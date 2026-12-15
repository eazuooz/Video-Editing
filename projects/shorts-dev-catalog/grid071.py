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



from score071 import pose,TICKS,VIEWS
titles={
 3:'위에서는 두 짐이 겹쳐 보여요',4:'카메라만 옆으로 옮겨 보면?',5:'노란 짐은 위에 떠 있어요',6:'바닥 위치만으로 알 수 있을까요?',
 7:'어느 상자끼리 닿았을까요?',8:'한 상자에서 나머지 11개로',9:'첫째와의 비교를 빼면 10개',10:'같은 쌍을 한 번씩만 이어요',11:'상자가 50개라면?',
 14:'짐이 차지하는 범위를 찾아요',15:'좌우의 끝에 선 두 개',16:'앞뒤의 끝에도 선 두 개',17:'높이까지 감싸면?',18:'짐 밖에 상자가 하나 더 생겨요',
 19:'짐을 돌려도 선은 바닥과 나란히',20:'노란 테두리를 보세요',21:'바닥 줄눈과 방향이 같아요',22:'가장 튀어나온 곳을 따라가요',23:'축 정렬 경계 상자',
 26:'두 짐 사이에 틈이 있을까요?',27:'왼쪽 짐의 오른쪽 끝',28:'오른쪽 짐의 왼쪽 끝',29:'줄 사이가 비었어요',30:'한 방향만 떨어져도 탈락',
 31:'떨어진 쌍을 지워 볼게요',32:'선이 남은 쌍만 다시 살펴봐요',33:'겉만 보고 후보부터 줄여요',34:'브로드 페이즈',
 35:'남은 쌍은 모두 닿았을까요?',36:'비스듬한 두 짐을 꺼내 봐요',37:'노란 테두리는 겹칩니다',38:'얇은 판이 틈을 통과해요',
 39:'틈을 가로지르는 방향',40:'모서리와 직각으로 자를 놓아요',41:'두 짐이 차지하는 길이를 표시해요',42:'자에 남은 빈 구간이 보여요?',43:'그래서 이 둘은 닿지 않아요',
 44:'이번엔 똑바로 놓인 두 상자',45:'좌우와 앞뒤가 모두 겹쳐요',46:'옆으로 보니 높이도 겹쳐요',47:'초록색 선은 두 개만 남아요',
 50:'두 공 사이를 재 볼게요',51:'파란 공의 반지름',52:'작은 공의 반지름도 더해요',53:'두 중심을 가까이 옮기면?',54:'한 점에서 만나요',
 55:'조금 더 가까워지면?',56:'두 중심 사이가 더 짧아져요',57:'겹친 만큼을 재 볼게요',58:'두 중심을 잇는 방향',59:'작은 공을 그만큼 밀어내요',
 60:'다시 겹쳐서 세 가지를 봐요',61:'어디서, 어느 쪽으로, 얼마나?',62:'내로우 페이즈',63:'어떻게 밀어낼지 정할 수 있어요',
 66:'창고 전체를 한 상자로 보면?',67:'안쪽 빈자리도 막혀요',68:'이 안의 두 점을 이었어요',69:'어디를 이어도 안에만 있으면 볼록해요',70:'입구 양쪽 벽을 이어 보세요',71:'선의 한가운데는 빈 곳이에요',
 74:'충돌을 계산하기 쉬운 모양들',75:'모양을 나눠 써 볼까요?',76:'벽 세 개에 따로 상자를 대요',77:'열린 길로 짐이 들어가요',78:'안쪽 벽에 딱 닿아요',79:'먼저 바깥 범위로 후보를 골라요',80:'실제 모양으로 길을 확인해요'}
assert set(titles)==set(VIEWS)

def project(s,x,y,z):
 a=math.radians(s['pitch'])
 return ((540+x*s['scale'])*902/1080,(462-s['scale']*((y-s['focus'])*math.cos(a)+z*math.sin(a)))*902/1080)

def line(d,p,q,c=gold,w=6):
 d.line([p,q],fill=ink,width=w+5)
 d.line([p,q],fill=c,width=w)

