"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit061 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit061.py') and doc['annotation']==sha(P/'grid061.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid061 import trace,grid
 from score061 import pose,span
 last_idx=-1;tested=0;measured=0;dots=0
 pose_rows=trace(engine['folder'])
 side={c['id']:0 for c in cues if c['shot'].startswith('D')}
 entries={};gate={}
 tests={c['start']+j:(c['id'],j,index) for c in cues if c['id'] in side for j,(_,_,index) in enumerate(c['views'])}

 file=dest/(k+'.mp4')
 anchors={n:s for s in segments for n in [s['start'],s['end']-1,(s['end']+s['start'])//2]}
 marked=0;low=[]
 errs=[];mids=[];black=[];sampled=0;panes=[];changes=[];prev=None
 with av.open(str(file)) as f:
  assert len(f.streams.video)==len(f.streams.audio)==1
  stream=f.streams.video[0];stream.thread_count=3
  assert (stream.width,stream.height,stream.average_rate)==(1080,1920,60)
  for n,frame in enumerate(f.decode(stream)):
   assert abs(frame.time-n/60)<.00001 and frame.format.name=='yuv420p'
   pl=frame.planes[0];y=np.frombuffer(pl,np.uint8).reshape(-1,pl.line_size)[:1920,:1080]
   roi=y[396:1380:10,48:1032:10].astype(np.float32);panes.append(round(float(roi.std()),2))
   # A close view of a single material can be flat. Check each flagged
   # decoded frame against its precise annotated game crop, including edges.
   if n%1500==0:print(k,n,len(low),flush=True)
   if panes[-1]<=20:
    assert 0<=n<timeline['frames']
    c=next(q for q in cues if q['start']<=n<q['start']+q['count'])
    expected=np.asarray(material(c,n)).astype(np.int16)
    actual=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[396:1380,48:1032].astype(np.int16)
    err=float(np.abs(expected-actual).mean())
    a=expected[::5,::5].mean(2);a-=a.mean()
    z=actual[::5,::5].mean(2);z-=z.mean()
    detail=float((a*z).sum()/math.sqrt((a*a).sum()*(z*z).sum()))
    assert err<10 and detail>.96 and actual.max()-actual.min()>120,(n,err,detail)
    low.append([n,round(err,4),round(detail,6)])
   if prev is not None:changes.append(float(np.abs(roi-prev).mean()))
   prev=roi
   has=bool(np.count_nonzero(y[1480:1720:5,56:1024:5]>160)>85)
   if has!=(k=='captioned'):black.append(n)
   if n in tests:
    i,j,idx=tests[n]
    r=pose_rows[idx];tick=float(r['tick'])
    rgb=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()[478:1380,89:991].astype(np.int16)
    state=pose(i,int(tick))
    if idx!=last_idx:
     ref=np.array(grid(cues[i-1],j,engine),dtype=np.int16);last_idx=idx
    assert int(r['view'])==state['view'] and int(r['id'])==i
    assert int(r['frame'])==idx
    assert int(r['tick'])==state['tick']
    assert int(r['step'])==state['step'] and int(r['halls'])==len(state['halls'])
    x,y=[round(float(r[a])*902/1080) for a in ('atX','atY')]
    assert 0<x<902 and 92<y<827,(i,j,x,y)
    if state['person']:
     assert abs(float(r['feet'])-.01)<.001 and 1.1<float(r['top'])<2.1
     measured+=1
    if 56<=i<=59:
     cells=[(round(float(r['x'+str(k)])*902/1080),round(float(r['y'+str(k)])*902/1080)) for k in range(9)]
     for tile in state['halls']:
      cells.append((round(451+902*(tile%7-3)/state['size']),round(451+902*(tile//7-3)*math.sin(math.radians(state['pitch']))/state['size'])))
     assert len(cells)==17
     for k0,(xx,yy) in enumerate(cells):
      red,green,blue=np.median(rgb[yy-2:yy+3,xx-2:xx+3],axis=(0,1))
      if 9<=k0<9+state['hallCount']:assert red>180 and green>blue+45,(i,j,k0,red,green,blue)
      else:assert green>red+55 and blue>red+55,(i,j,k0,red,green,blue)
      dots+=1
    box=np.s_[max(85,y-232):min(824,y+232):3,max(0,x-232):min(902,x+232):3]
    ref_part=ref[box];zone=rgb[box]
    err=float(np.abs(zone-ref_part).mean())
    a=ref_part.mean(2);a-=a.mean()
    z=zone.mean(2);z-=z.mean()
    assert a.std()>1 and z.std()>1,(i,j,x,y)
    corr=float((a*z).sum()/math.sqrt((a*a).sum()*(z*z).sum()))
    assert corr>.94 and err<13,(i,j,idx,x,y,err,corr)
    probe_key=f'{i}-centre'
    if probe_key not in entries or entries[probe_key][1]<err:entries[probe_key]=[n,err,x,y,corr]
    tested+=1
    if j==cues[i-1]['count']-1:
     gate[str(i)]=dict(frame=n,tick=int(tick),point=[x,y],
         measurement={k:state[k] for k in ('trail','seen','halls','step','options','hallCount','person')})
    side[i]+=1;marked+=1
   if n not in anchors:continue
   sub=anchors[n];c=cues[sub['id']-1];template=label(c,sub)
   pic=np.asarray(compose(c,n,template));decoded=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()
   def mae(a,b):return round(float(np.mean(np.abs(a.astype(np.int16)-b))),3)
   mr=mae(decoded[396:1380,48:1032],pic[396:1380,48:1032])
   mt=mae(decoded[:384],pic[:384]);ms=mae(decoded[1480:1720],pic[1920:] if has else pic[1480:1720])
   errs.append([n,mt,mr,ms])
   if n==(sub['end']+sub['start'])//2:
    mids.append(Image.fromarray(decoded).resize((180,320),Image.Resampling.LANCZOS))
    if k=='captioned' and sub['id'] in range(1,68):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score061 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==55
 def sample(i):return gate[str(i)]['measurement']
 assert [len(sample(i)['trail'])for i in (35,43,45)]==[6,5,4]
 assert sample(35)['halls']==sample(45)['halls']==sample(50)['halls'][:5]
 assert sample(50)['trail']==[0,1,4,7,8] and sample(57)['hallCount']==8
 assert sample(53)['halls']==sample(59)['halls']!=sample(65)['halls']
 assert len(sample(65)['seen'])==9 and len(sample(65)['halls'])==8
 assert measured==sum(cnt for i,cnt in side.items() if sample(i)['person'])>354
 assert dots==17*sum(side[i] for i in range(56,60))>782
 assert tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==55
 print('Checked',tested,'projected features across',len(gate),'lines.')
 assert not black and len(low)==sum(v<=20 for v in panes),(black[:8],min(panes))
 sheet=Image.new('RGB',(6*180,320*math.ceil(len(mids)/6)))
 for j,im in enumerate(mids):sheet.paste(im,(j%6*180,j//6*320))
 sheetfile=qa/(k+'-decoded.jpg');sheet.save(sheetfile,quality=96)
 m=hashlib.sha256();samples=0;duration=0
 with av.open(str(file)) as f:
  stream=f.streams.audio[0];duration=float(stream.duration*stream.time_base)
  assert stream.codec_context.sample_rate==48000 and len(stream.layout.channels)==2
  for packet in f.decode(stream):
   assert abs(packet.time-samples/48000)<1/48000
   y=packet.to_ndarray();m.update(y.tobytes());samples+=packet.samples
 assert 0<=samples-timeline['frames']*800<1024 and abs(duration-timeline['frames']/60)<.001
 res=dict(file=sha(file),avatarFrames=measured,passageSamples=dots,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==17068544]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'섀터드 픽셀 던전처럼 미로를',63,white,875);text(dr,540,635,'만들다 막히면 어디까지 돌아갈까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A62',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Only Incrementals' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #로그라이크 #유니티 #인디게임 #프로그래밍' if ko else 'How do you finish a maze at a dead end? #ShatteredPixelDungeon #GameDev #Unity #Roguelike #IndieGame'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='아홉 곳을 잇는 미로를 만들다 여섯 번째에서 막혔어요. 왔던 길을 되짚으면 이미 만든 길도 사라질까요? 섀터드 픽셀 던전의 복도를 오가며 갈림길을 살펴보고, 직접 만든 미로에서 네 번째 자리까지 돌아가 봅니다.' if ko else 'You hit a dead end at spot six of nine. Does walking back erase the path? Watch a corridor in Shattered Pixel Dungeon, then retrace our maze builder’s steps to spot four.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='동일한 복도를 오가고 문을 지나면 보이는 범위가 달라지는 여섯 구간을 원래 속도로 사용했습니다. 게임 화면 일부를 잘라 같은 순간을 아래에 확대했고 소리는 제외했습니다. 한 층을 구역으로 나누는 예는 고전 로그의 한 판본을 참고했습니다. 아홉 지점을 잇는 과정은 Unity로 만든 독립 실험입니다. 화면에 보인 게임이 이 순서로 길을 만든다고 추정하지 않습니다.' if ko else 'Six muted gameplay excerpts at normal speed. The lower crop magnifies the same moment. The floor layout example draws on one version of Rogue. Our nine-point maze is a separate Unity experiment. The footage shows exploration and visibility, not how Shattered Pixel Dungeon generates its levels.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nShattered Pixel Dungeon\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-061'):
  a,b=[test_movie(k,split()) for k in ('captioned','clean')]
  assert a['decodedAudio']==b['decodedAudio'] and a['frames']==b['frames']
  decoded=hashlib.sha256()
  with av.open(str(media/'master.m4a')) as src:
   for pcm in src.decode(audio=0):decoded.update(pcm.to_ndarray().tobytes())
  assert decoded.hexdigest()==a['decodedAudio']
  assert all(max(o['anchorMax'])<9 for o in [a,b])
  meta()
  store(qa/'validation.json',dict(encodedSha=sha(qa/'encoded.json'),captioned=sha(qa/'captioned-audit.json'),clean=sha(qa/'clean-audit.json'),audio=a['decodedAudio'],files={p.name:sha(p) for p in dest.iterdir() if p.is_file()},userApproved=False))
 print('Decoded both',sha(qa/'validation.json'))
if __name__=='__main__':run()
