"""Track timing and a second view of the same timestamp."""
from cue019 import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
@lru_cache(None)
def font(size):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
def text(d,x,y,s,size,color):
 f=font(size);l,t,r,b=d.textbbox((0,0),s,font=f)
 d.text((round(x-(r+l)/2),round(y-(t+b)/2)),s,color,font=f)
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 part=1 if index<=2 else 2 if index==14 else 3
 text(d,492,51,f'게임 화면     0{part} / 03',30,mint)
 text(d,492,128,'트랙매니아',51,white)
 d.rectangle((0,187,983,190),fill=mint)
 return im
def panel(rgb,index,j,length,when):
 im=plate(index).copy();d=ImageDraw.Draw(im)
 im.paste(rgb.resize((984,554),Image.Resampling.LANCZOS),(0,191))
 d.rectangle((0,745,round(983*(j+1)/length),749),fill=gold)
 if index==14:
  if when<39.50:
   label='빨간 결승문';desc='다가가는 중';color=gold
  else:
   label='다음 출발';desc='새 구간 시작';color=mint
  if when<39.50:
   # Keep the arch and the turn in view until the edit.
   x=round(np.interp(when,[37,37.75,38.5,39.15,39.6],[392,450,640,870,1040]))
   y=round(np.interp(when,[37,37.75,38.5,39.15,39.6],[475,448,420,383,325]))
  else:x,y=960,712
  x=max(480,min(1440,x));y=max(186,min(894,y))
  box=(x-480,y-186,x+480,y+186)
 else:
  first=index<=2
  label='12.822초' if first else '12.473초';color=gold
  desc='영상에 적힌 기록'
  box=(0,0,825,320) if when<(33.84 if first else 45.55) else None
 text(d,218,831,label,56,color);text(d,218,910,desc,33,mint)
 if box:
  x0,y0,x1,y1=box
  crop=rgb.crop(box).resize((515,200),Image.Resampling.LANCZOS)
  d.rectangle((round(x0*984/1920),191+round(y0*554/1080),round(x1*984/1920),191+round(y1*554/1080)),outline=color,width=3)
  im.paste(crop,(447,767));d.rectangle((447,767,962,967),outline=color,width=3)
 else:
  text(d,705,831,'1초에 60장',43,mint)
  text(d,705,910,'한 장에 약 16.67ms',35,white)
 return im
def sequence(vf,shot,group):
 with av.open(str(vf)) as v:
  assert not v.streams.audio
  s=v.streams.video[0];s.thread_count=2
  assert s.time_base==Fraction(1,1000)
  first=group[0]['sourcePts'][0]
  v.seek(first,stream=s);frames=(f for f in v.decode(s) if f.pts>=first)
  length=sum(c['count'] for c in group);pos=0;last=None
  for c in group:
   assert c['scale']==str(s.time_base)
   for local,target in enumerate(c['sourcePts']):
    f=next(frames);assert (f.width,f.height)==(1920,1080)
    while f.pts<target:f=next(frames)
    assert f.pts==target
    assert last is None or (last,target)==(39484,39900) or abs(float((target-last)*s.time_base)-1/60)<.0011
    sample=panel(f.to_image(),c['id'],pos,length,float(target*s.time_base));last=target
    yield c['start']+local,target,c['id'],sample
    pos+=1
  assert pos==length
def main():
 plan,h=locked(19);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('race019-'+pin);receipt=Q/'019'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('race019'):
  root.mkdir()
  trace=[];sample=[];last=None
  raw=read(Q/'019'/'timeline-source.json')['game']['pts']
  # Keep the spoken duration and every Unity time, but remove the creator's flash transition.
  # Extend the lead-in by the same number of source frames, without retiming either shot.
  c=next(c for c in job['cues'] if c['id']==14)
  j=raw.index(c['sourcePts'][0]);before=raw.index(39500);after=raw.index(39900)
  end=j+c['count']
  selected=raw[j-(after-before):before]+raw[after:end]
  assert len(selected)==c['count'] and selected[0]>=37000
  decision=dict(shot='G2',original=c['sourcePts'],before=selected[0],skip=[39500,39900],after=selected[-1],edited=selected)
  c['sourcePts']=selected
  for name,g in groupby(job['cues'],key=lambda c:c['shot']):
   if not name.startswith('G'):continue
   rows=list(g);shot=plan['gameShots'][name]
   base=D/'game'/shot['clip'];vf=base/read(base/'evidence.json')['name']
   assert sha(vf)==shot['sha256']
   previous=None
   for i,src,idx,im in sequence(vf,shot,rows):
    f=root/f'{i:06}.jpg';im.save(f,quality=97,subsampling=0)
    y=np.asarray(im.crop((0,191,984,745)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if previous is None else round(float(np.abs(y-previous).mean()),3)
    previous=y;rec=dict(shot=name,id=idx,frame=i,sourcePts=src,file=f.name,sha256=sha(f),change=delta)
    trace.append(rec)
    if src in (39484,39900,33700,45500) or i%60==0 or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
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
