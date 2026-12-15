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



from score070 import pose,TICKS,VIEWS
from balls070 import address,Disc,touch
import json,hashlib

instructions={
3:'코트 위에 공 256개',4:'하늘색 로봇을 찾아보세요',5:'양 끝의 두 공을 골랐어요',
6:'멀리 떨어져도 매번 잴까요?',7:'선 한 개가 비교 한 번이에요',
8:'공이 늘어나면 선도 늘어나요',9:'같은 두 공은 한 번만 비교해요',
12:'한 칸 앞으로 이동',13:'보라색 후보만 남겨요',14:'가까워도 닿지 않을 수 있어요',
15:'겹친 만큼만 밀어내요',16:'다음 이동도 새 위치에서',
17:'어느 공부터 살펴볼까요?',18:'바닥을 칸으로 나눠요',19:'가운데 점이 들어간 칸을 봐요',
20:'한 칸에 공 번호를 기록해요',21:'옆 칸은 안 봐도 될까요?',
22:'네 칸이 만나는 모서리',23:'공은 서로 겹쳐요',24:'가운데 점은 서로 다른 칸에',25:'대각선도 이웃이에요',
28:'크기가 같은 공들',29:'한 칸 너비를 공 지름과 같게',
30:'가운데 한 칸과 이웃 여덟 칸',31:'그 밖의 공은 너무 멀어요',
32:'오른쪽 공의 크기를 키우면?',33:'한 칸 건너도 겹쳐요',34:'더 큰 공만큼 범위를 넓혀요',
35:'빈칸은 건너뛰어요',36:'칸마다 공 번호만 기억해요',
37:'하늘색 공의 칸이 바뀝니다',38:'같은 칸에서 번호 두 개를 찾아요',39:'칸 주소로 명단 찾기',
40:'옆 칸의 두 공도 다시 재요',41:'가운데 점에서 가장자리까지',
42:'두 반지름을 더해요',43:'두 중심 사이가 더 멀어요',
44:'두 길이가 같아지면?',45:'중심이 더 가까워지면?',
48:'로봇을 중심으로 원을 펼쳐요',49:'공 가운데 점이 안에 있으면',
50:'뒤쪽도 원 안이면 초록색',51:'앞으로만 비춰 볼게요',52:'뒤쪽은 가까워도 빠져요',
53:'어디까지 불을 켤까요?',54:'줄에서 가장 가까운 점',55:'줄을 벗어나면 끝점까지 재요',
56:'줄을 무한히 늘린다면?',
59:'로봇이 공에 닿아요',60:'밀린 방향으로 굴러가요',61:'1초마다 속도가 절반이 돼요',62:'같은 1초 동안 간 거리를 보세요',
63:'두 공이 10 cm 겹쳤어요',64:'양쪽을 똑같이 움직인다면?',65:'나눠서 왼쪽 5 cm, 오른쪽 5 cm',66:'다시 닿는 자리까지만',
69:'제 실험에서 시간을 재 봤어요',70:'어느 쪽이든 같은 242쌍을 찾아요',71:'비교할 후보부터 줄였어요',
72:'거리를 잰 건 몇 쌍일까요?',73:'흩어져 있으면 빨라졌어요',
74:'같은 수의 공을 한곳에 모으면?',75:'다시 모든 쌍이 후보가 돼요',76:'칸을 나누는 시간까지 들어요',
77:'위에서는 두 공이 겹쳐 보여요',78:'옆에서 한 번 더 보세요',79:'위쪽 공이 떨어졌다가 튀어요',80:'높이와 속도도 알아야 해요'}
assert set(instructions)==set(VIEWS)
benchfile=Path('D:/YamyamProduction/shorts-dev-catalog/v1/review/070/benchmark-dadb026fb46482fb.json')
assert hashlib.sha256(benchfile.read_bytes()).hexdigest()=='87c7d2cf452cdf1e1c390d1c473c5936621fcd9af7a9b3fc3e9796b4de849476'
bench=json.loads(benchfile.read_bytes())
purple='#dcaaff';green='#82ff99';coral='#ff9676'
def objects(s):
 a=s['balls']
 return [a[j:j+6] for j in range(0,len(a),6)]

