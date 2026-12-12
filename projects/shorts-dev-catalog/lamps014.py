"""Same-frame temple magnifiers from original silent 1080p Celeste footage."""
from cue014 import *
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
 part=1 if index==1 else 2 if index==14 else 3
 text(d,492,51,f'게임 화면     0{part} / 03',30,mint)
 text(d,492,127,'셀레스트',53,white)
 d.rectangle((0,187,983,190),fill=mint)
 if part==1:
  text(d,193,827,'불빛 주변',42,gold);text(d,193,900,'같은 장면 확대',31,mint)
 elif part==2:
  text(d,96,858,'파랑',40,mint);text(d,584,858,'노랑',40,gold)
 else:
  text(d,195,827,'벽의 밝기',43,gold);text(d,195,900,'등불 옆부터 구석까지',29,mint)
 return im
def panel(rgb,index,j,length):
 im=plate(index).copy();d=ImageDraw.Draw(im)
 im.paste(rgb.resize((984,554),Image.Resampling.LANCZOS),(0,191))
 d.rectangle((0,745,round(983*(j+1)/length),749),fill=gold)
 if index==14:rects=[(380,665,170,204,270,mint),(1100,665,638,204,270,gold)]
 elif index==1:
  # Keep the glass light above the ledge, then open up to the next row of lights.
  u=ease((j-109)/36)
  rects=[(round(1006-309*u),round(773-162*u),380,round(210+114*u),564,gold)]
 else:
  # Horizontal camera pan around the gate. The full game frame stays in view above.
  rects=[(1433,574,380,round(308+12*ease(j/65)),564,gold)]
 for cx,cy,start,half,w,color in rects:
  hh=round(half*184/w)
  left,top,right,bottom=cx-half,cy-hh,cx+half,cy+hh
  assert 0<=left<right<=1920 and 0<=top<bottom<=1080
  d.rectangle((round(left*984/1920),191+round(top*554/1080),round(right*984/1920),191+round(bottom*554/1080)),outline=color,width=3)
  crop=rgb.crop((left,top,right,bottom)).resize((w,184),Image.Resampling.LANCZOS)
  im.paste(crop,(start,773));d.rectangle((start,773,start+w,957),outline=color,width=3)
 return im
def sequence(vf,shot,group):
 with av.open(str(vf)) as v:
  assert not v.streams.audio
  s=v.streams.video[0];s.thread_count=2
  first=group[0]['sourcePts'][0]
  v.seek(first,stream=s)
  frames=(f for f in v.decode(s) if f.pts>=first)
  length=sum(c['count'] for c in group);pos=0
  for c in group:
   assert c['scale']==str(s.time_base)
   for local,target in enumerate(c['sourcePts']):
    f=next(frames);assert f.pts==target and (f.width,f.height)==(1920,1080)
    yield c['start']+local,target,c['id'],panel(f.to_image(),c['id'],pos,length)
    pos+=1
  assert pos==length
def main():
 plan,h=locked(14);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('lamps014-'+pin);receipt=Q/'014'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('lamps014'):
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
    y=np.asarray(im.crop((0,215,984,769)).convert('L').resize((96,54)),dtype=np.float32)
    delta=None if previous is None else round(float(np.abs(y-previous).mean()),3)
    previous=y;rec=dict(shot=name,id=idx,frame=i,sourcePts=src,file=f.name,sha256=sha(f),change=delta)
    trace.append(rec)
    if i%60==0 or idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
    last=idx
  assert len(trace)==job['gameFrames']
  assert len({r['sourcePts'] for r in trace})==len(trace)
  assert all(a['shot']!=b['shot'] or b['sourcePts']-a['sourcePts'] in (16,17) for a,b in zip(trace,trace[1:]))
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
