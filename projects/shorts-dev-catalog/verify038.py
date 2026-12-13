"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit038 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit038.py') and doc['annotation']==sha(P/'grid038.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid038 import points
 pose_rows=points(engine['folder'],engine['trace'])
 side={i:0 for i in [9,10,11,12,26,44,45,48,50,55,56]}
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
    actual=frame.to_ndarray(format='rgb24')[396:1380,48:1032].astype(np.int16)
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
    rgb=frame.to_ndarray(format='rgb24')[478:1380,89:991].astype(np.int16)
    red,green,blue=np.moveaxis(rgb,-1,0)
    if i in (9,10,11,12):
     x=round(float(r['nearX'])*902/1080)
     red_count=int(((red>168)&(red>green*1.5)&(blue<155))[488:520,x+18:x+90].sum())
     assert red_count>570,(i,j,tick,x,red_count)
     if i==9 and tick in (0,100):entries.setdefault(str(int(tick)),[n,x,red_count])
    if i==26:
     # Blue probe and its arrow stay left of the grid boundary even after switching.
     x=round(451+302*(.3+.66*(tick/100)**2*(3-2*tick/100)-1))
     blue_count=int(((blue>140)&(blue>red*1.6))[586:619,x-16:x+17].sum())
     assert x<451 and blue_count>170,(i,tick,blue_count)
     gate.setdefault('nearest'+r['nearest'],[n,x,blue_count])
    if i in (44,45) and int(r['done'])==6:
     brightness=float(rgb[335:354,796:821].mean()) if i==44 else float(rgb[560:579,796:821].mean())
     gate.setdefault('thin' if i==44 else 'dense',[n,round(brightness,2)])
    if i in (48,50):
     gate.setdefault('shade' if i==48 else 'light',[n,round(float(rgb[455:465,585:601].mean()),2)])
    if i in (55,56) and (tick==0 or i==56):
     area=blue[:390,40:860].astype(float)
     gate.setdefault('day' if i==55 else 'night',[n,round(float(area.mean()),3)])
    side[i]+=1;marked+=1
   if n not in anchors:continue
   sub=anchors[n];c=cues[sub['id']-1];template=label(c,sub)
   pic=np.asarray(compose(c,n,template));decoded=frame.to_ndarray(format='rgb24')
   def mae(a,b):return round(float(np.mean(np.abs(a.astype(np.int16)-b))),3)
   mr=mae(decoded[396:1380,48:1032],pic[396:1380,48:1032])
   mt=mae(decoded[:384],pic[:384]);ms=mae(decoded[1480:1720],pic[1920:] if has else pic[1480:1720])
   errs.append([n,mt,mr,ms])
   if n==(sub['end']+sub['start'])//2:
    mids.append(Image.fromarray(decoded).resize((180,320),Image.Resampling.LANCZOS))
    if k=='captioned' and sub['id'] in range(1,61):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 print('Flag, probe, attenuation, viewpoint and stars',entries,gate)
 assert entries['0'][1]==451 and entries['100'][1]==301
 assert gate['nearest0'][1]<gate['nearest1'][1]<451
 assert gate['thin'][1]+50<gate['dense'][1]
 assert gate['light'][1]>gate['shade'][1]+10
 assert gate['day'][1]>gate['night'][1]+75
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
 res=dict(file=sha(file),flagPixels=entries,landmarks=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx=min((j for j,r in gameIndex.items()if r['shot']=='G1'),key=lambda j:abs(gameIndex[j]['sourcePts']/30000-369.03))
 assert abs(gameIndex[idx]['sourcePts']/30000-369.03)<.02
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'호라이즌 제로 던의 구름은',70,white,875);text(dr,540,635,'왜 그림 한 장으로 끝나지 않을까?',64,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A33','C46')];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='Improvised Gameplay' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #인디게임 #유니티 #호라이즌제로던 #그래픽스' if ko else "Why aren't Horizon Zero Dawn's clouds flat? #GameDev #IndieDev #Unity #HorizonZeroDawn #Graphics"
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='카메라를 옮겨도 하늘은 제자리인데, 구름이 산을 가리는 정도는 왜 달라질까요? 여섯 장의 하늘 사진을 접는 것부터 시작해, 같은 산에서 오는 빛이 서로 다른 두 길을 지나는 모습을 살펴봅니다.' if ko else "Why does the sky stay put when the camera moves? Fold six pictures into a skybox, build a cloud with depth and compare two paths from a mountain to the viewer."
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=read(P/'trials/038-game-survey.json')['credit']
  assert credit in plan['notes'] and plan['clip'] in credit
  note='호라이즌 제로 던의 실제 화면 다섯 구간을 원속도로 무음 발췌해 정사각형으로 배치하고 설명을 더했습니다. 관측소와 빛의 양은 Unity 설명용 모형의 결과입니다. 별빛과 대기는 밝기 차이를 보여 주는 예시입니다.' if ko else 'Five excerpts from Horizon Zero Dawn are muted, cropped to a square and annotated at original speed. The lookout, transmitted percentages and star visibility are illustrative Unity experiments.'
  note+='\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+'\n'.join([plan['docs'][1],plan['docs'][-1]])
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nHorizon Zero Dawn\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-038'):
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
