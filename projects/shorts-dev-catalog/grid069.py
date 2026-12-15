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



from score069 import pose,TICKS,VIEWS
from catch069 import PRESS,RADIUS,LINE,Y,Flight
from test_score069 import project
from pilot069 import xy
blue='#51b4ff';green='#7dffc0';coral='#ff9a7e';purple='#e6beff'
instructions={
 3:'공이 흰 선에 올 때를 보세요',4:'아직 손을 올리고 있는데…',5:'벌써 성공?',6:'공과 손 사이를 보세요',
 9:'이번엔 입력 시각도 표시할게요',10:'숫자 한 칸이 얼마일까요?',11:'한 칸은 1초의 60분의 1',
 12:'파란 표시가 버튼을 누른 순간',13:'초록색은 받을 수 있는 시간',14:'공이 이 안에 오면 성공',
 15:'공이 도착한 순간에 멈춰 볼게요',16:'열여섯은 초록색 안에 있어요',17:'지금 손은 어디 있죠?',18:'손이 다 올라온 건 그 뒤예요',
 21:'자세가 완성될 때까지 기다리면?',22:'누르는 시각은 그대로예요',23:'도착은 똑같이 열여섯째',24:'지금부터 받기로 한다면…',25:'손이 올라오기도 전에 지나갔죠',
 26:'입력과 동시에 기회를 줄게요',27:'언제까지 받을 수 있을까요?',28:'마지막 한 칸에 걸쳐요',29:'한 칸만 늦어도 놓칩니다',
 32:'누르는 순간 손을 옮기면?',33:'중간 자세가 사라져요',34:'남은 시간에 움직여 볼게요',
 35:'공이 늘 같은 높이로 올까요?',36:'손을 가운데로만 올리면…',37:'목표보다 19 cm 위로',38:'목표보다 19 cm 아래로',
 39:'공에서 흰 선까지 재요',40:'앞으로 오는 빠르기로 나눠요',41:'0.1초는 여섯 칸이에요',42:'그동안 얼마나 올라갈까요?',43:'중력이 위로 가는 속도를 줄여요',
 46:'공이 오는 높이에 맞출게요',47:'세 자세를 번갈아 볼게요',48:'선에 올 때 높이를 예상해요',49:'가장 가까운 높이는 어디죠?',
 50:'한 번에 건너뛰지 않고',51:'처음에는 조금만',52:'가운데서 더 빠르게',53:'마지막에는 부드럽게',
 54:'도착할 때까지 여섯 칸',55:'입력한 순간부터 움직여서',56:'도착에 맞춰 두 손을 모아요',57:'초록 구간은 그대로예요',
 60:'파란색은 버튼을 누른 때',61:'초록색은 허용된 여덟 칸',62:'노란색은 공이 도착한 때',63:'성공을 정한 건 어느 쪽일까요?',
 64:'처음엔 시간만 맞았어요',65:'같은 시각에 눌러도',66:'손을 움직일 시간을 맞추면',67:'이번엔 공과 손이 함께 움직여요'}
assert instructions.keys()==TICKS.keys()

def bottom(s):
 i=s['id'];t=s['clock'];start=s['opening']
 if i in (15,16,17,18,23,24,25,63,64):
  return ('공 도착  16' if t>=16 else '입력  10',gold if t>=16 else blue),('손 준비  20' if t>=20 else '손은 이동 중' if t>10 else '손은 제자리',purple)
 if i in (37,38):
  return ('손은 가운데',mint),('공은 위' if i==37 else '공은 아래',gold)
 if 39<=i<=43:
  left,right={39:('받는 선까지',f"{max(0,s['ball'][0]-LINE):.2f} m"),
   40:('0.48 m ÷ 4.8 m/s','0.1초'),41:('0.1초 × 초당 60칸','6칸 뒤 도착'),
   42:('현재 1.46 m','예상 1.51 m'),43:('위로 9.8 cm','중력으로 −4.9 cm')}[i]
  return (left,white),(right,gold)
 if 46<=i<=49:
  return ('도착 높이',white),(f"{s['height']:.2f} m  ·  "+['낮게','가운데','높게'][s['lane']] if t>=10 else '계산 전',gold)
 if 50<=i<=56:
  return (f'남은 시간  {16-t}칸',white),(f"손의 이동  {round(100*s['weight'])}%",purple)
 if i in (33,34):
  return ('손의 이동',white),(f"{round(100*s['weight'])}%",purple)
 return ('입력  10' if t>=10 else '입력 전',blue if t>=10 else white),(f'허용  {start} ~ {start+7}',green)

