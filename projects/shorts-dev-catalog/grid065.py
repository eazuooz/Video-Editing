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


from score065 import pose,TICKS,VIEWS
from climb065 import lengths
instructions={
3:'같은 동작을 두 사다리로 옮겨 보면?',4:'오른쪽 손과 가로대 사이를 보세요',5:'처음엔 두 쪽 다 맞았는데…',
8:'한 손이 오르는 거리를 재 볼게요',9:'가로대 한 칸은 30 cm',10:'가운데 가로대를 건너뛰어요',11:'두 칸을 오르면 60 cm',12:'이 움직임을 저장해 둡니다',
13:'같은 자리에 철제 가로대를 넣었어요',14:'이번엔 페인트를 칠했어요',15:'가로대 간격은 그대로예요',16:'손은 같은 곳에 도착해요',
19:'이번에는 사람을 그대로 두고',20:'한 칸을 4 cm 넓히면?',21:'손이 올라간 거리는 그대로',22:'두 칸이면 68 cm',23:'가로대까지 8 cm가 모자라요',
24:'두 사다리 모두 원래 간격으로',25:'왼쪽 인물만 작아진다면?',26:'움직임도 비례해서 줄이면?',27:'손이 닿기 전에 멈췄어요',28:'팔 길이는 지켜야 해요',
31:'아까 8 cm가 모자랐던 곳이에요',32:'손끝에서 가장 가까운 칸은?',33:'바로 위의 가로대예요',34:'여기를 다음 목표로 잡아요',35:'목표는 정해졌어요',36:'팔꿈치는 어디에 놓을까요?',
37:'어깨와 팔꿈치를 먼저 돌리면',38:'손이 도착하는 곳이 정해져요',39:'순서를 바꿔 볼까요?',40:'이번엔 손이 갈 곳부터 정해요',41:'팔 길이를 그대로 유지해요',42:'목표에 맞춰 두 관절을 돌려요',43:'끝에서 거꾸로 푸는 역운동학',
44:'어깨를 중심으로 위팔 길이만큼',45:'손목에서 팔꿈치까지도 재 봐요',46:'두 원이 만나는 곳을 찾아보세요',47:'팔꿈치가 아래로 오게 하려면?',48:'아래쪽 점에 팔꿈치를 놓아요',49:'무릎도 꺾일 방향을 정해 줘요',
52:'마지막에 한 번에 맞추면?',53:'닿기 한 장 전',54:'바로 다음 장에서 8 cm 이동',55:'이번엔 오른쪽을 보세요',56:'떠나기 전에 도착할 곳을 정해요',57:'움직일 때 조금씩 맞춰요',58:'잡으면 그 자리에 고정해요',59:'같은 칸에 부드럽게 도착했어요',
60:'키를 더 줄이면 닿을까요?',61:'두 원이 떨어져 있어요',62:'발은 그대로, 몸만 조금 더 위로',63:'다시 만나는 두 원',
66:'빠르게 내려가고 싶다면?',67:'한 손씩 기둥으로 옮겨요',68:'양손으로 잡고 발을 떼요',69:'기둥을 따라 아래로 미끄러져요'}
assert instructions.keys()==TICKS.keys()

def notes(s):
 i=s['id'];v=s['view']
 if v==1:return ('왼쪽  ·  맞음','오른쪽  ·  틈') if i>3 else ('처음 사다리','옮긴 사다리')
 if v==2:return ('한 칸 30 cm','두 칸 60 cm') if i>9 else ('처음 잡은 칸','다음 목표')
 if v==3:return ('철제' if i==13 else '페인트','간격 유지')
 if v==4:return ('손 60 cm','목표 68 cm') if i>=22 else ('같은 동작','간격 변경')
 if v==5:return ('왼쪽  ·  축소','오른쪽  ·  원래 키') if i>=25 else ('출발 지점','한 칸 30 cm')
 if v==6:return ('손이 멎은 곳','잡을 가로대')
 if v==7:return ('관절 먼저','손은 결과') if i<=38 else ('목표 먼저','관절은 결과')
 if v==8:return ('위팔 길이','아래팔 길이') if i<=45 else ('두 후보','아래쪽 선택') if i!=49 else ('허벅지','무릎 방향')
 if v==9:return ('끝에서 한 번','이동 중 나눠서')
 if v==10:return ('고정한 발','몸을 올림'if i>=62 else '짧아진 팔')
 return ('자체 시연','기둥 타기')