def cell(b):return address(Disc(b[0],b[2],b[3]),.5)
def location(b):
 x,z=cell(b)
 return f'가로 {x} · 세로 {z}'

def bottom(s):
 i=s['id'];v=s['view'];n=len(s['balls'])//6;g=s['distance'];t=s['timer']
 if v==1:
  return (f'공 {n}개',white),(f'비교 {n*(n-1)//2:,}쌍' if i in (7,9) else '먼 공도 비교?' if i in (5,6) else '거리 검사',gold)
 if v==2:
  if i==13:return ('전체 5개',white),(f"후보 {s['balls'][4::6].count(2)}개",purple)
  if i==14:return ('실제로 겹침',white),('공 1개',green)
  return ('한 칸 50 cm' if i==12 else '남은 겹침',white),(f'{g*100:.0f} cm' if i>12 else '로봇 이동',gold)
 if v==3:
  return ('하늘색 공 1번' if i>=19 else '공 4개',cyan),(location(objects(s)[0]) if i>=19 else '중심을 보세요',white)
 if v==4:
  return ('두 중심 사이',white),(f'{g*100:.1f} cm  '+('겹침' if g<.5 else '틈' if g>.5 else '닿음'),green if g<.5 else gold)
 if v==5:
  a,b=objects(s)[:2]
  return ('중심 간격 64 cm',white),(f'반지름 합 {(a[3]+b[3])*100:.0f} cm',green if a[3]+b[3]>=g else gold)
 if v==6:
  a=objects(s);key=cell(a[0])
  labels=' · '.join(str(j+1)for j,b in enumerate(a) if cell(b)==key)
  return (location(a[0]),cyan),('공 번호  '+labels,white)
 if v==7:
  cm=round(g*100,2)
  return (f'중심 간격 {cm:.0f} cm',cyan),('반지름 합 50 cm' if i<43 else f'{abs(cm-50):.1f} cm '+('틈' if cm>50 else '겹침') if cm!=50 else '딱 닿음',gold)
 if v in (8,9):
  tag={'fan':'앞쪽 부채꼴','circle':'원','strip':'폭 50 cm'}[s['shape']]
  return (tag,white),(f"초록색 {s['balls'][4::6].count(3)}개",green)
 if v==10:return (f'{t:.1f}초 · {g:.2f} m',gold),(f"초속 {s['speed']:.2f} m",cyan)
 if v==11:return (f'겹침 {g*100:.1f} cm',gold),(f'각자 {(0.1-g)*50:.1f} cm',cyan)
 if v in (12,13):
  r=bench['sparse' if v==12 else 'crowded']
  if i in (73,76):
   a=r['medianMs']
   return (f"전체 {a['all']:.2f} ms",gold),(f"칸 {a['cells']:.2f} ms",mint)
  if i in (71,72,75):
   return ('전체 32,640쌍',gold),(f"칸 {r['candidates']['cells']:,}쌍",mint)
  return ('공 256개',white),(f"닿은 쌍 {r['exact']:,}" if i==70 else '한곳에 모으기' if i==74 else '흩어진 공',gold)
 return ('바닥 간격 0 cm',cyan),(f'높이 차 {100*g:.0f} cm' if i>=78 else '위에서 관찰',gold)

def stroke(d,p,q,color,width=6):
 d.line([p,q],fill=ink,width=width+6)
 d.line([p,q],fill=color,width=width)

def dot(d,p,color=white,r=8):
 x,y=p
 d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),fill=ink)
 d.ellipse((x-r,y-r,x+r,y+r),fill=color)

