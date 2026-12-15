"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit060 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit060.py') and doc['annotation']==sha(P/'grid060.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid060 import trace,grid
 from score060 import pose,span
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
     assert all(int(r[a])==state[a] for a in ('seed','cursor','slot','prize','split','swap','counters'))
     from lock060 import numbers,bar_samples
     for lx,ly,digit,scale in numbers(state):
      for bx,by,active in bar_samples(lx,ly,digit,scale):
       dx,dy=round((bx+.5)*902/1080-.5),round((by+.5)*902/1080-.5)
       rr,gg,bb=np.median(rgb[dy-1:dy+2,dx-1:dx+2],axis=(0,1))
       assert (rr+gg>=330)==active,(i,j,idx,digit,dx,dy,active,rr,gg)
       measured+=1
     if state['view']==2:
      for dot in range(8):
       dx,dy=round((240.5+(dot%4)*200)*902/1080-.5),round((575.5+(dot//4)*197)*902/1080-.5)
       green=int(np.median(rgb[dy-1:dy+2,dx-1:dx+2,1]))
       assert (green>120)==(dot<state['counters']),(i,j,idx,dot,green)
       dots+=1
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
         measurement={k:state[k] for k in ('seed','cursor','slot','prize','split','swap','counters','high','low') if k in state})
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
    if k=='captioned' and sub['id'] in range(1,66):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score060 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==53
 def sample(i):return gate[str(i)]['measurement']
 assert (sample(15)['counters'],sample(16)['counters'])==(8,3)
 assert sample(22)['high'][:2]==sample(22)['low']==[2,4]
 assert (sample(27)['seed'],sample(30)['seed'],sample(30)['slot'])==(1,2,4)
 assert sample(45)['low']==[2,4,3] and sample(45)['prize']==3
 assert sample(50)['low']==[2,2,4] and sample(50)['prize']==4
 assert sample(56)['slot']==4 and sample(56)['prize']==1 and sample(56)['swap']
 assert sample(61)['low']==[2,4,3] and sample(61)['prize']==3
 assert measured==sum(len(list(numbers(pose(i, int(pose_rows[idx]['tick'])))))*7 for i,j,idx in tests.values())>8057
 assert dots==8*sum(side[i] for i in range(10,17))>664
 assert tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==53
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
 res=dict(file=sha(file),segmentSamples=measured,dotSamples=dots,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==4211712]
 assert gameIndex[idx]['id'] in (1,2)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'발라트로에서 같은 시드를 쓰면',63,white,875);text(dr,540,635,'같은 카드가 나올까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A61',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='OnlyGameplay' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #발라트로 #유니티 #인디게임 #프로그래밍' if ko else 'Same seed, same cards? #Balatro #GameDev #Unity #IndieGame #Programming'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='어제 두 번째 상자에서 왕관을 뽑았어요. 똑같이 시작했는데 오늘은 왜 진주가 나왔을까요? 발라트로의 팩을 열어 보고 보물 상자 두 줄로 차이를 짚어 봅니다.' if ko else 'Yesterday the second chest held a crown. Today you start with the same number but get a pearl. Why? Watch a pack open in Balatro, then follow two rows of treasure chests.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='발라트로 한 판에서 여섯 구간을 원래 속도로 보여 주고 같은 순간의 선택란, 팩, 결과표를 확대했습니다. 게임 소리는 제외했습니다. 점보 팩과 기본 팩은 크기도 다르고, 이 판에서 시드를 직접 입력하는 모습은 나오지 않습니다. 포켓몬 에메랄드와 다음 세대의 출발 조건도 짚습니다. Unity의 네 칸 실험에는 보물과 반짝임이 한 줄을 쓰는 경우와 따로 쓰는 경우가 있습니다. 여기서 쓰는 짧은 숫자 규칙은 설명을 위해 만들었습니다.' if ko else 'Six muted clips from one Balatro run play at normal speed with a magnified view. The Jumbo and regular packs differ in size. The footage does not show anyone entering a seed. We also compare the starting conditions in Pokémon Emerald and the next generation. Our Unity model uses a short sequence invented for this lesson to compare a shared draw with separate draws for treasure and sparkles.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nBalatro\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-060'):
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
