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
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


from score061 import pose,TICKS,VIEWS

instructions={
3:"길을 파던 중이에요",4:"여기서 끝내도 될까요?",5:"오른쪽의 세 점을 보세요",6:"막힌 자리에서 어디로 갈까요?",7:"한 층 전체를 볼게요",
10:"고전 로그의 한 층",11:"세 줄에 세 칸씩 나눠요",12:"방을 짓지 않을 곳은 비워요",13:"각 방의 크기를 골라요",14:"같은 구역 안에서 위치를 골라요",15:"방 사이를 연결해요",
16:"다음 층은 어디로 갈까요?",17:"출발점과 계단이 생겨요",18:"문자 지도의 예",19:"알파벳은 적을 가리켜요",20:"다른 기호는 물건을 가리켜요",21:"가운데 방을 볼게요",22:"방 안에도 미로를 만들 수 있어요",
25:"방 하나를 다시 볼게요",26:"길을 낼 아홉 지점",27:"사이에 벽을 한 칸씩 남겨요",28:"맨 왼쪽 위에서 시작해요",29:"아직 안 간 이웃은 어디죠?",30:"이번에는 오른쪽으로 갈게요",31:"벽 한 칸을 열어요",
32:"도착한 순서대로 번호를 붙여요",33:"아래로 두 번 내려가요",34:"왼쪽으로 한 번, 위로 한 번",35:"여섯 번째에서 막혔어요",36:"왼쪽은 방 밖이에요",37:"나머지 이웃은 이미 다녀왔어요",
40:"남은 세 점은 어떻게 갈까요?",41:"새 길을 낼 자리가 없어요",42:"지나온 순서가 필요해요",43:"끝에서부터 돌아가요",44:"다섯 번째에서도 막혔어요",45:"네 번째에선 어떨까요?",
48:"네 번째까지 돌아왔어요",49:"오른쪽에 안 간 곳이 있어요",50:"오른쪽 벽만 열어요",51:"왼쪽 통로도 열려 있어요",52:"두 번 더 올라가요",53:"아홉 곳이 전부 이어졌어요",
54:"기록을 꼭 남겨야 할까요?",55:"길을 다 팠다면?",56:"숫자와 안내선을 걷어요",57:"통로만 세어 봐요",58:"아홉 곳인데 왜 여덟 개일까요?",59:"처음 한 곳은 이미 열려 있었어요",
60:"같은 방에서 다시 출발해요",61:"이번엔 아래 대신 오른쪽으로",62:"이제 꺾이는 곳이 달라요",63:"로그를 닮은 게임, 로그라이크",64:"같은 크기에 새로운 길",65:"다음 모퉁이는 어디일까요?"}
assert set(instructions)==set(TICKS)

def notes(s):
 i=s['id'];k=len(s['seen']);step=s['step'];holes=len(s['halls'])
 if i<8:return '방 안의 미로',f"남은 곳  {9-k}"
 if i<13:return '한 층 전체','구역  9' if i==11 else '방을 놓을 자리'
 if i<16:return '방  7개','크기' if i==13 else '위치' if i==14 else '통로'
 if i<=22:
  if i==16:return '한 층 전체','다음 층은 어디로?'
  if i==17:return '노란색  출발','흰색  계단'
  if i==18:return '@  출발','%  계단'
  if i<=20:return 'A  적','!  물건' if i==20 else 'B  적'
  return '한 층의 일부','방 하나'
 if i<=27:return '방 하나','지점 사이 벽' if i==27 else '출발 전'
 if i in (36,37):return '방문한 곳  6','새 이웃  0'
 if i in (43,44,45,48,49):
  depth=len(s['trail'])
  name=f"{depth}에서 {depth-1}로 이동" if s['progress']>0 else f"현재  {depth}번째"
  return name,'통로  5개 유지'
 if i in (50,51):return '왼쪽 길 유지',f'통로  {holes}개'
 if i in (54,55):return '지나온 기록','열린 통로'
 if i==56:return '안내선 제거','열린 벽 유지'
 if i==57:return '노란 통로',f"{s['hallCount']}개"
 if i in (58,59):return '새로 간 곳  8','연 통로  8'
 if i>=60:return '두 번째 미로',f"방문한 곳  {k}"
 return f"방문한 곳  {k}", f"통로  {holes}개"


def point(row,j):
 return tuple(round(float(row[k+str(j)])*902/1080) for k in 'xy')


def badge(d,x,y,text,color):
 d.ellipse((x-27,y-27,x+27,y+27),fill=ink,outline=color,width=3)
 say(d,x,y,text,color,38,50)


def guides(d,row,s):
 i=s['id']
 d.rounded_rectangle((60,4,842,79),radius=18,fill=ink)
 say(d,451,41,instructions[i],white,41,753)
 if 18<=i<=20:
  ids={0:'@',8:'%'}
  if i>=19:ids.update({1:'A',7:'B'})
  if i==20:ids.update({3:'!',5:'?'})
  for j,sign in ids.items():
   x,y=point(row,j)
   badge(d,x,y,sign,orange if sign.isalpha() else gold)
 if s['showTrail'] and i>=28:
  for no,j in enumerate(s['seen'],1):
   x,y=point(row,j)
   badge(d,x-39,y+28,str(no),gold if j==s['trail'][-1] else white)
 if i in (5,6,40,41):
  for j in (2,5,8):
   x,y=point(row,j)
   d.ellipse((x-35,y-35,x+35,y+35),outline=orange,width=5)
 if i in (43,44,45,48,49):
  seq='  →  '.join(map(str,range(1,len(s['trail'])+1)))
  d.rounded_rectangle((136,727,766,791),16,fill=ink)
  say(d,451,759,seq,mint,36,620)
 for j,(word,col) in enumerate(zip(notes(s),(white,gold),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,36,402)


def panel(folder,index,s):
 row=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 im=plate(folder,index).copy()
 guides(ImageDraw.Draw(im),row,s)
 return im


def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
