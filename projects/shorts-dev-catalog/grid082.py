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



from score082 import pose,TICKS,VIEWS,SCENES
sequences=[['좁은 다리가 나타나면', '한 줄의 폭이 줄어들어요', '건넌 뒤엔 어떻게 하죠?'], ['길을 15번 찾을까요?', '직접 만든 양 떼 실험', '겹치는 길부터 찾아볼게요'], ['한 줄에 5마리', '모두 3줄'], ['오른쪽 끝의 양을 보세요', '가운데에서 오른쪽 두 칸', '이 고리가 내 자리'], ['목표는 건너편 깃발', '양 떼가 갈 곳이에요'], ['가운데에 점 하나', '자리만 남겨 볼게요'], ['점에서 깃발까지', '먼저 가운데 길 하나', '겹치는 구간이라면', '한 번만 찾으면 돼요', '건널 수 있는 길일까요?'], ['걸어도 되는 곳은?', '삼각형이 있는 곳만', '물에는 바닥이 없어요'], ['다리로 이어진 삼각형', '맞은편까지 연결돼요'], ['점을 앞으로 옮기면', '두 칸 오른쪽의 자리', '점과 함께 움직여요'], ['다른 자리도 표시해요', '고리 15개가 같이 이동', '처음 간격이 그대로예요', '고리를 따라가면 돼요'], ['간격을 그대로 두면', '오른쪽 끝은 어디로?'], ['물 위에 뜬 자리', '이 양은 물을 못 건너요'], ['목표는 풀밭인데', '곧장 가면 될까요?', '중간에 물이 있어요'], ['물에 닿기 전에', '안쪽으로 돌아가요'], ['다 같이 출발', '앞줄이 먼저 좁혀요', '뒷줄도 좁혀요'], ['한 줄만 남겨 보면', '가운데 빼고 4마리'], ['세 줄이 다 올라오면', '4마리씩 3줄', '15마리 중 12마리', '늘 같을까요?'], ['다리 폭만 넓혀요', '양 끝만 움직여요', '2마리씩 3줄'], ['다섯 칸이 들어가면', '모두 곧장 걸어요'], ['다시 좁은 다리', '고리는 먼저 땅 위로', '아직 복귀하는 중이에요'], ['앞줄이 먼저 돌아와요', '8마리에서 4마리로', '모두 제자리'], ['처음 그 양이에요', '다리에서는 돌아가도', '고리는 계속 움직여요'], ['다시 오른쪽 두 칸으로', '간격을 되찾았어요']]
titles={}
for group,(first,last) in zip(sequences,SCENES,strict=True):
 for j,title in zip(range(first,last+1),group,strict=True):
  titles[j]=title
assert titles.keys()==VIEWS.keys()

def project(s,p):
 from score082 import project as point
 x,y=point(s,p)
 return round(x*902/1080),round(y*902/1080)


def guide(im,s):
 d=ImageDraw.Draw(im)
 v=s['view'];i=s['id'];z=s['z']
 def label(txt,col=gold,y=760):
  tag(d,451,y,txt,col,39,800)
 def track(x,y,z,col):
  px,py=project(s,(x,y,z))
  d.polygon([(px-15,py-38),(px+15,py-38),(px,py-16)],fill=col,outline=ink,width=3)
 if v==1:
  return '다리 입구','줄의 폭'
 if v==2:
  label('한 마리마다 길 하나?',white)
  return '양 15마리','어떻게 줄일까?'
 if v==3:
  for j in range(3):
   x,y=project(s,(-3.79,.23,z+(1-j)*1.32))
   d.ellipse((x-22,y-22,x+22,y+22),fill=ink)
   say(d,x,y,str(j+1),gold,30,46)
  return '가로 5마리','세 줄에 15마리'
 if v in (4,10):
  for j in (1,2):
   x,y=project(s,(1.62*(j-.5),.06,z))
   tag(d,x,y+94,str(j)+'칸',white,32,104)
  track(3.24,.50 if v==4 else .12,z,gold)
  return '가운데 점','오른쪽 두 칸'
 if v in (5,6,7,8):
  if v==5 or i==18:
   track(0,.6,5.6,gold)
  if v in (6,7):
   x,y=project(s,(0,.08,z))
   d.ellipse((x-18,y-18,x+18,y+18),outline=ink,width=5,fill=gold)
  if v==8:return '삼각형은 바닥','빈 곳은 물'
  return '출발 지점','깃발까지' if v==5 else '가운데 길 하나' if v==7 else '무리의 중심'
 if v==9:return '서로 맞닿은 면','끊기지 않는 길'
 if v==11:return '초록은 원래 자리','간격 유지'
 if v in (12,13):
  track(3.24,.10,z,orange if s['wet']>=8 else mint)
  return '가운데는 다리','오른쪽은 물' if v==13 else '오른쪽은?'
 if v==14:
  tag(d,476,449,'물',orange,40,122)
  return '끝점은 풀밭','주황은 물 위'
 if v in (15,23):
  x=s['flock'][9*7]
  if v==23:track(x,.58,z,gold)
  return ('양이 가는 길','물 위는 피하기') if v==15 else ('노랑은 실제 양','고리는 원래 자리')
 if v==16:
  return '위쪽이 앞줄','아래쪽이 뒷줄'
 if v in (17,18,19,20):
  n=0
  for k in range(15):
   if v==17 and k//5!=1:continue
   x,z0,_,_,_,_,bent=s['flock'][7*k:7*k+7]
   if bent:n+=1
   px,py=project(s,(x,.5,z0))
   col=gold if bent else mint
   d.ellipse((px-13,py-41,px+13,py-15),fill=col,outline=ink,width=3)
  total=5 if v==17 else 15
  label(f'{total}마리 중 {n}마리 우회',gold if n else mint)
  return '초록 점은 직진','노란 점은 우회'
 if v in (21,22):
  return f"물 위의 자리 {s['wet']}개",f"우회 중인 양 {s['detour']}마리"
 if v==24:
  track(s['flock'][9*7],.6,z,gold)
  return '기준은 가운데','자리로 복귀'
 raise ValueError(s['view'])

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
