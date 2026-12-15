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



from score067 import pose,TICKS,VIEWS
from garden067 import Camera,floor,fly
instructions={
3:'언덕 너머 꽃까지 갈 수 있을까요?',4:'노란 반딧불을 보세요',5:'꽃에 닿기 전에 사라졌어요',
8:'비스듬히 내려다본 길',9:'꽃 아래를 누릅니다',10:'화면에서 땅을 향해',11:'선이 처음 닿은 자리',12:'오른쪽으로 출발',13:'그런데 높이는요?',
14:'처음 높이 그대로 출발',15:'땅에 막힌 반딧불',16:'내리막도 같은 규칙으로',17:'이번에는 꽃보다 위로',
20:'꽃은 땅보다 위에 있어요',21:'커서가 짚은 곳에서',22:'꽃 높이만큼 위로',23:'두 점을 곧게 잇습니다',24:'꽃에 도착했어요',
25:'방향만 고르는 게임이라면?',26:'보낼 거리는 그대로',27:'커서만 당겨 볼게요',28:'언덕 앞 평지를 누르면',29:'처음 높이로 가다 막혀요',30:'멀리 누르면 위로 가요',
33:'평지 뒤에 오르막이 있어요',34:'분홍 선은 평지에서 출발해요',35:'멀리 찍자 기울기가 커졌어요',36:'처음부터 끝까지 같은 경사라면?',37:'두 선이 겹쳐요',
38:'커서로는 방향만',39:'높이는 바로 밑의 땅에서',40:'땅과 같이 올라가요',41:'땅과 같이 내려가요',42:'커서만 더 멀리 옮겨도',43:'반딧불이 가는 길은 같아요',
46:'비탈 대신 절벽이라면?',47:'가장자리까지는 그대로',48:'절벽 높이만큼 뚝!',49:'발밑과의 간격은 일정해요',
50:'가기 전에 길을 보여 주려면?',51:'평평하게 그린 안내선',52:'선과 반딧불이 벌어졌어요',
53:'반딧불은 이 자리에 고정',54:'위에서는 선과 겹쳐요',55:'기울이면 다시 벌어져요',56:'카메라만 기울였습니다',
59:'실제로 갈 길을 그리면?',60:'꽃까지의 높이는 정확해요',61:'절벽에서 안내선도 아래로',62:'옆으로 튼 것처럼 보이죠?',
63:'위와 옆으로 나눠 봅니다',64:'위에서는 가는 방향만',65:'옆에서는 높이가 보이죠',66:'높이가 갑자기 바뀌어도',67:'방향은 계속 오른쪽!'
}
assert set(instructions)==set(VIEWS)

def xy(row,key):
 return tuple(round(float(row[key+axis])*902/1080)for axis in 'XY')

def stroke(d,pts,c,width=6):
 d.line(pts,fill=ink,width=width+5,joint='curve')
 d.line(pts,fill=c,width=width,joint='curve')

def dot(d,q,r,c,full=False):
 x,y=q
 d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),outline=ink,width=9)
 d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=5,fill=c if full else None)



def notes(s):
 v=s['view']
 if v in (4,5,6):return '커서까지 '+str(round(s['click'],1)).rstrip('0').rstrip('.')+' m','전체 거리 8 m'
 if v in (7,8):return '지면 위 75 cm',('단차 2 m' if v==8 else '같은 간격 유지')
 if v in (9,10):return '노란 선은 수평','기울기 '+str(round(s['pitch']))+'°'
 if v==11:return '비스듬히 보면 굽은 듯','옆에서는 2 m 아래'
 if v==12:return '위에서 본 방향','옆에서 본 높이'
 if v==2:return '흰색은 커서','꽃 아래 지면'
 return '처음 높이 유지','옆모습과 비교'

def guides(d,row,s):
 i,v=s['id'],s['view']
 top=xy(row,'mainBug')
 side=xy(row,'sideBug')
 x,y=side
 # The lower panel exposes the ground cross-section. Never invent a
 # continuation of the path where the firefly has entered the hillside.
 topLabel='위에서 본 모습' if s['pitch']>=89.9 else '비스듬한 시점'
 tag(d,163,115,topLabel,white,30)
 tag(d,84,483,'옆모습',white,30)
 # Dotted brackets connect the two guide heights only, not a physical fall.
 if v in (8,11,12) and s['guideEnd']>=4:
  for label,scale,offset,eye in [('side',102,808,Camera(0,0)),('top',78,351,Camera(s['yaw'],s['pitch']))]:
   if label=='top' and v!=11:continue
   a,b=[round((offset-scale*eye.plane((4,h,0))[1])*902/1080)for h in (2.75,.75)]
   for k in range(a+10,b-5,17):
    stroke(d,[(451,k),(451,k+7)],orange,5)
   if label=='side' and v==11:
    tag(d,360,(a+b)//2,'2 m',orange,32)
 if s['ground']>s['firefly'][1]:
  dot(d,side,23,orange)
  for k in (-1,1):stroke(d,[(x-10,y-k*10),(x+10,y+k*10)],orange,4)
 else:
  dot(d,top,22,gold)
  dot(d,side,24,gold)
 if v==2 and 9<=i<=11 or v in (4,5,6):
  dot(d,xy(row,'mainCursor'),20,white)
  dot(d,xy(row,'sideCursor'),17,white)
 if v in (7,8,9,10,11,12):
  _,gy=xy(row,'sideFloor')
  u=x-33 if x>693 else x+33
  stroke(d,[(u,y),(u,gy)],cyan,4)
  for k in (y,gy):stroke(d,[(u-9,k),(u+9,k)],cyan,4)
 if v in (9,10) and s['firefly'][0]>4:
  dot(d,xy(row,'mainFlat'),14,cyan)
  dot(d,xy(row,'sideFlat'),14,cyan)
 if v==6 and i<=35:
  tag(d,645,115,'분홍은 가까운 곳을 누른 방향',orange,28,454)
 if v==12 and i>=64:
  # Plan view has no yaw. The two arrow segments converge on the
  # projected end of the on-screen direction line.
  x,y=xy(row,'mainFlower')
  start=xy(row,'mainBug')[0]
  if s['guideEnd']>7.9:
   stroke(d,[(x-28,y-20),(x,y),(x-28,y+20)],gold,5)

def panel(folder,index,s):
 r,=trace(folder)[index]
 i=s['id']
 assert int(r['id'])==i and int(r['tick'])==s['tick'] and int(r['view'])==s['view']
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 guides(d,r,s)
 d.rounded_rectangle((60,4,842,79),radius=18,fill=ink)
 say(d,451,41,instructions[i],white,41,753)
 for j,(word,col) in enumerate(zip(notes(s),(white,gold),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,36,402)


 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row=trace(folder)[index][0]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
