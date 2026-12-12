"""Overlay measured Unity positions and elapsed time, never infer a game timer."""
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
 d=ImageDraw.Draw(pic);u=float(r['fraction'])
 def bubble(x,y,s,color=white,scale=34):
  w=round(font(scale).getlength(s)/2)+26
  assert 5<=x-w and x+w<=896 and 35<=y<=867
  d.rounded_rectangle((x-w,y-33,x+w,y+33),18,base,outline=color,width=2)
  tag(d,x,y,s,color,scale)
 x,y,z=(float(r[k]) for k in ('first','second','extra'))
 mode=int(r['mode'])
 def timer(f,total=60):
  d.rounded_rectangle((197,425,705,477),16,base,outline=white,width=2)
  if f>0:d.rounded_rectangle((205,457,205+round(492*f/total),469),6,gold)
  tag(d,451,442,f'{f/total:.2f}초',white,25)
 if mode==1:
  a=int(round(x*60));b=int(round(y*30))
  assert a==int(z) and b==a//2
  bubble(451,78,f'초당 60장   ·   {a}번 이동',coral)
  bubble(451,820,f'초당 30장   ·   {b}번 이동',jade)
  if i==6:timer(a)
  elif i==3:bubble(451,451,'1초를 60번으로 나누면?',gold,32)
  elif i==4:bubble(451,451,'한 장과 다음 장 사이',gold)
  elif i==5:bubble(451,451,'1초 동안 보는 장수 = 프레임 레이트',white,30)
  else:bubble(451,451,'한 장당 약 16.67ms' if i==7 else '30장이라면 약 33.33ms',gold)
 elif mode==2:
  left=451-3.3*902/13.55;unit=1.32*902/13.55
  for j in range(7):
   tag(d,left+j*unit,193,str(j),white,31)
  for v,h,label,color in [(x,510,'계산',gold),(y,591,'표시',jade),(z,671,'잘못된 값',coral)]:
   if v<0:continue
   tag(d,113,h,label+'  '+f'{v:.1f}'.removesuffix('.0'),color,28)
   d.ellipse((left+unit*v-12,h-12,left+unit*v+12,h+12),outline=white,width=4)
  bubble(451,83,{9:'한 번에 2.5칸',10:'2와 3 사이',11:'그릴 때만 반올림',12:'두 번째 이동',13:'이동하고 남은 양을 기억'}[i],white)
  if i in (10,11):
   bubble(451,808,'계산값 2.5   →   화면 표시 3',gold)
  elif i==12:bubble(451,808,'2.5 + 2.5 = 5     /     3 + 3 = 6',gold)
  elif i==13:bubble(451,808,'셀레스트도 다음 이동에 반영',jade)
  else:bubble(451,808,'눈금 한 칸 = 픽셀 하나',white)
 elif mode==3:
  left=451-.35*902/10.7;unit=902/10.7
  for j in range(5):tag(d,left+unit*j,710,str(j)+'m',gold if j==1 else white,29)
  bubble(451,90,{15:'두 장 사이를 직접 재 봅시다',16:'첫 장   ·   1m 전',17:'다음 장   ·   3m 뒤',18:'4m 중 1m 가는 순간',19:'첫 장에서 얼마나 지났을까?',20:'두 장 사이의 위치 추정'}[i],gold)
  note={15:'앞범퍼를 기준으로 측정',16:'시작   ·   0ms',17:'4m 이동   ·   약 16.67ms',18:'같은 속도라면 시간도 ¼',19:'16.67ms × ¼ = 약 4.17ms',20:f'{x+1:.2f}m   ·   {z:.2f}ms'}[i]
  bubble(451,818,note,jade,35)
  bubble(round(left+unit-122),233,'결승선 →',white,28)
  if i>=18:d.ellipse((left+unit*y*4-14,618-14,left+unit*y*4+14,618+14),outline=gold,width=5)
 elif mode==4:
  corrected=i>=25
  a='60장' if corrected else '60회'
  b='30장' if corrected else '50회'
  bubble(451,75,f'초당 {a}   ·   {x:g}칸',coral)
  bubble(451,824,f'초당 {b}   ·   {y:g}칸',jade)
  if i in (23,26):timer(int(z))
  elif i==22:bubble(451,451,'미국·일본과 유럽의 TV 갱신 횟수',white,28)
  elif i==24:bubble(451,451,'같은 1초에 10칸 차이',gold)
  else:bubble(451,451,'초당 60칸 × 경과 시간' if corrected else '한 번에 한 칸씩',gold,30)
 elif mode==5:
  assert x==y
  if i==29:
   box=(64,96,154,154)
   sample=pic.crop(box).resize((225,145),Image.Resampling.LANCZOS)
   d.rectangle(box,outline=gold,width=3)
   d.line([(154,114),(223,49),(321,49)],gold,width=3)
   pic.paste(sample,(322,8));d.rectangle((322,8,546,152),outline=gold,width=3)
   tag(d,648,76,'깃발 확대',gold,31)
   bubble(191,175,'내 화면',coral,26)
  else:bubble(451,75,'내 화면',coral)
  bubble(451,827,'친구 화면',jade)
  if z>0:bubble(451,451,'입력 대기   ·   두 차 모두 멈춤',gold,29)
  else:bubble(451,451,'신호 도착   ·   함께 이동' if i==29 else '둘이 같은 입력으로 계산',jade,30)
 else:raise KeyError(i)
 return pic