def bracket(d,x1,x2,y,label,col):
 if x1>x2:x1,x2=x2,x1
 stroke(d,(x1,y),(x2,y),col)
 for x in (x1,x2):stroke(d,(x,y-10),(x,y+10),col,4)
 if label:tag(d,(x1+x2)//2,y+46,label,col,32,410)

def guides(d,row,s):
 i=s['id'];v=s['view'];t=s['progress']
 src=[float(u)*902/1080 for u in [row['centres'],*row[None]]]
 pts=list(zip(src[::2],src[1::2],strict=True))
 n=len(pts)
 scale=s['scale']*902/1080
 a=objects(s)
 palette=[white,cyan,purple,green,coral]
 message=None
 if v in (2,4,5,7,11,14):
  for (x,y),ball in zip(pts,a,strict=True):
   r=ball[3]*scale
   d.ellipse((x-r,y-r,x+r,y+r),outline=palette[ball[4]],width=4)
 if v==1:
  if i in (3,4):
   x=451+scale*s['robot'][0]
   y=462*902/1080-scale*(s['robot'][1]*math.sin(math.radians(s['pitch']))+.18*math.cos(math.radians(s['pitch'])))
   d.ellipse((x-22,y-22,x+22,y+22),outline=cyan,width=5)
   stroke(d,(x,y+23),(x,y+75),cyan,4)
   tag(d,x,y+102,'로봇',cyan,34)
  if n==4:
   for j,k in [(0,3),(0,1),(0,2),(1,2),(1,3),(2,3)][:len(s['lines'])//5]:
    stroke(d,pts[j],pts[k],purple,4)
   for j,p in enumerate(pts):dot(d,p,cyan if j in (0,3) else white,8)
  if i==7:message=f'지금 그린 선  {len(s["lines"])//5}개'
  elif i==9:message='256 × 255 ÷ 2 = 32,640'
 elif v==2:
  if i>=13:
   for b,p in zip(a,pts):
    if b[4]!=0:dot(d,p,palette[b[4]])
  if i==13:message='로봇 칸과 주변 여덟 칸 안'
  if i in (14,15):message='로봇은 멈추고 공만 옮겨요' if i==15 else '초록색만 로봇에 닿았어요'
 elif v in (3,4,6):
  if i>=19:
   for j,(x,y) in enumerate(pts):
    dot(d,(x,y),white,7)
    dy=-51 if j==1 else 52 if v==6 else -49
    if v==4:dy=-78 if j else 82
    if v==6 and j==0:dy=62
    tag(d,x,y+dy,str(j+1),white,30)
  if v==4:
   if i>=23:message='두 중심이 경계 양쪽에 있어요' if i<25 else '대각선의 2번까지 확인'
  elif v==6:message='공이 들어간 칸만 네 곳' if i<37 else '한 칸에 1번과 2번' if cell(a[0])==cell(a[1]) else '가로로 이동 중'
 elif v==5:
  for j,p in enumerate(pts):dot(d,p,cyan if not j else white,6)
  if i==29:bracket(d,451-.25*scale,451+.25*scale,571,'한 칸 50 cm',mint)
  if i==30:message='내 칸까지 합치면 아홉 칸'
  if i>=31:
   message='한 칸씩 더 찾아요' if i==34 else '크기가 달라지면 범위도 달라져요' if i==32 else '가운데 점 사이에 한 칸이 비었어요'
   bracket(d,451+.25*scale,451+.75*scale,550,'빈칸',gold)
 elif v==7:
  (x,y),(z,_)=pts
  if i>=41:
   step=scale*.25
   stroke(d,(x,y),(x+step*(1 if i>41 else t),y),cyan)
   if i>=42:stroke(d,(x+step,y),(x+step*(2 if i>42 else 1+t),y),purple)
   for p in pts:dot(d,p)
   bracket(d,x,z,541,'중심 사이',gold)
   tag(d,451,170,'반지름 25 cm' if i==41 else '25 cm + 25 cm = 50 cm',white,34,675)
 elif v in (8,9):
  if v==9 and i>=54:
   ax,az,bx,bz,kind=s['lines']
   p=pts[0 if i==54 else 3]
   q=(451+bx*scale,462*902/1080)
   stroke(d,p,q,palette[kind],5);dot(d,q,palette[kind])
   if i==56 and kind==4:
    stroke(d,(451+.62*scale,q[1]),q,coral,6)
    message='잘못된 연장선은 빨간색'
   elif i>=55:message='끝점에서 25 cm까지만'
   else:message='줄과 직각이 되도록 재요'
  if i>=49:
   for j,p in enumerate(pts):dot(d,p,palette[a[j][4]],7)
  if i in (51,52):message='초록색은 앞쪽 90도 안'
 elif v==10:
  if i>59:
   p0=451-.86*scale
   for j,dist in enumerate((1,.5,.25)):
    if j>=s['timer']:break
    x=p0+scale*sum((1,.5,.25)[:j])
    z=min(x+dist*scale,pts[0][0])
    bracket(d,x,z,512+j*17,None,[cyan,gold,mint][j])
   message='1초마다  1 m → 0.5 m → 0.25 m' if i==62 else '선 하나가 1초 동안 이동한 거리'
 elif v==11:
  for p in pts:dot(d,p)
  if i>=64:
   for j,sign in enumerate((-1,1)):
    x=pts[j][0];y=pts[j][1]+17
    stroke(d,(x,y),(x+sign*62,y),white)
    for dy in (-14,14):stroke(d,(x+sign*62,y),(x+sign*47,y+dy),white,5)
  if i>=65:message='10 cm ÷ 2 = 5 cm'
 elif v in (12,13):
  if i>=75 or i==74 and t==1:
   # Draw the measured projected centres. Several overlap in this inset too.
   cx,cy=451,462*902/1080-.25*scale*math.cos(math.radians(s['pitch']))
   d.rectangle((428,cy-23,474,cy+23),outline=cyan,width=4)
   for sign in (-1,1):stroke(d,(474,cy+sign*23),(519,cy+sign*159),cyan,3)
   d.rounded_rectangle((519,cy-169,857,cy+169),12,fill=ink,outline=cyan,width=4)
   tag(d,688,cy-214,'중심점 15배 확대',cyan,33,335)
   for x,y in pts:
    px,py=688+15*(x-cx),cy+15*(y-cy)
    assert 527<px<849 and cy-159<py<cy+159
    d.ellipse((px-5,py-5,px+5,py+5),fill=gold,outline=ink,width=1)
  if i in (73,76):
   message='직접 측정 · 32회 중앙값 · 칸 만들기 포함'
  elif i>=74 and t>0:message='멀리 떨어진 쌍이 사라져요'
  else:message='접촉 검사만 비교 · 그림 그리는 시간 제외'
 elif v==14:
  if i>=78 and s['pitch']<50:
   for p in pts[1:]:dot(d,p)
   y,z=pts[1][1],pts[2][1];x=pts[1][0]+107
   stroke(d,(x,y),(x,z),gold)
   for a1 in (y,z):stroke(d,(x-10,a1),(x+10,a1),gold,4)
   message='높이 차가 50 cm일 때 접촉'
 if message:tag(d,451,745,message,mint,34,854)

def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert int(row['view'])==s['view'] and int(row['count'])==len(s['balls'])//6
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 guides(d,row,s)
 d.rounded_rectangle((35,4,867,79),radius=18,fill=ink)
 title=instructions[s['id']]
 if s['id']==23 and s['distance']>=.50:
  title='모서리로 두 공을 옮기면?' if s['distance']>.50 else '두 공이 닿았어요'
 say(d,451,41,title,white,40,806)
 for j,(word,col) in enumerate(bottom(s)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,35,402)
 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row,=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
