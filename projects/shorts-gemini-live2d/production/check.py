"""Full encoded video/audio pass and extraction of inspection views."""
from film import *
from fractions import Fraction
def audio(p):
 h=hashlib.sha256()
 with av.open(str(p)) as c:
  s=c.streams.audio[0];assert s.rate==48000 and s.channels==2
  prior=None;frames=0
  for packet in c.demux(s):
   if packet.pts is None:continue
   if prior is not None: assert packet.pts==prior
   prior=packet.pts+packet.duration
   h.update(bytes(packet))
   for f in packet.decode():
    assert np.isfinite(f.to_ndarray()).all()
    frames+=f.samples
  assert abs(prior*s.time_base-Fraction(T['frames'],60))<=Fraction(1,1000)
  assert abs(frames-800*T['frames'])<=1024
 return dict(packetData=h.hexdigest(),samplesDecoded=frames,endTime=float(prior*s.time_base))
def sheet(pics,name,cols,width):
 ht=round(width*16/9)
 out=Image.new('RGB',(cols*(width+2),math.ceil(len(pics)/cols)*(ht+2)),'#2a3645')
 for i,im in enumerate(pics):out.paste(im.resize((width,ht),Image.Resampling.LANCZOS),((width+2)*(i%cols),(ht+2)*(i//cols)))
 out.save(Q/name,quality=94)
def cover():
 img=next(stream('misaka',18.88))[0]
 im=Image.new('RGB',(1080,1920),'#0f1828')
 # Vertical poster uses a clean source frame directly from our own recording.
 im.paste(img.crop((687,88,1267,668)).resize((1080,1080),Image.Resampling.LANCZOS),(0,840))
 d=ImageDraw.Draw(im)
 for y,line,z,co in [(570,'Gemini  ×  Live2D',47,mint),(664,'그림 한 장이',86,white),(775,'어떻게 윙크할까?',89,gold)]:
  assert label(d,540,y,line,z,co)<864
 im.save(O/'cover.jpg',quality=97,subsampling=0)
 with Image.open(O/'cover.jpg') as pic:
  sample=Image.new('RGB',(1135,667),'#29313f')
  for j,h in enumerate((1920,1350,1080)):
   sample.paste(pic.crop((0,960-h//2,1080,960+h//2)).resize((375,round(375*h/1080)),Image.Resampling.LANCZOS),(380*j,0))
  sample.save(Q/'cover-crops.jpg',quality=94)
def movie_check():
 assert len(pts:=read(Q/'decoded-source-pts.json'))==T['frames']
 times=[round((r['start']+r['end'])*30) for r in T['cues']]
 points=[a for a,*_ in cuts]+[T['frames']]
 extra=[0,149,189,257,326,434,564,688,828,930,1257,1347,1426,1440,1556,1597,1621,1690,1730,1780,1817,1908,2025,2270,2310,2368,2500,2570,2716,2860,2923,3004,3065,3191,3397,3493]
 inspect=set(times+extra+points[:-1]+[a-1 for a in points[1:]])
 shots={};motion=[];results={};headers=[];boxes={}
 for i,code in enumerate(cuts):
  a,name,at,crop,tag=code
  ts=pts[a:points[i+1]]
  if crop:
   assert all(0<=v-at-k/60+.00051<.151 for k,v in enumerate(ts))
   assert all(v>=u for u,v in zip(ts,ts[1:]))
  else:assert all(v is None for v in ts)
  motion.append(dict(start=a,stop=points[i+1],source=name,offset=at,xySize=crop,header=tag,sourcePtsCount=len(set(ts)) if crop else None))
 ref=audio(A/'sound.m4a')
 for lang in ('ko','en'):
  txt=(O/f'{P.name}.{lang}.srt').read_text('utf8')
  assert txt==''.join(f"{r['id']}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r[lang]}\n\n" for r in T['cues'])
 for kind in ('clean','captioned'):
  file=O/f'{P.name}.{kind}.mp4';snd=audio(file);assert snd==ref
  with av.open(str(file)) as c:
   st=c.streams.video[0];st.thread_count=1
   assert st.average_rate==60 and st.width==1080 and st.height==1920 and st.sample_aspect_ratio==1
   assert st.codec_context.name=='h264'
   last=None;deltas=[];dupes=0;worst=0;errors=[];count=0
   for n,f in enumerate(c.decode(st)):
    assert f.pts*f.time_base==Fraction(n,60)
    y=np.frombuffer(f.planes[0],np.uint8,count=1920*f.planes[0].line_size).reshape((1920,-1))[:,:1080]
    area=y[396:1380,48:1032]
    assert max(y[396:1380:12,:38].max(),y[396:1380:12,-38:].max())<40 and area[::7,::7].std()>10
    sm=area[::9,::9].astype(np.int16)
    if last is not None:
     mae=np.abs(sm-last).mean()
     dupes=dupes+1 if mae<.02 else 0;worst=max(worst,dupes)
     deltas.append(round(float(mae),4))
    last=sm
    if kind=='clean':
     assert y[1480:1720].max()<30
     if n in inspect:headers.append((n,y[:1430:11,::11].astype(np.int16).copy()))
    else:
     q=cue(n);r=y[1480:1720]
     if not q:assert r.max()<40
     else:
      b=np.where((r>200).sum(axis=0)>24)[0]
      assert b.size and abs((b[0]+b[-1])/2-540)<3,(n,q)
      assert b[0]>=100 and b[-1]<=980
      boxes[q]=[int(b[0]),int(b[-1])]
     if n in inspect:
      num,orig=headers[len(shots)];assert n==num
      errors.append(float(np.abs(y[:1430:11,::11].astype(np.int16)-orig).mean()))
      shots[n]=f.to_image().resize((375,667),Image.Resampling.LANCZOS)
    count+=1
   assert count==T['frames']
   if errors:assert max(errors)<3 and len(boxes)==19
   for row in motion:
    if kind=='captioned':
     ds=deltas[row['start']:row['stop']-1];row['movingFrames']=sum(v>.02 for v in ds)
     assert row['movingFrames']>0
   results[kind]=dict(frames=count,sha256=sha(file),bytes=file.stat().st_size,audio=snd,longestIntervalBelowLumaDelta002=worst,comparisonMaxMAE=max(errors,default=None))
   print(kind,results[kind],flush=True)
 sheet([shots[n] for n in times],'all-cues.jpg',5,210)
 sheet([shots[n] for a in points[1:-1] for n in (a-1,a)],'joins.jpg',6,159)
 sheet([shots[n] for n in extra],'actions.jpg',6,164)
 sheet([shots[n] for n in [189,564,930,1440,1908,2570,2923,3397]],'phone.jpg',4,375)
 save(Q/'encoded.json',dict(verified=results,subBounds=boxes,shots=motion,inspectedFrames=sorted(inspect),audioLevels=read(Q/'levels.json'),asr=read(Q/'readback/short.asr-review.json')['complete']))
if __name__=='__main__':
 if sys.argv[1]=='cover':cover()
 elif sys.argv[1]=='verify':
  # Offline single-thread, read-only software playback. Only QC notes and samples
  # are written. No encoder, ASR model, graphics device, or engine is started.
  import psutil
  if os.name=='nt':psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
  movie_check()
