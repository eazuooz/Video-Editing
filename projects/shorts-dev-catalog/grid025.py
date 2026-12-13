"""Pilot-proven Unity views with labels attached to measured points in the contact study."""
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
def call(d,x,y,tx,ty,label,col=gold):
 for colour,w in [(navy,12),(col,6)]:
  d.line([(x,y),(tx,ty)],fill=colour,width=w)
 d.ellipse((x-15,y-15,x+15,y+15),fill=col,outline=navy,width=5)
 caption(d,tx,ty,label,col)
def ring(d,x,y,t):
 r=26+round(4*math.sin(t/12))
 for delta,col,w in [(4,navy,15),(0,gold,7)]:
  a=r+delta;d.ellipse((x-a,y-a,x+a,y+a),outline=col,width=w)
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
 def on(k):return v>=c['edges'][k]
 def xy(k):return tuple(round(float(r[k+axis])*902/1080) for axis in 'XY')
 def circle(pt,radius=27,col=gold):
  x,y=pt
  for delta,color,w in [(4,navy,12),(0,col,5)]:
   a=radius+delta
   d.ellipse((x-a,y-a,x+a,y+a),outline=color,width=w)
 def stroke(a,b,col=gold):
  for k,w in [(navy,11),(col,5)]:d.line([a,b],fill=k,width=w)
 def bracket(x,y,z,col):
  stroke((x,y),(x,z),col)
  for b in (y,z):stroke((x-14,b),(x+14,b),col)
 def mark(k,x,y,word,col=gold):
  call(d,*xy(k),x,y,word,col)
 if i==3:
  if on('sit'):circle(xy('seat'),34,mint)
 elif i==4:
  mark('seat',149,396,'좌판',mint)
  if on('shoe'):mark('toe',751,688,'바닥',mint)
 elif i in (5,6,7) and view==1:
  ax,ay=xy('ankle')
  end,y=xy('toe')
  base=xy('ground')[1]
  mark('ankle',655,243,'발목',gold)
  stroke((70,base),(830,base),mint)
  if (i==6 and on('under')) or (i==7 and not on('rise')):
   bracket(750,base,y,pink)
   caption(d,722,585,'8cm 아래',pink,43)
  if i==7 and abs(float(r['sole']))<.001:
   circle((end,y),27,mint);circle((ax-60,y),27,mint)
   caption(d,467,806,'바닥에 맞음',mint,46)
 elif i==8:
  if not on('sit'):circle(xy('toe'),26,mint)
  else:circle(xy('seat'),38)
 elif i in (9,12,20) and view==2:
  x,y=xy('seat')
  gap=float(r['hip'])-49
  if gap>1:
   top=round(y-gap*902/105)
   stroke((165,y),(411,y),mint)
   stroke((165,top),(411,top),pink)
   bracket(158,y,top,gold)
   if i!=9 or on('gap'):caption(d,316,593,'8cm 틈' if gap>=7.99 else '다시 앉기',gold,46)
  elif gap<.001:
   stroke((160,y),(411,y),mint)
   caption(d,304,593,'틈이 사라짐',mint,45)
 elif i in (10,11,20) and view==3:
  a=xy('knob');hand=xy('palm')
  delta=float(r['handY'])-108
  if view==3 and i==10 and t<67:circle(a,31,mint)
  else:
   circle(a,36,mint)
   if delta>1:
    circle(hand,35,pink)
    if delta>7.97:caption(d,396,188,'손만 8cm 위',pink,46)
   if abs(delta)<.001 and abs(float(r['handX'])-29)<.01:
    caption(d,595 if i==20 else 476,714 if i==20 else 186,'손잡이에 닿음',mint,46)
 elif i==13:
  if on('clap'):
   circle(xy('palm'),18,mint)
   circle(xy('other'),18,gold)
   if abs(float(r['handX']))<.01:caption(d,451,64,'같은 높이',mint,46)
 elif i==14:
  if on('lift'):
   x,y=xy('palm');x2,y2=xy('other')
   if y2-y>50:
    bracket(459,y,y2,gold)
    caption(d,451,625,'왼쪽 손이 8cm 위',gold,44)
 elif i==15:
  x,y=xy('palm');u,z=xy('other')
  # Compare a fixed reference level with two hand-following contact disks.
  for xx in range(80,809,29):stroke((xx,z),(xx+10,z),white)
  radius=round(3*902/51)
  circle((x,y),radius,gold)
  circle((u,z),radius,mint)
  caption(d,451,101,'각 원의 반지름 3cm',white,41)
  if on('test'):caption(d,451,780,'두 원이 떨어져요' if on('miss') else '겹쳐야 성공',pink if on('miss') else mint,47)
 elif i==16:
  if on('knee'):mark('knee',708,484,'무릎',mint)
 elif i in (17,18,19):
  kx,ky=xy('knee');ax,ay=xy('ankle')
  stroke((kx,ky),(ax,ay),mint)
  mark('knee',194,155,'무릎',mint)
  mark('ankle',189,557,'발목',gold)
  bracket(518,ky,ay,gold)
  length=float(r['knee'])-float(r['ankle'])
  if i==18:
   if on('joint'):caption(d,687,405,'정강이',gold,45)
  elif i==19:
   # Show endpoints instead of a transient intermediate length during the change.
   caption(d,695,405,'42 → 34cm' if on('short') else '42cm',gold,46)
 elif i==21:
  if float(r['sole'])<.001:circle(xy('toe'),27,mint)
 elif view==6:
  tx,y=xy('toe');x,ay=xy('ankle');px,_=xy('pin')
  stroke((x,ay),(x,y+62),mint)
  stroke((tx,y),(tx,y+62),mint)
  stroke((x,y+53),(tx,y+53),gold)
  stroke((px,y-109),(px,y+34),gold)
  length=float(r['forefoot'])-(float(r['ankleX'])-540)*43/1080-7
  if i==22:
   caption(d,470,813,f'가로 거리 {length:.2f}cm',gold,45)
  else:
   if i==24 or on('toe'):
    # Show a magnified copy of the actual gap. The orange mark stays fixed.
    area=panel.crop((604,612,757,736)).resize((306,248),Image.Resampling.LANCZOS)
    panel.paste(area,(538,50))
    d.rectangle((535,47,847,301),outline=navy,width=6)
    caption(d,688,339,'2배 확대',white,36)
    if i==23:caption(d,452,818,'약 1.77cm 부족',pink,47)
    if i==24 and px==tx:caption(d,452,818,'표시에 닿음',mint,47)
 elif view==7:
  circle(xy('toe'),30,mint)
  mark('knee',225,367,'무릎',gold)
  caption(d,732,595,'발끝 고정',mint,40)
 elif view==8:
  miss=float(r['miss'])
  if miss>0:
   area=panel.crop((598,716,716,819)).resize((354,309),Image.Resampling.LANCZOS)
   panel.paste(area,(40,493))
   d.rectangle((36,489,398,806),outline=navy,width=6)
   caption(d,217,460,'3배 확대',white,36)
   caption(d,677,179,'발이 떠요',pink,43)
  else:caption(d,675,177,'다시 닿아요',mint,41)
  circle(xy('pin'),37,gold)
 return panel
