"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit037 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit037.py') and doc['annotation']==sha(P/'grid037.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid037 import points
 pose_rows=points(engine['folder'],engine['trace'])
 side={i:0 for i in [7,17,20,24,29]}
 entries={};gate={}
 tests={c['start']+j:(c['id'],j,index) for c in cues if c['id'] in side for j,(_,_,index) in enumerate(c['views'])
        if c['exampleStart']<=j<c['exampleStart']+c['exampleFrames']}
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
    assert n in gameIndex,(n,panes[-1])
    c=cues[gameIndex[n]['id']-1]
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
    assert tick==j-cues[i-1]['exampleStart']
    yellow=(red>175)&(green>130)&(blue<121)&(red>green*1.08)
    if i==7:
     for origin in (120,240):
      if tick in (origin-1,origin):
       # The amber lamps flank the track. Exclude tan scenery between the two gateposts.
       light=(red>198)&(green>150)&(blue<106)
       lamps=[int(light[122:172,x:x+54].sum()) for x in (75,772)]
       assert all(v>2050 if tick==origin else v<100 for v in lamps),(tick,lamps)
       area=sum(lamps)
       assert (area>3100 if tick==origin else area<350),(tick,area)
       entries[str(int(tick))]=[n,area]
    else:
     origin=180 if i==29 else 60
     if tick in (origin-1,origin):
      area=int(yellow[112:210,408:568].sum())
      assert (area>1200 if tick==origin else area<250),(i,tick,area)
      gate[str(i)+'-'+str(int(tick))]=[n,area]
    if tick%15==0:
     expected=np.asarray(grid(cues[i-1],j,engine),dtype=np.int16)[600:]
     assert np.mean(abs(expected-rgb[600:]))<10,(i,tick)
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
    if k=='captioned' and sub['id'] in range(1,33):
     Image.fromarray(decoded).resize((375,667),Image.Resampling.LANCZOS).save(qa/f'encoded-{n}.png')
  assert n+1==timeline['frames'] and len(anchors)==len(errs)
 assert all(v==cues[i-1]['exampleFrames']for i,v in side.items()) and marked==sum(side.values())==1500
 print('Gate changes',entries,gate)
 assert len(entries)==4 and len(gate)==8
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
 f=dest/'clean.mp4';idx=min((j for j,r in gameIndex.items()if r['shot']=='G1'),key=lambda j:abs(gameIndex[j]['sourcePts']/1000-115.60))
 assert abs(gameIndex[idx]['sourcePts']/1000-115.60)<.02
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'트랙매니아',70,white,875);text(dr,540,635,'결승선에서 바로 곡을 바꾸면?',68,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A31',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='GranaDy' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #인디게임 #유니티 #트랙매니아 #게임음악' if ko else "Change the music at Trackmania’s finish line? #GameDev #IndieDev #Unity #Trackmania #GameAudio"
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='트랙매니아에서 차가 결승선에 도착하면 음악도 바로 바꿔야 할까요? 같은 주행에 다른 음악을 얹었습니다. 불이 들어오는 순간부터 두 박을 세어 보세요. 두 곡 사이에 네 음을 넣으면 어떤 차이가 날까요?' if ko else 'Should the music switch the instant a car reaches the finish line in Trackmania? Count two beats from the light. Listen to the same run with different transitions and hear what happens when four notes connect the tunes.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=read(P/'trials/037-game-survey.json')['credit']
  assert plan['notes'][2]==credit and 'g8ijyQu_6ao' in credit
  note='실제 주행은 원래 속도로 다섯 구간을 무음 발췌해 세로 화면에 맞춰 잘랐습니다. 직접 만든 Unity 코스와 자작곡으로 적응형 음악을 실험했습니다. 게임 자체의 음악이나 내부 구현을 설명하지 않습니다.' if ko else 'Five silent gameplay excerpts are cropped for portrait viewing at their original speed. The Unity track and original score illustrate adaptive music. The examples make no claim about the game’s own music system.'
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nTrackmania\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  desc=desc.replace(audio,audio+('음악 실험 구간에서 배경음 소거, 전후 감쇠 및 복귀 · ' if ko else 'Background muted for the five music examples, with fades around them. '),1)
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-037'):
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
