from fractions import Fraction
from cue055 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
regions={
 (1,2):(486,343,1060,320), (9,10):(298,345,1080,326),
 (21,22):(1324,321,556,168), (30,31):(0,422,600,182),
 (40,41):(542,374,560,170), (51,52):(538,390,620,188)}

# Screen widths on a 160-column observation grid, spaced one tenth of a second apart.
series=read(P/'trials/055-menu-scenes.json')['measurements']['series']
def advances(shot,start):
 data={i:w for i,w,*_ in series[shot]}
 sizes=[data[i] for i in range(start,start+19,6)]
 return [b-a for a,b in zip(sizes,sizes[1:])]
widthSteps={1:advances('G2',153),9:advances('G1',255)}
assert widthSteps=={1:[17,11,2],9:[14,14,4]}
crops={i:v for group,v in regions.items()for i in group}

def note(d,x,y,s,n,col,width):
 f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
 l,t,r,b=d.textbbox((0,0),s,font=f)
 assert r-l<=width,(s,r-l,width)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,col,font=f)


@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'눈을 크게 볼 때',2:'확대가 끝날 무렵',9:'옆얼굴이 커질 때',10:'커지는 폭을 비교해요',
        21:'오른쪽 목록을 보세요',22:'칸이 움직이는 동안',30:'이번엔 왼쪽이에요',31:'누를 곳이 움직인다면?',
        40:'안경을 고를 때',41:'눈 주변을 보세요',51:'파란 머리의 움직임',52:'정면을 향할 때'}
 observations={1:'두 눈에 주목하세요',2:'크기가 변하는 폭이 줄어요',9:'옆얼굴의 폭을 따라가 보세요',10:'마지막에 덜 커져요',
               21:'오른쪽 테두리를 기준으로 봐요',22:'틀은 고정되고 목록만 움직여요',
               30:'왼쪽에 뜰 창을 찾아보세요',31:'창은 제자리, 고른 표시는 왼쪽 위',
               40:'안경테가 나타나는 위치',41:'흰 테 다음에 어두운 테',
               51:'고개가 향하는 방향을 보세요',52:'정면에 가까워지면 덜 움직여요'}
 note(d,176,41,'심즈 4',38,mint,284)
 note(d,641,41,words[index],41,gold,606)
 d.rectangle((332,20,335,62),fill='#486178')
 d.rounded_rectangle((35,606,949,892),radius=10,outline=gold,width=4)
 note(d,492,936,observations[index],43,white,912)
 return im

def panel(pic,idx,shot,pts,frames):
 assert shot['viewport']==[0,0,1920,1080]
 im=plate(idx).copy()
 im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
 x,y,w,h=crops[idx]
 # Before the panel opens and after it closes the choices are on the upper left.
 slot=pts//256
 if idx in (30,31) and not (127<=slot-11205<175 or 193<=slot-11205<297):
  y=128
 assert 0<=x<x+w<=1920 and 0<=y<y+h<=1080
 # Preserve the source proportions in the simultaneous close view.
 detail=pic.crop((x,y,x+w,y+h))
 height=round(h*902/w)
 im.paste(detail.resize((902,height),Image.Resampling.LANCZOS),(41,749-height//2))
 d=ImageDraw.Draw(im)
 x0=41+round(902*x/1920);y0=82+round(507*y/1080)
 x1=41+round(902*(x+w)/1920);y1=82+round(507*(y+h)/1080)
 for u,du in [(x0,-1),(x1,1)]:
  for v,dv in [(y0,-1),(y1,1)]:
   stroke=[(u-23*du,v),(u,v),(u,v-18*dv)]
   d.line(stroke,navy,width=9)
   d.line(stroke,gold,width=5)
 # Show the three relative changes only after the last sample has appeared.
 if idx in (1,2,9,10):
  first=1 if idx<=2 else 9
  after=(205*60+171) if first==1 else (39*60+273)
  if pts>=after*256:
   d.rectangle((0,898,983,983),fill=navy)
   a,b,c=widthSteps[first]
   note(d,492,923,'방금 확대할 때  ·  0.1초마다 늘어난 폭',33,mint,934)
   note(d,492,963,f'화면 160칸 중   약 {a}칸  →  {b}칸  →  {c}칸',39,white,930)
 if idx==41 and slot-15000>=218:
  # The main view keeps moving. Keep three documented samples underneath it.
  assert len(frames)==3
  d.rectangle((0,602,983,983),fill=navy)
  note(d,492,639,'방금 본 안경테를 나란히 보면',38,mint,932)
  for j,(sample,caption) in enumerate(zip(frames,('흰 테','잠깐 사라짐','검은 테'),strict=True)):
   x=182+310*j
   im.paste(sample,(x-146,684))
   d.rounded_rectangle((x-148,681,x+148,860),radius=5,outline=gold,width=4)
   note(d,x,917,caption,39,white,294)
 return im

def sequence(file,shot,cues):
 assert sha(P/'trials/055-menu-scenes.json')=='3fe0441c22a8ccb8cf02ec085103a17cea4ccb95f8b3df7ffb3df42d86669a71'
 study=Q/'055'/read(P/'trials/055-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/055-input.json')['studySha']
 review=read(study)['shots']
 with av.open(str(file))as f:
  assert len(f.streams.video)==1 and not f.streams.audio
  s=f.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,15360) and abs(float(s.average_rate)-60)<.02 and (s.width,s.height)==(1920,1080)
  f.seek(cues[0]['sourcePts'][0],stream=s,backward=True)
  stream=f.decode(s);prev=None;pic=None;frames=[]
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
    if c['id']==41 and target//256-15000 in (169,193,204):
     frames.append(pic.crop((624,372,1024,608)).resize((292,172),Image.Resampling.LANCZOS))
    yield c['start']+local,target,c['id'],panel(pic,c['id'],by_time[target],target,frames)
def main():
 plan,h=locked(55);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush055-'+pin);receipt=Q/'055'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush055'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(detailRects=crops,selectorWindows=[[127,175],[193,297]],otherSelectorY=128,extraEyeSamples=[169,193,204],extraCrop=[624,372,1024,608],comparisonFrom=218,crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush055.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/055-input.json'),source=plan['clip'])
  for name,g in groupby(job['cues'],key=lambda c:c['shot']):
   if not name.startswith('G'):continue
   rows=list(g);shot=plan['gameShots'][name]
   base=D/'game'/shot['clip'];vf=base/read(base/'evidence.json')['name']
   assert sha(vf)==shot['sha256']
   previous=None
   for i,src,idx,im in sequence(vf,shot,rows):
    f=root/f'{i:06}.jpg';im.save(f,quality=97,subsampling=0)
    if idx in (30,31):
     assert np.std(np.asarray(im.crop((50,620,934,877))))>14,(i,src)
    y=np.asarray(im.crop((41,82,943,984)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if previous is None else round(float(np.abs(y-previous).mean()),3)
    previous=y;rec=dict(shot=name,id=idx,frame=i,sourcePts=src,file=f.name,sha256=sha(f),change=delta)
    trace.append(rec)
    if i%24==0 or i in [4719,4720,4721,4768,4769,4770,4771,4786,4787,4890,4891,4892,6216,6240,6251,6264,6265] or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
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
