"""Label observed hat changes from the Unity pose trace, including the two restoration orders."""
from series import *
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
import csv
gold='#ffdc86';jade='#7cf1cd';sky='#9cd6ff';white='#ffffff';base='#101b32';coral='#ff9070'
@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def tag(d,x,y,s,color=white,n=31):
 f=font(n);l,t,r,b=d.textbbox((0,0),s,font=f)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,color,font=f)
@lru_cache(None)
def trace(folder,pin):
 p=Path(folder)/'trace.csv'
 assert sha(p)==pin
 with p.open(encoding='utf-8-sig') as f:return {int(r['frame']):r for r in csv.DictReader(f)}
def grid(pic,i,n,engine):
 r=trace(engine['folder'],engine['trace'])[n];assert int(r['cue'])==i
 d=ImageDraw.Draw(pic);u=float(r['fraction'])
 def bubble(x,y,s,color=white,scale=34):
  w=round(font(scale).getlength(s)/2)+26
  assert 5<=x-w and x+w<=896 and 35<=y<=867
  d.rounded_rectangle((x-w,y-33,x+w,y+33),18,base,outline=color,width=2)
  tag(d,x,y,s,color,scale)
 def pair(l,r,a=gold,b=jade,y=782):
  bubble(219,y,l,a);bubble(683,y,r,b)
 if i==3:
  bubble(451,844,'우체부  +  모자',gold)
 elif i==4:
  if float(r['turnL'])<85:bubble(451,844,'정면에서 안 보인 부분',gold)
  else:
   # Find the visible curl beside the cap using the current image rather than a fixed arrow.
   import numpy as np
   rgb=np.array(pic.crop((554,235,762,411)),dtype=np.int16)
   mask=(rgb[:,:,0]>130)&(rgb[:,:,0]-rgb[:,:,1]>60)&(rgb[:,:,2]<110)
   y,x=np.where(mask)
   if len(x)>80:
    cx=554+int(np.median(x));cy=235+int(np.median(y))
    d.ellipse((cx-86,cy-86,cx+86,cy+86),outline=gold,width=7)
    d.line([(cx,cy-86),(cx,cy-111),(cx+59,cy-140)],fill=gold,width=6)
   bubble(451,844,'뒤통수에서 튀어나온 머리',coral)
 elif i==5:bubble(451,844,'다른 두 모형이 겹친 자리',gold)
 elif i==6:bubble(451,844,'모자마다 머리를 다시 만들면?',jade)
 elif i==7:
  count=int(r['choices']);styles=min(20,count);hats=count//styles
  assert count==styles*hats and 1<=count<=600
  bubble(451,87,'머리 20종 × 모자 30종'+(' = 600가지' if u>=.625 else ''),gold,36)
 elif i in (8,9):
  pair('착용 가능','귀가 겹쳐요' if r['capR']=='1' else '착용 제한',jade,coral)
 elif i in (12,13):
  if r['sidesL']=='1':pair('곱슬머리','생머리')
  else:pair('옆머리 사라짐','옆머리 사라짐',coral,coral)
 elif i in (14,15):
  if r['fringeL']=='1':pair('같은 앞머리','같은 앞머리',jade,jade)
  else:pair('곱슬머리','생머리')
 elif i==18:pair('윗부분 숨기기','원래 머리')
 elif i==19:pair('윗부분 숨기기','윗부분 줄이기')
 elif i in (20,21):
  if r['capL']=='1':pair('숨긴 쪽','줄인 쪽')
  else:
   bubble(451,96,'실험  ·  모자만 먼저 없애면?',coral)
   pair('빈 정수리','납작한 정수리')
 elif i in (22,23):
  if r['capL']=='1':pair('숨긴 쪽','줄인 쪽')
  else:
   bubble(451,96,'해제와 복원을 동시에',jade)
   pair('원래 머리','원래 머리',jade,jade)
 else:raise KeyError(i)
 return pic