def xy(row,key):
 return tuple(round(float(row[key+axis])*902/1080)for axis in 'XY')

def stroke(d,pts,c,width=6):
 d.line(pts,fill=ink,width=width+5,joint='curve')
 d.line(pts,fill=c,width=width,joint='curve')

def dot(d,q,r,c,full=False):
 x,y=q
 d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),outline=ink,width=9)
 d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=5,fill=c if full else None)

def ruler(d,x,yt,yb,word):
 stroke(d,[(x,yt),(x,yb)],white,4)
 for y in [yt,yb]:stroke(d,[(x-12,y),(x+12,y)],white,4)
 tag(d,x-95,(yt+yb)//2,word,gold,36)

def circle(d,pt,r,ratio,color,progress=1):
 count=max(1,math.ceil(112*progress))
 a=[k*math.tau*progress/count for k in range(count+1)]
 stroke(d,[(pt[0]+round(math.cos(t)*r*ratio),pt[1]+round(math.sin(t)*r))for t in a],color,5)
def guides(d,row,s):
 i=s['id'];v=s['view'];second=row['panel']=='1'
 p=s['second'] if second else s['actor']
 grip=xy(row,'grip');target=xy(row,'target')
 a,b,c=[xy(row,k) for k in ('shoulder','elbow','wrist')]
 ankle,knee,hip=[xy(row,k)for k in ('ankle','knee','hip')]
 x,y=target
 bottom=xy(row,'start')[1]
 unit=902/float(row['width'])
 if v in (1,5,9):
  dot(d,grip,22,cyan)
  if i not in (3,24,25,26,52,55) or s['progress']>.55:
   stroke(d,[(x-59,y),(x-24,y)],gold,6)
   if abs(y-grip[1])<6:dot(d,target,11,mint,True)
  if i in (4,5,27,28,53,54,58,59):
   diff=round((p['target']-p['grip'][1])*1000)
   if not second or v!=9 or i>=58:
    shown={80:'8 cm 아래',72:'7.2 cm 아래',0:'도착'}.get(diff,'약 8 cm 아래')
    if i in (4,5):shown='빈틈' if second else '도착'
    tag(d,676 if second else 225,738,shown,mint if diff==0 else orange,40)
  if i in (56,57) and second:dot(d,target,16,gold)
  return
 if v in (2,3,4):
  dot(d,grip,22,mint)
  stroke(d,[(x+20,y),(x+83,y)],gold,6)
  if i>=9:
   span=(p['target']-1.10)
   mid=round((bottom+y)/2)
   if i in (9,13,14,15,16,19,20):
    ruler(d,296,y,mid,f"{p['gap']*100:.0f} cm")
   elif i in (10,11,12,21,22,23):
    ruler(d,280,y,bottom,f"{span*100:.0f} cm")
    for yy in [y,mid,bottom]:
     stroke(d,[(301,yy),(343,yy)],gold,4)
    if i in (21,22,23):
     xx=712
     stroke(d,[(xx,bottom),(xx,grip[1])],mint)
     for yy in [bottom,grip[1]]:stroke(d,[(xx-14,yy),(xx+14,yy)],mint)
     tag(d,789,round((grip[1]+bottom)/2),f"{round((p['grip'][1]-1.10)*100)} cm",mint,31)
     if i==23:
      stroke(d,[(xx,y),(xx,grip[1])],orange,8)
      stroke(d,[(xx-20,y),(xx+20,y)],orange)
      tag(d,792,178,'8 cm',orange,38)
  return
 if v==6:
  dot(d,grip,25,cyan)
  if i==32:
   for k in range(3):dot(d,(x-71,y+round(unit*p['gap']*k)),14,white)
  if i>=33:
   stroke(d,[(x-98,y),(x-24,y)],gold)
   dot(d,target,19,gold,i>=34)
   tag(d,257,y-52,'여기가 목표' if i>=34 else '가장 가까운 칸',gold,36)
  if i==36:dot(d,b,21,orange)
  return
 if v==11:
  if i==66 or i==67:
   dot(d,grip,18,cyan)
   dot(d,xy(row,'farHand'),17,mint)
  elif i==68:
   dot(d,ankle,18,cyan)
   dot(d,xy(row,'farAnkle'),17,mint)
  else:
   yy=ankle[1]
   stroke(d,[(244,330),(244,yy)],cyan)
   stroke(d,[(225,yy-21),(244,yy),(263,yy-21)],cyan)
   if p['landing']:stroke(d,[(379,808),(523,808)],gold,6)
  return
 if i==49:
  stroke(d,[hip,knee,ankle],cyan,7)
  dot(d,knee,14,gold,True)
  stroke(d,[(knee[0]+24,knee[1]),(knee[0]+107,knee[1])],gold)
  stroke(d,[(knee[0]+89,knee[1]-14),(knee[0]+107,knee[1]),(knee[0]+89,knee[1]+14)],gold)
  return
 if v==10:
  dot(d,ankle,18,mint)
  if i>=62:
   stroke(d,[(339,682),(339,533)],mint)
   stroke(d,[(321,553),(339,533),(357,553)],mint)
   tag(d,180,626,f"몸 +{round(p['body']*100)} cm",mint)
  goal=xy(row,'goal')
  dot(d,goal,13,gold)
 else:goal=c
 if v in (8,10):
  r1,r2=lengths('R')[:2];ratio=math.cos(math.radians(float(row['yaw'])))
  circle(d,a,unit*r1*p['size'],ratio,cyan,s['progress']if i==44 else 1.)
  if i>=45:circle(d,goal,unit*r2*p['size'],ratio,gold,s['progress']if i==45 else 1.)
 if i<44 or i>=48:
  stroke(d,[a,b],cyan,7);stroke(d,[b,c],gold,7)
  dot(d,b,13,mint,True)
 if 46<=i<=48:
  dot(d,xy(row,'other'),14,white)
  dot(d,b,14,mint,i==48)
 if i>=40 and i<=43:
  dot(d,target,17,gold)
  stroke(d,[c,grip],white,4)
 if i==61:
  stroke(d,[c,goal],orange,6)
  tag(d,182,600,'아직 못 닿아요',orange)
 dot(d,a,12,cyan,True)
 dot(d,c,10,white,True)

def inset(im,d,row,s):
 i=s['id']
 if i in (22,23):
  x,y=xy(row,'target')
  crop=im.crop((x-56,y-30,x+56,y+58)).resize((280,220),Image.Resampling.LANCZOS)
  im.paste(crop,(39,529))
  d.rectangle((39,529,318,748),outline=gold,width=3)
  tag(d,179,779,'손 위치 확대',gold,31)
 elif i in (4,5,27,28,58,59) or (i in (53,54) and row['panel']=='-1'):
  x,y=xy(row,'target')
  col=473 if row['panel']=='1' else 22
  tile=im.crop((x-40,y-32,x+40,y+54)).resize((160,172),Image.Resampling.LANCZOS)
  im.paste(tile,(col,137))
  d.rectangle((col,137,col+159,308),outline=white,width=3)
  tag(d,col+80,338,'손 확대',white,28)
 elif s['view']==10:
  # Compare the two possible elbow loci in the arm plane, without foreshortening.
  p=s['actor'];sx,sy=p['nearArm'][:2];gx,gy=p['goal']
  def flat(x,y):
   return (round(161+(x-(gx+sx)*.5)*435),round(292-(y-(gy+sy)*.5)*435))
  start,end=flat(sx,sy),flat(gx,gy)
  r1,r2=lengths('R')[:2]
  d.rounded_rectangle((9,91,314,510),radius=18,fill=ink,outline='#315574',width=3)
  circle(d,start,r1*435*p['size'],1,cyan)
  circle(d,end,r2*435*p['size'],1,gold)
  dot(d,start,9,cyan,True)
  dot(d,end,9,gold,True)
  if p['miss']<1e-6:
   for hinge in [p['nearArm'][2:4],p['otherElbow']]:
    dot(d,flat(*hinge),10,mint,True)
  tag(d,155,545,'팔 옆면 확대',white,32)

def panel(folder,index,s):
 rows=trace(folder)[index]
 assert [int(z['panel'])for z in rows]==([-1,1] if s['paired'] else [0])
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im);i=s['id']
 for row in rows:
  assert int(row['id'])==i and int(row['tick'])==s['tick']
  inset(im,d,row,s)
  guides(d,row,s)
 if s['paired']:d.line((451,85,451,816),fill='#425668',width=3)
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
