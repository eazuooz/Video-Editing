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



from score074 import pose,TICKS,VIEWS,SCENES,STAR,CUT
sequences=[
['별 모양 케이크를 보세요','겉은 꽉 차 보이죠?','위쪽을 들어 보면','두 입구에 면이 없어요'],
['높이를 정해 두면','미리 나눈 곳에서만 맞아요'],
['직접 고른 높이','그때 새 면을 만들어요','얇은 판을 밀어 볼게요','평면의 일부만 그렸어요'],
['옆면을 가까이 보면','삼각형 두 개가 한 쌍','겉면만 덮여 있어요','한 장을 떼어 볼까요?'],
['판보다 위에 있는 점','판 아래로 한 점이 내려가요','전부 위에 있는 경우','하나만 아래에 있다면?'],
['점 세 개 중 하나는 아래','판이 두 변을 지나가요','만나는 곳에 점 두 개','두 점을 이어요','아래에 남은 삼각형','위에는 네모가 남아요','네모를 한 번 더 나누면','삼각형이 모두 세 개'],
['점 두 개는 어디에 찍죠?','아래 끝에서 한 칸','위 끝에서 세 칸','모두 네 칸 중 한 칸','변을 따라 4분의 1만큼'],
['비스듬히 그은 줄무늬','가운데 무늬를 가져오면','줄무늬가 꺾입니다','무늬를 읽는 위치도','똑같이 4분의 1로'],
['빛을 받는 방향','각 점의 법선','두 방향을 같은 비율로 섞어요','화살표 끝을 원까지 늘려요','방향은 같고 길이는 1'],
['구멍이 왜 생겼을까요?','아직 옆면만 잘랐어요','아래쪽을 위에서 보면','잘린 가장자리를 따라가요','처음 점에서 다시 만나요'],
['모퉁이는 모두 열 개','세 점씩 이어 보죠','위쪽 끝을 먼저 덮으면','다른 꼭짓점이 안에 있어요','빈 홈이 막혔어요'],
['튀어나온 모서리부터','안에 다른 점이 없는 곳','왼쪽 끝은 어때요?','삼각형으로 한 곳을 덮으면','남은 점은 아홉 개','같은 방법으로 하나씩'],
['마지막 세 점까지 이어 봐요','큰 삼각형 여덟 개','귀처럼 튀어나온 곳부터','하나씩 떼는 이어 클리핑'],
['모서리 사이에도 점이 있어요','노란 점을 향해 한 번 더','옆면과 점이 맞아요','아래 조각은 위로','위 조각은 아래로 덮어요'],
['겉과 똑같은 줄무늬','안쪽에만 빵 무늬','어디가 잘렸는지 보이죠?'],
['부딪힐 모양도 달라져야 해요','그대로 남겨 둔 옛 모양','공이 허공에서 멈춰요','위아래를 따로 감싸면','빈틈으로 지나갑니다'],
['팽팽하게 한 덩어리로 감싸면','별의 홈까지 막힙니다','홈을 비우려면?','여덟 조각을 따로 감싸요'],
['잘려서 벌어진 두 입구','양쪽을 새 면으로 덮었어요']]
titles={i:title for (a,b),seq in zip(SCENES,sequences,strict=True)for i,title in zip(range(a,b+1),seq,strict=True)}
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
 i=s['id'];v=s['view'];t=s['progress'];values=s['stats']
 def at(x,y,z=0):return project(s,(x,y,z))
 def mark(a,b,label,color):
  d.line([a,b],ink,9)
  leader(d,a,b,color)
  tag(d,*a,label,color,35)
 if v==1:
  if i==6:mark((701,665),at(.20,.28,-.05),'빈 곳',gold)
  return '겉에 있는 면','잘린 안쪽' if i>4 else '별 케이크'
 if v==2:return '새 높이' if i==8 else '같은 높이','미리 자른 곳'
 if v==3:return '노란 선','자를 위치' if i<13 else '얇은 판'
 if v==4:return '옆면의 그물','삼각형 한 장' if i>=18 else '삼각형'
 if v in (5,6):
  if i<29:
   for x,y in [(-1.05,1.14),(1.05,1.14),(-1.05,-.94)]:
    px,py=at(x,y)
    below=y<0 and s['flags']
    tag(d,px-54 if x<0 else px+54,py,'음' if below else '양',orange if below else mint,44)
  if i in (29,30,31,32):
   mark((405,714),at(-.86,-.57),'하나',gold)
   if i>=30:tag(d,410,223,'네모'if i==30 else '둘' if i==32 or t>.64 else '나누는 중',white,38)
  if v==5:return '위는 양수','아래는 음수'
  return ('판 위의 점 두 개','아래 한 개') if i<=28 else ('위에 두 개'if i>=31 else '남은 네모','아래 한 개')
 if v==7:
  if i>=34:tag(d,94,549,'1칸',orange,33)
  if i>=35:tag(d,94,314,'3칸',mint,33)
  if i>=36:tag(d,610,570,'1 ÷ 4 = 0.25',gold,42)
  return '아래부터','네 칸 중 한 칸'
 if v==8:
  if i>=39:
   mark((494,665),at(*s['marks']),'새 점',gold)
  return '변의 25%',{38:'원래 무늬',39:'가운데로',40:'무늬 50%',41:'무늬 위치',42:'무늬 25%'}[i]
 if v==9:
  if i>=45:
   tag(d,451,704,'길이  '+format(values[0],'.2f'),gold,37)
  return '두 방향','3 대 1로 섞기' if i>44 else '빛에 쓸 법선'
 if v==10:
  if i>=53 or i==52 and t>.82:
   mark((707,747),at(.44,-.84,.193),'보이는 바닥',cyan)
  return '한 바퀴','닫힌 경계' if i==54 else '열린 단면'
 if v==11:
  if i>=58:mark((712,182),at(0,.05,.53),'안에 든 점',gold)
  return '꼭짓점 열 개','안쪽 점 확인'
 if v==12:
  return '덮은 곳 '+str(values[0])+'개','남은 꼭짓점 '+str(values[1])+'개'
 if v==13:return '이어 클리핑','덮은 곳 '+str(values[0])+'개'
 if v==14:
  if i>=73:return '아래 조각','위 조각'
  return '사이에 점 열 개',f'삼각형 {values[0]}개'
 if v==15:return '겉의 줄무늬','같은 무늬'if i==77 else '안쪽 빵 무늬'
 if v in (16,17):
  x,y,z=s['marks']
  bx,by=at(x,y,z)
  if i in (82,84,86,88):
   for radius,tint,weight in ((27,ink,6),(24,gold,4)):
    d.ellipse((bx-radius,by-radius,bx+radius,by+radius),outline=tint,width=weight)
   if s['flags']:mark((684,693),at(x,y,z),'여기서 멈춤',orange)
   elif t>.88:mark((341,692),at(x,y,z),'통과',mint)
  if v==16:return ('예전 모양'if i<83 else '둘로 나눈 모양','조각 사이')
  return ('겉만 감싸기' if i<87 else '여덟 기둥','별의 홈')
 if v==18:
  label='열린 가장자리' if i==91 else '새로 만든 면'
  mark((750,706),at(.63,-.48,.34 if i==91 else .21),label,orange if i==91 else mint)
  return ('빈 곳 두 개','덮기 전')if i==91 else ('새로운 단면','양쪽 완성')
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
