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



from score084 import pose,TICKS,VIEWS,SCENES
sequences=[['공과 문을 함께 되감기', '이 순간부터 다시 점프'], ['녹화 영상만 돌린다면?', '같은 길만 다시 봐요'], ['공을 출발시켜 볼까요?', '공 중심이 고리 안에 오면', '문이 열려요'], ['같은 높이를 두 번 지나요', '올라갈 때와 내려올 때', '무엇이 다를까요?'], ['높이는 같아요', '속도를 화살표로 표시해요', '위로 갈까요, 아래로 갈까요?'], ['위치와 속도를 적어요', '처음 닿은 때도 적어요', '한 순간을 묶어 두기'], ['한 칸씩 거꾸로 읽으면', '열렸던 문도 닫혀요'], ['초당 60번 기록', '매번 다섯 값을 적으면', '3초 만에 이만큼'], ['점프 버튼만 남긴다면?', '똑같은 조건으로 다시 계산', '같은 결과'], ['점프 규칙을 바꾸면?', '위로 밀어 주는 힘을 줄여요'], ['버튼은 똑같이 눌렀지만', '낮게 뛰어 고리를 놓쳐요', '문은 그대로'], ['중간 기록을 지워 볼까요?', '양쪽 점만 남겨요'], ['두 점을 직선으로 잇기', '고리 아래로 지나가요'], ['원래는 이 길이었어요', '이때, 고리에 닿았어요', '직선으로 이으면 놓치는 순간', '문이 열리지 않아요'], ['열리던 중간에서 멈춰도', '공과 문을 함께 복원해요'], ['무엇을 빼도 될까요?', '왼쪽 돌기둥을 보세요'], ['처음 배치한 그대로', '기둥은 또 적지 않아도 돼요'], ['튀어 나오는 불꽃', '열두 개의 위치도 다 적을까요?'], ['방향과 빠르기를 뽑아요', '같은 숫자로 다시 뽑아요'], ['고리에 닿은 뒤 지난 시간', '같은 시각엔 같은 자리에'], ['브레이드의 기록 방법', '기준에서 달라진 부분만'], ['실험에서는 2초마다', '다섯 값을 전부 기록'], ['어느 칸과 비교할까요?', '기준까지 바로 가요'], ['가로 속도는 그대로', '높이는 달라졌어요', '달라진 칸만 적어요'], ['기준 상태를 먼저 꺼내요', '바뀐 곳만 다시 채워요'], ['공이 멈추고 새 기준이 생기면', '바뀐 값이 없어요'], ['기록을 찾는 표까지 포함', '실제 저장한 크기를 비교하면', '약 27% 줄었어요'], ['브레이드의 실제 기록은?', '개발자 조너선 블로의 설명', '엑스박스 360에서', '약 40MB에 담은 시간', '짧게는 30분', '길게는 한 시간'], ['움직이는 물체가 많아지면', '기록할 자리도 더 필요해요'], ['점프를 고르기 전으로'], ['이번에는 낮은 점프', '문을 못 열었어요'], ['다시 선택하면', '결말도 바꿀 수 있죠']]
titles={}
for group,(first,last) in zip(sequences,SCENES,strict=True):
 for j,title in zip(range(first,last+1),group,strict=True):
  titles[j]=title
assert titles.keys()==VIEWS.keys()

def project(s,p):
 from score084 import project as point
 x,y=point(s,p)
 return round(x*902/1080),round(y*902/1080)


