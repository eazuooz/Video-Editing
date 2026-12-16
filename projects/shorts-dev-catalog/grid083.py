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



from score083 import pose,TICKS,VIEWS,SCENES
sequences=[['도착은 한곳인데', '가는 길은 어떻게 나눌까?'], ['보석 세 개를 준비해요', '같은 길로 동시에 출발', '하나처럼 보여요'], ['매번 경로를 그려야 할까요?', '점 네 개로 시작해요'], ['왼쪽 상자에서 출발', '오른쪽 주머니에 도착', '양끝은 고정'], ['안쪽 두 점을 올리면', '길을 휘는 손잡이', '이 점은 지나지 않아요'], ['실제 위치를 찾아볼까요?', '먼저 절반부터'], ['이웃한 점끼리 이어요', '선분은 세 개'], ['절반까지 이동', '파란 점을 찍으면', '점 네 개가 세 개로'], ['비율을 바꿔요', '시작에서 35%', '왼쪽은 위로', '위쪽은 오른쪽으로', '오른쪽은 아래로'], ['선분의 길이가 달라도', '같은 비율로 나눠요'], ['파란 점끼리 연결', '기울어진 두 선분', '각 선분에서 35%씩', '초록 점이 두 개'], ['초록 점끼리 연결', '남은 선분 하나', '여기서도 35%'], ['마지막에 찍은 점', '보석이 지나는 자리', '손잡이 아래로 지나가요'], ['비율을 바꾸면', '점과 보석이 함께 움직여요', '0%면 출발점'], ['상자를 떠나서', '100%에 도달하면', '주머니 입구에 닿아요'], ['같은 시간 간격으로 표시', '가운데 간격이 더 넓어요', '구간마다 다른 속력'], ['4개에서 하나씩 줄여요', '위치를 구하는 방법', '드 카스텔조 알고리즘'], ['보석이 지나간 자리', '점을 이어 나타낸 선', '베지어 곡선'], ['겹친 길을 나눠 볼게요', '손잡이의 높이를 바꿔요', '위아래로 갈라지는 길'], ['손잡이를 앞뒤로도 옮기면', '위에서 봐도 달라요'], ['던질 때 한 번만', '두 손잡이를 무작위로 선택', '도중에 바꾸면 자리가 튀어요'], ['세 개가 다 보이죠?', '같은 순간에 출발', '각자 다른 길로 이동'], ['끝점은 바꾸지 않았어요', '주머니 하나에 쏙']]
titles={}
for group,(first,last) in zip(sequences,SCENES,strict=True):
 for j,title in zip(range(first,last+1),group,strict=True):
  titles[j]=title
assert titles.keys()==VIEWS.keys()

def project(s,p):
 from score083 import project as point
 x,y=point(s,p)
 return round(x*902/1080),round(y*902/1080)


def guide(im,s):
 d=ImageDraw.Draw(im)
 v=s['view'];i=s['id']
 def label(txt,col=gold,y=760):
  tag(d,451,y,txt,col,38,800)
 def mark(p,txt,col=white,offset=-68):
  x,y=project(s,p)
  tag(d,max(98,min(804,x)),y+offset,txt,col,32,198)
 start=(-4,1,0);end=(4,1,0)
 if v in (1,2,4,23):
  if v!=23:
   mark(start,"출발",gold,156)
  if v!=23 and (v!=4 or i>10):
   mark(end,"도착",mint,156)
  if v==1:return '세 갈래','한 주머니'
  if v==2:return '보석은 3개','경로는 1개'
  if v==4:return '상자 위','주머니 입구'
  return '같은 끝점','같은 도착'
 if v in (3,5,6,7,8,9,10,11,12,13,14,15,16,17,18):
  if v==3:return '양끝 2개','안쪽 2개'
  if v in (5,6):
   for j in (3,6):
    if i>=14:mark(s['controls'][j:j+3],"손잡이",gold)
   return ('양끝은 고정','중간만 이동') if v==5 else ('첫 번째 선분','절반은 50%')
  if v==7:return '점은 4개','선은 3개'
  if v in (8,9,10):
   if i>=25:
    side=min(2,i-25)
    if i>27:pass
    elif side==1:tag(d,451,147,'8 중 2.8',cyan)
    elif side==0:tag(d,176,144,'4 중 1.4',cyan)
    else:tag(d,726,144,'4 중 1.4',cyan)
   if v==10:return '4 × 35% = 1.4','8 × 35% = 2.8'
   return ('파란 점 3개' if i<=23 or i>=27 else '시작부터 표시'),f"각 선분의 {s['ratio']*100:.0f}%"
  if v==11:return '파랑 3 → 초록 2','각 선분의 35%'
  if v==12:return '초록 2 → 금빛 1','마지막도 35%'
  if v==13:
   x,y=project(s,s['check'])
   d.ellipse((x-31,y-31,x+31,y+31),outline=ink,width=7)
   d.ellipse((x-31,y-31,x+31,y+31),outline=gold,width=4)
   return '금빛 점 1개','보석의 위치'
  if v in (14,15):
   label(f"진행률  {s['ratio']*100:.0f}%")
   return '0%는 상자','100%는 주머니'
  if v==16:
   if i>48:label('직선 간격   2.57     2.85     2.85     2.57',cyan,158)
   return '시간은 4등분','간격은 달라요'
  if v==17:return '4  →  3  →  2  →  1','위치 계산'
  if v==18:return '점이 그린 길','베지어 곡선'
 if v==19:return '출발점 고정','높이 변경'
 if v==20:return '시점 이동','옆으로 분리'
 if v==21:
  label('도중에 다시 뽑기' if i==65 else '처음에 한 번',orange if i==65 else mint)
  return '중간 두 점','매번 변경' if i==65 else '도착까지 고정'
 if v==22:return '보석은 3개','경로도 3개'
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
