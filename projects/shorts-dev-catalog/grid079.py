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



from score079 import pose,TICKS,VIEWS,SCENES
sequences=[['떨어지는 한 장만 골라 볼까요?', '가로 위치를 바꾸면 흔들려요', '미리 위치를 적을까?', '그때그때 계산할까?'], ['표를 찾아 읽는 시간도 들어요', '두 방법 모두 시간이 들죠', '직접 재 보겠습니다'], ['위에서 본 회전 막대', '끝에 점 하나를 찍어요', '점 아래로 선을 내리면', '가로 위치만 남아요'], ['종이는 가로로만 따라가요', '오른쪽 끝에서 느려지고', '가운데를 빨리 지나가요', '이 값을 찾는 세 가지 방법'], ['먼저 한 바퀴를 나눕니다', '더 잘게 나누면 1,024칸', '각 칸이 시작하는 위치를 저장'], ['어느 칸에 들어왔나요?', '칸의 첫 위치를 꺼내요', '룩업 테이블'], ['지금 얼마나 돌았을까?', '각도의 사인을 구해요', '위에서부터 오른쪽으로', '가로로 간 거리예요'], ['비슷한 곡선을 만들 수 있을까?', '반 바퀴를 펼쳐 봐요', '시작과 끝은 0, 중간은 1', '세 점을 잇는 포물선', '나머지 반은 뒤집어요'], ['같은 각도로 세 번 계산', '출발할 때는 일치', '살짝 돌리면?', '분홍색이 좀 더 나가요'], ['꼭대기에서는 일치', '그 뒤로 다시 벌어져요', '노란색은 정말 딱 맞을까?'], ['한 칸을 크게 확대했어요', '파랑은 계속 바뀝니다', '노랑은 첫 위치에 그대로', '이 차이도 따로 잴게요'], ['가로 45장', '세로 55줄', '모두 2,475장'], ['같은 각도면 한쪽으로 몰려요', '출발 각도를 흩어 놓아요', '어느 방식을 쓰더라도', '같은 종이는 같은 각도에서'], ['64화면 연속 계산', '걸린 시간을 64로 나눠요', '화면을 그리는 시간은 제외', '가로 위치만 측정'], ['표가 책상 위에 있으면', '손만 뻗으면 되죠', '멀리 있는 책장이라면?', '꺼내 오는 시간이 들어요'], ['필요한 값을 가까운 곳에', '가까이 두면 빨리 읽어요', '가까운 저장 공간이 캐시', '값이 없으면 가져와야 해요'], ['모두 같은 표를 읽어요', '내용이 같은 표를 복사', '한 장에 한 벌씩', '읽을 순서를 뒤섞어요'], ['각 조건에서 31번 측정', '짧은 시간부터 차례대로', '16번째가 가운데 기록', '1초를 100만 개로 나누면', '한 조각이 1마이크로초'], ['표와 포물선을 비교하면?', '사인은 얼마나 걸릴까요?', '표를 여러 곳에 흩으면?'], ['표를 찾는 시간이 늘었어요', '그래도 표가 가장 빨랐어요', '참고한 실험은 결과가 달라요', '거기선 간단한 계산이 1등'], ['기록이 포개지는 구간도 있어요', '캐시에 값이 없던 횟수는?', '이번에 따로 재지 않았어요'], ['게임도 그만큼 빨라질까요?', '1초를 60장으로 나눠요', '한 장에 쓸 수 있는 시간'], ['가장 긴 가운데 기록을 대 봐요', '한 화면 시간의 1%보다 작아요', '화면을 그릴 시간은 따로 들어요'], ['위치는 얼마나 정확할까?', '가운데에서 양쪽으로', '각각 120픽셀'], ['기준에서 가장 멀어진 두 순간', '표는 한 픽셀 안쪽', '포물선은 거의 7픽셀'], ['이 컴퓨터에서 이 효과라면?', '표 한 벌을 같이 읽을래요', '가장 짧은 계산 시간', '한 픽셀보다 작은 차이'], ['더 정확해야 한다면?', '사인을 직접 구해요', '얼마나 정확한지', '얼마나 빠른지, 둘 다 재 보세요']]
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
def guide(im,s):
 d=ImageDraw.Draw(im)
 i,v=s['id'],s['view']
 values=s['stats']
 def mark(n):return project(s,s['marks'][n*3:3*n+3])
 def point(x,n,word,tint):
  leader(d,(x,754),mark(n),tint)
  tag(d,x,754,word,tint,34)
 def count(label):
  tag(d,451,755,label,gold,38,785)
 def circle(c,r,col):
  x,y=c
  d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=7)
  d.ellipse((x-r+1,y-r+1,x+r-1,y+r-1),outline=col,width=4)
 if v==1:
  if i in (3,4):circle(mark(s['tracked']),70,gold)
  count({3:'직접 만든 실험',4:'양쪽으로 살랑살랑',5:'위치를 미리 저장',6:'계산과 비교'}[i])
  return '가로 위치','한 장만 추적'
 if v==2:
  tag(d,451,121,'저장된 값 찾기',gold)
  count('가로 위치 구하기')
  return '노랑 · 저장','파랑 · 계산'
 if v in (3,4,7):
  angle=values[0]*360
  if i>=13:circle(mark(0),25,gold)
  if i>=14:
   circle(mark(1),39,gold)
   if v==7:
    tag(d,139,363,f'{angle:.0f}도',gold,39)
    tag(d,764,363,f'{values[1]:+.2f}',cyan,39)
    count('반지름 1인 원')
    return '위가 0도','각도의 사인'
   if v==4:
    count({16:'같은 가로 위치',17:'점 사이가 좁아요',18:'점 사이가 넓어요',19:'세 방법을 비교'}[i])
    return '파랑 · 같은 시간 간격','노랑 · 종이'
   count('아래로 선을 내려요' if i==14 else '가로 방향만')
  return '분홍 · 막대','노랑 · 끝점' if i>=13 else '위에서 보기'
 if v==5 and i<22:
  tag(d,451,380,f'{values[0]:,}칸',gold,56)
  return '한 바퀴','등간격으로 분할'
 if v in (5,6):
  from paper079 import TABLE
  for j in range(5):
   x=round(451+(j-2)*138.6)
   say(d,x,294,f'{j+82}',ink if j+82==values[0] else white,36,114)
   say(d,x,388,f'{TABLE[j+82]:.3f}',ink,34,122)
  tag(d,451,166,'표의 일부    ·    반지름 1',mint,36,745)
  if i>=24:count(f'{int(values[0])}번 칸에서  {values[1]:.3f}')
  else:count('번호는 0번부터')
  return '위 · 칸 번호','아래 · 첫 위치'
 if v==8:
  for x,y,t in [(119,452,'0'),(284,130,'1'),(451,452,'0')]:
   tag(d,x,y,t,gold,33)
  if i>=34:tag(d,618,653,'-1',cyan)
  count('왼쪽부터 0도 → 180도' if i in (31,32,33) else '0도 → 360도')
  return '가로 · 회전각','세로 · 위치'
 if v in (9,10,11):
  for j,(word,c) in enumerate([('표',gold),('사인',cyan),('포물선','#ff95b1')][:len(values)-1]):
   x,y=mark(j)
   tag(d,229 if x>370 else 635,y-65,word,c,32)
  if v==11:
   count('다음 칸 직전' if i>=44 else '한 칸 안에서')
   return '노랑 · 첫 값','파랑 · 변화'
  if i>=38:
   gap=abs(values[2]-values[3])
   if gap>.015:
    x0,y0=mark(1);x1,y1=mark(2)
    d.line((x0,y0+55,x0,y1-12),white,3)
    circle((x1,y1),36,'#ff9aa7')
  count(f'회전각  {round(values[0]*360/262144)}도')
  return '흰 선 · 사인','분홍 · 포물선'
 if v==12:
  count(f"{s['quantity']:,}장")
  if i==48:tag(d,451,586,'맨 앞쪽 확대',mint,40,733)
  return '한 줄 45장','한 줄부터' if i==48 else '모두 55줄'
 if v==13:
  count('같은 출발각' if i==51 else '종이마다 다른 출발각')
  return '가로 위치 비교','2,475장'
 if v==14:
  if i>=57:tag(d,451,245,'가로 위치  2,475개',gold,44,745)
  count(f"{s['step']+1} / 64 화면")
  return 'CPU 계산','그리기 제외'
 if v in (15,16):
  circle(mark(0),65,gold)
  tag(d,218,129,'책상' if v==15 else '가까운 캐시',cyan,35)
  tag(d,675,129,'책장' if v==15 else '먼 쪽 저장소',mint,35)
  count('가져오는 시간' if i in (64,68) else '거리로 비유하면')
  return '노랑 · 표','거리 비유'
 if v==17:
  tag(d,451,124,'종이 5장만 표시',mint,34)
  count('공유하는 표 한 벌' if i==69 else '같은 내용이 여러 곳에')
  return '종이 2,475장','표 한 벌' if i==69 else '표 2,475벌'
 if v==18:
  if i>=75:
   tag(d,451,132,'가운데 값   5.84 µs',gold,38,748)
   circle(mark(0),17,gold)
   count('1 µs = 1초의 100만 분의 1' if i>=76 else '짧은 순서로 16번째')
  else:count('31번의 기록')
  return '표 한 벌','한 화면당 시간'
 if v in (19,20):
  for j,(t,c) in enumerate(zip(['표','포물선','사인'],[gold,'#ff9aae',cyan])):
   x,y=mark(j)
   if j==2 and i==78:continue
   say(d,136,y,t,c,37,169)
   tag(d,739,y,f'{values[j]:.2f} µs',white,35)
  if i>=83:count('참고작 1등 · 간단한 계산')
  elif i==81:count('표를 여러 곳에 흩은 결과')
  elif i==80:count('다음 조건은 여러 벌')
  else:count('짧을수록 빨라요')
  return '내 실험 · 한 벌' if v==19 else '내 실험 · 여러 벌','가운데 기록'
 if v==21:
  tag(d,452,156,'한 벌   5.24 ~ 6.44 µs',mint,36,672)
  tag(d,452,627,'여러 벌   5.00 ~ 7.81 µs',cyan,36,676)
  count('기록의 10~90% 구간')
  return '노랑 · 가운데','흰 선 안 · 겹침'
 if v==22:
  if i==90:circle(mark(0),48,gold)
  count(f"{values[0]}장" if i<90 else '1초 ÷ 60 약 16,667 µs')
  return '한 칸이 한 화면','1초에 60장'
 if v==23:
  tag(d,451,174,'한 화면 약 16,667 µs',white,38,793)
  tag(d,451,602,'앞쪽 1% 확대   약 166.67 µs',cyan,35,775)
  count('사인   55.14 µs  약  0.33%')
  return '노랑 · 계산 시간','여러 벌 조건'
 if v==24:
  for j in range(3):
   x,y=mark(j)
   tag(d,x+66*(j-1),y+158,['-120','0','+120'][j],cyan,34)
  count('시연 원본의 픽셀 기준')
  return '왼쪽 120','오른쪽 120'
 if v==25:
  tag(d,451,167,'표   0.73픽셀',gold,40,716)
  tag(d,451,613,'포물선   6.72픽셀','#ffadbf',40,720)
  count('각각 가장 큰 차이를 확대')
  return '파랑 · 기준','한 칸 · 1픽셀'
 if v in (26,27):
  if i in (106,107,109,110,111):
   count('표   5.84 µs  ·  최대 0.73픽셀' if v==26 else '사인   53.88 µs  ·  0.001픽셀 미만')
  else:count('내 실험의 선택')
  return '공유하는 표' if v==26 else '직접 계산','내 컴퓨터 기준'
 raise ValueError(i)
def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert int(row['view'])==s['view'] and int(row['count'])==len(s['marks'])//3
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 words=guide(im,s)
 d.rounded_rectangle((35,4,867,79),radius=18,fill=ink)
 say(d,451,41,titles[s['id']],white,40,806)
 for j,(word,col) in enumerate(zip(words,(cyan,orange),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,35,402)
 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row,=trace(folder)[index]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