def guide(im,s):
 d=ImageDraw.Draw(im)
 v,i,t,u=s['view'],s['id'],s['step'],s['progress']
 on=s['phase']>=0
 door='문 열림' if s['opening']>=1 else '문 닫힘' if s['opening']==0 else f"열림 {round(100*s['opening'])}%"
 def label(txt,col=gold,y=749):
  tag(d,451,y,txt,col,37,795)
 def bar(y,key,ratio,value,col):
  d.rounded_rectangle((75,y-25,827,y+25),radius=14,fill=ink)
  say(d,176,y,key,white,29,189)
  d.rounded_rectangle((279,y-8,623,y+8),radius=7,fill='#344f63')
  if ratio>.02:d.rounded_rectangle((279,y-8,round(279+344*ratio),y+8),radius=7,fill=col)
  say(d,728,y,value,col,29,174)
 def cursor(count=120):
  x=round(130+642*t/count)
  d.line((130,732,772,732),fill='#5b8a99',width=6)
  for j in range(0,count+1,10):
   xx=round(130+642*j/count)
   d.line((xx,721,xx,743),fill=gold if j%120==0 else white,width=5 if j%120==0 else 2)
  d.ellipse((x-12,720,x+12,744),fill=cyan,outline=ink,width=3)
 def values():
  from score084 import HIGH
  names=('가로','높이','가로 속도','세로 속도','첫 접촉')
  record=s['state']
  baseline=HIGH[(t//120)*120]
  for k,(name,field,ref) in enumerate(zip(names,record,baseline,strict=True)):
   x=121+165*k
   show=k!=4 or i>=17
   col=(gold if field!=ref else white) if v>=21 else mint
   d.rounded_rectangle((x-78,112,x+78,214),radius=15,fill=ink)
   say(d,x,137,name,white,27,146)
   value=(str(field) if field!=-1 else '없음') if k==4 else f'{field/1200:.2f}'
   say(d,x,182,value if show else '·',col,33,147)
 if v==1:
  cursor()
  return '되감기' if i==2 else '다시 시작',door
 if v==2:
  label('영상 재생만 가능',orange)
  return '입력 불가','같은 결말'
 if v==3:
  label('고리 통과' if on else '공의 중심을 보세요',mint if on else white,185)
  return '출발대','문이 열려요' if on else '고리와 문'
 if v in (4,5):
  label('같은 높이  2.65',cyan,167)
  if i>=14:
   tag(d,238,276,'상승 ↗',cyan,36)
   tag(d,664,276,'하강 ↘',mint,36)
  return ('왼쪽에서 상승','오른쪽에서 하강') if i>=14 else ('올라갈 때','내려올 때')
 if v in (6,7,21,22,23,24,25,26):
  values()
  cursor(180 if v in (22,26) else 120)
  if v==6:return f'{t}번 기록',door
  if v==7:return f'{t}칸으로 복원',door
  if v==21:return '기준  0칸','노랑은 달라진 값'
  if v==22:return '기준  0칸','새 기준  120칸'
  if v==23:return f'바로 앞  {max(t-1,0)}칸' if i==59 or u<.25 else '기준  0칸',f'현재  {t}칸'
  if v==24:return '가로 속도  4','변경된 값은 노랑'
  if v==25:return '기준 꺼내기' if t==0 else '바뀐 값 반영','목표  71칸' if t==0 else '71칸 복원'
  return ('120칸에 착지','새 기준 저장') if i==66 else ('120칸이 기준','바뀐 값  0개')
 if v==8:
  cursor(180)
  label(f'{t/60:.1f}초    {t+1}칸    {(t+1)*20:,}바이트',cyan,165)
  return '시작도 한 칸','한 칸 20바이트'
 if v==9:
  label('조건 유지',mint)
  return '같은 버튼',door
 if v in (10,11):
  label('위로 뛰는 속도   6 → 5',orange,168)
  return '점프 버튼 동일',door
 if v in (12,13,14):
  if v>12:label('고리 중심  3.40       직선  2.65',gold,160)
  if v==12:return '30번째 칸','90번째 칸'
  return '실제 곡선' if i in (37,38) else '직선으로 복원',door
 if v==15:
  cursor()
  return f'{t}번째 칸',door
 if v in (16,17):
  tag(d,158,220,'돌기둥',gold,35)
  return '위치는 고정','공만 이동'
 if v in (18,19,20):
  if v==18:return '빛 12개','장식 효과'
  label(f'첫 접촉 후  {max(0,t-57)}칸',cyan,749)
  return '시작값 84','같은 조건으로 계산'
 if v==27:
  bar(144,'전부 저장',1,'3,620',white)
  bar(211,'묶어 저장',2634/3620,'2,634',mint)
  label('색인 724바이트 포함',cyan)
  return '공 실험 · 바이트','181칸 모두 복원'
 if v==28:
  if i>=74:label('약 40MB에 담은 기록',cyan,760)
  if i>=75:bar(143,'짧을 때',.5*u if i==75 else .5,'30분',cyan)
  if i>=76:bar(210,'길 때',u,'60분',mint)
  return '개발자 기록','공은 이해용 예시'
 if v==29:
  bar(143,'공 1개',t/360,'1배',cyan)
  bar(210,'공 3개',t/120,'3배',gold)
  return '전부 저장할 때','공만 비교'
 if v==30:
  cursor()
  return '점프 전' if t==0 else '되감는 중',door
 if v in (31,32):
  label('높은 점프' if i==84 else '낮은 점프',cyan if i==84 else orange)
  return '다시 선택' if i>=83 else '낮게 출발' if t<60 else '고리를 놓침',door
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
