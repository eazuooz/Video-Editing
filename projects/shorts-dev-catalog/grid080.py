"""Pair every visible marker with the corresponding Unity projection."""
import csv, math
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ink='#0b2033';mint='#7ff8d8';white='#f4f9ff';gold='#ffdf59';orange='#ff9977';cyan='#6ceaff'
@lru_cache(None)
def face(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
@lru_cache(maxsize=1)
def trace(folder):
 out=[]
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:
  for row in csv.DictReader(fp):
   n=int(row['frame'])
   if len(out)==n:out.append([])
   out[n].append(row)
 return out

@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


def tag(d,x,y,s,color=white,n=33,w=370):
 f=face(n)
 a,b,r,t=d.textbbox((0,0),s,font=f)
 k=(r-a)//2+14
 d.rounded_rectangle((x-k,y-n//2-9,x+k,y+n//2+9),12,fill=ink)
 say(d,x,y,s,color,n,w)



from score080 import pose,TICKS,VIEWS,SCENES
sequences=[
 ['물기둥에 빛을 맞춰 볼게요', '노란 고리는 물 끝을 따라가야 해요', '어라? 불빛만 멈췄네'],
 ['같은 표에서 꺼낸 높이', '일치하던 두 값이 왜 벌어질까요?', '1초와 2초 사이를 보세요'],
 ['분수대 위를 0m로 잡아요', '파란 점이 물 끝이에요', '시간에 따라 높이가 변해요'],
 ['같은 시간에 같은 높이만큼', '꼭대기에서도 그대로라면?', '직선과 곡선을 비교해요', '꼭대기에서 완만하게'],
 ['분수 쇼의 설계도', '먼저 움직임을 그려요', '가로로 갈수록 시간이 흘러요', '세로로 읽으면 물의 높이'],
 ['2초까지 올라가서', '높이 3m에 도달', '4초에 원래 자리로', '꼭대기에서 살짝 느리게'],
 ['곡선을 표로 옮겨 볼까요?', '1초 간격으로 기록', '처음과 끝을 포함해 다섯 줄'],
 ['1초 칸에서 높이를 꺼내요', '2초 칸도 볼까요?', '시계를 반 칸 돌리면', '1.5초 칸이 없어요'],
 ['불빛은 앞 칸의 값을 유지', '2초 직전에도 1m', '2초에 갑자기 3m'],
 ['앞 칸만 본 불빛', '물은 위로, 빛은 제자리', '벌어진 높이 차를 보세요'],
 ['앞뒤 두 점을 이어요', '먼저 시간의 절반', '높이 차도 절반만 올라요'],
 ['1초의 높이에서 시작', '두 점의 높이 차는 2m', '절반인 1m를 더해요', '1.5초에 도달할 높이'],
 ['시간이 1/4만 지났다면?', '높이 차도 1/4만', '두 점을 곧게 잇는 선형 보간'],
 ['두 점에 자를 대면', '곧은 경사가 생겨요', '바로 이 선을 따라간 물'],
 ['원래 설계와 비교해요', '분홍 곡선을 겹쳐 보면', '저장한 점은 같아요', '점 사이는 다르네요'],
 ['1.5초에서 멈춰 볼게요', '곡선 위의 높이를 읽으면', '분홍 점은 2.25m', '두 점의 차이는 25cm'],
 ['긴 자 하나로 이으면', '둥근 부분이 남아요', '더 짧은 자로 이으면?'],
 ['1초를 네 구간으로', '원래 높이를 다시 읽고', '그 점들끼리 이어요'],
 ['0초부터 4초까지', '0.25초 간격으로 저장', '다시 1.5초를 찾으면', '이번엔 표에 있어요'],
 ['여기선 정확히 일치', '다른 시각은 어떨까요?', '1초마다 60번씩', '두 높이의 차이를 재요'],
 ['4초 동안 가장 많이 벌어진 순간', '1초 간격으로 저장하면', '0.25초 간격으로 저장하면'],
 ['우리 분수에 적용해 볼게요', '물과 빛이 함께 움직이게', '한 번 구한 높이를 둘 다 사용'],
 ['다시 1.5초가 되면', '둘 다 2.25m', '내려올 때도 나란히'],
 ['물 끝이 처음 높이에 돌아올 때', '4초에 맞춰 켜기', '이제 가장자리까지 반짝!'],
 ['점을 더 촘촘히 찍어', '설계와의 차이를 줄이고', '두 곳에 같은 높이를 보내', '빛까지 딱 맞췄어요']
]
titles={}
for group,(first,last) in zip(sequences,SCENES,strict=True):
 for j,title in zip(range(first,last+1),group,strict=True):
  titles[j]=title
assert titles.keys()==VIEWS.keys()

def project(s,p):
 x,y,z=p
 pitch=math.radians(s['pitch']);yaw=math.radians(s['yaw'])
 dx=x*math.cos(yaw)-z*math.sin(yaw)
 dy=(y-s['focus'])*math.cos(pitch)+(z*math.cos(yaw)+x*math.sin(yaw))*math.sin(pitch)
 return round((540+s['scale']*dx)*902/1080),round((462-s['scale']*dy)*902/1080)
def leader(d,start,end,tint=gold):
 d.line([start,end],tint,5)
 x,y=end
 d.ellipse((x-8,y-8,x+8,y+8),tint,outline=ink,width=2)
pink='#ff8fa8'
def fmt(x,n=2):
 return f'{x:.{n}f}'.rstrip('0').rstrip('.')

def guide(im,s):
 d=ImageDraw.Draw(im)
 v,i=s['view'],s['id']
 t,truth,held,linear,k,u=s['stats'][:6]
 f=fmt
 def result(txt,color=white):
  tag(d,451,756,txt,color,40,795)
 if s['flags']&1:
  late=s['flags']&2
  for j in range(4):
   x,y=project(s,(2.18,j,0))
   say(d,x+46,y,str(j)+'m',cyan if abs(linear-j)<.01 else white,31)
  tag(d,152,148,f(t)+'초',white,39)
  x,y=project(s,(0,linear,0))
  if v==3:
   leader(d,(x-158,y-45),(x-10,y),cyan)
   tag(d,x-223,y-49,'물 끝',cyan)
   result('시작점에서 '+f(linear)+'m 위' if linear else '시작 높이 0m')
   return '분수 실험','시계 '+f(t)+'초'
  if v==24 and 3.995<=t<4:tag(d,152,148,'4초 직전',white,39)
  if v==24:
   on=s['flags']&4
   result('4초에 도착!' if on else '아직 기다려요',gold if on else white)
   return '물 끝 '+f(linear)+'m','가장자리 '+('켜짐' if on else '꺼짐')
  if late:
   amt=linear-held
   result(f(amt)+'m 차이' if amt else '같은 높이',gold)
   if amt>.25:
    ax,ay=project(s,(-.85,(linear+held)*.5,0))
    tag(d,ax-100,ay,'차이',gold,34)
  else:result('물 끝과 빛이 같은 높이',gold)
  return '물 끝 '+f(linear)+'m','불빛 '+f(held if late else linear)+'m'
 if v in (2,7,8):
  for j,h in enumerate([0,1,3,1,0]):
   x,y=project(s,((j-2)*1.63,1.24,0))
   active=j==t or v==7 and j<=t
   say(d,x,y,f'{j}초',ink if active else white,38)
   say(d,x,project(s,(0,.23,0))[1],f'{h}m',ink,39)
  tag(d,451,157,'시간별 높이표',mint,38)
  if v==7:
   result(f(t)+'초  /  '+f(truth)+'m')
   return '파랑  설계 곡선','초록  저장한 높이'
  x,y=project(s,s['marks'][:3])
  tag(d,x,y-50,f(t)+'초',gold,30)
  if v==2:
   for val,word,c,dy in [(held,'불빛',gold,-1.69),(linear,'물 끝',cyan,-2.43)]:
    y=project(s,(0,dy,0))[1]
    say(d,201,y,word,c,34)
    say(d,646,y,f(val)+'m',c,34)
   result('표에 없는 시간은?' if i==8 else '두 높이를 비교하세요')
   return '물 끝 '+f(linear)+'m','불빛 '+f(held)+'m'
  result('표에 있어요' if t==int(t) else '두 칸 사이예요',gold)
  return '1초에 1m','2초에 3m'
 if v==21:
  for j,text in enumerate(('1초 간격','0.25초 간격')):
   y=project(s,(0,1.05-2.1*j,0))[1]
   c=pink if not j else cyan
   say(d,229,y-67,text,c,38)
   if i>=79+j:
    say(d,674,y-67,'약 '+f(s['stats'][6+j],1)+'cm',c,39)
  result('시작과 끝 포함 241번 측정')
  return '촘촘한 표  17줄','처음 표  5줄'
 focus=v in range(11,19)
 start,stop=(1,2) if focus else (0,4)
 low=1 if focus else 0
 def graph(a,b):
  return project(s,((a-1.5)*5.15,(b-2)*1.86,0) if focus else ((a-2)*1.62,(b-1.5)*1.29,0))
 for j in range(start,stop+1):
  x,y=graph(j,low)
  say(d,x,y+47,str(j)+'초',white,34)
 for j in range(low,4):
  x,y=graph(start,j)
  if v!=12:say(d,x-65,y,str(j)+'m',white,32)
 if v==12:
  for j in (1,3):say(d,93,graph(1,j)[1],str(j)+'m',white,32)
 if focus:
  for j in ([1.25,1.5,1.75] if v==13 or v==18 else [1.5]):
   x,y=graph(j,1)
   d.line([(x,y),(x,y+12)],gold,4)
   say(d,x,y+47,f(j)+'초',gold,30)
 if v==4:
  result('높이를 일정하게 더하면 직선' if i<16 else '정점에 가까울수록 완만하게')
  return '흰색  일정한 속도','분홍  설계 곡선'
 if v in (5,6):
  result(('가로축  시간' if i==20 else '분수의 높이를 정해요') if i in (18,20) else f(t)+'초에 '+f(truth)+'m',pink)
  return '가로  시간','세로  높이'
 if v==9:
  label='2초 직전' if 1.995<=t<2 else f(t)+'초'
  result(label+'에 '+f(held)+'m',gold)
  return '앞 칸 유지','새 칸에서 점프'
 if v in (11,12,13,14):
  if i in (42,43,44,45,46,47,48,49):
   result({42:'시간의 절반',43:'1m + 1m = 2m',44:'시작 높이 1m',45:'3m - 1m = 2m',46:'2m의 절반을 더해요',47:'1m + 1m = 2m',48:'1초에서 0.25초 더',49:'1m + 0.5m = 1.5m'}[i])
  else:result(f(t)+'초에 '+f(linear)+'m',cyan)
  return '파랑  두 점 잇기','노랑  현재 위치'
 if v in (15,16,17,18,19,20,25):
  gap=abs(truth-linear)*100
  if v in (15,16,20) or i==95:
   diff='0.1cm 미만' if 0.00001<gap<.05 else f(gap,1)+'cm'
   result('차이 '+diff,white)
   if i in (59,60,61,62,63,64,65) and gap>13:
    x,y=graph(t,truth)
    _,y1=graph(t,linear)
    d.line([(x+22,y),(x+50,y),(x+50,y1),(x+22,y1)],white,5)
    if i==63:tag(d,x+134,(y+y1)//2,'25cm',gold,34,135)
  elif v==17:result('자 4개로 이어 보기' if i==66 else '자 하나로 이은 높이 2m')
  elif v==18:result('0.25초마다 한 점씩')
  elif v==19:result('양 끝까지 17줄' if i<=71 else f(t)+'초에 '+f(linear)+'m')
  else:result('촘촘한 표' if i==94 else '물 끝과 빛이 나란히')
  return ('보간 '+f(linear)+'m','설계 '+f(truth)+'m') if v in (15,16,20) else ('파랑  보간한 높이','분홍  설계 곡선')
 raise ValueError(i)
def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert int(row['view'])==s['view'] and int(row['count'])==len(s['marks'])//3
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 words=guide(im,s)
 d.rounded_rectangle((35,4,867,79),radius=18,fill=ink)
 say(d,451,41,titles[s['id']],white,40,806)
 for j,(word,col) in enumerate(zip(words,(cyan,pink if s['view'] in (4,15,16,17,18,19,20,21,25) else gold),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,35,402)
 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row,=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