def pin(d,p,c=gold,r=10):
 x,y=p
 d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=ink,width=3)

def arrow(d,p,q,c):
 x,y=q
 a=math.atan2(q[1]-p[1],q[0]-p[0])
 line(d,p,q,c)
 for b in (a+.53,a-.53):
  line(d,(x-17*math.cos(b),y-17*math.sin(b)),q,c,5)

def bracket(d,a,b,y,c):
 line(d,(a,y),(b,y),c,5)
 for x in (a,b):line(d,(x,y-12),(x,y+12),c,4)

def guide(im,s):
 i,v,t=s['id'],s['view'],s['progress']
 d=ImageDraw.Draw(im)
 def at(x,y,z):return project(s,x,y,z)
 n=s['step'];flags=s['flags'];amt=s['amount']
 if v==1:
  if s['pitch']>58:
   # A dashed outline distinguishes the floor crate even when the forklift obscures it.
   p=[at(x,.55,z)for x,z in ((-.60,.3),(.6,.3),(.6,-.3),(-.60,-.3))]
   for a,b in zip(p,p[1:]+p[:1],strict=True):
    def pos(u):return tuple(x+u*(y-x)for x,y in zip(a,b))
    for j in range(9):line(d,pos(j/9),pos((j+.55)/9),cyan,4)
  if s['pitch']<=32:
   a=at(.65,.55,0);b=at(.65,1.24,0)
   for p in (a,b):line(d,p,(712,p[1]),gold,4)
   line(d,(712,a[1]),(712,b[1]),gold,5)
   tag(d,792,(a[1]+b[1])/2,'69 cm',gold,32,146)
  return ('바닥에 놓인 짐','지게차가 든 짐') if i<5 else ('바닥 위치는 겹쳐요','높이는 달라요')
 if v==2 or v==6 or i==47:
  if v==6 and n<=12:
   for k in range(0,len(s['lines']),7):
    x,y,z,u,w,r,_=s['lines'][k:k+7]
    line(d,at(x,y,z),at(u,w,r),gold,8)
  for j in range(12):
   x,y,z,_,h=s['boxes'][j*9:j*9+5]
   p=at(x,y+h+.02,z)
   if v==2 and i in (8,9) and j==i-8:pin(d,p,cyan,26)
   if v==6 and i>=32 and j in (9,10):pin(d,p,gold,29)
   if i==47 and j in (4,5,6):pin(d,p,mint,28)
   pin(d,p,ink,20)
   say(d,*p,str(j+1),white,25)
  if v==2:
   if i==11:
    tag(d,451,748,'50 × 49 ÷ 2 = 1,225',white,41,744)
    return ('상자 12개 · 66쌍','상자 50개 · 1,225쌍')
   return ('상자 12개',f'지금까지 {n}쌍')
  if i==47:
   tag(d,451,745,'5번과 6번   ·   6번과 7번',mint,37,750)
   return ('후보 8쌍','실제 접촉 2쌍')
  if i>=32:tag(d,451,742,'예를 들어 10번과 11번',gold,36,760)
  return ('처음 66쌍',f'남은 후보 {n}쌍')
 if v in (3,4):
  a,b,y,h,z,r=s['spans']
  if i>=15:
   left=at(a,h,0)[0];right=at(b,h,0)[0]
   bracket(d,left,right,672,gold)
   tag(d,451,741,f'바깥 너비 약 {round((b-a)*100)} cm',gold,36,678)
  return [('짐 한 개','줄을 그을 위치'),('좌우','너비'),('좌우와 앞뒤','너비와 깊이'),('높이까지','세 방향')][flags] if v==3 else (f'짐은 {round(s["direction"])}° 회전','테두리 방향 고정')
 if v==5:
  left=s['spans'][1];right=s['spans'][6]
  for j,x in enumerate([left,right][:flags]):
   p=at(x,.55,-.3)
   line(d,p,(p[0],647),gold,4)
   pin(d,p,cyan if not j else orange)
  if flags==2:
   bracket(d,at(left,0,0)[0],at(right,0,0)[0],647,gold)
   tag(d,451,720,f'틈 {round(amt*100)} cm',gold,40)
  return ('왼쪽 짐','오른쪽 짐') if i<29 else ('가로에서 탈락','검사 끝')
 if v==7:
  for j,x in enumerate((-.465,.465)):
   px,py=at(x,.55,0)
   pin(d,(px,py),ink,32)
   say(d,px,py,str(10+j),cyan if not j else orange,35)
  if i==38:
   # Track the top of the moving sheet.
   x,y=at(s['boxes'][18],s['boxes'][19]+s['boxes'][22],s['boxes'][20])
   p1=at(s['boxes'][18]-.17677,.505,s['boxes'][20]-.17677)
   p2=at(s['boxes'][18]+.17677,.505,s['boxes'][20]+.17677)
   d.line([p1,p2],fill=white,width=4)
   pin(d,(x,y),white,8)
   line(d,(x+10,y+10),(x+63,y+63),white,4)
   tag(d,x+84,y+84,'얇은 판',white,31,145)
  return ('바깥 범위는 겹쳐요','짐도 겹칠까요?') if i<38 else ('틈 약 5.8 cm','두께 1.4 cm')
 if v==8:
  # A ruler along the normal of the two facing sides, in the plane of their lids.
  scale=math.sqrt(.5)
  def ruler(u):return at(-u*scale,.55,u*scale)
  def lid(u,t):return at((-u+t)*scale,.55,(u+t)*scale)
  lo,hi,start,end=s['marks']
  for j,(a,b,c,w) in enumerate([(lo,hi,cyan,-.329),(start,end,orange,.329)]):
   for u in (a,b):
    if i>=40:line(d,lid(u,w),ruler(u),c,3)
    pin(d,lid(u,w),c,9)
  if i>=40:
   line(d,ruler(-.94),ruler(.94),white,6)
   for k in range(-9,10):line(d,lid(k/10,-.021),lid(k/10,.021),white,3)
  if i>=41:
   for a,b,c in ((lo,hi,cyan),(start,end,orange)):
    line(d,ruler(a),ruler(b),c,13)
    for u in (a,b):line(d,lid(u,-.05),lid(u,.05),c,4)
  if i>=42:
   x,y=ruler(0)
   d.ellipse((x-32,y-32,x+32,y+32),outline=gold,width=4)
   line(d,(x,y+33),(x,611),gold,4)
   # Sixfold inset also draws the adjacent portions at the same magnification.
   half=3*amt*s['scale']*902/1080
   d.rounded_rectangle((274,613,628,687),14,fill=ink,outline=gold,width=3)
   line(d,(302,649),(451-half,649),cyan,20)
   line(d,(451+half,649),(600,649),orange,20)
   bracket(d,451-half,451+half,649,gold)
   tag(d,451,747,'틈을 6배로 확대 · 약 5.8 cm',gold,36,728)
  return ('10번 짐 · 60 cm','11번 짐 · 60 cm') if i>=41 else ('긴 면에 직각으로','너비를 재 봐요')
 if v==9:
  # Project the shared part of both boxes. This covers the coincident faces.
  a,b=s['spans'][6],s['spans'][1]
  near=at(a,0,-.3);far=at(b,.55,.3)
  zone=(near[0],far[1],far[0],near[1])
  d.rectangle(zone,fill='#715630',outline=gold,width=4)
  for y in range(round(far[1])+10,round(near[1])-13,23):
   d.line([(near[0]+4,y+10),(far[0]-4,y)],fill=gold,width=4)
  if i>=45:
   for k in (a,b):
    x,y=at(k,.55,-.3)
    line(d,(x,y),(x,631),gold,4)
   bracket(d,at(a,0,0)[0],at(b,0,0)[0],631,gold)
   tag(d,451,723,'가로로 겹친 길이 27 cm',gold,35,735)
  return ('6번 짐','7번 짐') if i<46 else ('위에서 겹쳐요','높이도 겹쳐요')
 if v in (10,11,12):
  a,y,z,r,_,b,_,_,k,_=s['balls']
  p,q=at(a,y,z),at(b,y,z)
  left,right=at(a+r,y,z),at(b-k,y,z)
  if i>=51:line(d,p,left,cyan,8)
  if i>=52:line(d,q,right,orange,8)
  for pt,clr in [(p,cyan),(q,orange)]:pin(d,pt,clr,12)
  if i>=53:
   bracket(d,p[0],q[0],598,white)
   for pt in (p,q):line(d,(pt[0],pt[1]+13),(pt[0],588),white,3)
   cm=100*(b-a)
   value=f'{cm:.1f} cm'
   if abs(amt)>1e-7 and round(cm,1)==50:
    value='50 cm보다 조금 '+('멀어요' if amt<0 else '가까워요')
   tag(d,451,672,'중심 사이 '+value,white,37,635)
  if s['marks']:
   assert abs(s['marks'][9]-amt)<1e-6 and s['marks'][6:9]==[1.,0.,0.]
   line(d,right,left,gold,17)
   pin(d,left,gold);pin(d,right,gold)
   mid=at((s['marks'][0]+s['marks'][3])/2,y,z)
   line(d,(mid[0],mid[1]-12),(mid[0],201),gold,4)
   tag(d,mid[0],163,'한 점에서 접촉' if amt<1e-7 else ('겹침 0.1 cm 미만' if amt<.001 else f'겹침 {100*amt:.1f} cm'),gold,35,410)
   if i in (58,59,61,62,63):
    arrow(d,(q[0]+13,q[1]),(q[0]+170,q[1]),gold)
  if i<51:return ('큰 공','작은 공')
  if i<53:return ('반지름 30 cm','반지름 20 cm' if i==52 else '작은 공은?')
  if i<=57:return ('30 + 20 = 50 cm','중심 거리와 비교' if i<57 else '50 − 45 = 5 cm')
  if i<=60:return ('큰 공은 그대로','작은 공만 이동')
  return ('접촉 위치와 방향','겹친 거리')
 if i in (74,75):
  for x,word,c in [(-.96,'공',cyan),(0.,'상자',orange),(.96,'캡슐',mint)]:
   tag(d,at(x,0,0)[0],620,word,c,36)
  return ('간단한 모양','필요한 곳에만')
 if flags:
  # The boundary in the model has no filled faces. Illustrate its filled footprint.
  poly=[at(x,.55,z)for x,z in ((-.8,.6),(.8,.6),(.8,-1),(-.8,-1))]
  ImageDraw.Draw(im,'RGBA').polygon(poly,fill=(255,111,72,99))
 if i in (68,69,70,71):
  for sign in (-1,1):pin(d,at(sign,.57,-.68),white,13)
  if i>=70:
   x,y=at(0,.57,-.68)
   arrow(d,(x,y+102),(x,y+9),gold)
   tag(d,x,y+141,'빈 곳',gold)
  return ('한 덩어리로 보면','선 전체가 안쪽') if i<70 else ('세 벽만 보면','가운데가 바깥')
 if i<=67:
  a,b=at(-.79,.56,-1),at(.79,.56,-1)
  line(d,a,b,orange,10)
  tag(d,451,721,'입구까지 막힘',orange)
  return ('큰 상자 한 개','빈 곳도 채워져요')
 if not n:
  x,y=at(0,.49,s['boxes'][-7]+.2)
  if amt>.42:arrow(d,(x,y),(x,y-77),mint)
 else:
  line(d,at(-.25,.49,.6),at(.25,.49,.6),mint,8)
  tag(d,451,720,'안쪽 벽에 접촉',mint,35)
 if i==79:
  corners=[at(x,.56,z) for x,z in ((-1.2,-1),(1.2,-1),(1.2,1),(-1.2,1))]
  d.line([*corners,corners[0]],fill=orange,width=6)
 return ('바깥 범위로 후보','벽마다 닿는지 확인') if i>=79 else ('벽 세 개','입구는 비워 둬요')

def panel(folder,index,s):
 row,=trace(folder)[index]
 assert int(row['id'])==s['id'] and int(row['tick'])==s['tick']
 assert int(row['view'])==s['view'] and int(row['count'])==len(s['boxes'])//9+len(s['balls'])//5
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
