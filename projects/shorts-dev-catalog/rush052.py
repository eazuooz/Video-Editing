from fractions import Fraction
from cue052 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
crops={i:[0,942,660,102] for i in (1,2,3,7,8,17,18,36,46,47)}

def note(d,x,y,s,n,col,width):
 f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
 l,t,r,b=d.textbbox((0,0),s,font=f)
 assert r-l<=width,(s,r-l,width)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,col,font=f)


@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'쓰러지면 쉬워질까?',2:'왼쪽 아래를 보세요',3:'얼마나 남을까요?',
        7:'다른 방에서 본 체력',8:'숫자만으로 알 수 있을까?',17:'다음 동작을 볼 기회',18:'다시 움직일 시간',
        36:'혼자서 연습한다면?',46:'도움을 직접 선택해요',47:'실수한 뒤의 한 번'}
 observations={1:'보라색 방에서 체력이 줄어요',2:'빨간 줄은 지금 남은 체력',3:'오른쪽 75는 최대 체력',
               7:'왼쪽 숫자 60에 주목하세요',8:'갓 모드 선택 여부는 알 수 없어요',
               17:'체력은 줄어도 계속 움직여요',18:'다음 행동을 살펴보세요',
               36:'앞서 지나온 방을 다시 볼게요',46:'남은 체력과 저항은 달라요',47:'체력 15로도 더 움직여요'}
 note(d,190,41,'하데스',38,mint,252)
 note(d,622,41,words[index],40,gold,656)
 d.rectangle((322,20,325,62),fill='#486178')
 note(d,492,646,'왼쪽 아래  ·  체력 표시 확대',37,mint,832)
 d.rounded_rectangle((41,697,943,861),radius=17,outline='#598293',width=3,fill='#142438')
 note(d,492,923,observations[index],44,white,916)
 return im


def panel(pic,idx,shot,pts):
 assert shot['viewport']==[0,0,1920,1080]
 im=plate(idx).copy()
 im.paste(pic.resize((902,507),Image.Resampling.LANCZOS),(41,82))
 x,y,w,h=crops[idx]
 im.paste(pic.crop((x,y,x+w,y+h)).resize((880,136),Image.Resampling.LANCZOS),(52,711))
 d=ImageDraw.Draw(im)
 x=41+round(x*902/1920)
 y=82+round(y*507/1080)
 d.rounded_rectangle((x-4,y-5,x+round(w*902/1920)+2,y+round(h*507/1080)+6),radius=8,outline=gold,width=4)
 return im

def sequence(file,shot,cues):
 study=Q/'052'/read(P/'trials/052-input.json')['sourceStudy']
 assert sha(study)==read(P/'trials/052-input.json')['studySha']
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
 plan,h=locked(52);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush052-'+pin);receipt=Q/'052'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush052'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(detailRects=crops,crops={k:[t['viewport']for t in v['cuts']] for k,v in plan['gameShots'].items()},speed=1,nativeFps='60/1',detailSource=sha(P/'rush052.py'),scale='1/15360',originalAudio=False,framing=sha(P/'trials/052-input.json'),source=plan['clip'])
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
