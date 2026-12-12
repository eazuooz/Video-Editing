"""Wardrobe view plus a second view of the same timestamp."""
from cue016 import *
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
 part=1 if index<=2 else 2 if index<=11 else 3
 text(d,492,51,f'게임 화면     0{part} / 03',30,mint)
 text(d,492,128,'호그와트 레거시',51,white)
 d.rectangle((0,187,983,190),fill=mint)
 tag,hint={1:('분홍 머리','귀 옆을 보세요'),2:('챙의 크기','옆머리의 변화'),3:('모자 없이','귀 위의 머리')}[part]
 text(d,161,825,tag,46,gold);text(d,161,904,hint,33,mint)
 return im
def window(index,when):
 # Focus on the ear, including the cuts to the full outfit in the last source excerpt.
 if index<=2:
  u=ease((when-539.15)/.55)
  return round(1007-46*u),round(633-8*u),280
 if index<=11:return 995,579,304
 # Screen readings taken every two 30 Hz source frames while the menu pulls out.
 track=[(411.80,584),(411.867,541),(411.933,453),(412,364),(412.067,322),(412.133,287),(412.2,242),(412.3,210),(413.467,210),(413.533,225),(413.60,239),(413.667,278),(413.733,318),(413.8,355),(413.867,418),(413.933,480),(414.0,523),(414.10,584)]
 cy=round(np.interp(when,*zip(*track)))
 u=(cy-210)/374
 return round(960+62*u),cy,round(223+79*u)
def panel(rgb,index,j,length,when):
 im=plate(index).copy();d=ImageDraw.Draw(im)
 im.paste(rgb.resize((984,554),Image.Resampling.LANCZOS),(0,191))
 d.rectangle((0,745,round(983*(j+1)/length),749),fill=gold)
 cx,cy,half=window(index,when)
 color=gold if index<=2 else mint
 w=638;start=320;hh=round(half*204/w)
 left,top,right,bottom=cx-half,cy-hh,cx+half,cy+hh
 assert 0<=left<right<=1920 and 0<=top<bottom<=1080
 d.rectangle((round(left*984/1920),191+round(top*554/1080),round(right*984/1920),191+round(bottom*554/1080)),outline=color,width=3)
 crop=rgb.crop((left,top,right,bottom)).resize((w,204),Image.Resampling.LANCZOS)
 im.paste(crop,(start,764));d.rectangle((start,764,start+w,968),outline=color,width=3)
 return im
def sequence(vf,shot,group):
 with av.open(str(vf)) as v:
  assert not v.streams.audio
  s=v.streams.video[0];s.thread_count=2
  assert s.average_rate==30
  first=group[0]['sourcePts'][0]
  v.seek(first,stream=s);frames=(f for f in v.decode(s) if f.pts>=first)
  length=sum(c['count'] for c in group);pos=0;last=None
  for c in group:
   assert c['scale']==str(s.time_base)
   for local,target in enumerate(c['sourcePts']):
    if pos%2==0:
     f=next(frames);assert f.pts==target and (f.width,f.height)==(1920,1080)
     assert last is None or (target-last)*s.time_base==Fraction(1,30)
     sample=panel(f.to_image(),c['id'],pos,length,float(target*s.time_base));last=target
    else:assert target==last
    yield c['start']+local,target,c['id'],sample
    pos+=1
  assert pos==length and pos%2==0
def main():
 plan,h=locked(16);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('hats016-'+pin);receipt=Q/'016'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('hats016'):
  root.mkdir()
  trace=[];sample=[];last=None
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
    if i%60==0 or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
    last=idx
  assert len(trace)==job['gameFrames']
  assert len({r['sourcePts'] for r in trace})*2==len(trace)
  assert all(a['sourcePts']==b['sourcePts'] and a['sha256']==b['sha256'] for a,b in zip(trace[::2],trace[1::2],strict=True))
  sheet=Image.new('RGB',(4*304,326*((len(sample)+3)//4)))
  d=ImageDraw.Draw(sheet)
  for j,c in enumerate(sample):
   x,y=j%4*304,j//4*326
   with Image.open(root/c['file']) as im:sheet.paste(im.resize((304,304),Image.Resampling.LANCZOS),(x,y))
   d.text((x+6,y+306),str(c['id'])+'   '+str(c['frame'])+'   src '+str(c['sourcePts']))
  p=receipt.with_suffix('.jpg');sheet.save(p,quality=96)
  store(receipt,dict(plan=h,timing=sha(path),impl=impl,base=root.as_posix(),frames=trace,previews=sample,sheetSha=sha(p),publicApproved=False,realtimePlayback=False))
  print(receipt,len(trace),len(sample))
if __name__=='__main__':main()
