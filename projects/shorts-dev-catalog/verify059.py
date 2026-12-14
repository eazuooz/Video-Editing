"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit059 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit059.py') and doc['annotation']==sha(P/'grid059.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid059 import trace,grid
 from score059 import pose,span
 last_idx=-1;tested=0;measured=0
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
    probes=[]
    for q in (0,):
     x,y=[round(float(r[a])*902/1080) for a in ('x','y')]
     assert 0<x<902 and 92<y<827,(i,j,q,x,y)
     # Check the point on the actual encoded frame, then check its surrounding view.
     median=np.median(rgb[y-2:y+3,x-2:x+3],axis=(0,1))
     area=rgb[y-5:y+6,x-5:x+6]
     source=ref[y-5:y+6,x-5:x+6]
     assert np.abs(area-source).mean()<26,(i,j,q,median)
     assert area.max()>162 and np.max(np.ptp(area,axis=2))>30,(i,j,q,median)
     assert int(r['tint'])==0x51e3ff and median[2]-median[0]>40,(i,j,idx,x,y,median)
     assert all(int(r[a])==state[a] for a in ('apples','ore','island','count','total','valid'))
     from lock059 import numbers,bar_samples
     for lx,ly,digit in numbers(state):
      for bx,by,active in bar_samples(lx,ly,digit):
       dx,dy=round((bx+.5)*902/1080-.5),round((by+.5)*902/1080-.5)
       rr,gg,bb=np.median(rgb[dy-1:dy+2,dx-1:dx+2],axis=(0,1))
       assert (rr+gg<246)==active,(i,j,idx,digit,dx,dy,active,rr,gg)
       measured+=1
     probes.append([int(u) for u in median])
     box=np.s_[max(92,y-160):min(827,y+160):3,max(0,x-160):min(902,x+160):3]
     ref_part=ref[box];zone=rgb[box]
     err=float(np.abs(zone-ref_part).mean())
     a=ref_part.mean(2);a-=a.mean()
     z=zone.mean(2);z-=z.mean()
     assert a.std()>1 and z.std()>1,(i,j,q,x,y)
     corr=float((a*z).sum()/math.sqrt((a*a).sum()*(z*z).sum()))
     assert corr>.94 and err<13,(i,j,idx,q,x,y,err,corr)
     probe_key=f'{i}-{q}'
     if probe_key not in entries or entries[probe_key][1]<err:entries[probe_key]=[n,err,x,y,corr]
     tested+=1
    if j==cues[i-1]['count']-1:
     gate[str(i)]=dict(frame=n,tick=int(tick),rgb=probes,
         measurement={k:state[k] for k in ('digits','island','total','valid','ore','apples','count') if k in state})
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
    if k=='captioned' and sub['id'] in range(1,65):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score059 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==52
 def sample(i):return gate[str(i)]['measurement']
 assert sample(25)['ore']==3 and sample(25)['apples']==5 and sample(25)['count']==2
 assert sample(32)['ore']==0 and sample(32)['apples']==5 and sample(32)['island']==2
 assert sample(39)['digits']==[2,5,1,8] and sample(40)['digits']==[2,7,1,0]
 assert sample(42)['digits']==[2,5,2,9] and sample(45)['apples']==5
 assert sample(46)['digits']==[2,6,1,8] and not sample(46)['valid']
 assert sample(52)['digits']==[5,2,1,8] and sample(52)['valid']
 assert sample(57)['island']==5 and sample(57)['apples']==2
 assert sample(62)['digits']==[2,5,1,8] and sample(62)['ore']==0
 assert measured>12614 and measured%7==0
 assert tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==52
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
 res=dict(file=sha(file),segmentSamples=measured,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==3698688]
 assert gameIndex[idx]['id'] in (33,34)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'팩토리오에서 캔 광석을',63,white,875);text(dr,540,635,'공책에 저장할 수 있을까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A60',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='FlyMaker Raw Footage' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #팩토리오 #유니티 #인디게임 #프로그래밍' if ko else 'Could you save ore on paper? #Factorio #GameDev #Unity #IndieGame #Programming'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='광산에서 광석 세 개를 캤고 사과도 다섯 개 챙겼습니다. 그런데 종이에 적힌 대로 다시 시작하니 사과만 남았습니다. 네 자리 중 두 자리를 맞바꾸면 무슨 일이 생길까요?' if ko else 'Three pieces of ore and five apples. Why do only the apples come back when we read our note? Watch what happens when two of the four digits trade places.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='팩토리오 여섯 구간을 원래 속도로 보여 주고 같은 순간의 물건과 지형을 확대했습니다. 게임 소리는 뺐습니다. 미국판 캐슬바니아 II의 암호와 젤다의 전설의 배터리 저장을 살펴본 다음, Unity에서 종이 암호를 직접 설계했습니다. 이 실험은 팩토리오의 저장 방식을 가정하지 않습니다. 섬 번호와 사과 수, 종이 번호에 합계의 끝자리를 붙입니다. 2518을 2618로 옮긴 실수는 드러나지만 5218도 합은 8이라서 자리를 바꾼 실수는 지나칩니다.' if ko else 'Six muted Factorio clips play at normal speed with a matching detail view. We look at passwords in the US release of Castlevania II and battery saves in The Legend of Zelda. Our Unity experiment uses a custom paper code independent of Factorio’s save system. We write the island, apple count and slip number, then the last digit of their sum. The check catches 2618 in place of 2518, but swapping the first two digits to get 5218 leaves the sum at eight.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nFactorio\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-059'):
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
