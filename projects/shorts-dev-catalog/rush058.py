from fractions import Fraction
from cue058 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
# Track the driver, road markings and the bend signs in the same source image.
tracks={
 'G1':[(54.4,960,744),(55.6,957,667),(56.48,1220,418),(57.9,974,295),(58.98,835,301),(59.37,1032,296),(60.8,1195,412),(61.5,1220,448)],
 'G2':[(80.4,1077,788),(81.5,1054,812),(82.6,1018,797),(83.65,974,814),(85.9,952,790)],
 'G3':[(200.1,918,765),(201.2,866,796),(202.5,894,809),(203.4,871,811),(204.65,810,759),(205.8,902,790)],
 'G4':[(140,939,811),(142.42,951,802),(143.1,955,769),(143.73,943,736),(144.33,951,762),(145.13,957,719),(146.3,960,791)],
 'G5':[(289,958,748),(290,911,683),(291,884,739),(292.25,1054,712),(293.4,1015,707),(294.4,943,749)],
 'G6':[(237.1,1117,444),(237.7,1042,360),(238.6,922,312),(239.05,838,298),(239.48,602,223),(240.2,916,714),(241.1,963,755),(242.4,957,763)]
}
def crop_for(name,t):
 pts,xs,ys=zip(*tracks[name])
 x,y=round(np.interp(t,pts,xs)),round(np.interp(t,pts,ys))
 dx,dy=(513,190) if name=='G6' else (693,257)
 box=x-dx,y-dy,x+dx,y+dy
 assert box[0]>=0 and box[1]>=0 and box[2]<=1920 and box[3]<=1080
 return box
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={'G1':'방향키로 그림을 그릴까요?','G2':'어느 쪽을 눌렀을까요?','G3':'도착점만 같다면?',
        'G4':'같은 길이 필요한 이유는?','G5':'방향을 어떻게 알릴까요?','G6':'다섯 줄로 그린 모양은?'}
 detail={'G1':'자동차와 길가의 표지','G2':'오른쪽 가장자리와 흙길','G3':'왼쪽 붉은 선과 바퀴','G4':'지면에서 떨어지는 바퀴','G5':'휘어지는 길의 경계','G6':'표지와 오른쪽 굽이'}
 for x,s,n,col in [(205,'트랙매니아',31,mint),(679,words[index],35,gold),(492,detail[index]+' 확대',32,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(353 if x==205 else 525)
  cy=617 if x==492 else 41
  d.text((round(x-(l+r)/2),round(cy-(t+b)/2)),s,col,font=f)
 d.rectangle((405,20,408,62),fill='#486178')
 return im
def panel(pic,idx,shot,pts):
 assert shot['viewport']==[0,0,1920,1080]
 im=plate(shot['window']).copy()
 im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
 box=crop_for(shot['window'],pts/1000)
 d=ImageDraw.Draw(im)
 l,t,r,b=[round(v*902/1920)for v in box]
 for x,s in ((l+41,1),(r+41,-1)):
  for y,u in ((t+82,1),(b+82,-1)):
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill='#172a44',width=8)
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill=gold,width=5)
 im.paste(pic.crop(box).resize((902,334),Image.Resampling.LANCZOS),(41,645))
 return im
def sequence(file,shot,cues):
 study=Q/'058'/read(P/'trials/058-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/058-input.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,1000) and s.average_rate==Fraction(9317500,155271) and (s.width,s.height)==(1920,1080)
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
     window=by_time[target];x,y,w,h=window['viewport']
     raw=review[window['window']]
     assert hashlib.sha256(pic.crop((x,y,x+w,y+h)).tobytes()).hexdigest()==raw['pixels'][raw['pts'].index(target)]
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(58);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush058-'+pin);receipt=Q/'058'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush058'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='9317500/155271',detailSource=sha(P/'rush058.py'),scale='1/1000',originalAudio=False,framing=sha(P/'trials/058-input.json'),source=plan['clip'])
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
