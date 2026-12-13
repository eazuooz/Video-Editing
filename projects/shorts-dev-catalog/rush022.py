"""Native-speed square Factorio excerpts for the quarry. Keep the source cursor, placement and ore count in view."""
from cue022 import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 words={1:'철광석을 직접 캡니다',2:'언제 손을 뗄 수 있을까요?',12:'석탄을 넣으면 움직입니다',17:'오른쪽에 떨어진 용광로',18:'채굴기 바로 위가 출구',33:'출구 바로 위에 상자를 놓아요',34:'왼쪽 아래 첫 칸을 보세요'}
 for x,s,n,col in [(169,'팩토리오',35,mint),(646,words[index],36,gold)]:
  f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
  l,t,r,b=d.textbbox((0,0),s,font=f);assert r-l<(303 if x==169 else 595)
  d.text((round(x-(l+r)/2),round(41-(t+b)/2)),s,col,font=f)
 d.rectangle((320,20,323,62),fill='#486178')
 return im
def panel(pic,idx,shot):
 x,y,w=shot['crop'];assert 0<=x<=1920-w and 0<=y<=1080-w and w in (435,500,560,565,486)
 im=plate(idx).copy()
 im.paste(pic.crop((x,y,x+w,y+w)).resize((902,902),Image.Resampling.LANCZOS),(41,82))
 if idx==34:
  # The count is small on a phone. Magnify only the same frame’s slot, with no redrawn number.
  slot=pic.crop((969,513,1021,565)).resize((205,205),Image.Resampling.NEAREST)
  x0=41+round((969-x)*902/w);y0=82+round((513-y)*902/w)
  d=ImageDraw.Draw(im)
  d.rounded_rectangle((x0-5,y0-5,x0+101,y0+101),radius=11,outline=gold,width=5)
  d.line((x0+92,y0-6,285,360),fill=navy,width=12)
  d.line((x0+92,y0-6,285,360),fill=gold,width=5)
  d.rounded_rectangle((78,140,301,363),radius=12,outline=gold,fill=navy,width=5)
  im.paste(slot,(87,149))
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
 plan,h=locked(22);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('rush022-'+pin);receipt=Q/'022'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('rush022'):
  root.mkdir()
  trace=[];sample=[];last=None
  decision=dict(crops={k:v['crop'] for k,v in plan['gameShots'].items()},speed=1,nativeFps=60,scale='1/15360',originalAudio=False,events=sha(Q/"022/events-cd7600368a5e67c3.json"),source=plan['clip'])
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
