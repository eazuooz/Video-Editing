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
 # The actor is still at the garden end until the narrator says "backwards".
 # Show the matching arrival pose until that word, including the incoming arrow.
 if i==27 and t<c['edges']['start']:
  rows=points(engine['folder'],engine['trace'])
  prior=index-1
  assert int(rows[index]['id'])==27 and int(rows[prior]['id'])==26
  assert all(rows[index][key]==rows[prior][key] for key in ('x','z','face','signal','step'))
  assert rows[prior]['signal']=='garden'
  i,index=26,prior
 assert label==c['shot'] and t==v
 name=f'{index:05}.png'
 im=sample(engine['folder'],name,engine['hashes'][name])
 panel=im.resize((902,902),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(panel)
 r=points(engine['folder'],engine['trace'])[index]
 assert int(r['id'])==i
 angle=float(r['angle'])
 dot=float(r['dot'])
 angleLabel=f'{round(angle):d}°'
 if abs(angle-60)<.5 and angle!=60:angleLabel=f'{angle:.2f}°'
 if 4<=i<=9:
  for x,title,tone in [(135,'-1',pink),(451,'0',white),(766,'+1',mint)]:
   d.rounded_rectangle((x-48,650,x+48,714),radius=14,fill=tone)
   caption(d,x,682,title,navy,43,pill=False)
  if i<6:
   caption(d,451,788,'파란색은 고정     노란색만 회전' if i==5 else '시작점도 길이도 같아요',gold,43)
  else:
   n=0 if abs(dot)<.00001 else dot
   caption(d,451,789,f'{angleLabel}     그림자   {n:.2f}',pink if n<0 else mint,52)
 elif 10<=i<=20:
  if i<12:
   caption(d,451,130,'로봇이 보는 방향' if i==10 else '손님을 가리키는 방향',white if i==10 else gold,47)
   caption(d,451,770,'지금은 같은 방향',mint,42)
  elif i<15:
   length=math.hypot(float(r['x']),float(r['z']))
   caption(d,205,140,f'거리   {length:.1f} m',white,41,394)
   caption(d,205,222,f'그림자   {float(r["tipX"]):.2f}',mint,41,394)
   caption(d,451,784,'화살표 길이를 1로' if i==14 else '처음에는 정면에서 1이었죠',gold,44)
  else:
   signal=r['signal']
   outside=signal=='angle'
   display=f'{dot:.2f}'
   if display=='0.50' and abs(dot-.5)>.00001:display='0.50 미만' if dot<.5 else '0.50 초과'
   caption(d,205,148,angleLabel,gold,48)
   caption(d,205,233,'내적  '+display,pink if outside else mint,41)
   if i>=19:
    dist=math.hypot(float(r['x']),float(r['z']))
    t=f'{dist:.1f} m'
    if t=='6.0 m' and dist>6:t='6 m 초과'
    caption(d,205,314,t,white,40)
   status={'angle':'각도 밖','wall':'벽에 가림','visible':'범위 안','range':'거리 밖'}[signal]
   if i==17:status='경계 포함'
   caption(d,769,815,status,mint if signal=='visible' else pink,41,225)
 elif 23<=i<=28:
  room=r['signal']
  caption(d,210,96,'방',mint if room=='hall' else white,48)
  caption(d,692,96,'정원',mint if room=='garden' else white,48)
  x=float(r['x'])
  note='파란색은 정원 쪽' if i==23 else '아직 방 안' if i<26 else '문턱에 닿음' if abs(x)<.00001 else '정원에 도착   +1' if i==26 and x>0 else '방으로 복귀   -1' if i==27 and x<0 else '정원 방향   +1' if i==26 else '방 방향   -1' if i==27 else '통과하지 않음'
  caption(d,451,800,note,gold,49)
 elif 29<=i<=36:
  if i<=31:
   caption(d,451,111,'노란색은 조명 쪽' if i==31 else '표면에 수직인 방향' if i==30 else '공의 오른쪽 끝을 보세요',gold if i==31 else white,48)
   caption(d,451,800,'파란색이 법선' if i>29 else '화살표는 표면과 직각',mint,45)
  else:
   caption(d,198,118,angleLabel,gold,49)
   caption(d,451,806,f'직접광 비율   {float(r["direct"]):.2f}',mint,49)
   if i==34 or i==32:
    caption(d,452,712,f'닿는 폭   {float(r["span"]):.2f}',white,38)
   elif i==35 and dot<0:caption(d,452,712,'직접 닿지 않음',pink,38)
 return panel
