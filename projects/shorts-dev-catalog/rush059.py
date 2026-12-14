from fractions import Fraction
from cue059 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
# Centre a live magnifier on the visible ore, inventory or selection brackets.
tracks={
 'G1':[(179,785,468),(185.6,785,468)],
 'G2':[(540.8,642,382),(547.2,642,382)],
 'G3':[(46.6,960,508),(53,960,508)],
 'G4':[(238.8,1099,590),(241.2,1099,590),(242.4,1199,590),(244.4,1199,590)],
 'G5':[(446.8,674,437),(449.5,674,437),(450.4,872,486),(451.5,778,447),(452.8,766,453)],
 'G6':[(213.6,1085,516),(215,1044,511),(216.4,1064,483),(217.8,1061,475),(219.2,1037,473),(220.6,1031,466)]
}
def crop_for(name,t):
 pts,xs,ys=zip(*tracks[name])
 x,y=round(np.interp(t,pts,xs)),round(np.interp(t,pts,ys))
 dx,dy={'G1':(351,130),'G2':(162,60),'G3':(378,140),'G4':(189,70),'G5':(297,110),'G6':(270,100)}[name]
 box=x-dx,y-dy,x+dx,y+dy
 assert box[0]>=0 and box[1]>=0 and box[2]<=1920 and box[3]<=1080
 return box
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={'G1':'광석을 공책에 담으려면?','G2':'무엇이 늘어났을까요?','G3':'어디에 서 있었을까요?',
        'G4':'숫자를 잘못 옮긴다면?','G5':'확인만 하면 될까요?','G6':'무엇을 남길까요?'}
 detail={'G1':'설비 옆의 광물','G2':'물건 창 첫 줄','G3':'인물 곁의 지형','G4':'철광석과 진행 막대','G5':'물건 창에서 설치 위치로','G6':'석탄을 캐는 자리'}
 for x,s,n,col in [(205,'팩토리오',31,mint),(679,words[index],35,gold),(492,detail[index]+' 확대',32,white)]:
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
 box=crop_for(shot['window'],pts/15360)
 d=ImageDraw.Draw(im)
 l,t,r,b=[round(v*902/1920)for v in box]
 for x,s in ((l+41,1),(r+41,-1)):
  for y,u in ((t+82,1),(b+82,-1)):
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill='#172a44',width=8)
   d.line([(x+s*28,y),(x,y),(x,y+23)],fill=gold,width=5)
 im.paste(pic.crop(box).resize((902,334),Image.Resampling.LANCZOS),(41,645))
 return im
def sequence(file,shot,cues):
 study=Q/'059'/read(P/'trials/059-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/059-input.json')['studySha']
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
     assert hashlib.sha256(pic.crop((x,y,x+w,y+h)).tobytes()).hexdigest()==raw['pixels'][raw['pts'].index(target)]
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target)
def main():
 plan,h=locked(59);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush059-'+pin);receipt=Q/'059'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush059'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush059.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/059-input.json'),source=plan['clip'])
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
