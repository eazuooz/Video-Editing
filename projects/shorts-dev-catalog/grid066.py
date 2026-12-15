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


from score066 import pose,TICKS,VIEWS
words = {
3:"빵집에서 해 볼게요",4:"빵은 위로, 그림자는 제자리",5:"둘이 따로 움직인 이유는?",
8:"손님에게 빵을 보여 주려면?",9:"내 눈높이에서 봅니다",10:"손을 앞으로 쭉",11:"이번엔 몸 쪽으로 살짝",12:"빵 뒤가 잘 보이나요?",
13:"반대편에서 보면?",14:"코앞까지 당긴 빵",15:"얼굴을 가리는 빵",16:"양쪽 다 불편해요",
19:"팔을 한 벌 더 준비해요",20:"손님이 볼 전신",21:"내 화면에만 그릴 팔",22:"둘 다 같이 들어 볼게요",
23:"전신이 빵을 들어요",24:"눈앞의 팔도 같이 올라요",25:"이번엔 둘 다 내리고",26:"눈앞의 팔만 들어요",27:"그림자는 왜 멈췄을까요?",
28:"내 화면에만 보이는 팔",29:"이 팔을 뷰모델이라고 해요",30:"여기서 손을 멈추고",31:"빵을 작게 보이게 하려면?",
34:"손은 그대로 둘게요",35:"한 번에 보는 각도가 시야각",36:"벽을 보는 각도는 고정",37:"팔만 더 넓게 봅니다",38:"55도에서 90도까지",39:"같은 화면에 더 넓게 담으면",40:"빵이 차지하는 폭이 줄어요",41:"뒤쪽 벽돌의 폭은 그대로",
42:"옆에서 빛을 따라가 볼게요",43:"노란 점에서 빛이 와요",44:"전신이 든 빵에 막히면",45:"빛이 닿지 않는 자리가 그림자",
46:"눈앞의 팔은 그림자를 꺼요",47:"두 팔 모두 빛을 막으면?",48:"그림자가 두 개나 생겨요",
51:"두 팔을 모두 그리면?",52:"손과 빵이 두 번 보여요",53:"내 눈에만 전신을 숨기면",54:"전신은 계속 빛을 가려요",55:"머리 그림자도 남았어요",
56:"손님 눈에는 빵만 보일까요?",57:"손님에게 보이는 전신",58:"이쪽에선 뷰모델을 숨겨요",59:"손님이 보는 빵은 아직 아래",
62:"두 팔을 다시 맞춰 볼게요",63:"빵을 들라는 신호 하나를",64:"두 팔에 함께 보냅니다",65:"내 눈에는 조금 작아도",66:"손님이 볼 때도 올라간 빵",67:"손과 그림자가 한 박자로!"
}
assert set(words)==set(VIEWS)
instructions=words

def xy(row,key):
 return tuple(round(float(row[key+axis])*902/1080)for axis in 'XY')

def stroke(d,pts,c,width=6):
 d.line(pts,fill=ink,width=width+5,joint='curve')
 d.line(pts,fill=c,width=width,joint='curve')

def dot(d,q,r,c,full=False):
 x,y=q
 d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),outline=ink,width=9)
 d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=5,fill=c if full else None)


def width(s):
 return 902*.17/(2*s["hand"][2]*math.tan(math.radians(s["fov"]*.5)))

def notes(s):
 v=s["view"]
 if v==7:return "벽 시야각 70°",f"팔 시야각 {round(s['fov'])}°"
 if s['camera']=='side':return '빛을 가린 빵','벽에 남은 그림자'
 if v==8:return '전신 그림자 켬','팔 그림자 '+('켬' if s["extra"] else '끔')
 if v==9:return ('전신 표시' if s['overlap'] else '전신 숨김'),'그림자는 켬'
 if s['camera']=='counter':return '손님 시점','전신만 표시'
 return {1:('벽의 그림자','내가 보는 빵'),2:('내 시점','손과 눈의 거리'),4:('전신의 팔','화면용 팔'),
 5:('전신의 그림자','눈앞의 팔'),6:('전신은 그대로','눈앞의 팔만'),11:('벽의 그림자','눈앞의 팔')}[v]

def ruler(d,x,y,length,c):
 a=x-round(length/2); b=a+round(length)
 assert a>6 and b<896
 stroke(d,[(a,y),(b,y)],c,4)
 for u in (a,b):stroke(d,[(u,y-11),(u,y+11)],c,4)

def guides(d,r,s):
 i=s['id'];v=s['view']
 x,y=b=xy(r,'bun');w=xy(r,'wall');a=xy(r,'other')
 if s['camera']=='counter':
  dot(d,b,39 if v==10 else 52,gold)
  if v==3:tag(d,450,178,'가게 반대편',gold)
  return
 if s['camera']=='studio':
  d.line((456,110,456,802),fill='#53727b',width=3)
  for px,q,t,col in [(225,b,'전신',cyan),(674,a,'화면용 팔',gold)]:
   tag(d,px,155,t,col,38)
   if i in (19,22) or (i==20)==(px==225):dot(d,q,69,col)
  return
 if s['camera']=='side':
  if i==42 and s['progress']<.78:return
  for q,t,col in [(a,'빛',gold),(b,'빵',white),(w,'그림자',cyan)]:
   tag(d,q[0],218,t,col)
  def along(p,q,k):return tuple(round(u+(z-u)*k)for u,z in zip(p,q))
  stroke(d,[along(a,b,.25),along(a,b,.76)],gold,5)
  if i>=44:
   for k in range(3,18,2):stroke(d,[along(b,w,k/20),along(b,w,(k+1)/20)],cyan,4)
   dot(d,w,41,cyan)
  return
 if v==7:
  tag(d,232,170,'벽돌 한 칸',cyan)
  ruler(d,234,267,round(902*.450/(4.012*math.tan(math.radians(35)))),cyan)
  tag(d,685,132,'빵의 폭',gold)
  ruler(d,x,215,width(s),gold)
  return
 if v==2:
  tag(d,451,170,'내 눈으로 보는 장면',white)
  return
 if v==6:tag(d,451,150,'눈앞의 팔만 따로',gold,35)
 if v in (1,5,8,11):
  dot(d,w,39,cyan)
  if s['extra']:dot(d,a,39,gold)
 if v==9:
  if s['overlap']:
   bx,by,bz=s["body"]
   scale=451/(bz*math.tan(math.radians(35)))
   dot(d,(round(451+bx*scale),round(451-(by-1.56)*scale)),115,cyan)
  if i==55:dot(d,(211,557),54,cyan)
 if v in (1,5,6,9,11):
  dot(d,b,round(width(s)*.57),gold)

def panel(folder,index,s):
 r,=trace(folder)[index]
 i=s['id']
 assert int(r['id'])==i and int(r['tick'])==s['tick'] and r['camera']==s['camera']
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 guides(d,r,s)
 d.rounded_rectangle((60,4,842,79),radius=18,fill=ink)
 say(d,451,41,instructions[i],white,41,753)
 for j,(word,col) in enumerate(zip(notes(s),(white,gold),strict=True)):
  x=232+438*j
  d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
  say(d,x,861,word,col,36,402)


 return im

def grid(c,v,engine):
 folder=engine['folder'];index=c['views'][v][2]
 row=trace(folder)[index][0]
 return panel(folder,index,pose(c['id'],int(row['tick'])))
