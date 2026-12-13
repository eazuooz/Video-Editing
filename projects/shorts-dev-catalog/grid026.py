"""Attach the comparison to the observed front face, fixed key, yellow tile and finish line."""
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
  if i==3:
   caption(d,451,66,'어떤 두 쌍을 낼까요?' if pos<.82 else '5 두 장과 3 두 장',mint,47)
   if pos>=.82:
    box(339,337,222,180,mint);box(564,337,222,180,mint)
  if i==4:
   caption(d,451,66,'처음 패' if pos<.5 else '다른 패라면?',white,45)
   if pos>.9:caption(d,451,781,'9 두 장을 고를 수도 있죠',mint,45)
  if i==24:
   caption(d,451,66,'노란 2를 따라가세요' if pos<.57 else '시간을 거꾸로',gold,45)
   if pos<.57:
    x,y=xy('mark')
    stroke((x,156),(x,y-85))
   if pos>=.99:caption(d,451,783,'다시 버리기 직전으로',white,44)
  if i==25:
   caption(d,451,66,'10과 4를 버리면?' if pos<.85 else '어떤 두 장이 올까요?',gold,45)
   if pos<=.35:
    for x in (99,603):box(x,559,99,176,pink)
   if pos>=.85:
    for x in (501,702):
     box(x,559,99,176,gold);caption(d,x,559,'?',gold,61,80,False)
  if i in (26,27):
   x,y=xy('mark')
   caption(d,451,66,'노란 2가 들어왔어요' if i==26 else '한 장이 하는 두 가지 일',gold,45)
   stroke((x,160),(x,y-86))
   if i==26 and pos>=.87:caption(d,451,784,'8 한 쌍과 2 세 장',mint,47)
   if i==27:caption(d,451,784,'다음에 낼 패의 단서' if on('next') else '방금 버려서 얻은 결과',mint,46)
 elif view==1:
  if i==5:
   caption(d,251,106,'왼쪽 문',orange,48)
   caption(d,652,106,'오른쪽 문',mint,48)
   caption(d,451,830,'열쇠는 하나뿐',gold,46)
  else:
   if i!=6 or on('odd'):caption(d,251,106,'홀수  1·3·5',orange,45)
   if i!=6 or on('even'):caption(d,652,106,'짝수  2·4·6',mint,45)
   if i==6:caption(d,451,830,'흰 앞면의 눈을 보세요',white,44)
   if i in (7,12) and float(r['roll'])==1:
    box(468,706,177,174,mint)
    caption(d,701,700,'4는 짝수',mint,44)
   if i in (8,10,11,13):
    if abs(float(r['key']))>.99:
     circle(xy('mark'),74,mint if i==8 else pink if i==13 else gold)
     if i==13:caption(d,204,664,'고정',pink,45)
    if i==11:caption(d,451,830,'결정은 한 번만',gold,47)
   if i in (9,14):
    caption(d,451,838,'주사위 → 선택' if i==9 else '선택 → 주사위',mint if i==9 else gold,45)
    if on('name'):caption(d,451,222,'입력 무작위성' if i==9 else '출력 무작위성',white,45)
 elif view==2:
  caption(d,259,112,'홀수',orange,44)
  caption(d,643,112,'짝수',mint,44)
  if i==15:
   if on('odds'):caption(d,259,53,'50%',gold,40)
  if i in (16,17):
   if float(r['choose'])==1:caption(d,451,837,'왼쪽에 고정하면 3 / 6',gold,42)
   if i==17 and on('four'):box(578,516,140,142,pink)
  if i in (18,19):
   if float(r['choose'])==2:caption(d,451,837,'보고 고르면 6 / 6',mint,42)
   if i==19:
    stroke((260,189),(260,222),orange);stroke((645,189),(645,222),mint)
 elif view==3:
  caption(d,259,61,'확정',mint,47)
  caption(d,643,61,'주사위',orange,47)
  if i==29:
   stroke((450,535),(450,659))
   stroke((450,535),(433,557));stroke((450,535),(467,557))
   caption(d,451,830,'선을 넘으면 도착',white,46)
  if i>=30:
   caption(d,259,825,'항상 한 칸',mint,43)
  if i==31 and on('odd'):
   caption(d,643,825,'짝수는 제자리' if pos>=.68 else '홀수는 두 칸',orange,42)
   circle(xy('other'),86,orange)
  if i in (32,33):
   caption(d,643,825,'두 칸 또는 제자리',orange,39)
   if i==32 and not on('safe'):
    caption(d,451,143,'평균은 둘 다 한 칸',gold,43)
   else:
    caption(d,259,143,'도착 100%',mint,41)
    caption(d,643,143,'도착 50%',orange,41)
    circle(xy('mark'),88,mint)
 return panel
