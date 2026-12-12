"""Native-speed square Age of Empires II DE examples. Mark original game design history separately."""
from cue021 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'회관 옆 일꾼들을 보세요',2:'모두의 위치를 보낼까요?',18:'회관 앞에서 걷는 일꾼들',19:'한 명에서 수백 명으로',30:'초기작 설계  ·  두 차례 뒤 실행',31:'초기작 설계  ·  도착할 시간',35:'모든 발걸음을 보내야 할까요?',36:'같은 조건과 명령이면?'}
 for x,s,n,col in [(169,'에이지 2 결정판',35,mint),(646,words[index],36,gold)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(303 if x==169 else 595)
  d.text((round(x-(l+r)/2),round(41-(t+b)/2)),s,col,font=f)
 d.rectangle((320,20,323,62),fill='#486178')
 return im
def panel(pic,idx,shot):
 x,y,w=shot['crop'];assert 0<=x<=1920-w and 0<=y<=1080-w and w>=710
 im=plate(idx).copy()
 im.paste(pic.crop((x,y,x+w,y+w)).resize((902,902),Image.Resampling.LANCZOS),(41,82))
 return im
def sequence(file,shot,cues):
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,15360) and s.average_rate==60 and (s.width,s.height)==(1920,1080)
  f.seek(cues[0]['sourcePts'][0],stream=s,backward=True)
  stream=f.decode(s);prev=None
  for c in cues:
   for local,target in enumerate(c['sourcePts']):
    frame=next(stream)
    while frame.pts<target:frame=next(stream)
    assert frame.pts==target and (prev is None or target-prev==256)
    prev=target
    yield c['start']+local,target,c['id'],panel(frame.to_image(),c['id'],shot)
def main():
 plan,h=locked(21);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush021-'+pin);receipt=Q/'021'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush021'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:v['crop'] for k,v in plan['gameShots'].items()},speed=1,nativeFps=60,scale='1/15360',originalAudio=False,DEFootage=True,originalDesignCues=[30,31],source=plan['clip'])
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
    if i%36==0 or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
    last=idx
  assert len(trace)==job['gameFrames']
  assert len({r['sourcePts'] for r in trace})==len(trace)
  assert all(a['sourcePts']<b['sourcePts'] for a,b in zip(trace,trace[1:]))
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
