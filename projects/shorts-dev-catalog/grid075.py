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



from score075 import pose,TICKS,VIEWS,SCENES,bay
sequences=[
['로봇이 도는 쪽을 보세요','바로 앞 정문을 두고','가까운 옆문도 지나','반대편까지 돌아가요'],
['막히면 뒤로 가라?','그런 명령은 없어요','어떻게 뒷문을 골랐을까요?'],
['어디에 둘까요?','창고 안 받침대에 상자 놓기','가능한 행동을 줘요','열기 → 진입 → 놓기'],
['아무 데나 놓으면?','창고 밖이면 배달 실패','실은 채 안에 있어야','놓으면 배달이 끝나요','시작 조건과 결과가 한 쌍'],
['끝난 모습부터 출발','마지막 동작을 거꾸로','배달 직전엔 짐을 들고','어디에 있어야 할까요?'],
['이미 짐을 실었어요','안으로 들어가야 해요','안에 들어갈 길은 세 곳'],
['닫힌 정문 앞에서','들어가려면 열린 문이 필요','문 열기를 앞에 붙여요','이제 순서대로','문 열기 → 진입 → 놓기'],
['후보가 여럿이라면?','에이 스타로 찾기','거꾸로 고른 행동의 비용','남은 준비에 드는 최소 예상','합이 작은 쪽부터 확인'],
['한 칸이 수고 한 점','버튼 하나면 한 점','정문 열기는 두 점','시작이 싸면 끝까지 쌀까요?','옆문으로 들어가려면 다섯 점','내려놓기 한 점 추가','옆문은 모두 일곱 점','정문 열고 들어가기','놓기까지 모두 다섯 점','뒷문으로는 아홉 점'],
['목표는 상자 배달','할 수 있는 일을 이어서','목표 지향 행동 계획','첫 글자를 따서 GOAP'],
['아는 정보로 비교하면','가장 적은 건 정문 다섯 점'],
['손잡이를 돌려 보니','정문이 잠겨 있네요','열린다는 예상이 빗나갔어요'],
['정문을 열 수 없어요','조건 하나를 바꿉니다','열 수 없는 문은','들어갈 수도 없어요'],
['다시 비용을 비교하면','일곱 점이 아홉 점보다 작아요','옆문 버튼을 꾹','셔터가 도중에 멈췄어요'],
['입구 높이는 120cm','상자 윗면은 160cm','40cm가 모자라요','남은 길은 뒷문','창고를 빙 돌아서','안쪽에 내려놓아요'],
['이미 쓴 손잡이 두 점','버튼에 한 점 더','돌아서 배달까지 아홉 점','쓴 비용은 모두 열두 점','목표는 그대로예요','알게 된 조건이 달라졌죠'],
['같은 셔터에서 다시 시작','한 점으로 할 수 있는 일','짐받이를 아래로 내려요','상자 윗면은 이제 100cm','이번엔 들어갈 수 있어요'],
['낮추고 → 들어가고 → 놓기','지금부터 일곱 점','이미 쓴 세 점까지 열 점'],
['입구가 99cm라면?','1cm 차이로 돌아가요','실패할 때 갈 곳 대신','할 수 있는 일을 주면','조건에 따라 길을 고릅니다']]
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
 def at(x,y,z):
  dx,dz=s['offset']
  return project(s,(x-dx,y,z-dz))
 def note(x,y,point,word,tint=gold):
  leader(d,(x,y),point,tint)
  tag(d,x,y,word,tint,32)
 if s['flags']:
  values=s['stats']
  if len(values)==3:
   for j,(door,value,color) in enumerate(zip(['정문','옆문','뒷문'],values,[cyan,orange,mint],strict=True)):
    z=1.72-j*1.68
    x,y=at(-2.65,.26,z)
    tag(d,88,y,door,color,31)
    if value and t>.55:tag(d,793,y,str(value)+'점',white,30)
   if i in (56,57):return '정문 5 < 옆문 7','뒷문은 9'
   return '왼쪽부터 더해요','한 칸 = 한 점'
  if v==8:
   name,cost,estimate=[('완료',0,1),('놓기',1,2),('진입과 놓기',3,2),('정문 열기까지',5,0)][0 if i<37 else i-36]
   tag(d,451,218,name,white)
   if t>.48:tag(d,451,650,f'{cost} + {estimate} = {cost+estimate}',gold)
   return '고른 행동의 비용','남은 준비 예상'
  if i in (91,92):
   tag(d,451,212,'2 + 1   |   1 + 5 + 1',gold,38)
   tag(d,451,664,'합계 10점',mint,39)
   return '이미 쓴 3점','남은 7점'
  tag(d,451,215,'2' if i==77 else '2 + 1' if i==78 else '2 + 1 + 9',gold,40)
  if t>.58:tag(d,451,651,'누적 '+str(values[0])+'점',mint)
  return '손잡이와 버튼','뒷문 배달'
 x,z,height,cz,door,opening,distance=s['stats']
 if i in (68,71,72,73,85,86,87,88,89,93):
  top=round(100*height)
  gap=round(100*opening)
  if i in (71,72,73,85,87,88,89,93):
   note(692,158,at(-2.45,opening,.39),f'입구 {gap}cm',orange)
  if i in (72,73,85,87,88,89,93):
   note(183,168,at(x,height,cz),f'전체 {top}cm',cyan)
   # Each ruler reaches from its own floor contact to the measured top.
   for px,pz,ceiling,off,col in [(x,cz,height,-121,cyan),(-2.45,.39,opening,118,orange)]:
    for yv in (0,ceiling):
     u,b=at(px,yv,pz)
     d.line((u+off-13,b,u+off+13,b),col,6)
    d.line((u+off,at(px,0,pz)[1],u+off,b),col,6)
   if i in (73,88,89,93):
    tag(d,451,747,f'{abs(top-gap)}cm '+('부족' if top>gap else '여유'),orange if top>gap else mint,38)
  return ('옆문 셔터','올라가는 중' if t<.98 else '도중에 멈춤') if i==68 else ('상자까지 포함','통과 가능' if top<=gap else '걸리는 높이')
 if i in (3,4,5,6,7,8,9,27,50,51,52,53,61,62,63,64,65,66,74,75,94,95,96,97):
  if i in (3,4,7,8,9,27,50,51,52,53,61,62,63,64,95,96):
   note(398,722,at(0,.48,-1),'정문 잠김' if 61<=i<=64 else '정문',orange if 61<=i<=64 else cyan)
  if i in (5,7,8,9,27,50,51,52,53,61,62,63,64,65,66,96):
   note(138,267,at(-2.45,.46,.39),'옆문',orange)
  if i in (6,7,8,9,27,50,51,52,53,61,62,63,64,65,66,74,75,94,95,96):
   note(714,148,at(1.3,.46,2),'뒷문',mint)
  if i in (65,66):return '옆문 7점','뒷문 9점'
  if 61<=i<=64:
   a,b=at(0,.61,-1.)
   for size,color in [(15,ink),(9,orange)]:
    for k in (-1,1):d.line((a-21,b-21*k,a+21,b+21*k),color,size)
   return '정문은 제외','남은 두 길'
  if i in (74,75,94):return '옆문 높이 부족','뒷문 선택'
  return '우리 배달 로봇','창고를 위에서'
 if i in (12,13,14,19,20,21,22,23,24,76):
  if i in (12,13,14,19,20,21,23,76):
   note(701,176,at(0,.31,bay.TRAY[1]),'목표 위치',mint)
  return ('완료부터 거꾸로','이전 상태') if i in (21,22,23,24) else ('창고 안','받침대 위에 놓기')
 if i in (58,59,60):
  note(722,180,at(.51,.87,-1.115),'손잡이',gold)
  return '열기 시도','잠김 확인' if i>=59 else '정문'
 if i in (30,31,32,33,34):return '열린 문이 필요','열기 → 진입'
 if i in (16,17):
  note(172,677,at(x,.2,z),'아직 밖',orange)
  return '현재 위치 · 밖','필요한 위치 · 안'
 if i in (15,18,25,26):return '상자 운반','창고 안으로'
 if i==67:
  a,b=at(-3.7,.57,1.15)
  note(180,146,(a,b),'버튼',mint)
  if t>.85:d.ellipse((a-22,b-22,a+22,b+22),outline=mint,width=5)
  return '버튼까지 이동' if t<.86 else '버튼 도착','옆문'
 if i==90:return '낮춘 상자','옆문으로'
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
