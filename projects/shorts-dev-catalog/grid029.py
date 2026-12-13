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
 if view==0:
  tag(451,842,'한 덩어리로 빚기' if i==4 else '고개와 함께 회전',gold)
 elif view==1:
  tag(125,86,{6:'한 장',7:'두 장',8:'세 장'}[i],gold)
  if i==7:tag(748,810,'뒤쪽 판',pink,36)
  if i==8:tag(738,815,'헤어 카드',mint)
 elif view==2:
  if i<=14:
   tag(168,85,{9:'관절 세 개',10:'짧은 머리',11:'긴 머리',12:'겹친 구간',13:'끝만 이동',14:'중간은?'}[i],pink if i in (12,14) else gold)
   tag(571,721,'어깨 단면',white,36)
   if i==12 or i==14:assert int(r['inside'])>0
   if i==10:assert float(r['nearest'])>0
  elif i<18:
   tag(163,90,{15:'40마디',16:'휘어 보기',17:'겹침 해소'}[i],mint)
   tag(575,718,'어깨 단면',white,36)
   if i==17:assert float(r['nearest'])>0
  else:
   tag(187,86,{18:'길이가 다른 선',19:'한 올씩 그리기',20:'움직임과 표현'}[i],gold,37)
   tag(636,666,'민트색은 기준선',mint,34)
   tag(636,733,'금색은 더한 가닥',gold,34)
 elif view==3:
  if i==24:
   tag(451,844,'같은 가닥 그대로',mint,38)
  else:
   tag(451,84,'모형의 가닥 수와 굵기',white,36)
   if i==25 and p<.56: tag(451,836,'30가닥에서 10가닥으로',gold,40)
   elif i==25:tag(451,836,'10가닥    굵기 유지',gold,40)
   elif i==26 and p<.64:tag(451,836,'10가닥    굵기만 늘리기',mint,40)
   else:tag(451,836,'10가닥    굵기 3배',mint,40)
 elif view==4:
  tag(697,91,'어깨 확대',mint)
  tag(717,417,'떨어지는 곳',gold,36)
  tag(245,834,'옆바람을 가정한 모형',white,34)
 else:raise ValueError(view)
 return panel
