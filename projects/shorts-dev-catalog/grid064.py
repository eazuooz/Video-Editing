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


from score064 import pose,TICKS,VIEWS
instructions={
 3:'두 연못에 같은 물방울을 떨어뜨리면?',4:'왼쪽은 같은 그림이 한 번 더 나와요',
 5:'오른쪽은 바로 물결로 넘어가요',6:'가운데 칸을 비교해 보세요',
 7:'그림을 그릴 그래픽 카드 두 장',8:'잎 옆에 같은 물결이 보이죠?',
 9:'처음 시킨 일은 같아요',10:'장치가 읽는 모양은 달라요',
 11:'기계가 읽는 명령이 기계어예요',12:'사람이 쓴 프로그램에서 시작해요',
 13:'기계가 읽게 바꾸는 게 컴파일',16:'수면을 삼각형으로 나눠요',
 17:'꼭짓점이 모여 면이 돼요',18:'왼쪽에서 한 방울을 떨어뜨리면?',
 19:'왼쪽 점부터 움직여요',20:'삼각형의 꼭짓점을 정점이라고 해요',
 21:'점의 높이를 하나씩 계산해요',22:'물결은 여기서 멈출게요',
 23:'왼쪽 경사면이 밝아요',24:'빛을 옮기면 반대쪽이 밝아져요',
 25:'각 위치에 칠할 색이 달라져요',26:'점의 위치와 화면의 색',
 27:'그림을 계산하는 작은 프로그램',30:'서로 다른 회사의 장치라도',
 31:'중앙 처리 장치 두 개를 보세요',32:'두 장치가 세모를 읽는다면?',
 33:'같은 세모를 보낼 수 있어요',34:'그래픽 카드라면 어떨까요?',
 35:'같은 회사여도 세대가 다르면',36:'서로 다른 명령이 필요할 수 있어요',
 37:'그럼 어디까지 미리 바꿔 둘까요?',38:'일단 공통 모양으로 바꿔요',
 39:'게임에는 이 모양으로 담아요',40:'둘 다 같은 육각형을 받아요',
 41:'여기서 내 카드의 드라이버가',42:'내 카드에 맞게 마저 바꿔요',
 43:'들어온 육각형은 같았지만',44:'나온 기호를 위아래로 비교해요',
 45:'쓸 기기를 미리 안다면?',46:'맞는 모양으로 담아 둘 수 있어요',
 47:'내 컴퓨터에 꼭 맞는 결과라면?',48:'미리 받아 둔 걸 쓸 수도 있어요',
 51:'첫 물방울을 다시 볼게요',52:'실제 게임을 잰 값은 아니에요',
 53:'1초를 60칸으로 나누면?',54:'노란 선이 다음 화면을 띄울 때예요',
 55:'그리기에 10밀리초가 들면?',56:'노란 선보다 일찍 끝나요',
 57:'그리기 전에 준비가 필요하다면?',58:'준비에만 18밀리초를 써요',
 59:'준비한 다음에 그려요',60:'노란 선을 넘어갔어요',
 61:'앞 그림이 한 번 더 보여요',62:'준비를 기다리며 멈칫했죠?',
 63:'셰이더 컴파일 스터터링',66:'두 번째에는 뭐가 빠졌죠?',
 67:'만들었던 세모를 저장해요',68:'같은 세모가 필요하면 꺼내 써요',
 69:'보관해 둔 결과가 캐시예요',70:'드라이버를 바꾸면 어떨까요?',
 71:'예전 세모를 쓸 수 없는 경우예요',72:'새 모양을 다시 준비해요'}
assert set(instructions)==set(VIEWS)


def notes(s):
 i=s['id']
 if i<=6:
  return ('같은 위치','같은 높이') if i==3 else ('첫 물방울','두 번째 물방울')
 if i<=13:return '기호는 예시','같은 그림' if i in (7,8,9,12) else '서로 다른 명령'
 if i<=21:return ('삼각형의 변','노란 점은 정점') if i==17 else ('수면의 모양','정점 셰이더' if i>=20 else '물결의 시작')
 if i<=27:return '모양 고정','조명만 이동' if i<=24 else '픽셀 셰이더'
 if i<=36:return '기호는 예시','같은 명령' if i<=33 else '다른 명령'
 if i<=44:return ('개발사','중간 형태') if i<=40 else ('내 컴퓨터','카드별 명령')
 if i<=48:return '미리 준비','기기가 맞을 때'
 if i<=54:return '설명용 예시','1초에 60장'
 if i<=57:return '설명용 예시','그리기  10 ms'
 if i<=63:return '설명용 예시','준비  18 ms' if i==58 else '18 + 10 = 28 ms'
 if i<=69:return '보관한 결과','같은 조건'
 return '조건이 맞으면 재사용','달라지면 재확인'


