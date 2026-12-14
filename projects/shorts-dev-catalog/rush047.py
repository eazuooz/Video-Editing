from fractions import Fraction
from cue047 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
crops={1: [580, 236, 1160, 590], 29: [727, 272, 972, 496], 39: [310, 120, 1080, 548]}
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'바위를 돌아오는 길',29:'어느 쪽이 빠를까요?',39:'여럿이면 어떨까요?'}
 detail={1:'물음표를 따라 보세요',29:'길의 굽이',39:'수레 옆을 지나는 사람'}
 for x,s,n,col in [(205,'섀도우 택틱스',33,mint),(679,words[index],35,gold),(492,detail[index],32,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(353 if x==205 else 525)
  cy=535 if x==492 else 41
  d.text((round(x-(l+r)/2),round(cy-(t+b)/2)),s,col,font=f)
 d.rectangle((405,20,408,62),fill='#486178')
 return im
def panel(pic,idx,shot,pts):
 assert shot['viewport']==[0,0,1920,1080]
 im=plate(idx).copy()
 im.paste(pic.resize((752,423),Image.Resampling.LANCZOS),(116,82))
 x,y,w,h=crops[idx];box=x,y,x+w,y+h
 d=ImageDraw.Draw(im)
 l,t,r,b=[round(v*752/1920)for v in box]
 for x,s in ((l+116,1),(r+116,-1)):
  for y,u in ((t+82,1),(b+82,-1)):
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill='#172a44',width=8)
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill=gold,width=5)
 width=round(414*w/h);assert width<=902
 im.paste(pic.crop(box).resize((width,414),Image.Resampling.LANCZOS),((984-width)//2,562))
 if idx==39:
  # Manual positions inside the 270 by 137 survey crop every 15 source frames.
  track=[(47,69),(55,71),(65,74),(73,74),(81,76),(88,76),(97,75),
         (103,74),(111,73),(119,70),(128,69),(136,69),(144,69),(152,70),
         (159,70),(166,71),(174,73),(182,74),(190,76),(198,77),(206,78)]
  t=(pts-132*15360)/3840
  assert 0<=t<20
  j=int(t)
  x,y=[(1-(t-j))*a+(t-j)*b for a,b in zip(track[j],track[j+1])]
  x,y=round((984-width)/2+x*width/270),round(562+y*414/137)
  for size,color in ((10,'#092436'),(6,'#ffe45a')):
   for angle in (15,105,195,285):
    d.arc((x-48,y-48,x+48,y+48),start=angle,end=angle+60,fill=color,width=size)
 return im
def sequence(file,shot,cues):
 study=Q/'047'/read(P/'trials/047-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/047-input.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,15360) and abs(float(s.average_rate)-60)<.02 and (s.width,s.height)==(1920,1080)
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
      assert target-prev==256
     prev=target;pic=frame.to_image()
     window=by_time[target];x,y,w,h=window['viewport']
     raw=review[window['window']]
     assert hashlib.sha256(pic.crop((x,y,x+w,y+h)).tobytes()).hexdigest()==raw['pixels'][raw['pts'].index(target)]
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(47);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush047-'+pin);receipt=Q/'047'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush047'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(detailRects=crops,crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush047.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/047-input.json'),source=plan['clip'])
  for name,g in groupby(job['cues'],key=lambda c:c['shot']):
   if not name.startswith('G'):continue
   rows=list(g);shot=plan['gameShots'][name]
   base=D/'game'/shot['clip'];vf=base/read(base/'evidence.json')['name']
   assert sha(vf)==shot['sha256']
   previous=None
   for i,src,idx,im in sequence(vf,shot,rows):
    f=root/f'{i:06}.jpg';im.save(f,quality=97,subsampling=0)
    y=np.asarray(im.crop((41,82,943,984)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if previous is None else round(float(np.abs(y-previous).mean()),3)
    previous=y;rec=dict(shot=name,id=idx,frame=i,sourcePts=src,file=f.name,sha256=sha(f),change=delta)
    trace.append(rec)
    if i%24==0 or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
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
