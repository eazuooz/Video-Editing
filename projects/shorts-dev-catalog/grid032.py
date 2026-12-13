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


def marker(t):
 return 451+round(902*.4/1.67*math.sin(2*math.pi*t))

def grid(c,t,engine):
 label,v,index=c['views'][t]
 i=c['id']
 assert label==c['shot'] and t==v
 name=f'{index:05}.png'
 im=sample(engine['folder'],name,engine['hashes'][name])
 panel=im.resize((902,902),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(panel)
 r=points(engine['folder'],engine['trace'])[index]
 assert int(r['id'])==i and int(r['view'])==int(label[1:])
 if 3<=i<=10:
  count=int(r['retained'])
  if i<5:
   caption(d,451,55,'같은 땅, 같은 48자리' if i==3 else '파란 상자가 카메라',white,41)
  else:
   if i<=7:
    before,after,color={5:(48,40,'#77e1ff'),6:(40,32,gold),7:(32,20,pink)}[i]
    assert count==(before if t<c['edges']['change'] else after)
    value=f'{before}포기' if count==before else f'{before}  -  {before-after}  =  {after}'
    caption(d,451,40,value,color,44)
   else:
    assert count==20
    caption(d,451,40,{8:'노란 원은 남겨요',9:'48포기 중 20포기',10:'그리기 전에 고르기'}[i],gold if i==8 else mint,41)
 elif 13<=i<=18:
  if i<=15:
   caption(d,211,60,'삼각형 11개',mint,46)
   if i!=13:caption(d,691,60,'삼각형 3개',gold,46)
  elif i==16:
   caption(d,451,49,'두 잎을 나란히 축소',white,42)
  else:
   # Leave a full gap between each bracket and the scaled pair in the centre.
   for x,side in [(386,-1),(516,1)]:
    d.line([(x-16*side,402),(x,402),(x,498),(x-16*side,498)],gold,width=6)
   caption(d,451,68,'작아진 두 잎을 비교해 보세요' if i==17 else '거리별로 바꾼 모형',mint,41)
   caption(d,451,828,'왼쪽 11개     오른쪽 3개',gold,42)
 elif 19<=i<=22:
  caption(d,451,57,'노란 눈금이 처음 위치' if i==19 else '뿌리까지 이동' if i==20 else '뿌리는 같은 자리',gold if i<21 else mint,44)
 elif 23<=i<=30:
  cards=int(r['cards'])
  if i==23:caption(d,451,63,'한 잎씩 세운 모형',white,45)
  if i==24:caption(d,451,63,'그림 한 장에 풀잎 24개',gold,43)
  if i==25:
   caption(d,451,63,'잎 사이로 주황색 공이 보여요',gold,41)
   # The marker tracks the ball without covering the gap.
   x=marker(float(r['t']))
   d.polygon([(x-14,418),(x+14,418),(x,444)],navy)
   d.polygon([(x-10,421),(x+10,421),(x,439)],gold)
  if i in (26,27,28):
   angle=float(r['angle'])
   status=f'판 {cards}장'
   if i!=27 and angle==90:status+='    옆에서 본 모습'
   caption(d,451,52,status,gold if cards==1 else mint,42)
   if cards==1 and angle>=84:
    # The guide leaves the actual yellow edge and the grass silhouette uncovered.
    for side in (-1,1):
     x=451+side*68
     d.line((x+side*188,482,x+side*41,482),fill=gold,width=18)
     d.polygon([(x,482),(x+side*58,445),(x+side*58,519)],gold)
    caption(d,210,385,'판의 옆모습',white,48)
  if i>=29:caption(d,451,52,'끝만 움직여요' if i==29 else '겹친 곳은 여러 번',mint if i==29 else gold,40)
 elif 31<=i<=35:
  places=int(r['positions']);calls=int(r['requests'])
  assert calls==(1 if i>=34 or i==33 and t>=c['edges']['change'] else places)
  caption(d,451,102,f'그릴 자리    {places}곳',white,48)
  caption(d,451,818,f'그리기 요청    {calls}회',mint if calls==1 and places>1 else gold,52)
 else:raise ValueError(i)
 return panel
