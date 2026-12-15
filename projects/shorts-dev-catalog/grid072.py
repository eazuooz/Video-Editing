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



from score072 import pose, TICKS, VIEWS, stage, sim, CART, CARD

titles={
 3:'깃발까지 짐을 옮겨 보죠',4:'산길을 오르는 배달 게임',5:'첫 갈림길에서 왼쪽으로',6:'카드를 써서 짐을 더 실어요',7:'배달 실패',8:'빈 수레로 다시 출발',
 9:'매번 같은 길이면 어떨까요?',10:'이상한 길을 다시 볼 수 있을까?',11:'번호가 뽑는 순서를 정해요',12:'같은 시작 번호를 입력해요',13:'번호표도 같은 순서로 나와요',
 16:'길과 카드가 한 줄에서 뽑아요',17:'앞에서 한 장씩 가져가요',18:'길이 먼저 뽑으면 직진',19:'이번에는 카드가 먼저 뽑아요',20:'한 장 밀리니 길도 달라져요',
 21:'번호표를 두 줄로 분리해요',22:'카드가 자기 줄에서 뽑아요',23:'길의 첫 번호는 그대로예요',24:'같은 조건으로 다시 출발',25:'길이 같은 곳으로 이어져요',
 26:'어느 쪽 길이 끊겼나요?',27:'바로 위나 옆 칸까지만 가요',28:'두 칸 옆으로는 못 가요',29:'도착점부터 거꾸로 확인해요',30:'위로 이어지는 칸을 찾아요',
 31:'끝까지 갈 수 있으면 초록색',32:'첫 갈림길에서 막히면 다시 뽑아요',33:'이제 첫 선택이 둘 다 가능해요',
 36:'여기엔 열 종류가 있어요',37:'금색은 딱 한 종류',38:'꺼낸 카드를 도로 넣어요',39:'매번 열 종류 중 하나를 뽑아요',
 40:'금색이 한꺼번에 두 장?',41:'세 장을 한 묶음으로 세요',42:'세 장씩 만 번 뽑아 봐요',43:'한 장이라도 금색이 나온 묶음',44:'딱 한 번 뽑는다면?',45:'세 번 중 한 번이라도 나온다면?',
 48:'짐 하나당 표 두 장',49:'짐 두 개면 표 네 장',50:'손수레로 짐만 두 배',51:'도장은 짐마다 한 장 더',
 52:'각각 늘어난 표만 더해 볼까요?',53:'원래 네 장에 여섯 장을 더하면',54:'새 짐에도 도장을 찍으면?',55:'초록색 두 장이 더 생겨요',56:'두 장을 같이 쓰면 열두 장',
 57:'이 두 카드를 번갈아 쓰면?',58:'이동하면 연료를 쓰고 표를 받아요',59:'쉬면 연료도 돌아와요',
 62:'봇이 이동과 휴식을 반복해요',63:'손패와 연료는 제자리',64:'표만 끝없이 늘어나요',65:'휴식에서 연료 보충을 빼면?',66:'연료가 없어서 한 번에 멈춰요',
 67:'손수레가 승률을 높였을까요?',68:'비교를 위해 만든 200판',69:'손수레를 고른 100판',70:'고르지 않은 100판',71:'누가 주로 골랐을까요?',
 72:'같은 실력끼리 다시 비교해요',73:'초보의 승률은 똑같아요',74:'숙련자의 승률도 같아요',
 77:'배달을 마치면 손패는 비워요',78:'다음부터 뽑을 수 있는 카드',79:'손수레와 도장이 다시 만나면?',80:'새 조합을 시험하러 다시 출발'
}
assert titles.keys()==VIEWS.keys()

def project(s,x,y,z):
 a=math.radians(s['pitch'])
 return ((540+x*s['scale'])*902/1080,(462-s['scale']*((y-s['focus'])*math.cos(a)+z*math.sin(a)))*902/1080)

def line(d,p,q,c=gold,w=6):
 d.line([p,q],fill=ink,width=w+5)
 d.line([p,q],fill=c,width=w)