def tag(d,x,y,s,color=white,n=33,w=370):
 f=face(n)
 a,b,r,t=d.textbbox((0,0),s,font=f)
 k=(r-a)//2+14
 d.rounded_rectangle((x-k,y-n//2-9,x+k,y+n//2+9),12,fill=ink)
 say(d,x,y,s,color,n,w)


def detail(d,s):
 i=s['id']
 if i<=6:
  for j,x in enumerate([233,669]):
   tag(d,x,134,['첫 번째','두 번째'][j],(gold,mint)[j],38)
  tag(d,451,205,'설명용 비교' if i==3 else '접촉 전후 3장 확대',cyan,33)
  if i>=4:
   for j,x in enumerate([233,669]):
    tag(d,x,610,('앞 그림 반복','바로 바뀜')[j],(gold,mint)[j],33)
 elif s['view'] in (2,5,6,7):
  cpu=30<=i<=33
  if i<=13:names=('그래픽 카드 A','그래픽 카드 B')
  elif cpu:names=('중앙 처리 장치 A','중앙 처리 장치 B')
  elif i<=36:names=('이전 세대','다음 세대')
  elif i<=44:names=('드라이버 A','드라이버 B')
  else:names=('콘솔 예시','내 컴퓨터 예시')
  for j,y in enumerate((281,630)):
   tag(d,430,y-117,names[j],(mint,gold)[j],31)
   word='프로그램'
   if cpu:word='세모'
   elif 38<=i<=44:word='공통'
   elif i>=45:word='준비됨' if not j else '일치할 때'
   tag(d,137,y+106,word,white,30)
   p=s['laneA' if j==0 else 'laneB']
   if p>=.68:
    tag(d,620,y+107,'세모' if j==0 or cpu else '마름모',mint if j==0 or cpu else gold,30)
   if p>=.96:tag(d,760,y+107,'결과',white,30)
 elif s['view']==3:
  if i>=18:
   for x,label in [(328,'1'),(575,'2'),(822,'3')]:
    tag(d,x,316,label,gold,34)
    d.line([(x,351),(x,377)],fill=ink,width=8)
    d.line([(x,350),(x,376)],fill=white,width=4)
 elif s['view']==4:
  # Lock the observations to two positions on the same slope for the full light sweep.
  for x in (162,740):
   for r,w,c in ((35,11,ink),(34,5,white)):
    d.ellipse((x-r,451-r,x+r,451+r),outline=c,width=w)
  phi=math.acos(max(-1.,min(1.,s['light'])))
  u=round(451+304*math.cos(phi));v=round(298-147*math.sin(phi))
  tag(d,u,v,'빛',gold,35)
  if i<=23 or i>=25:tag(d,162 if i<=23 else 740,558,'밝은 쪽',gold)
 else:
  tag(d,451,108,'설명용 시간 예시',gold,29)
  if s['view']>=9:
   tag(d,117,165,'저장',white,31)
   tag(d,782,165,'요청',white,31)
  if i>=53:
   for x,txt in [(100,'0'),(451,'16.67'),(802,'33.33 ms')]:
    tag(d,x,537,txt,gold if x==451 else white,29)
  if i>=55:
   say(d,261,590,'바로 그리기' if i<=63 else '캐시 사용',mint,31,291)
   if s['baseMs']>=9.99:say(d,205,631,'10',ink,30)
  if i>=57:
   say(d,268,700,'준비부터' if i<=63 else '다시 준비',orange,31,251)
   if s['prepMs']>=17.99:say(d,288,743,'18',ink,30)
   if s['drawMs']>=9.99:say(d,583,743,'10',ink,30)
   if i>=59 and s['drawMs']>=9.99:say(d,677,698,'28 ms',white,30,245)


def guides(d,row,s):
 i=s['id']
 detail(d,s)
 d.rounded_rectangle((60,4,842,79),radius=18,fill=ink)
 say(d,451,41,instructions[i],white,41,753)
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
