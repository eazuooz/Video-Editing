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



from score077 import pose,TICKS,VIEWS,SCENES
sequences=[['이 모형의 갈기는 100가닥', '목이 딱 멈추면', '끝은 좀 더 움직여요', '움직임을 푼 건 10가닥'], ['나머지 90가닥의 비밀은?', '노란 한 올만 볼게요', '한 올씩 따로 그려요', '스트랜드 헤어'], ['점을 하나씩 놓고', '이으면 한 가닥', '가운데 점만 옮기면', '그 부분이 휘어요'], ['뿌리를 공중에 두면', '목은 돌아가도', '뿌리만 제자리에'], ['목덜미를 확대해 볼게요', '삼각형이 이어진 그물', '모형의 겉면 · 메시'], ['꼭짓점 셋을 보세요', '흰 점의 위치를 기억해요', '삼각형이 돌아가도', '셋의 비율은 그대로예요'], ['100번을 손으로 찍을까요?', '넓은 면에는 많이', '좁은 면에는 적게', '면적에 맞춰 나눠 심어요'], ['뿌리에서 점을 이어요', '모두 곧게 뻗으면', '갈기보다 솔 같죠?'], ['어느 방향으로 자랄까요?', '몸통은 아래로', '다리는 뼈를 따라', '갈기는 목을 타고', '양옆으로 늘어지게'], ['빗질한 듯 나란하죠?', '뿌리는 옮기지 않아요', '이웃한 끝끼리 모으면', '작은 다발이 돼요'], ['색은 어디서 가져올까요?', '목에 무늬를 입혀요', '표면에 입힌 그림 · 텍스처'], ['뿌리가 노랑이라면', '한 올 전체가 노랑', '털에 무늬가 남았어요'], ['목을 돌려 볼게요', '갈기 전체를 고정하면', '끝까지 딱 멈춰요'], ['뿌리만 고정하면?', '끝은 가던 쪽으로 더 가요', '벌어진 점 사이를', '원래 간격으로 당겨요'], ['100가닥이 전부 이러면?', '여섯 구간씩 한 차례', '매번 다 풀어야 할까요?'], ['열 가닥만 골랐어요', '움직임의 기준이 되는 털', '이게 가이드예요', '간격을 고치는 횟수는?'], ['남은 90가닥 중 한 올', '같은 쪽의 가까운 가이드', '가이드가 얼마나 움직였나', '그만큼 내 모양에 더해요'], ['100가닥이 다 움직여도', '간격은 10가닥만 고쳐요', '그리기는 여전히 100가닥'], ['위쳐 3 PC · 모두 적용', '참고작의 다른 예 · 프래그마타', '그리는 데 걸리는 시간은?', '참고작 개발자의 실험', '56묶음이면 56만 가닥'], ['1초에 60장을 그리려면', '한 장에 쓸 수 있는 시간', '그중 털에만 3.8밀리초', '한 장의 약 23%예요'], ['처음 본 갈기예요', '100가닥이 다 흔들리지만', '이 모형의 길잡이는 10가닥']]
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
def guide(im,s):
 d=ImageDraw.Draw(im)
 i,v=s['id'],s['view']
 values=s['stats']
 def mark(n):return project(s,s['marks'][n*3:3*n+3])
 def point(x,n,word,tint):
  leader(d,(x,754),mark(n),tint)
  tag(d,x,754,word,tint,34)
 def count(label):
  tag(d,451,755,label,gold,38,785)
 def circle(c,r,col):
  x,y=c
  d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=7)
  d.ellipse((x-r+1,y-r+1,x+r-1,y+r-1),outline=col,width=4)
 if v in (1,21):
  if i in (3,87):return '갈기 모형','100가닥'
  if i in (6,89):return '민트 · 기준 10','나머지 90'
  circle(mark(0),23,mint)
  circle(mark(1),25,gold)
  if i==5:
   from score077 import pose,TICKS
   stopped=project(s,pose(4,TICKS[4])['marks'][3:6])
   x,y=stopped
   d.line([(x,y+27),(x,y+69)],white,4)
   tag(d,x,y+95,'멈출 때의 끝',white,31)
  return '민트 · 뿌리','노랑 · 끝'
 if v==2:
  if i<=8:point(175 if i==8 else 657,0,'뿌리',mint)
  return ('100가닥 중','노란 한 가닥') if i==7 else ('한 가닥','선으로 표현')
 if v==3:
  if i==11:
   from score077 import pose,TICKS
   full=pose(i,TICKS[i])
   for j in range(int(values[0]),7):
    x,y=project(s,full['marks'][3*j:3*j+3])
    d.ellipse((x-13,y-13,x+13,y+13),outline='#67899e',width=3)
  if i==11:count(f"{int(values[0])} / 7")
  if i>=13:point(699,3,'옮긴 점',orange)
  return ('점 7개','사이 6구간') if i!=11 else ('점부터 찍어요','목표 7개')
 if v==4:
  if i==19:
   point(228,0,'떠 버린 뿌리',orange)
   point(703,1,'목덜미',cyan)
  return '빨강 · 뿌리','파랑 · 붙을 자리'
 if v==5:
  if i==22:point(692,0,'뿌리',orange)
  return '목덜미 확대','삼각형 한 면'
 if v==6:
  if i>23:count('빨강 29%   +   민트 52%   +   노랑 19%')
  return '색 점 · 꼭짓점','흰 점 · 뿌리'
 if v==7:
  if i in (28,29):
   for j in range(int(values[1])):
    circle(project(s,s['dots'][5*j:5*j+3]),10,mint)
  if i in (28,29):count(f"선택한 면에 {int(values[1])}개")
  if i==30:count(f"{int(values[1])} / 100")
  return '삼각형 28개','민트 · 뿌리'
 if v==8:return '똑같은 방향','직선 100가닥'
 if v==9:
  if i<=38:return '노랑 · 몸통','파랑 · 다리' if i==38 else '털의 방향'
  return '목덜미 위에서','양쪽으로'
 if v==10:
  tips=[]
  for j in (22,26):
   a=8*(6*j+5)+3
   tips.append(project(s,s['lines'][a:a+3]))
  for p in tips:circle(p,12,gold)
  d.line(tips,gold,3)
  count(f'표시한 두 끝의 간격   {100*values[1]/.0416724:.0f}%')
  return '노랑 · 한 다발','끝만 모으기' if i>=43 else '모으기 전'
 if v in (11,12):
  if 46<=i<=49:point(654,2,'이 자리의 색',gold)
  if i==50:return '노랑 53가닥','갈색 47가닥'
  return ('무늬 입히기','뿌리의 위치') if i<=47 else ('한 점의 색','한 올에 적용')
 if v==13:return '전체 고정','노란 끝을 보세요'
 if v==14:
  if i in (56,57):return '민트 · 고정','빨강 · 멈춘 순간' if values[0]>31 else '흰 점 · 자유'
  x,y=mark(0)
  a,b=mark(1)
  leader(d,(451,742),((x+a)//2,(y+b)//2),orange if i==58 else mint)
  count(f'첫 간격   {100*values[1]:.1f}%')
  return '원래 길이 100%','늘어남' if i==58 else '간격 보정'
 if v==15:
  count(f"{int(values[0])} × 6 = {int(values[1])}번")
  return '가닥 수 × 6','한 차례 기준'
 if v==16:
  if i==68:count('10 × 6 = 60번')
  return '민트 · 가이드','10가닥만 계산'
 if v==17:
  if i==69:return '노랑 · 한 가닥','나머지는 회색'
  if i==72:count('내 모양 + 가이드의 이동량')
  return '민트 · 가이드','노랑 · 따라갈 털'
 if v==18:
  if i==74:count('간격 보정   600번 → 60번')
  return '물리 10가닥','그리기 100가닥'
 if v==19:
  if i==78:return '헤어웍스','자체 갈기 모형'
  if i==79:return '다른 게임 사례','자체 모형'
  for j in range(56):
   x,y=project(s,(-.8+(j%8)*.23+.0175,.57-(j//8)*.19,0))
   d.rounded_rectangle((x-38,y-31,x+38,y+31),7,outline='#4f7888',width=2)
  if i!=82:
   tag(d,451,373,'한 칸에 털 1만 가닥',gold,46,681)
   tag(d,451,479,'8칸 × 7줄',white,40,500)
  count(f"{int(values[0])}묶음 × 1만 가닥")
  return '한 묶음이 1만','참고작 실험'
 if v==20:
  if i==83:
   count(f"{int(values[0])} / 60장")
   return '합쳐서 1초','한 칸이 한 장'
  tag(d,451,205,'약 16.7밀리초',cyan,35)
  if i>=85:tag(d,185,591,'3.8밀리초',gold,34)
  if i==86:count('3.8 ÷ 16.7 ≈ 23%')
  return '파랑 · 한 장','노랑 · 털' if i>=85 else '참고작 실험'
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
 for j,(word,col) in enumerate(zip(words,(cyan,orange),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,35,402)
 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row,=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
