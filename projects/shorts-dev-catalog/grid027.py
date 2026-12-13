"""Trace projected card width, wall crossing and the camera line in the matching native view."""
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
 def on(k):return v>=c['edges'][k]
 def xy(k):return tuple(round(float(r[k+axis])*902/1080) for axis in 'XY')
 def circle(pt,radius=27,col=gold):
  x,y=pt
  for delta,color,w in [(4,navy,12),(0,col,5)]:
   a=radius+delta
   d.ellipse((x-a,y-a,x+a,y+a),outline=color,width=w)
 def stroke(a,b,col=gold):
  for k,w in [(navy,11),(col,5)]:d.line([a,b],fill=k,width=w)
 def box(x,y,w,h,col):
  for cc,b in [(navy,13),(col,6)]:
   d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),radius=12,outline=cc,width=b)
 pos=float(r['t'])
 orange='#ffad72'
 if view==0:
  w=float(r['width']);col=gold if i<=6 else mint
  a,b=xy('mark'),xy('other')
  left,right=sorted([a[0],b[0]])
  if i==3:msg='그림 한 장'
  elif i==4:msg='정면에서 본 폭'
  elif i==6:msg='다시 정면으로'
  elif i==8:msg='빌보드' if v>=c['edges'].get('name',0) else '항상 앞면이 보여요'
  else:msg=('고정' if i==5 else '회전')+f"   폭 {round(100*w)}%"
  caption(d,451,62,msg,col,45)
  if i in (4,5,7,8):
   if right-left>=16:stroke((left,146),(right,146),col)
   for x in (left,right):stroke((x,124),(x,168),col)
   if right-left<28:circle((451,404),50,gold)
 elif view==1:
  for x,col,name in [(231,gold,'왼쪽'),(671,mint,'오른쪽')]:
   caption(d,x,45,name,col,34)
  for k,col in [('mark',gold),('other',mint)]:circle(xy(k),55,col)
  if i==12 and pos>.1:
   circle((572,397),43,pink)
   caption(d,750,410,'벽과 겹침',pink,36)
  elif i==10:
   caption(d,451,727,'위에서 본 배치',white,35)
  elif i==11:
   caption(d,451,727,'각자 앞면을 봐요',mint,36)
 elif view==2:
  label={14:'시작',15:'벽에서 멈춤',16:'한 칸만 열기',17:'통로로 퍼져요',18:'높을수록 짙어요'}[i]
  caption(d,223,57,label,white,39)
  x,y=xy('mark')
  if i==14:circle((246,438),51)
  if i in (15,16):circle((x,y),59,gold)
  if i==17:
   if pos<.45:circle((x,y),56,gold)
   else:circle(xy('other'),53,mint)
  if i==18:
   caption(d,160,841,'짙음',mint,38)
   caption(d,744,841,'옅음',white,38)
 else:
  # Upper slice and lower view share the moving hole, bright source and line of sight.
  if i<=24:
   msg={19:'회색 칸  =  연기',20:'민트색  =  시선',21:'연기 한 겹' if pos<.18 else ('연기 세 겹' if pos>.85 else '겹이 늘면…'),
    22:'옆에서 온 빛',23:'퍼져 나오는 빛',24:('부피 표현' if v>=c['edges'].get('name',0) else '칸마다 빛을 계산해요')}[i]
   caption(d,221,482,msg,gold if i in (22,23) else white,35,380)
   if i in (19,20):caption(d,696,482,'아래는 창문',mint,34)
   if i in (20,22,23):circle(xy('other') if i==20 else (451,241),30,mint if i==20 else gold)
   if i==21 and pos>.86:box(451,245,110,312,gold)
  else:
   msg={25:'가운데를 비워요',26:'또렷한 창살',27:'연기를 지나가요',28:'다시 정면',29:'빈칸도 이동해요'}[i]
   caption(d,685,487,msg,gold,37,380)
   x=451+round(102*(pos*pos*(3-2*pos) if i==29 else 0))
   if i!=27 and i!=28:
    box(x,245,106,310,mint)
    if i>25 or pos>.85:box(x,736,111,182,gold)
   if i==27 and pos>.8:
    for pt in ((348,345),(554,143)):circle(pt,40,gold)
    box(451,736,111,182,gold)
 return panel
