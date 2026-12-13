"""Pilot-proven Unity views with labels attached to measured points in the front section."""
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
def grid(c,t,engine):
 label,v,*indices=c['views'][t];i=c['id'];edges=c['edges']
 assert t==v
 def read_png(j):
  name=f'{j:04}.png'
  return sample(engine['folder'],name,engine['hashes'][name])
 def on(mark):return v>=edges[mark]
 def ramp(start,end):return min(1,max(0,(v-edges[start])/(edges[end]-edges[start])))
 if label=='pair':
  assert i==21 and len(indices)==2
  panel=Image.new('RGB',(902,902),navy);d=ImageDraw.Draw(panel)
  caption(d,451,98,'나무의 위치는 고정',white,45,pill=False)
  for a,ix in enumerate(indices):
   x=a*456
   panel.paste(read_png(ix).resize((446,446),Image.Resampling.LANCZOS),(x,208))
   caption(d,x+223,709,('낮춘 지형' if on('flat') else '왼쪽')if a==0 else '원래 산',mint if a==0 else gold,42,pill=False)
  if on('left'):d.rounded_rectangle((3,202,443,660),radius=7,outline=mint,width=7)
  return panel
 assert len(indices)==1 and label==c['shot']
 panel=read_png(indices[0]).resize((902,902),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(panel)
 if i==4:
  caption(d,451,438,'땅',gold,43)
  if on('sea'):caption(d,730,765,'바다',mint,43)
 elif i==5 and on('divide'):
  d.rectangle((241,254,661,636),outline=navy,width=6)
 elif i==6 and on('remove'):caption(d,349,760,'바다가 들어온 곳',mint)
 elif i==7 and on('add'):caption(d,620,760,'땅이 나온 곳',gold)
 elif i==9:
  caption(d,455,612,'사막',gold)
  if on('snow'):caption(d,452,354,'눈밭')
 elif i==10 and on('buffer'):caption(d,451,448,'중간 기후',mint)
 elif i==11 and on('wet'):
  caption(d,312,683,'건조',gold)
  caption(d,590,683,'습함',mint)
 elif i==12:
  if on('left'):caption(d,252,684,'건조',gold)
  if on('right'):caption(d,656,684,'습함',mint)
 elif i in (17,18,19,20):
  if i==17:caption(d,451,705,'큰 굴곡',gold)
  if i==18 and on('first'):caption(d,451,705,'더 작은 굴곡' if on('again') else '작은 굴곡',mint)
  if (i==19 and on('near')) or i==20:caption(d,451,706,'점선은 처음의 산',gold)
 elif i in (22,23,24,26,27,28,29,30,31,33):
  if i<=28 and (i!=22 or on('point')) or i==33:
   call(d,451,185,637,109,'지표')
  if i==24 or i==33:
   if on('roof'):call(d,451,448,229,359,'천장')
   if on('floor'):call(d,451,667,232,737,'바닥',mint)
  if i==26 and on('value'):ring(d,451,448,v)
  if i==27:
   if on('solid'):caption(d,310,334,'돌',gold)
   if on('air'):caption(d,364,547,'빈 곳',mint)
  if i==28:
   y=round(185+263*ramp('down','roof')+219*ramp('again','floor'))
   ring(d,451,y,v)
   if on('roof'):call(d,451,448,229,359,'천장')
   if on('floor'):call(d,451,667,232,737,'바닥',mint)
  if i==29:
   if on('water'):call(d,349,590,219,738,'물',mint)
   if on('right'):call(d,712,637,734,771,'마른 통로')
  if i==30:call(d,387,519,206,338,'넓은 방',mint)
  if i==31:call(d,711,637,717,786,'가는 통로',gold)
 elif i==32 and on('tip'):
  caption(d,455,245,'석순',gold)
 return panel
