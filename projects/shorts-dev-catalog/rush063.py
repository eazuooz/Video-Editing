from fractions import Fraction
from cue063 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
# Retain the full 16:9 field. Zoom into the same source frame below it.
# Coordinates follow the slider's body, so the strip does not chase every cursor jump.
tracks={
 'G1':[(69.5,915,334),(71.55,915,334),(72.39,954,646),(73.74,954,646),(74.5,954,611)],
 'G2':[(3,812,253),(3.75,812,488),(4.74,946,724),(5.68,1154,695),(6.4,1080,379),(7.32,854,320),(8.13,815,487),(8.75,815,659),(9,815,659)],
 'G3':[(17.5,831,694),(18.37,722,560),(19.09,735,258),(19.99,801,252),(20.93,883,419),(21.72,930,650),(22.62,718,779),(23.5,707,547)],
 'G4':[(31,1066,692),(31.85,1227,643),(32.68,1126,250),(33.59,871,290),(34.35,730,546),(35.36,825,622),(36.2,1066,707),(37,1130,475)],
 'G5':[(48.5,1113,394),(49.31,1107,544),(50.27,973,760),(51.04,931,585),(51.81,861,258),(52.7,764,441),(53.61,716,731),(54.5,800,678)],
 'G6':[(74.5,896,648),(75.3,896,650),(75.91,905,489),(76.66,937,380),(77.45,1224,590),(78.23,1199,771),(79.5,1185,761)]
}
def crop_for(name,t):
 pts,xs,ys=zip(*tracks[name])
 x,y=round(np.interp(t,pts,xs)),round(np.interp(t,pts,ys))
 # 902 x 330, no aspect distortion
 box=x-451,y-165,x+451,y+165
 assert box[0]>=240 and box[1]>=60 and box[2]<=1680 and box[3]<=1020,box
 return box

@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={'G1':'초록색 원에서 출발해요','G2':'누른 채 길을 따라가요','G3':'구부러진 곳을 보세요',
        'G4':'어느 쪽으로 휘어지죠?','G5':'방향이 얼마나 달라지죠?','G6':'커서의 움직임을 보세요'}
 for x,s,n,col in [(205,'osu!',40,mint),(679,words[index],35,gold),(492,'같은 순간  ·  부분 확대',33,white)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(353 if x==205 else 525)
  cy=621 if x==492 else 41
  d.text((round(x-(l+r)/2),round(cy-(t+b)/2)),s,col,font=f)
 d.rectangle((405,20,408,62),fill='#486178')
 return im

def panel(pic,idx,shot,pts):
 assert shot['viewport']==[240,0,1440,1080]
 im=plate(shot['window']).copy()
 im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
 box=crop_for(shot['window'],pts/15360)
 d=ImageDraw.Draw(im)
 l,t,r,b=[round(v*scale)for v,scale in zip(box,(902/1920,507/1080)*2,strict=True)]
 for x,s in ((l+41,1),(r+41,-1)):
  for y,u in ((t+82,1),(b+82,-1)):
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill='#172a44',width=8)
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill=gold,width=5)
 im.paste(pic.crop(box),(41,654))
 return im
def sequence(file,shot,cues):
 study=Q/'063'/read(P/'trials/063-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/063-input.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,15360) and s.average_rate==Fraction(60,1) and (s.width,s.height)==(1920,1080)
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
     assert hashlib.sha256(pic.tobytes()).hexdigest()==raw['fullFrameHashes'][raw['pts'].index(target)]
     assert hashlib.sha256(pic.crop((x,y,x+w,y+h)).tobytes()).hexdigest()==raw['pixels'][raw['pts'].index(target)]
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(63);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush063-'+pin);receipt=Q/'063'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush063'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush063.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/063-input.json'),source=plan['clip'])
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
