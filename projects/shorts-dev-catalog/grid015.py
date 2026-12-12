"""Measure the offsets in the native camera trace. Keep the action and the landing clear."""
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
 d=ImageDraw.Draw(pic)
 u=float(r['fraction'])
 if i in (4,5,7,8,9):
  d.rounded_rectangle((30,682,872,888),22,base)
  for j,(label,c,k) in enumerate([('기둥',coral,'near'),('숲',jade,'mid'),('산',gold,'far')]):
   val=min(10,-float(r[k])/.4)
   if i in (8,9):val=[10,4,1][j]
   y=725+60*j
   tag(d,107,y,label,c)
   for a in range(10):
    x=684-55*a;d.rounded_rectangle((x,y-13,x+48,y+14),5,'#2e4863')
    width=round(min(1,max(0,val-a))*48)
    if width>0:d.rounded_rectangle((x+48-width,y-13,x+48,y+14),4,c)
   tag(d,802,y,(f'{val:.1f}' if 0<val<9.95 else str(round(val)))+'칸',c,29)
 if i==6 and float(r['yaw'])>11:
  d.rectangle((0,0,901,82),base)
  tag(d,451,43,'옆에서 본 단면',jade,34)
  if float(r['split'])>.90:
   for x,col,s in [(174,gold,'산'),(451,jade,'숲'),(728,coral,'기둥')]:
    d.rounded_rectangle((x-83,755,x+83,835),24,base);tag(d,x,794,s,col,36)
 if i in (10,11):
  names=['물결','섬','산','구름']
  d.rounded_rectangle((32,738,870,878),24,base)
  for j,(s,c,k) in enumerate(zip(names,[white,jade,gold,sky],['near','mid','far','cloud'])):
   x=147+203*j;tag(d,x,780,s,c)
   w=round(abs(float(r[k]))*16)
   d.line((x-83,834,x+83,834),fill='#2e4863',width=9)
   d.ellipse((x+67-w,822,x+91-w,846),c)
 if i in (14,15,16,17,18,20,21,22,23):
  t={14:'먼 숲과 가까운 숲',15:'먼 곳의 색은 흐리게',16:'앞을 지나가는 가지',17:'가지 뒤의 주인공',18:'노란 착지점은 보이게',20:'그늘   +   햇살',21:'안개   +   등불',22:'먼지   +   불씨',23:'나무 사이의 공기'}[i]
  d.rounded_rectangle((158,735,744,839),24,base);tag(d,451,788,t,gold,35)
  if i==18:
   x=673;top=501
   d.polygon([(x-24,top),(x+24,top),(x,top+29)],gold) if u<.57 else None
 if 24<=i<=27:
  d.rounded_rectangle((40,714,862,874),24,base)
  tag(d,143,788,'어둠',white);tag(d,759,788,'밝음',white)
  def smooth(x):
   a=min(1,max(0,x));return a*a*(3-2*a)
  def blend(a,b,t):return tuple(round(k+(v-k)*t)for k,v in zip(a,b))
  for j in range(500):
   h=j/499
   a=blend((0,0,0),(255,255,255),h);b=blend((18,14,59),(255,195,67),h);c=blend((0,24,56),(122,244,255),h)
   col=a if i==24 else blend(a,b,smooth(1.6*u)) if i==25 else b if i==26 else blend(b,c,smooth(2*u))
   d.line((201+j,762,201+j,816),col)
  d.rectangle((201,762,700,816),outline=white,width=2)
  # Move a pointer from the shadows to the highlights; the comparison input stays still.
  x=201+round(499*smooth(u))
  d.polygon([(x-12,736),(x+12,736),(x,757)],white)
  d.polygon([(x-12,841),(x+12,841),(x,820)],white)
 return pic
