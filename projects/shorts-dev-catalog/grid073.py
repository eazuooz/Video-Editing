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



from score073 import pose, TICKS, VIEWS, boundary, SCENES
sequences=[
['다리에 장식을 걸어요','끝이 둘로 갈라진 천','흔들리는 천에 선을 그어요','아래 두 조각이 떨어집니다'],
['0.2초를 늘려 볼게요','천만 멈추고 풍차는 돌아요','그림이 몇 번 바뀔까요?','0.2초에 열두 장'],
['초당 예순 장을 그리려면?','1초를 똑같이 60등분','한 장에 약 16.7밀리초'],
['한 장마다 걸린 시간','다른 일에 10밀리초','조각 만들기 18밀리초 추가','한 장에 28밀리초','빨간 선을 넘으면 늦어요'],
['조각을 만드는 데 걸린 시간','네 가지 일로 나눠요','모양을 뜨고 경계를 찾아요','이어진 곳끼리 묶고 다시 그려요'],
['바람이 불기 전','오른쪽 천의 끝을 보세요','노란 뼈대가 움직이면','그물의 점이 따라갑니다','뼈대로 모양을 바꾸는 스키닝','옛 모양을 쓰면 끝이 어긋나요','지금 보이는 모양을 떠요'],
['카메라를 옆으로 돌리면','화면에 그은 선','선을 뒤쪽으로 밀어 넣어요','판이 천을 지나갑니다','시선이 나란한 카메라예요'],
['확대하면 보이는 삼각형','변 위에 두 점을 찍어요','두 점을 이어 경계를 그려요','빨간 점은 양쪽이 같이 써요','양쪽 경계에 틈이 없어요'],
['이미 둘로 갈라진 끝','두 끝을 한 묶음으로 다루면?','같이 끌려와요'],
['한 변을 같이 쓰나요?','연결된 곳끼리 한 묶음','찾아서 합치는 방법','유니온 파인드','위 하나와 아래 둘'],
['조각 안에서 점 번호를 다시 매겨요','새 번호로 삼각형을 이어요','삼각형으로 짠 그물이 메시예요','이제 하나씩 움직일 수 있어요'],
['천이 멈춰 있는 열두 장','첫 장에서 미리 모양을 떠요','다섯째 장에서 선이 완성돼요','다섯째 장에서 경계를 찾아요','여섯째 장에서 묶어요','일곱째 장에서 새로 그려요','열두 장 뒤에는 준비가 끝나요'],
['한꺼번에 하면 가장 느린 장은?','나누면 모두 한도 안에 들어와요','조각 만드는 시간은 그대로예요','다른 일이 1밀리초 더 걸린다면?','다섯째 장이 조금 늦어요'],
['떨어지는 두 장식','왼쪽은 계속 모양이 바뀌어요','오른쪽은 딱딱해요','오른쪽을 겉에서 감싸요','겉을 감싼 모양으로 부딪힘을 봐요','움푹 팬 곳을 건너뛰어요','이런 겉모양이 볼록 껍질이에요'],
['처음에 감싸는 일이 더 들어요','두 자락 사이도 막힐 수 있어요','조각을 준비하는 순간과','그 뒤의 시간을 따로 재요'],
['왜 천을 잠깐 멈췄을까요?','모양이 변하지 않을 때','한 장에 몰리지 않게','조각을 준비해 뒀어요']]
titles={i:s for (a,b),words in zip(SCENES,sequences,strict=True)for i,s in zip(range(a,b+1),words,strict=True)}
assert set(titles)==set(TICKS)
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
 i=s['id'];view=s['view'];t=s['progress'];v=s['stats'];k=s['step']
 if view==1:return ('다리 위 장식','아랫자락 두 개') if i<5 else ('노란 선','아래로 분리')
 if view==2:
  for j in range(12):
   x=73+j*64
   d.rounded_rectangle((x,715,x+53,756),7,fill=gold if j<k else '#405777')
  say(d,451,787,f'{k} / 12장' if i>=9 else '상황을 느리게 본 예시',white,36)
  return '천은 정지','풍차는 회전'
 if view==3:
  tag(d,451,173,'1초 = 1,000밀리초',white,40,674)
  if i>=14:tag(d,470,267,'1,000 ÷ 60 = 약 16.7' if i==15 else '1,000 ÷ 60',gold,48,617)
  return '전체 60장','노란색 한 장'
 if view==5:
  if i==21 or (i==22 and t<.83):
   tag(d,451,724,'조각 작업 합계 18밀리초',gold,37,760)
  else:
   for j,word in enumerate(['모양','경계','묶기','그리기']):
    x=round(451+(j-1.5)*188)
    tag(d,x,281,word,white,34,170)
    tag(d,x,350,str(v[j]),gold,45)
   tag(d,451,730,'4 + 6 + 3 + 5 = 18',white,40,610)
  return '예시 시간','단위 밀리초'
 if view in (4,12,13):
  peak=int(v[-1]);base=int(v[-2])
  label={16:'예시 시간',17:'다른 일 10',18:'10 + 18',19:'10 + 18',20:'10 + 18',
    60:'펄럭임 정지',61:'모양 +4',62:'선 완성',63:'경계 +6',64:'묶기 +3',65:'그리기 +5',66:'분리 준비 끝',
    67:'모두 한 장에',68:'네 장에 분산',69:'합계는 18',70:'다른 일 11',71:'11 + 6'}[i]
  tag(d,227,141,label,white,36,380)
  tag(d,664,141,'최대 '+str(peak)+'밀리초',orange if peak>16 else mint,37,377)
  for j in range(12):
   x=round(451+(j-5.5)*61.169)
   say(d,x,685,str(j+1),gold if j==(k if view==12 else 4) else white,34,60)
  say(d,451,766,'가로는 그림 순서  ·  세로는 시간',white,34,800)
  return '예시  ·  밀리초','한도 약 16.7'
 if view==6:
  if i==32:
   from score073 import skin,PHASE,shifted
   verts,_,rest,_=skin(PHASE,1)
   def end(coords,i):return project(s,shifted(coords[i],(1.12,0,1.12*.76)))
   for j in (42,48):
    d.line([end(verts,j),end(rest,j)],gold,6)
   left,right=end(verts,48),end(rest,48)
   x0,y0=end(rest,6);x1,y1=right
   for y in range(y0,y1-6,22):
    d.line([(x0,y),(x1,y+10)],white,5)
   leader(d,(605,710),left,orange)
   leader(d,(807,710),right,white)
   tag(d,604,742,'지금 끝',orange,37)
   tag(d,804,742,'이전 끝',white,37)
  return '바람 불기 전','지금 보이는 모양'
 if view==7:return ('옆에서 본 천','화면 앞쪽의 선') if i<36 else ('노란 선','깊이 방향으로 확장')
 if view==8:
  if 40<=i<=42:
   a=project(s,boundary()[1])
   leader(d,(184,216),(a[0],a[1]-16),orange)
   tag(d,183,184,'공유하는 점' if i==42 else '변 위의 점',white,36,302)
  return '삼각형 확대',('변을 공유' if i<43 else '경계점 열 개')
 if view==9:return '두 자락','한 묶음으로 이동' if i>=47 else '경계 한 줄'
 if view==10:return '변을 공유하면 연결','세 묶음' if i>49 else '왼쪽부터 찾기'
 if view==11:
  if i in (54,55,56):
   for j,off in enumerate([(-29,-75),(-27,88),(47,87)]):
    x,y=project(s,s['marks'][3*j:3*j+3])
    tx,ty=x+off[0],y+off[1]
    leader(d,(tx,ty),(x,y))
    tag(d,tx,ty,str(v[j]),white,35)
  return '아래 왼쪽 조각',('삼각형 하나' if i!=57 else '따로 이동')
 if view in (14,15):
  tag(d,231,164,'계속 펄럭임',cyan,37)
  tag(d,671,164,'딱딱한 조각',mint,37)
  if i>=79:
   for j in (0,1):
    p,q=project(s,s['marks'][j*6:j*6+3]),project(s,s['marks'][j*6+3:j*6+6])
    x=(p[0]+q[0])//2;y=(p[1]+q[1])//2
    leader(d,(x,715),(x,y+12),orange if j else cyan)
    tag(d,x,733,'막힌 틈' if j else '열린 틈',orange if j else cyan,38)
  return ('바뀌는 모양','유지되는 모양') if i<77 else ('천의 표면','볼록 껍질')
 if view==16:return ('천이 멈춘 틈',f'{k} / 12장') if i!=88 else ('준비 완료','아래 두 조각 분리')
 raise ValueError(i)

def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert int(row['view'])==s['view'] and int(row['count'])==len(s['things'])//9+(3 if s['faces'] else 0)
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
