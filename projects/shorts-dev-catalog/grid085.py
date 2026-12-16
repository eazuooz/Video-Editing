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



from score085 import pose,TICKS,VIEWS,SCENES
sequences=[['두 땅을 같은 크기로', '한 변이 9m인 두 땅', '양쪽 모두 59그루'], ['어느 쪽이 더 빽빽해 보이나요?', '겹친 두 나무를 보세요', '아래에 중심이 두 개'], ['각 위치를 따로 추첨', '어디에 떨어질까요?', '바로 옆에도 심어요'], ['원 안에 네 그루', '근처엔 빈 곳도 있어요'], ['줄을 맞춰 심으면?', '열이 그대로 드러나요'], ['사이로 열린 시야', '직접 만든 숲에서 보기', '두 그루만 남겨요'], ['먼저 한 그루를 심고', '밑동 중심에 줄을 묶어요'], ['줄 길이는 1m', '팽팽하게 당겨서', '원을 그려요'], ['중심이 원 안이면 탈락', '다른 자리를 뽑아요'], ['중심 사이 최소 1m', '간격을 지키며 무작위로', '푸아송 디스크 샘플링'], ['빈 곳이 나올 때까지?', '한 번 던져 볼까요?'], ['처음에는 쉽게 통과', '나무가 늘어나면?', '계속 탈락해요'], ['어느 나무가 가까울까?', '전부 잰다면?'], ['한 번 더 던지면 될까?', '언제 멈추면 될까?'], ['뻗어 갈 나무만 표시', '목록에서 하나를 골라요'], ['1m 안쪽은 탈락', '가까운 곳부터 넓히기', '바깥은 2m까지'], ['두 원 사이에 던져요', '노란 점을 보세요'], ['처음 나무에선 충분해요', '옆 나무에서도 그럴까요?'], ['옆 나무까진 겨우 0.49m', '이 자리는 탈락'], ['가까운 곳만 확인하려면?', '네모 칸으로 나눠요'], ['한 칸의 대각선은 1m', '칸 안의 두 점은 더 가까워요'], ['후보 칸에서 두 칸씩', '가까운 나무가 모두 들어와요', '세 칸 옆이라면?', '두 칸의 폭은 약 1.41m'], ['다른 후보를 볼까요?', '가장 가까운 나무까지 1.22m', '이번엔 심어요'], ['새로 심은 곳도 목록에 추가', '이곳에서도 다음 자리 찾기'], ['여기서 더 나아갈 수 있을까?', '연속 서른 번 실패'], ['나무는 남기고', '목록에서만 지워요'], ['나무는 모두 그대로', '표시만 줄어들어요'], ['마지막 한 곳까지', '목록이 비면 멈춰요'], ['1m보다 가까운 쌍 세기', '왼쪽은 56쌍', '오른쪽은 0쌍'], ['섬 둘레에서 달리기', '같은 물가에 100명', '다 같이 출발하면?'], ['일단 무작위로 놓으면?', '두 출발 자리가 겹쳐요'], ['중심을 1m 이상 띄우면?', '가장 가까워도 겹치지 않아요'], ['나무에도 출발점에도', '개수는 그대로', '거리를 정하니 달라졌죠']]
titles={}
for group,(first,last) in zip(sequences,SCENES,strict=True):
 for j,title in zip(range(first,last+1),group,strict=True):
  titles[j]=title
assert titles.keys()==VIEWS.keys()

def project(s,p):
 from score085 import project as point
 x,y=point(s,p)
 return round(x*902/1080),round(y*902/1080)


