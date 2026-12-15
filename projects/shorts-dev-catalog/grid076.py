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



from score076 import pose,TICKS,VIEWS,SCENES,path
sequences=[['연못 끝의 노란 오리를 보세요', '저 멀리선 줄을 잘 따라와요', '도착 직전에 한 바퀴 더?', '길을 잃었을까요?'], ['오리 세 줄에 여섯 마리씩', '각자 모두를 살핀다면', '나머지 열일곱 마리', '18 × 17 = 306번'], ['날갯짓도 각자 따로', '길 찾기도 각자 따로', '참고작의 좀비 5천 마리', '한 장에 200밀리초', '다섯 장이면 벌써 1초'], ['개별 계산은 최대 100마리', '거리도 20m 안으로', '우리 연못은 더 작게'], ['다리 끝에 자리가 둘', '두 칸 안에 들어와도', '세 마리 모두 갈 순 없어요', '자리를 받은 둘만 출발'], ['왼쪽 자리까지 어떻게 갈까', '우선 한 칸을 왔어요', '남은 가로와 세로를 더해요', '합이 작을수록 먼저', '에이 스타로 찾은 길'], ['뒤에 오는 오리들은요?', '같은 목적지를 향한다면', '안내판 한 장을 나눠 써요'], ['연못을 작은 칸으로 나눠요', '목적지에 0을 씁니다', '한 칸 옆에는 1', '그 바깥에는 2, 그다음 3', '바위는 건너뛰어요'], ['숫자가 하나 작은 쪽으로', '어디서든 한 칸씩', '화살표를 모은 플로 필드'], ['곧장 가면 여덟 칸', '바위 때문에 갈 수 없어요', '빈틈을 돌아서', '열두 칸 만에 도착'], ['둘이 같은 칸에 있어요', '방향도 같죠', '겹쳐도 저절로 안 떨어져요'], ['주변만 살펴볼까요?', '파란 원 안에 든', '이웃 셋만 볼게요', '먼 한 마리는 빼고요'], ['첫째 · 너무 붙으면 떨어져요', '오른쪽이 너무 가깝죠', '왼쪽으로 비켜요'], ['둘째 · 함께 가는 방향을 봐요', '이웃의 평균 속도에 맞춰요', '셋째 · 혼자 멀어지지 않게', '이웃의 중심으로 조금만'], ['세 힘을 섞는다면?', '무리 지어 움직이는 보이드', '갈 길은 바닥 화살표로', '비킬 쪽은 이웃을 보고'], ['맨 뒤는 이웃을 안 살펴요', '참고작은 미리 그려 둬요', '고정된 곡선 아흔 줄', '여기서는 세 줄만'], ['같은 선으로 출발', '조금씩 늦게 출발', '한 줄로 헤엄쳐 와요'], ['다시 노란 오리를 보세요', '곡선이 끝나는 자리', '그 자리에서 화살표를 읽고', '옆 친구를 피해 앞으로'], ['목적지까지 두 칸', '그런데 왜 빙빙 돌까요?', '두 자리 모두 사용 중'], ['왼쪽 자리가 비면', '이제 자기 길을 찾습니다', '왼쪽 한 칸 · 앞으로 두 칸', '도착해서 날개를 펴요'], ['처음엔 두 자리가 찼어요', '가까이 온 것만으로는', '빈자리도 생겨야', '혼자 길을 찾을 차례예요']]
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
 i,v,t=s['id'],s['view'],s['progress']
 values=s['stats']
 def at(x,z,y=.14):
  dx,dz=s['offset']
  return project(s,(x-dx,y,z-dz))
 def note(x,y,point,word,tint=gold):
  leader(d,(x,y),point,tint)
  tag(d,x,y,word,tint,32)
 if i==3:
  note(689,716,at(4,3),'노란 오리')
  return '연못 실험','다리 앞 두 자리'
 if i in (5,6) or v in (5,19,20,21):
  for q,x in enumerate((3,5)):
   free=i in (21,22,23,24,85,86,87,88,91,92) and (not q or v==5)
   if v==5:
    label='자리 '+str(q+1) if i<23 else '배정'
   elif i in (87,88,92) and not q:label='도착' if i==88 or t>.93 else '배정'
   elif not q and i in (85,91) and t<.35:label='이동 중'
   else:label='빈자리' if free else '사용 중'
   note(176 if not q else 726,150,at(x,8),label,mint if free else orange)
  if v==5:return ('자리 두 곳','오리 세 마리') if i<23 else ('두 마리 출발','한 마리 대기')
  if i in (85,91):return '거리 그대로','자리 하나 비움'
  if i in (86,87,88,92):return '개별 경로','왼쪽 자리로'
  return '노란 오리','아직 대기 중'
 if v==2:
  if i>=8:tag(d,451,714,f'{values[1]+1} × {values[2]} = {values[3]}' if i==10 else str(values[2])+'마리',gold,37)
  return '노랑 · 보는 쪽','흰색 · 이웃'
 if v==3:
  if i>=14:
   for j in range(5):
    x,y=at(1.44+1.28*j,2.75)
    if i==15 or j==0:tag(d,x,643,'200',gold if not j else cyan,30)
  return ('참고작 수치','단위 · 밀리초') if i>=13 else ('지나갈 곳','자세 바꾸기')
 if v==4:
  if i<18:
   tag(d,451,708,'거리와 수를 함께 제한',white)
   return '참고작 수치','실제 오리 수와 별개'
  return '연못 실험','두 칸 · 두 자리'
 if v==6:
  if i in (26,27,28):
   for (x,z),g,h,f in path.candidates():
    a,b=at(x,z)
    tag(d,a,b,str(g) if i==26 else f'{g}+{h}' if i==27 else str(f),mint if i==28 and f==3 else white,31)
  if i in (25,29):note(182,153,at(3,8),'왼쪽 자리',mint)
  if i==28:tag(d,451,739,'동점이면 여기선 왼쪽부터',mint,32,565)
  return ('한 칸씩 이동','도착까지 세 칸') if i in (25,29) else ('이미 온 칸','남은 칸 예상')
 if v in (7,8,9,10) or i in (78,79):
  if v==8:
   for (x,z),count in path.FLOW.items():
    if count<=values[0]:
     a,b=at(x,z)
     tag(d,a,b,str(count),gold if not count else white,30)
   return '도착까지 몇 칸?','회색 · 바위'
  if v==9:return '작은 수 쪽으로','모두 함께 사용'
  if v==10:
   if i==44:note(671,264,at(4,4),'막힘',orange)
   if i>=45:note(162,261,at(2,4),'통로',mint)
   return ('직선 · 8칸','바위에 막힘' if i==44 else '비어 있을 때') if i<45 else ('왼쪽으로 우회',f'{int(values[1])} / 12칸 이동')
  return '한 장의 안내판','주변도 확인' if i==79 else '같은 방향'
 if v==11:return '이동 방향 같음','간격도 그대로'
 if 12<=v<=15:
  if i==55:note(749,158,at(7,2),'원 밖',orange)
  if v==12:return '반경 두 칸','이웃 세 마리'
  if v==13:return '분리','가까우면 멀리'
  if v==14:return ('정렬','평균 속도') if i<61 else ('응집','중심 쪽으로')
  return ('분리 · 정렬 · 응집','보이드') if i<65 else ('파랑 · 갈 길','노랑 · 실제 이동')
 if i==4 or v in (16,17) or i in (76,77):
  if i in (70,71):return '참고작 · 90줄','여기서는 세 줄'
  if i in (73,74,75):return '경로는 같아요','출발만 다르게'
  if i==77:note(742,158,at(4,0),'곡선 끝',mint)
  return '미리 그린 곡선','개별 탐색 없음'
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
