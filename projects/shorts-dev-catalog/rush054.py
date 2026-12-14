from fractions import Fraction
from cue054 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
regions={
 (1,2):(977,568,724,220), (13,14,15):(500,519,1020,310),
 (24,25):(395,414,948,288), (37,38):(240,530,984,300),
 (39,40):(631,469,900,274), (52,53):(646,565,936,284)}
crops={i:v for group,v in regions.items()for i in group}

def note(d,x,y,s,n,col,width):
 f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
 l,t,r,b=d.textbbox((0,0),s,font=f)
 assert r-l<=width,(s,r-l,width)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,col,font=f)


@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'가운데가 왜 하얄까?',2:'빛이 약해진 뒤',13:'언덕을 오르는 오리',14:'뒤가 환해졌어요',15:'짙어진 윤곽',
        24:'하얀 귀를 따라가 보세요',25:'어두운 나무를 지날 때',
        37:'밝은 물 위의 기둥',38:'나무와 물의 경계',39:'숲속을 내려가는 나루',40:'나무 뒤에서 나온 뒤',
        52:'나뭇가지의 작은 빛',53:'빛 주위도 함께 보세요'}
 observations={1:'바닥에서 빛이 퍼져요',2:'하얀 귀를 찾아보세요',13:'밝은 귀  ·  어두운 언덕',
               14:'귀와 배경이 모두 밝아요',15:'이제 몸이 더 어두워요',
               24:'귀가 지나가는 자리를 확대했어요',25:'뒤가 어두워 귀가 또렷해요',
               37:'세로로 놓인 나무를 보세요',38:'기둥은 짙고 물은 밝아요',
               39:'앞 나무가 잠깐 가려요',40:'몸도 숲도 어두워요',52:'하얀 꽃을 찾아보세요',53:'빛과 주변의 차이가 중요해요'}
 note(d,176,41,'오리와 눈먼 숲',35,mint,284)
 note(d,641,41,words[index],41,gold,606)
 d.rectangle((332,20,335,62),fill='#486178')
 d.rounded_rectangle((35,606,949,892),radius=10,outline=gold,width=4)
 note(d,492,936,observations[index],43,white,912)
 return im

def panel(pic,idx,shot,pts):
 assert shot['viewport']==[0,0,1920,1080]
 im=plate(idx).copy()
 im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
 x,y,w,h=crops[idx]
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
 return im

def sequence(file,shot,cues):
 study=Q/'054'/read(P/'trials/054-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/054-input.json')['studySha']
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
 plan,h=locked(54);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush054-'+pin);receipt=Q/'054'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush054'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(detailRects=crops,crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush054.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/054-input.json'),source=plan['clip'])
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
