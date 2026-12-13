"""Validate both masters, all frame and audio timestamps, every caption edge and the underlying shot."""
from edit035 import *
import av,struct
def validate_encoded():
 check_inputs();doc=read(qa/'encoded.json')
 assert doc['plan']==h and doc['frames']==timeline['frames'] and doc['dest']==dest.as_posix()
 assert doc['source']==sha(P/'edit035.py') and doc['annotation']==sha(P/'grid035.py')
 assert all(sha(dest/f)==v for f,v in doc['files'].items())
 return doc
def test_movie(k,segments):
 from grid035 import points
 pose_rows=points(engine['folder'],engine['trace'])
 side={8:0,9:0,12:0,24:0,30:0}
 entries={9:[None,None],12:[None,None]}
 gate={}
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
    r=pose_rows[idx];tick=int(r['tick'])
    pixels=frame.to_ndarray(format='rgb24')[478:1380,89:991].reshape(2,451,902,3).astype(np.int16)
    if i in (8,9,12):
     red,green,blue=np.moveaxis(pixels[:,165:315,580:],-1,0)
     flags=(red>144)&(red>green*1.84)&(green>2*blue)&(blue<43)&(green>48)
     counts=flags.sum(axis=(1,2))
     for k2,count in enumerate(counts):
      if i==8:assert count<10,(n,i,j,tick,count)
      elif count>=10 and entries[i][k2] is None:entries[i][k2]=tick
    if i==24:
     red,green,blue=np.moveaxis(pixels[1,99:194],-1,0)
     wall=int(((green>red*1.85)&(blue<green)&(green>74)).sum())
     if tick<=100:assert wall<40,(n,tick,wall)
     if tick in (100,112,124,148):gate[tick]=wall
    if i==30:
     # The fixed lower shot includes the first cone near x=225 and the last fence on the right.
     red,green,blue=np.moveaxis(pixels[1,180:298,180:260],-1,0)
     assert ((red>green*1.8)&(green>2*blue)&(red>145)).sum()>380
     red,green,blue=np.moveaxis(pixels[1,136:300,870:],-1,0)
     assert ((red>145)&(green>110)&(blue<125)).sum()>110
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
 assert all(v==cues[i-1]['count'] for i,v in side.items()) and marked==sum(side.values())
 print('Decoded cone entries and wall',entries,gate)
 assert entries=={9:[121,91],12:[81,61]}
 assert gate[100]<gate[112]<gate[124]<gate[148]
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
 res=dict(file=sha(file),coneTick=entries,greenPixels=gate,sectionFramesChecked=marked,sideFrames=side,frames=n+1,fps=60,width=1080,height=1920,duration=duration,decodedSamples=samples,decodedAudio=m.hexdigest(),
  sheet=sha(sheetfile),checks=errs,anchorMax=[max(r[j] for r in errs) for j in [1,2,3]],minimumSd=min(panes),lowContrastCompared=low,meanChange=round(float(np.mean(changes)),3),captionMismatch=black)
 store(qa/(k+'-audit.json'),res)
 print(k,n+1,res['anchorMax'],samples,duration,flush=True)
 assert all(a<limit for a,limit in zip(res['anchorMax'],[6,10,6]))
 return res
def meta():
 f=dest/'clean.mp4';idx=min((j for j,r in gameIndex.items()if r['shot']=='G1'),key=lambda j:abs(gameIndex[j]['sourcePts']/1000-43.20))
 assert abs(gameIndex[idx]['sourcePts']/1000-43.20)<.02
 cover=Image.new('RGB',(1080,1920),navy)
 with av.open(str(f)) as m:
  stream=m.streams.video[0];stream.thread_count=2
  m.seek(int(idx/60/stream.time_base),stream=stream)
  frame=next(z for z in m.decode(stream) if round(z.time*60)==idx)
  cover.paste(frame.to_image().crop((48,396,1032,1380)),(48,717))
 dr=ImageDraw.Draw(cover)
 text(dr,540,529,'셀레스트',70,white,875);text(dr,540,635,'주인공을 옆에 두면 뭐가 보일까?',68,gold,875)
 cover.save(dest/'cover.jpg',quality=97,subsampling=0)
 srcs=[source(k) for k in ('A29',)];cr=read(D/'game'/plan['clip']/'evidence.json')
 assert cr['author'].strip()=='TheTimebreaker' and cr['sha256']==plan['gameShots']['G1']['sha256']
 for lang in ['ko','en']:
  ko=lang=='ko'
  title=plan['title']+' #게임개발 #인디게임 #유니티 #셀레스트 #카메라' if ko else 'Celeste: Why put the hero off-center? #GameDev #IndieDev #Unity #Celeste #CameraDesign'
  assert title.count('#')==5 and len(title)<=100
  name='description.'+lang+'.txt';v=v3/'output/01'/name
  assert sha(v)==read(prev/'delivery.json')['01']['files'][name]
  template=v.read_text(encoding='utf-8-sig')
  intro='똑같은 길을 같은 속도로 달리는데 왜 한쪽에서 표지가 먼저 보일까요? 셀레스트에서 발판을 건너는 장면을 보고, 자전거 두 화면으로 앞쪽 여백과 방향 전환을 비교합니다.' if ko else 'Why does the same marker appear sooner at the same speed? Watch a platform crossing in Celeste and compare two views of one bicycle ride.'
  sign='주제 참고 영상' if ko else 'Topic references'
  game='게임 화면 출처' if ko else 'Gameplay sources'
  audio='배경음악　' if ko else 'Music　'
  credit=read(P/'trials/035-camera-survey.json')['credit']
  assert plan['notes'][2]==credit and 'c3IbaEYVUbY' in credit
  note='셀레스트의 장면 네 곳을 원래 속도로 무음 발췌했습니다. 가로 화면 전체를 유지하고 아래에 같은 순간의 부분 확대를 넣었습니다. 자전거 속도와 카메라의 이동 거리는 Unity 시연을 위해 정한 조건입니다. 게임 자체의 구현 방식은 추정하지 않았습니다.' if ko else 'Four silent gameplay excerpts play at their original speed. The full width is visible above a magnified detail from the same frame. Speeds and camera offsets belong to our separate Unity demonstrations. We make no claim about the internal settings of Celeste.'
  desc=intro+'\n\n'+template.split('\n\n',1)[1].split(sign)[0]+sign+'\n'+'\n'.join(src['channel']+' · '+src['url'] for src in srcs)+'\n\n'+game+'\n'+credit+'\nCeleste\n'+note+'\n\n'+audio+template.split(audio)[-1].strip()
  assert desc.count(credit)==1 and desc.index(credit)<desc.rindex(audio)
  assert desc.endswith('https://www.youtube.com/watch?v=ZOc84gXN-lg')
  for p,s in [('title.'+lang+'.txt',title),(name,desc)]:
   (dest/p).write_bytes((s+'\n').encode())
def run():
 doc=validate_encoded()
 with reserve('qa-035'):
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
