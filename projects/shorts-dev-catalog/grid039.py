"""Panels for the bell experiment. All distances are relative to the centre of the same ring."""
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

def flash(d,x,y,rad,color,v):
 radius=rad+int(5*math.sin(math.pi*v/28))
 d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=ink,width=10)
 d.ellipse((x-radius+2,y-radius+2,x+radius-2,y+radius-2),outline=color,width=6)

def lanes(d,i,v,c,row):
 t=int(row['tick'])
 clocks=[int(row[k+'Ms']) for k in ['runner','server','tagger']]
 active={11:1,12:1,13:1,14:0,15:2,16:2,17:2,18:1,19:1,20:1,21:1,22:2,23:1,24:1,25:1,26:0}.get(i)
 if i==14 and v>=c['edges']['server']:active=1
 for j,(who,color,ms) in enumerate(zip(['주자 화면','서버','술래 화면'],[orange,white,cyan],clocks)):
  y=270*j
  if i<=10 and j==1:
   d.rectangle((0,270,901,539),ink)
   say(d,451,350,'같은 방울을 보고 있어요',mint,43)
   say(d,451,443,'두 화면의 시간 차이   0초',white,38)
   continue
  hue=color if active==j or i<=10 else '#bfd0dc'
  d.rectangle((0,y,901,y+54),ink)
  say(d,137,y+27,who,hue,36)
  x=round(float(row['rst'[j]+'x'])*902/1080)
  if i<=12:
   label='같은 위치' if i==10 else ['위치 보냄','기록 비교','위치 받음'][j] if i>10 else '출발 전'
  else:
   label=f'중심에서 {abs(round(ms*.4))} cm' if ms!=0 else '원 한가운데'
   if ms==76:label='원 밖'
   if j==1 and i>=23:label='기록과 현재 위치'
   if j==2 and i>=16:label='버튼을 누른 화면'
  say(d,626,y+27,label,hue,34)
  if j==active or i<=10:
   d.rounded_rectangle((4,y,897,y+260),12,outline=hue,width=5)
   if j==1 and i>=23:x=328
   if i>=14:flash(d,x,y+171,36,gold,v)
  if i>=23 and j==1:
   d.rounded_rectangle((250,y+59,408,y+114),14,ink)
   say(d,329,y+86,'기록',gold,35)
  if (j==1 and i in [19,20]) or (j==2 and i in [16,17]):
   d.rounded_rectangle((694,y+113,873,y+196),16,ink)
   say(d,784,y+154,'원 안' if ms<=75 else '원 밖',mint if ms<=75 else orange,38)
 if i==21:
  for slot in range(1,1+min(3,1+int(v*3/c['count']))):
   x=14+slot*60
   d.rounded_rectangle((x-27,395,x+27,481),7,ink,white,width=3)
   d.ellipse((x-25+slot*8,428,x-11+slot*8,442),gold)
 if i in [11,12,13,18,22]:
  phase=(v/max(1,c['count']-1))
  reverse=i in [18,22]
  y=int(701-270*min(1,t/100)) if reverse else int(167+540*phase)
  x=820
  for z in range(169,704,22):d.line((x,z,x,z+10),cyan,4)
  d.ellipse((x-17,y-17,x+17,y+17),cyan,ink,width=4)
 d.rectangle((0,811,901,901),ink)
 note={9:'위는 주자  ·  아래는 술래',10:'지연이 없을 때',11:'주자  →  서버  →  술래',12:'두 쪽의 기록이 모이는 곳',13:'한 구간에 0.05초씩 더하면?',14:'주자의 위치가 한 박자 늦게 도착',15:'술래는 0.1초 전 모습을 봐요',16:'술래가 버튼을 눌렀어요',17:'술래가 본 장면을 고정해요',18:'버튼 소식도 이동 중',19:'지금 방울과 원의 중심 사이  60 cm',20:'현재만 검사하면    놓침',21:'위치와 시각을 함께 저장해요',22:'같은 버튼 소식을 다시 보내요',23:'기록 속 방울과 지금의 방울',24:'기록으로 검사하면    잡음',25:'지연 보상  ·  과거의 위치를 비교',26:'기록은 그대로  ·  주자는 계속 이동'}[i]
 if i==18 and t==100:note='버튼 소식이 서버에 도착했어요'
 if i==16 and v<c['edges']['press']:note='여기서 누르면?'
 if i in [20,24] and v<c['edges']['result']:note='현재 위치만 비교' if i==20 else '술래가 본 시각의 위치를 비교'
 say(d,451,855,note,orange if i==20 else mint,37)

def court(d,i,v,c,row):
 x,y=[round(float(row['r'+a])*902/1080) for a in 'xy']
 ms=int(row['runnerMs'])
 note={3:'방울을 단 주자와 술래',4:'상대가 본 순간은 언제였을까?',5:'출발점으로 되돌려 볼게요',7:'노란 방울이 판정 기준이에요',8:'방울이 원 안에 있을 때 버튼을 눌러요',
 28:'주자의 화면을 따라가 보세요',29:'결과를 기다리는 동안',30:'노란 방울 두 개는 서로 다른 시각',31:'늦게 눌러도 잡힐까?',32:'버튼을 0.1초 늦게 누르면?',33:'기록 속 방울도 원 밖이에요',35:'같은 방울  ·  두 사람이 본 순간'}[i]
 if i==29 and int(row['occluded']):note='방울이 모퉁이를 돌았어요'
 if i==29 and row['result']=='1':note='결과 도착   ·   잡혔어요'
 if i==32 and ms>=250:note='지금 눌렀어요'
 if i==33 and v>=c['edges']['result']:note='늦은 입력   ·   놓쳤어요'
 if i==8 and ms==0:note='원 안에서 누르면 잡아요'
 d.rounded_rectangle((22,19,880,113),20,ink)
 say(d,451,65,note,gold if i in (7,8,29,33) else white,40)
 if i in [3,4,5,7,8]:
  d.rounded_rectangle((116,786,786,875),20,ink)
  say(d,280,830,'주자',orange,41)
  say(d,625,830,'술래',cyan,41)
  for at,co in [(175,orange),(518,cyan)]:d.ellipse((at,810,at+38,848),co)
 if i in [7,8,28,29,30,32,33,35]:flash(d,x,y,46,gold,v)
 if i in [30,33,35]:
  # Same camera for the three comparison shots. Mark the server record, not the runner.
  p=int(row['historyMs'])*.004
  yaw=math.radians(18)
  ax=round(451+902/2.02*(math.cos(yaw)*(p-.095)-math.sin(yaw)*.115))
  ay=round(451+902/2.02*math.sin(math.radians(54))*(math.sin(yaw)*(p-.095)+math.cos(yaw)*.115))
  flash(d,ax,ay,49,mint,v)
  d.rounded_rectangle((21,779,881,874),20,ink)
  say(d,241,826,'술래가 본 기록',mint,39)
  say(d,659,826,'주자가 본 위치',gold,39)
 elif i in [28,29,31,32]:
  d.rounded_rectangle((96,781,806,871),20,ink)
  say(d,451,825,'벽 뒤로 이동' if int(row['occluded']) else '모퉁이를 향해',cyan,40)

def grid(c,v,engine):
 idx=c['views'][v][2];path=engine['folder'];row=trace(path)[idx]
 assert int(row['id'])==c['id']
 im=plate(path,idx).copy();d=ImageDraw.Draw(im)
 render=court if row['view'] in ('1','5') else lanes
 render(d,c['id'],v,c,row)
 return im
