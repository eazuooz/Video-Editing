"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit057 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit057.py') and doc['annotation']==sha(P/'grid057.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid057 import trace,grid
 from score057 import pose,span
 last_idx=-1;tested=0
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
     if 3<=state['view']<=6:
      px=146+394*state['x'] if state['view']==6 else 328+424*state['x']
      assert abs(x-px*902/1080)<1 and abs(y-539*902/1080)<1
     if i in (58,59):
      at=state['scanA' if i==58 else 'scanB']
      assert abs(x-(125+830*at)*902/1080)<1
      assert int(r['countA'])==state['countA'] and int(r['countB'])==state['countB']
     assert int(r['tint']) in (0x51e3ff,0xffbc41,0xff9269)
     diff=(median[2]-median[0])*(1 if int(r['tint'])==0x51e3ff else -1)
     assert diff>40,(i,j,idx,x,y,median)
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
         measurement={k:state[k] for k in ('left','right','countA','countB','flood','cut','x') if k in state})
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
    if k=='captioned' and sub['id'] in range(1,63):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 from score057 import pose,span
 assert set(gate)==set(map(str,side))
 for code,row in gate.items():
  i=int(code)
  last=pose(i,span(i)[1])
  assert row['tick']==last['tick']
 assert len(gate)==49
 def sample(i):return gate[str(i)]['measurement']
 assert sample(23)['left']['dots']==[.5,.5,.5,-.5]
 assert sample(36)['left']['rows']==[.5,0] and sample(36)['left']['value']==.25
 assert sample(37)['x']==.25 and sample(37)['left']['weights'][0]==.103515625
 assert sample(42)['left']['plain']==2 and sample(43)['right']['plain']==-1
 assert sample(46)['left']['value']==sample(46)['right']['value']==.25
 assert [sample(i)['countA'] for i in (57,58,59)]==[0,37,37]
 assert [sample(i)['countB'] for i in (57,58,59)]==[0,0,5]
 assert tested==marked==timeline['engineFrames'] and len(entries)==len(gate)==49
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
 res=dict(file=sha(file),projectedPixels=entries,projectedSamples=tested,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx,=[j for j,r in gameIndex.items() if r['sourcePts']==28697669]
 assert gameIndex[idx]['id'] in (2,3)
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'발헤임 같은 언덕을 만들려다',63,white,875);text(dr,540,635,'왜 가시밭이 됐을까?',67,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A56',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Gabriel Faro' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #절차적생성 #유니티 #인디게임 #발헤임' if ko else 'Why do random hills turn into spikes? #Valheim #GameDev #PerlinNoise #Unity #IndieGame'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='발헤임에서처럼 걷기 좋은 언덕을 만들고 싶은데, 점마다 주사위를 굴리니 가시밭이 됐어요. 옆 칸과 화살표를 같이 쓰면 왜 달라질까요? 두 칸이 만나는 선에서 높이를 계산하고, 같은 높이까지 물을 부어 물가가 어떻게 달라지는지 보세요.' if ko else 'We wanted a rolling hill like the ones we explore in Valheim. Rolling the dice at each point gave us spikes. What changes when neighbouring squares share arrows? Compare the heights along their seam, then count where the two profiles meet the water.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=cr['author']+' · '+cr['title']+'\n'+cr['url']+'\n'+cr['license']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='발헤임 건축 장면에서 고른 여섯 구간은 원래 속도로 소리를 빼고 위아래에 같은 시각의 전체 화면과 확대 화면을 배치했습니다. 게임의 구체적인 지형 계산법은 화면으로 판단하지 않습니다. Unity 시연에서는 개선된 펄린 노이즈를 2차원에서 설명합니다. 꼭짓점에서 한 점으로 향하는 변위와 단위 방향의 내적 네 개를 가로로 두 번, 세로로 한 번 섞습니다. 두 지형의 가로 길이와 높이 범위, 단면 위치와 수면을 맞췄습니다. 37회와 5회는 이 단면에서 얻은 값입니다.' if ko else 'Six Valheim construction excerpts play at source speed, muted, with matching detail views. The footage does not establish the terrain algorithm used by Valheim. Our Unity demonstration uses a 2D example of improved Perlin noise. We blend four corner dot products twice horizontally and once vertically. Both profiles have the same width, height range, slice location and water level. The 37 and 5 crossings are specific to these profiles.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join(plan['docs'])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nValheim\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-057'):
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