def pin(d,p,c=gold,r=10):
 x,y=p
 d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=ink,width=3)

def arrow(d,p,q,c):
 x,y=q
 a=math.atan2(q[1]-p[1],q[0]-p[0])
 line(d,p,q,c)
 for b in (a+.53,a-.53):
  line(d,(x-17*math.cos(b),y-17*math.sin(b)),q,c,5)

def bracket(d,a,b,y,c):
 line(d,(a,y),(b,y),c,5)
 for x in (a,b):line(d,(x,y-12),(x,y+12),c,4)


def center(s,j):
 a=s['things'][9*j:9*j+9]
 return project(s,a[0],a[1]+a[4]/2,a[2])
def marks(s):
 a=s['marks']
 return zip(a[::2],a[1::2],strict=True)
def locate(s,t):
 return next(k for k,v in enumerate(s['things'][8::9]) if v==t)

def guide(im,s):
 d=ImageDraw.Draw(im)
 v=s['view']
 i=s['id']
 step=s['step']
 st=s['stats']
 t=s['progress']
 def at(j,txt,color=gold,n=36):
  tag(d,*center(s,j),str(txt),color,n)
 if v in (1,2,14):
  cart=locate(s,CART)
  x,y=center(s,cart)
  # Leave the cart visible and the path open.
  if v==2:
   if i<12:
    if i<=10:
     x,y=project(s,*stage(1,0))
     for lane,col in ((0,orange),(1,gold)):
      u,vv=project(s,*stage(lane,1))
      arrow(d,(x+(u-x)*.40,y+(vv-y)*.40),(u,vv),col)
    tag(d,451,744,'시작 번호  →  뽑는 순서',gold,40,810)
    return ('주황 · 왼쪽' if i<=10 else '길을 뽑는 순서','노랑 · 직진' if i<=10 else '시드에 따라 결정')
   for k in range(i-11):
    route=sim.journey(7,[0]*4,False)[0]
    rolls=sim.journey(7,[0]*4,False,trace=True)
    col=gold if not k else mint
    offset=k*20-10
    pts=[project(s,*stage(l,floor)) for floor,l in enumerate(route)]
    for j,(p,q) in enumerate(zip(pts,pts[1:])):
     value=min(1,max(0,5*(t if i==12+k else 1)-j))
     if value==0:break
     a=(p[0]+offset,p[1])
     b=(p[0]+offset+(q[0]-p[0])*value,p[1]+(q[1]-p[1])*value)
     line(d,a,b,col,7)
     pin(d,b,col,9)
    nums='   '.join(str(num)for _,num in rolls)
    tag(d,451,707+k*76,f'{k+1}회   시드 7     {nums}',col,37,830)
   return '같은 시드','같은 번호표 순서'
  if i in (3,4,5,8,77,80):
   tag(d,115,688,'출발',cyan)
   tag(d,112,132,'도착',gold)
   arrow(d,(179,681),(386,641),cyan)
   arrow(d,(177,132),(391,161),gold)
  pin(d,(x,y+44),cyan,10)
  if i in (6,7):tag(d,192,730,'짐 추가',gold)
  if i>=78:
   tag(d,691,730,'도장 개방',gold)
  return ('수레 위 짐  '+str(st[1])+'개',('도장 · 선택 가능' if st[2] else '손패 초기화')if v==14 else ('다시 도전' if i>=7 else '목표 · 위쪽 깃발'))
 if v in (3,4):
  for j,num in marks(s):
   x,y=center(s,j)
   if v==3 and i==19 and j==0:
    # Keep the displaced route and card visibly linked to their draws.
    arrow(d,(x,y-47),(x-83,y-100),gold)
    tag(d,x-121,y-122,'카드',gold,33)
   at(j,num,white if s['things'][9*j+7]==1 else gold,40)
  tag(d,161,545 if v==3 else 593,'공용' if v==3 else '길',cyan)
  if v==4: tag(d,161,434,'카드',gold)
  tag(d,451,751,'0~19 왼쪽     20~39 직진     40~59 오른쪽',white,32,840)
  c,num,lane=st
  a='카드  '+(str(c)+'번' if i in (19,20)or i>=22 else '대기')
  b='길  '+str(num)+'번  ·  '+('왼쪽','직진','오른쪽')[lane] if i in (18,20)or i>=23 else '길  ·  대기'
  return a,b
 if v in (5,6):
  if v==5:
   p=project(s,*stage(0,2))
   r=project(s,*stage(2,3))
   y=259
   if i!=26:
    bracket(d,p[0],r[0],y,gold)
    pin(d,(451,y),gold,8)
    tag(d,451,y-48,'두 칸',gold)
    tag(d,451,734,'한 번에 못 가는 거리',orange,36,810)
   return '왼쪽 · 막힘','오른쪽 · 도착 가능'
  if step>0:
   for k in range(step):
    x0=99
    y1=project(s,*stage(1,4-k))[1]
    y2=project(s,*stage(1,3-k))[1]
    arrow(d,(x0,y1),(x0,y2-18),mint)
  if step==4:tag(d,451,748,'끝까지 이어지는 선택지  '+str(st[1])+'개',mint,36,810)
  return '진행  ↑   검사  ↓','다시 뽑은 길'if s['flags'] else '처음 뽑은 길'
 if v==7:
  if i==38:
   x,y=center(s,0)
   pin(d,(x,y+8),gold)
  elif i==39:tag(d,451,749,str(step)+'장 / 3장',cyan)
  return '카드 10종','금색 1종' if i>=37 else '모두 같은 확률'
 if v==8:
  tries,seen,count,hit=st
  if i<42:tag(d,451,353,f'금색 {count}장   →   {hit}묶음',gold,40,810)
  else:tag(d,451,360,f'{tries:,}번 중 {seen:,}번',gold,40,810)
  tag(d,294,710,'한 장',cyan)
  tag(d,608,710,'세 장 중 한 장 이상',gold,33)
  return '한 장   10%',('세 장   27.19%' if tries==10000 else '세 장   집계 중')
 if v in (9,10):
  k=0
  for count in st:
   x,_=center(s,k)
   tag(d,x,673,str(count)+'장',mint if count==3 else white)
   k+=1+count
  if i>=52:
   tag(d,451,765,'4  +  4  +  2'+('  +  '+str(step-10) if step>10 else '')+'  =  '+str(step),gold,37,810)
  return f'짐  {len(st)}개',f'표  {step}장'
 if v in (11,12):
  ride,fuel,tickets=st
  tag(d,218,672,'손패 · 이동' if ride else '손패 · 휴식',cyan if ride else mint)
  tag(d,440,672,f'연료 {fuel}',orange)
  tag(d,670,672,f'표 {tickets}',gold)
  tag(d,451,764,'다음 이동 불가' if s['flags'] and ride and not fuel else '첫 상태' if not step else ('이동 카드 사용' if not ride else '휴식 카드 사용'),white)
  return '이동  ·  연료 −1','휴식  ·  연료 '+('유지' if s['flags'] else '+1')
 if v==13:
  for k,(j,num) in enumerate(marks(s)):
   x,y=center(s,j)
   wins,plays=st[2*k:2*k+2]
   clr=mint if k%2==0 else orange
   if k%2==0:tag(d,94,y,('초보' if k==0 else '숙련')if s['flags'] else '전체',white,33)
   tag(d,x,y+87,str(wins)+'승 / '+str(plays)+'판',white,32)
   tag(d,x,y+153,str(num)+'%',clr,43)
  tag(d,451,745,'같은 실력끼리 비교' if i>71 else '숙련자 90판  ↔  숙련자 10판'if i==71 else '가상 기록  ·  전체 200판',white,36,810)
  return '손수레 선택','손수레 미선택'
 raise ValueError(i)

def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert int(row['view'])==s['view'] and int(row['count'])==len(s['things'])//9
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
