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



from score081 import pose,TICKS,VIEWS,SCENES
sequences=[['로봇 둘이 손뼉을 쳐요', '파랑 먼저 출발', '노랑은 9장 뒤에 출발', '출발은 따로, 도착은 같이'], ['두 원이 가까워져요', '원이 만날 때가 누를 때'], ['직접 만든 실험', '버튼을 따로 눌러요', '목표는 같은 박'], ['늦게 누른 노랑', '점수를 후하게 줬을까요?', '점수 없이 비교해요', '손바닥 사이를 보세요'], ['둘 다 평소 속도로', '파랑은 도착', '노랑은 9장이 더 필요해요'], ['노랑만 빠르게', '이제 같은 박에 닿아요', '몇 배 빨라야 할까요?'], ['다음 박을 찾으려면?', '박자가 일정한 소리', '소리의 크기를 그려 봐요'], ['소리가 날 때 솟는 파형', '1분에 120번', '1초에 두 번'], ['한 칸의 길이는 0.5초', '같은 간격이 반복돼요', '옆에도 같은 칸이 생겨요'], ['시작 후 1초에 눌러요', '노랑은 1.15초에 눌러요', '노랑은 몇 칸 왔을까요?'], ['한 칸의 길이', '시간을 칸 수로 바꿔요', '두 칸을 채우고', '열 조각 중 세 조각'], ['다음 한 칸의 끝', '세 칸이면 1.5초', '여기에 맞춰요'], ['목표를 미리 정해요', '누르는 순간', '박을 기다리지 않고 출발'], ['파랑에게 남은 시간', '노랑은 얼마나 남았죠?', '도착할 시각에서', '시작한 시각을 빼요', '노랑에게 남은 시간'], ['1초에 화면 60장', '반 초에는 30장', '손을 모으는 데 30장', '노랑에겐 21장'], ['같은 동작을 짧은 시간에', '약 1.43배 빠르게', '같은 순간에 닿아요'], ['출발을 더 늦춰 볼까요?', '반 박만 남았어요', '절반의 시간, 두 배 속도'], ['시간을 더 좁히면?', '다음 박 바로 앞에서 눌러요'], ['남은 시간은 딱 한 장', '평소의 30배 속도', '무슨 일이 있었죠?'], ['한 장씩 비교해 볼게요', '왼쪽이 누른 순간', '오른쪽이 바로 다음 장', '중간 자세가 안 보여요'], ['우리 로봇의 새 규칙', '최소한 반 박을 줘요', '15장이면 그대로'], ['14장만 남았다면?', '도착을 한 박 뒤로', '손은 누르자마자 움직여요'], ['아까 한 장 남았을 때는?', '도착까지 한 박을 더 줘요', '1장에 30장을 더하면?'], ['평소보다 살짝 느리게', '중간 동작이 이제 보이죠?'], ['무대의 조명 두 개', '다른 길에도 될까요?'], ['먼저 왼쪽부터', '노랑은 조금 늦게 출발'], ['남은 시간만큼', '각자 속도를 바꿔요', '두 불빛이 같은 박에 만나요'], ['박수가 맞은 이유', '시작은 버튼에', '도착은 박자에']]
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
 from sound081 import wave_peaks
 from score081 import LIVE
 d=ImageDraw.Draw(im)
 v,i,mode=s['view'],s['id'],s['flags']
 a,b,l,r,t1,t2,p,q,pulse,k1,k2=s['stats']
 f=s['step']
 def result(txt,color=white):tag(d,451,754,txt,color,41,804)
 def pin(x,y,col):
  d.line([(x,y-14),(x,y+14)],ink,10)
  d.line([(x,y-14),(x,y+14)],col,5)
 def pos(j):
  return project(s,s['marks'][j*3:j*3+3])
 if mode==2:
  if v==2:
   result('바깥 원이 안쪽에 닿는 순간' if f>=30 else '바깥 원을 보세요')
   return '작은 원  고정','큰 원  줄어듦'
  say(d,451,143,'1분에 120번' if i>=30 else '직접 만든 박 소리',mint,38)
  y=586
  d.line((91,y,811,y),'#7da7c2',3)
  for j in range(3):
   x=102+j*342
   for h,amp in enumerate(wave_peaks()[:38]):
    z=x+round(h*342/150)
    length=max(1,round(51*amp))
    d.line((z,y-length,z,y+length),mint if f>=j*30 else '#6e8ca9',3)
   say(d,x,675,('0초','0.5초','1초')[j],white,33,168)
  cur=102+round(f*342/30)
  d.polygon([(cur-13,y-78),(cur+13,y-78),(cur,y-57)],gold)
  if v==9:
   x=102 if i==32 else 444
   d.line((x,510,x,496,x+342,496,x+342,510),gold,5)
  result('120 ÷ 60 = 2' if i in (30,31) else '1 ÷ 2 = 0.5초' if v==9 else '소리 하나에 봉우리 하나')
  return ('박자  120 BPM','간격  0.5초') if i>=30 else ('세로  소리의 크기','가로  시간')
 if mode==1:
  xlo=project(s,(-2.64,0,0))[0]
  xhi=project(s,(2.64,0,0))[0]
  def x(t):return round(xlo+(xhi-xlo)*t/120)
  for frame in range(0,121,30):
   col=gold if frame==90 else mint if frame==120 and v in (22,23) else white
   say(d,x(frame),147,fmt(frame/60)+'초',col,32,155)
  if v in (11,12):
   for j in range(60,91,3):d.line((x(j),384,x(j),413),mint if j<=min(f,69) else '#6185a6',4)
   d.line((x(60),398,x(90),398),'#6185a6',3)
  for j,start,goal,col in ((0,a,l,cyan),(1,b,r,gold)):
   y=pos(j)[1]
   px,py=pos(j)
   d.polygon([(px-11,py-49),(px+11,py-49),(px,py-28)],white)
   if v==11:
    txt='1칸은 0.5초' if not j else '노랑  1.15초'
   elif v in (18,23):
    txt='다음 박까지 1장' if not j else '도착까지 31장' if v==23 else '1장 = 1/60초'
   elif v in (21,22):
    txt=('딱 절반  15장' if not j else '그대로  15장' if v==21 else '14 + 30 = 44장')
   else:
    val=fmt((goal-start)/60)+'초' if v in (12,14) else str(goal-start)+'장'
    txt=('파랑  ' if not j else '노랑  ')+val
   tag(d,249,y+58,txt,col,31,348)
  if v in (18,21,22,23,15,16):
   # Magnify the final portion to make one display interval legible.
   count=1 if v==18 or i==82 else 15 if v==21 else 14 if v==22 else 31 if v==23 else 21 if i in (58,59,60) else 30
   say(d,163,659,'확대  '+str(count)+'장',mint,32,235)
   pitch=16
   for j in range(count):
    px=322+pitch*j
    d.rectangle((px,646,px+12,671),fill=gold if j<min(count,1 if v==23 else 14 if v==22 else count) else mint)
   if v==22:
    for j in range(30):
     px=322+pitch*j
     d.rectangle((px,680,px+12,694),fill=mint)
    say(d,163,688,'추가 30장',mint,27,235)
  if v in (11,12):
   tag(d,451,657,'0.5초씩  |  1칸  →  2칸  →  3칸' if v==12 else '0.5초를 다시 10등분해요',mint,32,667)
  strip={38:'0.5초마다 한 칸',39:'1.15 ÷ 0.5 = 2.3칸',40:'0.5초 × 2칸 = 1초',41:'2칸 + 0.3칸 = 2.3칸',
         42:'2.3칸 다음은 3칸',43:'0.5초 × 3칸 = 1.5초',44:'둘 다 1.5초에 도착',
         50:'1.5 − 1 = 0.5초',51:'1.5 − 1.15 = ?',52:'도착  1.5초',53:'시작  1.15초',54:'1.5 − 1.15 = 0.35초',
         55:'1초 = 60장',56:'0.5 × 60 = 30장',58:'0.35 × 60 = 21장',
         59:'평소 걸리는 시간 ÷ 남은 시간',60:'30 ÷ 21 ≈ 1.43배',67:'1.5초까지 한 장만 남겨요',68:'누르고 바로 다음 장',
         76:'한 박 = 30장',77:'반 박 = 15장',78:'15장이면 다음 박에 도착',79:'한 장 더 늦게 눌렀어요',80:'1.5초에서 2초로 이동',
         82:'한 장 뒤에 바로 닿았다면?',83:'한 박을 더 줘요',84:'1 + 30 = 31장'}
  result(strip[i])
  if v==11:return '큰 칸  0.5초','작은 칸  0.05초'
  if v==18:return '남은 시간  1장','속도  30배'
  if v==21:return '15장 남음','넘기지 않아요'
  if v==22:return '15장  그대로','14장  한 박 추가'
  if v==23:return '처음  1장','바꾼 뒤  31장'
  return '파랑  1초에 시작','노랑  1.15초에 시작'
 if mode==3:
  for j,col in enumerate((cyan,gold)):
   x,y=pos(j)
   if abs(pos(0)[0]-pos(1)[0])>105:
    d.polygon([(x-13,y-63),(x+13,y-63),(x,y-42)],col)
  say(d,451,126,'두 길의 끝은 무대 한가운데',mint,35)
  say(d,451,616,'가운데',white,36)
  result('같은 순간 도착' if f==90 else '왼쪽부터 켜져요' if f<69 else '늦게 켠 쪽이 더 빠르게')
  return '파랑  30장','노랑  21장'
 # The two glowing floor plates switch on when the button is pressed.
 labels=[]
 for j,(pressed,goal,at,u,col) in enumerate([(a,l,t1,p,cyan),(b,r,t2,q,gold)]):
  x1,y=pos(2*j)
  x2,_=pos(2*j+1)
  x=(x1+x2)//2
  if v==20:
   state=['직전','한 장 뒤'][j]
  elif at<pressed:state='누르기 전'
  elif at==pressed:state='누름'
  elif at<goal:state='이동 중'
  else:state='도착!'
  tag(d,x,142,state,mint if u==1 else col,36)
  if u<1 and x2-x1>38:
   d.line((x1,y+55,x2,y+55),ink,8)
   d.line((x1,y+55,x2,y+55),col,4)
   for px in (x1,x2):pin(px,y+55,col)
  if u==1:
   d.line((x,y-37,x,y+22),ink,4)
  if v==20:labels.append('누른 장' if not j else '다음 장')
  elif v in (19,24):labels.append(('걸린 시간  '+str(r-b)+'장') if not j else ('속도  '+fmt(k2)+'배'))
  else:labels.append(('파랑  ' if j==0 else '노랑  ')+('1배' if goal-pressed==30 else '약 1.43배' if goal-pressed==21 else fmt(30/(goal-pressed))+'배'))
 if v==20:
  result('같은 로봇을 한 장씩 비교해요' if i<75 else '사이의 자세는 보이지 않아요')
 elif v==5:result('아직 9장 남았어요' if f==90 else '같은 속도, 출발만 다르게')
 elif v==4:result('점수 대신 손의 간격을 봐요')
 elif v==19:result('한 장 만에 손뼉' if f>=90 else '한 장 뒤에 바로 도착')
 elif v==24:result('30 ÷ 31 ≈ 0.97배')
 elif v==22:result('누름은 그대로, 도착은 한 박 뒤')
 elif v==17:
  result('노랑  1.25초 → 1.5초' if f<90 else '0.25초 만에 도착')
 elif v==13:result('출발까지 기다리는 시간  0초')
 else:result('같은 박에 도착' if f==90 else '누르면 발판이 켜져요' if i<35 else '파랑  1초    노랑  1.15초')
 if v in (1,3,4,10,13):labels=['파랑  1초에 누름','노랑  1.15초에 누름']
 if v==22:labels=['15장  그대로','14장  한 박 추가']
 return labels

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