def clock(d,s):
 t=s['clock'];a=s['arrival'];start=s['opening']
 def at(n):return 46+30*n
 d.rounded_rectangle((8,672,894,816),14,fill=ink)
 # Each cell covers one complete tick. The cursor never interpolates an outcome.
 for k in range(28):
  x=at(k);hue=green if start<=k<=s['closing'] else '#314659'
  d.rounded_rectangle((x-13,729,x+13,766),3,fill=hue)
 if t>=PRESS:
  x=at(PRESS)
  d.polygon([(x-14,722),(x,704),(x+14,722)],fill=blue)
  say(d,x,692,'입력',blue,26,88)
 if t>=a:
  x=at(a)
  d.ellipse((x-12,735,x+12,759),fill=gold,outline=ink,width=3)
  say(d,x,697,f'공 {a}',gold,29,108)
 x=at(t)
 d.rounded_rectangle((x-16,723,x+16,772),5,outline=white,width=4)
 for k in sorted(set([0,10,17,20,27,start,s['closing']])):
  say(d,at(k),793,str(k),white,26,50)
 say(d,130,698,f'시각  {t}',white,30,210)
 if t>=a:
  remark,color={'got':('시간 성공',green),'late':('늦었어요',coral),'early':('너무 일찍',coral)}[s['status']]
  if s['mode']=='mid':
   remark,color='높이 차이',coral
  elif s['linked']:
   remark,color='잡았어요',green
  say(d,742,697,remark,color,31,220)
 elif t>=10:
  say(d,742,697,'받을 수 있어요' if s['live'] else '받기 전',green if s['live'] else white,29,235)

def ring(d,x,y,r,color):
 x,y,r=map(round,(x,y,r))
 d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),outline=ink,width=7)
 d.ellipse((x-r,y-r,x+r,y+r),outline=color,width=4)

def guides(d,row,s):
 i=s['id'];t=s['clock'];a=s['arrival']
 gx,gy=xy(row,'goal')
 bx,by=xy(row,'ball')
 wx,wy=xy(row,'RWrist')
 size=RADIUS*902/s['size']
 if 39<=i<=43 or i in (3,4,5,6,14,17,21,23,37,38,48,49,54,55,56,64):
  for y in range(132,639,28):
   if abs(y-by)<size+17 or (abs(gx-wx)<24 and abs(y-wy)<35):continue
   d.line((gx,y,gx,y+14),fill=white,width=5)
 if 39<=i<=42:
  y=442
  for x in (gx,bx):d.line((x,y-20,x,y+20),fill=white,width=5)
  d.line((gx,y,bx,y),fill=white,width=4)
  tag(d,(gx+bx)/2,y+55,f"{max(0,s['ball'][0]-LINE):.2f} m",white,37)
 if 42<=i<=43 or i in (48,49):
  ball=Flight(a,s['lane'])
  for step in range(1,7):
   x,y=project(s,*ball.state(16-step)[:2])
   if math.dist([x,y],[bx,by])>size+16:d.ellipse((x-6,y-6,x+6,y+6),fill=gold)
  if bx-gx>size+14:ring(d,gx,gy,14,white)
 if 46<=i<=49 and (i!=48 or t>=10):
  for lane,(h,title) in enumerate(zip(Y,['낮게','가운데','높게'])):
   _,y=project(s,LINE,h)
   tag(d,794,y,title,green if lane==s['lane'] else '#bfc6d0',29)
   if lane==s['lane'] and bx<630:d.line((gx+size+28,y,711,y),fill=green,width=4)
 if i in (4,5,6,15,16,17,18,23,24,25,33,34,36,37,38,49,50,51,52,53,54,55,56,57,63,64,65,66,67):
  ring(d,wx,wy,14,purple)
 if i in (6,17,64) and math.hypot(gx-wx,gy-wy)>size+50:
  # Stop at the ball outline. The dashed segment indicates separation only.
  length=math.dist([wx,wy],[gx,gy])
  for k in range(23,int(length-size-14),15):
   x=wx+(gx-wx)*k/length;y=wy+(gy-wy)*k/length
   d.ellipse((x-4,y-4,x+4,y+4),fill=white)
  tag(d,730,515,'손은 아직 아래',purple,31,300)
 if i in (24,25,18) and not s['visible']:
  ring(d,gx,gy,size,coral)
  tag(d,705,534,'이미 통과',coral)
 if s['visible']:
  ring(d,bx,by,size+6,gold)
 if 50<=i<=53:
  x=420;y=582
  d.rounded_rectangle((x,y,x+413,y+34),10,fill=ink)
  if s['weight']>0:
   d.rounded_rectangle((x+3,y+4,x+3+407*s['weight'],y+30),8,fill=purple)
  tag(d,626,536,'손이 움직인 비율',purple,32)
 clock(d,s)

def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert row['status']==s['status'] and int(row['clock'])==s['clock']
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 guides(d,row,s)
 d.rounded_rectangle((35,4,867,79),radius=18,fill=ink)
 say(d,451,41,instructions[s['id']],white,40,806)
 for j,(word,col) in enumerate(bottom(s)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,35,402)
 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row,=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
