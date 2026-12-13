"""Overlay the simulated clock and the physical measurements from the same Unity frame."""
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
 sec=float(r['sec']);progress=float(r['t'])
 def say(y,s,color=white,n=42):
  caption(d,451,y,s,color,n)
 def clock():
  say(846,f'모형 시계   {sec:.1f}초',mint)
 if view==0:
  msg={3:'출발점에서 등대까지',4:'1초에 5m씩',5:'산이 막은 지름길',6:'점선은 원래 길',7:'62.5m + 62.5m = 125m',
       8:'같은 속력으로 돌아가기',9:'20초에서 25초로'}[i]
  say(66,msg,gold)
  if i==3:
   caption(d,127,659,'출발',mint,36)
   caption(d,776,659,'도착',gold,36)
  if i in (4,8):clock()
  else:say(843,{3:'직선 100m',5:'산을 피해 가려면?',6:'등대는 같은 자리',7:'직선보다 25m 더 길어요',9:'차이는 5초'}[i],mint)
 elif view==1:
  # Both lanes use the same simulation clock and horizontal speed.
  for y,key in [(66,'top'),(435,'bottom')]:
   visible=float(r[key])>0
   caption(d,230,y,'등대가 보여요' if visible else '산에 가려요',mint if visible else pink,38)
   gap=10 if key=='top' or i<13 else 18 if i>=14 else 10+8*progress**2*(3-2*progress)
   caption(d,688,y,f'산 너비  {2*gap:.0f}m',white,35)
  if i==16:
   say(842,'처음 보인 때   위 5.35초   아래 8.50초',gold,38)
  else:clock()
 elif view==2:
  msg={20:'길면 무조건 좋을까?',21:'등대까지 표지 없이',22:'노란 깃발이 두 번째',23:'첫 번째부터 두 번째까지',
       24:'노란 깃발만 앞으로',25:'앞 간격을 지나면',26:'뒤 간격은 더 멀어져요'}[i]
  say(65,msg,gold)
  if i>=22:
   first=float(r['marker'])-10
   if i==24 or i==22:
    say(844,f'앞 {first:.0f}m     뒤 {100-first:.0f}m',mint)
   else:
    distance,start=(50,2) if i==23 else (20,2) if i==25 else (80,6)
    say(844,f'{distance}m 구간     경과 {max(0,sec-start):.1f}초',mint)
  elif i==21:clock()
  else:say(843,'125m 그대로',mint)
 elif view==3:
  say(66,'거리감 살피기' if i<30 else '명소 사이 좁히기',gold)
  say(845,{27:'무엇을 기준으로 잡을까?',28:'교토 사례를 풀어 본 모형',29:'직접 걸어 보는 거리',30:'런던 사례를 풀어 본 모형',31:'굽이와 명소 순서는 유지',32:'이동할 길이 짧아져요'}[i],mint,40)
 else:raise ValueError(view)
 return panel
