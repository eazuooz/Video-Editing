from fractions import Fraction
from cue036 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'어디서 뛰시겠어요?',2:'흰 바닥 위의 빨간 발판',7:'멀리 보이는 단서',8:'난간 너머의 탑',15:'첫 시도',16:'다음 시도',24:'벽을 넘은 뒤',25:'다시 보이는 탑'}
 for x,y,s,n,col in [(169,41,'미러스 엣지',34,mint),(646,41,words[index],39,gold),(825,879,'부분 확대',39,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f)
  assert r-l<(303 if x!=646 else 595)
  d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,col,font=f)
 d.rectangle((320,20,323,62),fill='#486178')
 d.rounded_rectangle((18,650,663,971),radius=9,outline=mint,width=5)
 return im

# The full-width view above stays untouched. Only the labelled detail follows an area of interest.
targets={
 'G1':[(229000,960,615),(230000,1480,485),(231000,1300,433),(232200,868,520),(233800,1068,650),(234700,942,838),(235200,997,578),(236900,950,680)],
 'G2':[(219400,1080,522),(220400,1240,516),(221000,1430,387),(222100,540,251),(223200,728,221),(224600,975,230),(225600,992,338),(226300,398,338)],
 'G3':[(149000,573,622),(149800,793,647),(150800,1140,670),(151000,1140,670),(151033,984,496),(152400,959,596),(153100,966,823),(153800,849,504),(154300,883,675),(154733,1036,564),(155500,960,573),(156400,965,427),(157100,955,673)],
 'G4':[(239000,1139,644),(240600,1367,619),(241500,985,722),(242600,973,613),(243500,431,222),(244200,635,257),(244800,865,396),(245500,999,526),(246900,962,514)]}
def detail(key,pts):
 ms=pts/15.36
 knots=targets[key]
 x,y=[round(np.interp(ms,[a[0]for a in knots],[a[j]for a in knots]))for j in (1,2)]
 x=min(1560,max(360,x));y=min(175+730,max(175,y))
 return (x-360,y-175,x+360,y+175)
def panel(pic,idx,shot,ms):
 assert shot['viewport']==[0,0,1920,1080] and pic.size==(1920,1080)
 im=plate((15 if ms<151.033*15360 else 16) if idx in (15,16) else idx).copy()
 im.paste(pic.resize((984,554),Image.Resampling.LANCZOS),(0,82))
 box=detail(shot['window'],ms)
 im.paste(pic.crop(box).resize((630,306),Image.Resampling.LANCZOS),(26,658))
 return im
def sequence(file,shot,cues):
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,15360) and s.average_rate==s.guessed_rate==30 and (s.width,s.height)==(1920,1080)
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
      assert target-prev==512
     prev=target;pic=frame.to_image()
     # Cover the small green FPS display in the corner without changing the view.
     ImageDraw.Draw(pic).rectangle((0,0,338,60),fill=navy)
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(36);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush036-'+pin);receipt=Q/'036'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush036'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},detail=targets,speed=1,nativeFps='30/1',scale='1/15360',originalAudio=False,framing=sha(P/'trials/036-game-survey.json'),source=plan['clip'])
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
