"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit058 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit058.py') and doc['annotation']==sha(P/'grid058.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid058 import trace,grid
 from score058 import pose,span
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
     assert all(int(r[a])==state[a] for a in ('lit','phase','index','count'))
     assert abs(state['travel']-float(r['travel']))<.00001
     if i<=34:
      dist=state['travel'];at=min(int(dist),4);path=state['pathA']
      lane=path[at]+(dist-at)*(path[at+1]-path[at])
      par=298+(lane+1.5)*107 if state['view']==3 else 540+(lane+1.5)*137
      assert abs(x-par*902/1080)<1
     if i>=35:
      from lock058 import lamp_points
      for lx,ly,light in lamp_points(state):
       dx,dy=round(lx*902/1080),round((ly+14)*902/1080)
       patch=rgb[dy-2:dy+3,dx-2:dx+3]
       rr,gg,bb=np.median(patch,axis=(0,1))
       tag=1 if rr>212 and gg>183 else 0 if gg>91 and bb>119 else -1
       assert tag==light,(i,j,idx,dx,dy,light,(rr,gg,bb))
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
         measurement={k:state[k] for k in ('pathA','pathB','travel','index','lamps','lit','phase','count') if k in state})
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
 from score058 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==52
 def sample(i):return gate[str(i)]['measurement']
 assert sample(20)['pathA'][2]==-2 and sample(20)['pathB'][2]==0
 assert sample(22)['pathA'][3:]==sample(22)['pathB'][3:]==[-1,-2,-3]
 assert sample(40)['lamps'][:5]==[0,0,1,0,0] and sample(42)['lamps'][5:]==[0,1,0,0,0]
 assert sample(59)['lamps']==sample(63)['lamps']
 assert [i for i,q in enumerate(sample(59)['lamps']) if q]==[2,8,10,11,12,13,14,18,22]
 assert [sample(i)['count'] for i in (59,63)]==[25,5] and measured>3885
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
 res=dict(file=sha(file),lampSamples=measured,projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==58783]
 assert gameIndex[idx]['id'] in (2,3)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'트랙매니아에서 운전하던 키로',63,white,875);text(dr,540,635,'화살표도 그릴 수 있을까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A58',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='GranaDy' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #트랙매니아 #유니티 #인디게임 #프로그래밍' if ko else 'Can steering keys draw an arrow? #Trackmania #GameDev #Unity #IndieGame #Programming'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='운전할 때 누르는 두 방향으로 그림까지 그려 볼게요. 다섯 번 눌러 같은 장소에 도착한 두 차가 다른 길을 지난 이유부터 찾아보세요. 차가 읽던 기록을 전구에 연결하면 어느 쪽을 가리킬까요?' if ko else 'Two cars arrive at the same spot in five beats. Where did their routes split? Follow one set of steering inputs from the road to a panel of lamps and see which way the sign points.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='트랙매니아에서 고른 여섯 구간의 소리를 빼고 원래 속도로 전체 화면과 같은 시점의 확대 화면을 나란히 배치했습니다. 실제 플레이 영상만으로 누른 키나 게임 내부 방식을 알 수는 없습니다. Unity 실험에서 왼쪽은 끄고 오른쪽은 켭니다. 다섯 줄을 한꺼번에 읽으면 같은 표시를 25박자에서 5박자로 줄일 수 있습니다. 프로그램 카운터는 다음 명령 위치를 가리키는 책갈피에 비유했습니다. SGDQ 2022에서 TASBot, Sauraen, Savestate, dwangoAC가 선보인 시간의 오카리나 시연에서는 새로운 명령까지 실행했습니다. 여기서는 미리 만든 두 규칙만 사용합니다.' if ko else 'We muted six Trackmania excerpts and paired each full frame with a detail at the same time and speed. Footage alone cannot establish exact inputs or game internals. In our Unity model, left turns a lamp off and right turns it on. Reading five rows at once takes five beats instead of 25. Our bookmark represents the program counter, which indicates the next instruction. The Ocarina of Time demonstration by TASBot, Sauraen, Savestate and dwangoAC at SGDQ 2022 ran new instructions. Our model uses two preset rules.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nTrackmania\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-058'):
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
