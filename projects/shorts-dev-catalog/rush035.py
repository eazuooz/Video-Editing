from fractions import Fraction
from cue035 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'다음 발판이 보이는 순간',2:'다리로 이어지는 길',15:'방향이 바뀌는 순간',21:'방을 넘어가는 순간',31:'다음 발판의 위치',32:'한눈에 보이는 발판들'}
 for x,y,s,n,col in [(169,41,'셀레스트',34,mint),(646,41,words[index],39,gold),(825,879,'부분 확대',39,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f)
  assert r-l<(303 if x!=646 else 595)
  d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,col,font=f)
 d.rectangle((320,20,323,62),fill='#486178')
 d.rounded_rectangle((18,650,663,971),radius=9,outline=mint,width=5)
 return im

# The full-width view above stays untouched. Only the labelled detail follows an area of interest.
targets={
 'G1':[(40000,1475,431),(41100,1580,470),(41467,950,544),(42067,360,678),(43033,732,702),(44000,1160,718),(45000,500,760)],
 'G2':[(457000,960,368),(459650,950,502),(460480,1060,510),(460940,963,625),(461580,1145,410),(463000,1060,518)],
 'G3':[(431000,537,380),(434983,1040,510),(435980,1060,280),(436983,990,185),(437350,970,860),(438000,1060,810)],
 'G4':[(130000,337,633),(131150,378,417),(132283,415,304),(133417,1051,504),(134567,1447,786),(135700,1554,458),(136833,1280,892),(137980,1240,580)]}
def detail(key,ms):
 knots=targets[key]
 x,y=[round(np.interp(ms,[a[0]for a in knots],[a[j]for a in knots]))for j in (1,2)]
 x=min(1560,max(360,x));y=min(175+730,max(175,y))
 return (x-360,y-175,x+360,y+175)
def panel(pic,idx,shot,ms):
 assert shot['viewport']==[0,0,1920,1080] and pic.size==(1920,1080)
 im=plate(idx).copy()
 im.paste(pic.resize((984,554),Image.Resampling.LANCZOS),(0,82))
 box=detail(shot['window'],ms)
 im.paste(pic.crop(box).resize((630,306),Image.Resampling.LANCZOS),(26,658))
 return im
def sequence(file,shot,cues):
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,1000) and s.average_rate==Fraction(36368000,606023) and s.guessed_rate==60 and (s.width,s.height)==(1920,1080)
  f.seek(cues[0]['sourcePts'][0],stream=s,backward=True)
  stream=f.decode(s);prev=None;pic=None
  by_time={n:cut for cut in shot['cuts'] for n in cut['pts']}
  for c in cues:
   for local,target in enumerate(c['sourcePts']):
    if target!=prev:
     frame=next(stream)
     while frame.pts<target:frame=next(stream)
     assert frame.pts==target and (prev is None or prev<target)
     if prev is not None and by_time[target]==by_time[prev]:
      assert target-prev in (16,17)
     prev=target;pic=frame.to_image()
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(35);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush035-'+pin);receipt=Q/'035'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush035'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},detail=targets,speed=1,nativeFps='36368000/606023',scale='1/1000',originalAudio=False,framing=sha(P/'trials/035-camera-survey.json'),source=plan['clip'])
  for name,g in groupby(job['cues'],key=lambda c:c['shot']):
   if not name.startswith('G'):continue
   rows=list(g);shot=plan['gameShots'][name]
   base=D/'game'/shot['clip'];vf=base/read(base/'evidence.json')['name']
   assert sha(vf)==shot['sha256']
   previous=None
   for i,src,idx,im in sequence(vf,shot,rows):
    f=root/f'{i:06}.jpg';im.save(f,quality=97,subsampling=0)
    y=np.asarray(im.crop((0,82,984,636)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if previous is None else round(float(np.abs(y-previous).mean()),3)
    previous=y;rec=dict(shot=name,id=idx,frame=i,sourcePts=src,detail=list(detail(name,src)),file=f.name,sha256=sha(f),change=delta)
    trace.append(rec)
    if i%15==0 or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
    last=idx
  assert len(trace)==job['gameFrames']
  assert len({r['sourcePts'] for r in trace})==job['uniqueGameFrames']
  assert all(a['shot']!=b['shot'] or a['sourcePts']<=b['sourcePts'] for a,b in zip(trace,trace[1:]))
  sheet=Image.new('RGB',(4*304,326*((len(sample)+3)//4)))
  d=ImageDraw.Draw(sheet)
  for j,c in enumerate(sample):
   x,y=j%4*304,j//4*326
   with Image.open(root/c['file']) as im:sheet.paste(im.resize((304,304),Image.Resampling.LANCZOS),(x,y))
   d.text((x+6,y+306),str(c['id'])+'   '+str(c['frame'])+'   src '+str(c['sourcePts']))
  p=receipt.with_suffix('.jpg');sheet.save(p,quality=96)
  store(receipt,dict(plan=h,timing=sha(path),impl=impl,base=root.as_posix(),frames=trace,previews=sample,decision=decision,sheetSha=sha(p),publicApproved=False,realtimePlayback=False))
  print(receipt,len(trace),len(sample))
if __name__=='__main__':main()
