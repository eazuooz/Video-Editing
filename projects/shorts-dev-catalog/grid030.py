"""Use labels only on the open areas of the Unity model."""
from series import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import math
navy='#101d32';white='#f4f7fc';gold='#ffde79';mint='#79e3ce'
@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def caption(d,x,y,s,col=white,n=38,limit=860,pill=True):
 l,t,r,b=d.textbbox((0,0),s,font=font(n))
 a=r-l;h=b-t
 assert a<=limit and 12<=x-a/2<=x+a/2<=890 and 12<=y-h/2<=y+h/2<=890,(x,y,s,a,h)
 if pill:d.rounded_rectangle((x-a//2-12,y-h//2-11,x+a//2+12,y+h//2+11),radius=12,fill=navy)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,col,font=font(n))
@lru_cache(12)
def sample(folder,name,pin):
 f=Path(folder)/name
 assert sha(f)==pin
 with Image.open(f)as im:
  assert im.size==(1080,1080)
  return im.convert('RGB')
import csv
pink='#ff8c90'

@lru_cache(2)
def points(folder,pin):
 f=Path(folder)/'trace.csv'
 assert sha(f)==pin
 return list(csv.DictReader(f.read_text('utf-8-sig').splitlines()))


def grid(c,t,engine):
 label,v,index=c['views'][t]
 i=c['id']
 assert label==c['shot'] and t==v
 name=f'{index:05}.png'
 im=sample(engine['folder'],name,engine['hashes'][name])
 panel=im.resize((902,902),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(panel)
 r=points(engine['folder'],engine['trace'])[index]
 assert int(r['frame'])==index and int(r['id'])==i
 view=int(r['view'])
 p=float(r['t'])
 def tag(x,y,msg,c=white,n=39):caption(d,x,y,msg,c,n)
 def arrow(x,y,u,z,col=gold):
  a=math.atan2(z-y,u-x)
  for ink,w in [(navy,23),(col,11)]:
   d.line([(x,y),(u,z)],fill=ink,width=w)
   for delta in (-.63,.63):
    p=a+delta
    d.line([(u-36*math.cos(p),z-36*math.sin(p)),(u,z)],fill=ink,width=w)
 def pair(left,right,footer):
  tag(226,159,left,mint,41)
  tag(676,159,right,gold,41)
  tag(451,758,footer,white,39)
 if view in (1,10):
  if i in (4,14):
   if p>=.86:arrow(429,283,513,388,mint)
  elif i in (5,15):
   if p>.55:tag(330,784,'화면 밖으로',gold)
  elif i in (6,16):
   arrow(611,276,738,401,mint)
   tag(426,773,'거울 속에는 남아요',mint)
 elif view==2:
  tag(214,89,'복제한 방',mint)
  tag(214,810,'원래 방',gold)
  if i in (8,10):tag(118,449,'거울',white,36)
 elif view==3:
  if i==11:tag(451,189,'뒤쪽 방을 없애 볼까요?',mint)
  if i>=12:tag(230,798,'앞쪽 4 m',gold,42)
  if i==13:tag(212,102,'뒤쪽 4 m',mint,42)
 elif view==4:
  tag(451,64,'위에서 본 단면',white,35)
  tag(217,785,'카메라 쪽' if i<21 else '거울 쪽',mint,37)
  if i>19:
   col=4 if i==20 else 3
   tag(654,785,'노란 등  '+str(col)+'번째',gold,38)
   # Cell centres at the fixed depth of the yellow light, kept clear of the circles.
   for k in range(4):
    x=round(451+((k+.5)*.5-1)*(1.91 if i==20 else 3.31)*902/7.48)
    tag(x,186,str(k+1),gold if k+1==col else white,37)
   if i==22:arrow(773,451,678,492,pink)
 elif view==5:
  if i<=26:
   pair('512 × 512','256 × 256','가로와 세로를 절반씩' if i<=24 else '픽셀 4개 자리에 1개' if i==25 else '흰 끈의 계단을 보세요')
   if i==26:arrow(684,681,645,603)
  elif i<=28:
   pair('매번 갱신','한 장씩 건너뛰기','같은 순간을 확대했어요' if i==27 else '가방 왼쪽 선을 비교해요')
   if i==28:
    for x in (258,702):
     for y in (345,586):d.line((x,y,x,y+49),fill=white,width=5)
    arrow(623,293,689,369)
  else:
   pair('그대로 그리면','뒤쪽을 빼면','분홍 상자는 거울 뒤에 있어요' if i==29 else '나머지 방도 그려야 해요')
 elif view==6:
  tag(451,94,'지금은 빈방이에요',mint)
  for k,msg in enumerate(('오른쪽','왼쪽','위','아래','앞','뒤')):
   if int(r['mode'])>=k:tag(160+288*(k%3),392+288*(k//3),msg,white,34)
  tag(451,820,'한 지점에서 찍은 사진',gold)
 elif view==7:
  tag(451,833,'둥근 손잡이에 비친 방',mint)
 elif view==8:
  if i==34:tag(451,837,'사진에는 사람이 없어요',mint)
  else:pair('거울 카메라','고정된 사진','옆으로 갈 때 액자를 보세요')
 elif view==9:
  if i in (36,37,38):
   tag(353,798,'화면에서 거리 맞추기' if i<=37 else '찾은 색을 가져와요',mint)
   if i==36 or (i==37 and p>.56) or i==38:arrow(380,305,513,395)
   if i==37:
    # Guides connect observed source and reflected patches. They are not hit coordinates.
    if .1<p<.74:arrow(548,447,645,447,mint)
  elif i==39:tag(451,120,'수면 아래를 보세요',mint)
  elif i==40:
   if p>.55:tag(449,806,'가져올 빨간색이 없어요',gold,38)
  else:
   pair('거울 카메라','화면 정보만','한쪽에서만 가방이 보여요' if i==41 else '경계를 흐려도 그대로예요')
   arrow(206,302,325,404,mint)
 else:raise ValueError(view)
 return panel
