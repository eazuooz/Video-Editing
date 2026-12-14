from fractions import Fraction
from cue053 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
crops={i:[453,537,1122,348] for i in (1,2,15,16,17,18,29,30,37,38,54,55)}

def note(d,x,y,s,n,col,width):
 f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
 l,t,r,b=d.textbbox((0,0),s,font=f)
 assert r-l<=width,(s,r-l,width)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,col,font=f)


@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'뽑을수록 달라질까?',2:'내고 다시 뽑은 수만큼',15:'숫자 7을 찾아보세요',16:'아직 고르는 중',
        17:'세 장을 뽑으면?',18:'남은 장수가 바뀌었죠',29:'이번에는 다른 판',30:'더미의 숫자를 보세요',
        37:'하트 에이스 옆을 보세요',38:'34장에서 32장으로',54:'새 판의 첫 일곱 장',55:'어떤 기다림을 바꿨을까?'}
 observations={1:'오른쪽 아래 장수에 주목하세요',2:'29장에서 26장으로',15:'같은 숫자에 다른 무늬',16:'더미는 그대로 32장',
               17:'32장 중에서 세 장을 보충해요',18:'더미에 남은 카드는 29장',29:'29장에서 세 장을 뽑으면?',30:'별 뽑기는 따로 만든 실험',
               37:'아직 더미에 34장이 있어요',38:'남은 장수와 당첨 확률은 달라요',54:'47장으로 시작한 판',55:'게임에서는 장수만 확인했어요'}
 note(d,187,41,'발라트로',38,mint,260)
 note(d,622,41,words[index],40,gold,656)
 d.rectangle((322,20,325,62),fill='#486178')
 note(d,365,626,'손에 든 카드',36,mint,611)
 note(d,836,626,'남은 장수',35,gold,208)
 d.rounded_rectangle((36,656,720,875),radius=9,outline='#598293',width=3)
 d.rounded_rectangle((730,656,948,875),radius=9,outline=gold,width=4)
 note(d,492,926,observations[index],44,white,918)
 return im

def panel(pic,idx,shot,pts):
 assert shot['viewport']==[0,0,1920,1080]
 im=plate(idx).copy()
 im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
 x,y,w,h=crops[idx]
 im.paste(pic.crop((x,y,x+w,y+h)).resize((674,209),Image.Resampling.LANCZOS),(41,661))
 im.paste(pic.crop((1622,903,1790,1071)).resize((206,206),Image.Resampling.LANCZOS),(736,663))
 d=ImageDraw.Draw(im)
 d.rounded_rectangle((799,506,886,586),radius=6,outline=gold,width=4)
 return im

def sequence(file,shot,cues):
 study=Q/'053'/read(P/'trials/053-framing.json')['sourceStudy']
 assert sha(study)==read(P/'trials/053-framing.json')['studySha']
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
 plan,h=locked(53);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush053-'+pin);receipt=Q/'053'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush053'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(detailDeck=[1622,903,168,168],detailRects=crops,crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush053.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/053-framing.json'),source=plan['clip'])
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
