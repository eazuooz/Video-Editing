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



from score086 import pose,TICKS,VIEWS,SCENES
sequences=[['길도 스무 번 찾아야 할까?', '수레 20대'], ['목적지는 창고 하나'], ['땅을 네모 칸으로', '위·아래·왼쪽·오른쪽'], ['창고는 바로 오른쪽', '한 칸 앞이 벽이라면?'], ['거꾸로 세어 봐요', '창고까지 남은 거리 0'], ['한 걸음 떨어진 네 칸', '그다음 줄은 두 걸음'], ['벽 건너로 바로 갈 수 없어요', '문을 통해 건너편으로'], ['출발 칸에서 창고까지 15칸', '바로 아래로 가면 14칸'], ['하나 작아지는 쪽은?', '첫 방향은 아래'], ['한 칸에 화살표 하나씩', '목적지에는 화살표가 없어요'], ['한 칸 내려가 볼까요?', '창고에서 더 멀어졌어요'], ['하지만 문까지는 더 가까워요'], ['아래쪽 문을 지나 오른쪽으로', '위로 꺾으면 창고 도착'], ['같은 화살표를 따라가요', '모두가 보는 방향 지도', '플로우 필드'], ['출발할 때마다 길을 찾으면?', '첫 수레가 살펴본 곳', '다음 수레도 다시 살펴요'], ['같은 칸도 여러 번', '스무 대를 합치면 1,940번'], ['창고에서 한 번만 찾으면?', '지나갈 수 있는 109칸'], ['이동에도 할 일이 있어요', '화살표를 한 칸씩 따라가요', '스무 대가 움직인 건 총 330걸음'], ['에이지 오브 엠파이어 4', '개발팀은 시간을 따로 쟀어요'], ['기병 수를 늘려 봤어요', '한 명에서 200명까지'], ['한 명과 200명을 비교하면?', '방향 지도 계산은 약 4.5배'], ['각자 움직임을 다듬는 시간은?', '모두 합쳐 약 70배'], ['둘 다 같은 칸을 원한다면?'], ['파란 수레가 먼저 들어가요', '노란 수레는 잠깐 멈춰요'], ['화살표는 방향만 알려 줘요', '차례는 따로 정해야 해요'], ['옆으로 밀리면?', '원래 줄까지 돌아갈까요?'], ['지금 있는 칸부터 읽으면', '여기서도 창고에 닿아요'], ['문을 닫으면?', '옛 화살표는 막힌 칸을 가리켜요', '다시 세면 왼쪽에는 길이 없어요'], ['한 명에게도 지도 한 장이 필요할까?', '이번엔 수레 한 대만'], ['창고 바로 옆에서 시작', '출발 칸과 도착 칸', '두 칸을 보면 도착'], ['처음부터 온 지도를 만든다면?', '한 대여도 109칸을 살펴요'], ['언제 함께 쓰면 좋을까?', '목적지가 같나요?'], ['같은 문을 지날 수 있나요?'], ['한 번 계산한 화살표를', '스무 대가 함께 따라가요']]
titles={}
for group,(first,last) in zip(sequences,SCENES,strict=True):
 for j,title in zip(range(first,last+1),group,strict=True):
  titles[j]=title
assert titles.keys()==VIEWS.keys()

def project(s,p):
 from score086 import project as point
 x,y=point(s,p)
 return round(x*902/1080),round(y*902/1080)


def guide(im,s):
 d=ImageDraw.Draw(im)
 v,i,p=s['view'],s['id'],s['progress']
 n=s['step']
 def badge(label,color=gold,y=131):
  tag(d,451,y,label,color,34,746)
 if v==1:return '수레 20대','한곳으로'
 if v==2:return '가운데 벽','깃발 아래 창고'
 if v==3:return '한 번에 한 칸','대각선 제외'
 if v==4:return '왼쪽의 수레','오른쪽의 창고'
 if v<=7:
  badge('창고까지 몇 걸음?',mint)
  return f'{n}칸 확인','숫자 = 남은 걸음'
 if v==8:return '노랑  15','연두  14'
 if v==9:return '하나 작은 이웃','15 → 14'
 if v==10:return f'화살표 {n}개','창고  0'
 if v==11:
  badge(f"직선 거리   5 → {s['nearest']:.2f}칸",orange)
  return f'남은 길  {15-n}칸',f'문까지  {6-n}칸'
 if v in (12,13):
  return f'이동  {n}칸',f'남은 길  {15-n}칸'
 if v==14:return '수레 20대','지도 1장'
 if v in (15,16):
  badge('목표가 나올 때까지 사방으로')
  return f"수레  {s['active']} / 20",f'살핀 횟수  {n:,}'
 if v==17:
  badge('먼저 찾은 1,940번과 비교')
  return '목표에서 한 번',f'살핀 횟수  {n}'
 if v==18:return '지도 계산  109칸',f"전진  {s['checks']}번"
 if 19<=v<=22:
  badge('GDC 2022  ·  개발팀 측정',mint,131)
  say(d,451,194,'비교할 기병 수' if v<=20 else '방향 지도 계산' if v==21 else '조정 시간 합계',white,38)
  for j,(label,x) in enumerate(zip(('1명','10명','200명'),(219,451,683))):
   tag(d,x,705,label,gold if v==20 and min(2,int(p*3))==j else white,40,202)
   if v>=21:
    nums=('0.247','0.376','1.11') if v==21 else ('0.008','0.044','0.561')
    tag(d,x,760,nums[j]+' ms',cyan if v==21 else gold,35,218)
  if v<=20:return '방향 지도 계산','개별 움직임 조정'
  return 'ms = 1/1000초','약 4.5배' if v==21 else '약 70배'
 if v==23:return '화살표 두 개','가려는 칸 하나'
 if v==24:return '파랑  이동','노랑  대기'
 if v==25:return '방향은 그대로','차례가 오면 이동'
 if v==26:return '옆으로 두 칸','현재 위치가 바뀜'
 if v==27:
  from score086 import NEW_PATH
  return f'새 길  {n}칸 이동',f'앞으로  {len(NEW_PATH)-1-n}칸'
 if v==28:
  if i==62:return '왼쪽  도달 불가','오른쪽  54칸'
  return '문 닫기' if i==60 else '옛 지도','방향 다시 계산'
 if v==29:return '수레 한 대','가까운 목적지'
 if v==30:return '개별 탐색',f'살핀 칸  {n}개'
 if v==31:return '지도 전체',f'살핀 칸  {n}개'
 if v==32:return '같은 목적지','창고 한 곳'
 if v==33:return '통행 조건','한 칸 너비의 문'
 return '방향 지도 한 장',f"누적  {s['checks']}걸음"


def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert int(row['view'])==s['view'] and int(row['count'])==len(s['marks'])//3
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 words=guide(im,s)
 d.rounded_rectangle((35,4,867,79),radius=18,fill=ink)
 say(d,451,41,titles[s['id']],white,40,806)
 for j,(word,col) in enumerate(zip(words,(cyan,gold),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,35,402)
 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row,=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