def guide(im,s):
 d=ImageDraw.Draw(im)
 v,i,p=s['view'],s['id'],s['progress']
 n=s['step'];live=s['active'];count=s['checks']
 def badge(label,color=gold,y=133):
  tag(d,451,y,label,color,34,746)
 def twin(a,b):
  for x,col,word in [(236,cyan,a),(666,mint,b)]:tag(d,x,151,word,col,35,390)
 def pins():
  pair=[project(s,s['marks'][j:j+3]) for j in (0,3)]
  for j,(x,y) in enumerate(pair):
   hue=cyan if not j else gold
   direction=(-1 if pair[0][0]<=pair[1][0] else 1)*(1 if not j else -1)
   sx=x+direction*80
   sy=y-90
   for color,r in [(ink,14),(hue,7)]:
    d.line((sx,sy,x,y),color,r)
   d.ellipse((x-9,y-9,x+9,y+9),fill=hue,outline=ink,width=3)
   tag(d,sx,sy,'A' if not j else 'B',hue,32,90)
 if v==1:
  twin('무작위','간격 유지')
  return f'{n}그루',f'{n}그루'
 if v in (2,3):
  if i in (6,7,11):pins()
  return ('두 중심 사이','약 17cm') if v==2 else ('먼저 심은 나무','새로운 자리')
 if v==4:return ('무작위 배치','원 안에 네 그루' if i==12 else '원 안은 비었어요')
 if v==5:return '줄 맞추기','수량 유지'
 if v==6:return '줄기 사이','위에서 보기' if i>=18 else '시야가 열려요'
 if v==7:return '첫 나무','밑동이 기준'
 if v==8:return '줄 길이 1m','중심에서 같은 거리'
 if v==9:
  badge(f"중심 사이 {s['nearest']:.2f}m",orange if i==25 else mint)
  return '기준 1m','다시 뽑기' if i==25 else '여기는 가능'
 if v==10:return f'{n}그루','작은 점이 중심'
 if v in (11,12):
  return ('빈 땅에서 시작' if v==11 else '같은 자리부터','통과' if s['nearest']>=1 else f'탈락 {n+1}번')
 if v==13:return '기존 나무 24그루',f'거리 확인 {count}번'
 if v==14:return f'탈락 {n+1}번','종료 조건은?'
 if v==15:return '초록은 탐색 목록','노랑은 고른 나무'
 if v==16:return '안쪽 1m','바깥쪽 2m' if i>42 else '너무 가까워요'
 if v==17:return '고른 나무에서','거리 1.26m'
 if v in (18,19):
  badge('처음엔 1.26m' if i==47 else '옆 나무까진 약 0.49m',gold if i==47 else orange)
  return '기준 1m','통과할까요?' if i==47 else '너무 가까워요'
 if v==20:return '한 칸씩 나누기','밑동 위치 기준'
 if v==21:
  return '한 칸의 대각선 1m',f"두 점 사이 {s['nearest']:.2f}m"
 if v==22:
  if i>=57:badge('한 칸의 폭은 약 0.71m')
  else:badge('흰 원 안쪽만 탈락',white)
  return '후보 칸은 노랑','확인 범위 5×5칸'
 if v==23:
  badge('최단 거리 1.22m',mint)
  return '후보 주변 3그루','심어도 돼요'
 if v==24:return '한 곳 더하기','새 나무도 탐색'
 if v in (25,26):
  if v==25:return '연속 탈락',f'{count} / 30'
  return '나무는 24그루',f'목록 {live}곳'
 if v in (27,28):
  return '나무는 59그루',f'목록 {live}곳' if live else '목록이 비었어요'
 if v==29:
  twin('무작위','간격 유지')
  if i==73:return '비교 시작','비교 시작'
  return f'가까운 쌍 {n}개','가까운 쌍 0개'
 if v==30:return '해안을 따라',f'출발점 {n}개'
 if v in (31,32):
  if p>.43:badge('가장 가까운 두 중심',white)
  return '지름 1m',f"간격 {s['nearest']:.3f}m"
 if v==33:
  twin('무작위','간격 유지')
  return ('나무 59그루','나무 59그루') if i==86 else ('100명 중 63쌍 겹침','100명 중 0쌍 겹침')
 raise ValueError(v)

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
