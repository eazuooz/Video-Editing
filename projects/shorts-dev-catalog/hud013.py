"""Exact Subnautica source-to-cut map, with matched magnifiers from the same decoded frame."""
from cue013 import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import numpy as np, av
gold='#edce83';mint='#79e3ce';white='#f5f5f5';navy='#101d32'
@lru_cache(None)
def font(size):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
def text(d,x,y,s,size,color):
 f=font(size);l,t,r,b=d.textbbox((0,0),s,font=f)
 d.text((round(x-(r+l)/2),round(y-(t+b)/2)),s,color,font=f)
# The original HUD remains visible throughout. Coordinates are in the 1920 x 1080 source.
def crops(index):
 if index==12 or index==13:return [('장비', (775,955,1145,1080),570)]
 if index==19:return [('기체와 전력',(1480,797,1852,960),414)]
 if index==18:return []
 return [('수심',(831,18,1089,170),260),('산소',(134,745,340,941),164)]
@lru_cache(None)
def plate(index):
 im=Image.new('RGB',(984,984),navy);d=ImageDraw.Draw(im)
 part=1 if index<=3 else 2 if index<=13 else 3 if index<=19 else 4
 text(d,492,57,'게임 화면     0'+str(part)+' / 04',30,mint)
 text(d,492,140,'서브노티카',52,white)
 d.rectangle((0,212,983,214),fill=mint)
 if index==18:text(d,492,855,'잠수정에 올라타면?',43,gold)
 for j in range(4):d.rounded_rectangle((330+84*j,951,402+84*j,960),4,fill=mint if j==part-1 else '#445875')
 boxes=crops(index)
 if len(boxes)==2:
  text(d,105,855,boxes[0][0],39,gold if index!=3 else white)
  text(d,620,855,boxes[1][0],39,gold if index!=2 else white)
 elif boxes:text(d,210,855,boxes[0][0],38,gold)
 return im
def panel(rgb,index,j,length):
 im=plate(index).copy();d=ImageDraw.Draw(im)
 im.paste(rgb.resize((984,554),Image.Resampling.BILINEAR),(0,215))
 d.rectangle((0,769,round(983*(j+1)/length),773),fill=gold)
 for name,rect,width in crops(index):
  region=rgb.crop(rect);height=round(region.height*width/region.width)
  assert height<=193
  x=175 if name=='수심' else 708 if name=='산소' else 315 if name=='장비' else 426
  y=862-height//2
  # Fit the magnified tool strip between the source progress line and the four markers.
  if height>168:
   width=round(width*164/height);height=164;y=779
  d.rounded_rectangle((x-4,y-4,x+width+3,y+height+3),4,fill=mint)
  im.paste(region.resize((width,height),Image.Resampling.LANCZOS),(x,y))
 return im
def sequence(vf,shot,group):
 i=shot['inFrame'];stop=shot['outExclusive'];length=sum(c['count'] for c in group)
 with av.open(str(vf)) as con:
  s=con.streams.video[0];s.thread_count=3
  assert (s.width,s.height)==(1920,1080) and str(s.average_rate)=='60000/1001' and not con.streams.audio
  con.seek(int((i*1001/60000)/s.time_base),stream=s)
  it=con.decode(s);f=next(it);pos=0
  for c in group:
   for local in range(c['count']):
    target=i+round(pos*1000/1001)
    while round(f.time*60000/1001)<target:f=next(it)
    assert abs(f.time-target*1001/60000)<.00002 and target<stop
    if local==0:assert target==c['sourceFirst']
    if local==c['count']-1:assert target==c['sourceLast']
    rgb=f.reformat(format='rgb24').to_image()
    yield c['start']+local,target,c['id'],panel(rgb,c['id'],pos,length)
    pos+=1
def main():
 plan,h=locked(13);path,job=make()
 assert job['plan']==h and not job['shortages']
 impl=sha(Path(__file__));pin=hashlib.sha256((sha(path)+impl).encode()).hexdigest()[:16]
 root=W/('hud013-'+pin);receipt=Q/'013'/(root.name+'.json')
 if receipt.exists():
  r=read(receipt)
  assert all(sha(root/x['file'])==x['sha256'] for x in r['frames'])
  print('Verified gameplay panels',len(r['frames']));return
 assert not root.exists(),'Keep partial receipt for inspection'
 with reserve('hud013'):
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
    previous=y;rec=dict(shot=name,id=idx,frame=i,sourceFrame=src,file=f.name,sha256=sha(f),change=delta)
    trace.append(rec)
    if idx!=last or i==rows[-1]['start']+rows[-1]['count']-1 or (delta or 0)>25:sample.append(rec)
    last=idx
  assert len(trace)==job['gameFrames']
  assert len({r['sourceFrame'] for r in trace})==len(trace)
  assert all(a['shot']!=b['shot'] or b['sourceFrame']==a['sourceFrame']+1 for a,b in zip(trace,trace[1:]))
  sheet=Image.new('RGB',(4*304,326*((len(sample)+3)//4)))
  d=ImageDraw.Draw(sheet)
  for j,c in enumerate(sample):
   x,y=j%4*304,j//4*326
   with Image.open(root/c['file']) as im:sheet.paste(im.resize((304,304),Image.Resampling.LANCZOS),(x,y))
   d.text((x+6,y+306),str(c['id'])+'   '+str(c['frame'])+'   src '+str(c['sourceFrame']))
  p=receipt.with_suffix('.jpg');sheet.save(p,quality=96)
  store(receipt,dict(plan=h,timing=sha(path),impl=impl,base=root.as_posix(),frames=trace,previews=sample,sheetSha=sha(p),publicApproved=False,realtimePlayback=False))
  print(receipt,len(trace),len(sample))
if __name__=='__main__':main()
