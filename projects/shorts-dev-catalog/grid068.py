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



from score068 import pose,TICKS,VIEWS,SWAPS,COINS,WORK,POST,smooth
instructions={
3:'축제장에 풍선이 몇 개 있죠?',4:'네 줄에 네 개씩',5:'불이 켜진 풍선만 세 보세요',6:'동전을 하나씩 던지면?',
9:'풍선 하나가 빠졌어요',10:'잠깐, 빠지기 전으로 돌아갈게요',11:'풍선마다 다른 이름표',12:'아래 칸에 이름을 적어요',
13:'6번이 나가요',14:'여섯째 칸이 비었어요',15:'뒤의 열 칸을 다 옮길까요?',16:'순서가 중요하지 않다면',17:'맨 끝의 16번만 옮겨요',
18:'여섯째 칸에 누가 있죠?',19:'16번 풍선은 제자리예요',20:'15개를 두 무리로 나누면?',21:'새 풍선에 17번을 달아요',22:'여기서 명단을 고정해요',
25:'이제 하나씩 던져 볼게요',26:'앞면이면 노란불',27:'매번 앞면이 나올 확률은 절반',28:'한 개가 더 켜졌어요',29:'직전에 앞면이 나와도',30:'뒷면이 더 잘 나올까요?',
31:'다음 한 번도 반반이에요',32:'4,096칸에 한 번씩 던져요',33:'노란 칸을 세어 보세요',34:'반보다 11개 모자라요',
37:'먼저 섞고 앞에서 여덟 칸',38:'아직 안 정한 맨 끝 칸과',39:'남은 칸 중 하나를 골라요',40:'두 칸의 이름을 바꿔요',41:'앞의 여덟 칸만 켜요',
42:'여기선 교환 한 번에 한 칸',43:'실제로 바꾼 횟수예요',44:'한 장을 그릴 시간이 정해져요',45:'그 안에 끝내지 못한다면?',46:'미리 섞어 뒀더라도',47:'명단이 달라지면 다시 계산해요',
50:'이제는 칸에 순위를 매겨요',51:'한 줄을 네 줄로 접어요',52:'왼쪽 위가 0행 0열',53:'주황색 다섯째 칸을 따라가요',
54:'먼저 행과 열을 바꿔요',55:'첫 줄의 두 번째로 왔죠?',56:'첫 줄 전체를 오른쪽 한 칸',57:'맨 끝의 13이 맨 앞으로',58:'주황색은 0행 2열로',59:'나머지 줄도 각자 정한 만큼',
60:'같은 줄은 같은 거리만큼',61:'겹치는 번호가 없죠?',62:'밀었던 만큼 반대로',63:'행과 열도 되돌려요',64:'페이스텔 구조를 쓴 예예요',
65:'바꾸고 밀기를 네 번',66:'주황색 다섯째 칸은 어디로?',67:'한 줄에 네 칸씩 세면',68:'순위 0부터 7까지',69:'하나도 겹치지 않아요',
72:'풍선이 구불구불 놓여도',73:'명단의 위치는 그대로예요',74:'각 칸에서 순위를 계산해요',
75:'이번엔 동전 딱 한 개',76:'두 무리 중 한쪽을 켜요',77:'한 풍선이 뽑힐 기회는 절반',78:'가능한 조합은 두 가지뿐',
79:'4,096개를 딱 반으로',80:'순위가 낮은 쪽만 켜면?',81:'정확히 절반이에요',82:'반대쪽을 켜도 정확히 절반!'
}
assert set(instructions)==set(TICKS)


def group(s):
 return '뒷면' if s['flip'] else '앞면'

def notes(s):
 v=s['view']; i=s['id']; t=s['progress']
 lamps=sum(s['lit'])
 if v==1:return '풍선 16개',f'불 켠 수 {lamps} / 8'
 if v==2:return '풍선의 이름표',f"명단에 {sum(bool(k) for k in s['slots'])}개" if i==12 else '빠지기 전과 비교'
 if v==3:return '명단의 여섯째 칸','16번으로 채움' if s['slots'][5]==16 else ('빈칸' if not s['slots'][5] else '6번')
 if v==4:return '이름과 위치 구별','16개 준비' if s['slots'][15] else '15개 남음'
 if v==5:return '각자 동전 한 개', f'불 켠 수 {lamps}개'
 if i==31:return '앞면 50%', '뒷면 50%'
 if v in (6,15):return f"확인 {s['active']:,}개", f"노란 칸 {s['count']:,}개"
 if v==7:return f"교환 {s['turns']}번",f'불 켠 수 {lamps}개' if i==41 else '앞 여덟 칸을 선택'
 if v==8:
  if i<=43:return '명단 4,096칸',f"교환 {s['turns']:,}번"
  if i<=45:return '예시 시간표','다음 장 지연' if i==45 and t>.45 else '한 장 그릴 시간'
  return '이전 명단','새 명단' if i==47 else '미리 계산'
 if v in (9,10,11,12):
  r,c=s['tiles'][8:10]
  c=c%4
  label=f'{round(r)}행 {round(c)}열' if abs(r-round(r))+abs(c-round(c))<.01 else '이동 중'
  if i in (50,51):return '주황색은 다섯째', '칸 번호와 순위'
  if 65<=i<=66:return f"완료 {int(s['phase'])} / 4회",label
  if i==67:return '1행 3열','1 × 4 + 3 = 7'
  if i>=68:return '순위 0 ~ 7',f'불 켠 수 {lamps}개'
  return '다섯째 칸의 위치',label
 if v==13:return '앞 절반의 순위',f'불 켠 수 {lamps}개'
 if v==14:return group(s)+(' · 8 ~ 15' if s['flip'] else ' · 0 ~ 7'),f'불 켠 수 {lamps}개'
 raise ValueError(v)

def pos(row,k):
 return tuple(round(float(row[f'b{k}{axis}'])*902/1080) for axis in 'XY')


def center(k):return 46+54*k
def highlight(d,x,y,r,colour=gold):
 d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=9)
 d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline=colour,width=5)
def tokens(d,s):
 i=s['id'];v=s['view'];t=s['progress']
 if i<11:return
 shift=None
 if v==7 and s['turns'] and i<=40:shift=SWAPS[s['turns']-1]
 if i==38:shift=(15,)
 if i==39:shift=SWAPS[0]
 if v==5:
  amt=min(16,int((i-25+t)*4))
  if amt:
   word='앞면 · 켜기' if COINS[amt-1] else '뒷면 · 끄기'
   tag(d,451,128,f'{amt}번째   {word}',gold if COINS[amt-1] else white,35,515)
 if v==3 and i==15:
  for k in range(6,16):
   x=center(k);y=718
   d.polygon([(x-15,y),(x+6,y-12),(x+6,y+12)],fill=orange)
  tag(d,451,124,'열 칸을 한 칸씩 당기는 대신…',white,33,620)
 if v in (13,14):
  if i>=74:d.rounded_rectangle((12,694,889,741),9,fill=ink)
  for k,r in enumerate(s['rank']):
   x=center(k)
   if v==13 and i<74:continue
   if v==13 and k>=int(t*16):continue
   say(d,x,720,str(r),gold if (r<8)!=s['flip'] else white,31,51)
  tag(d,451,122,'아래 두 줄은 순위와 이름표' if i>=74 else '아래 한 줄은 명단',mint,34,672)
 for k,value in enumerate(s['slots']):
  x=center(k);y=774
  yes=value>0 and s['lit'][s['labels'].index(value)]==1
  hue=gold if yes else '#243f58'
  edge='#597a93'
  if i in range(13,21) and k==5:edge=gold if value else orange
  if shift and k in shift:edge=orange
  if (i==17 and k in (5,15)) or (i==21 and k==15) or (18<=i<=19 and k==5):edge=mint
  if v==5 and amt==k+1:edge=mint
  if i==41 and k<8:edge=mint
  d.rounded_rectangle((x-25,y-30,x+25,y+30),7,fill=hue,outline=edge,width=4)
  if value and not (i==17 and k==15 and t>0):
   say(d,x,y,str(value),ink if yes else white,34,48)
  if not value and k==5 and i>=13:say(d,x,y,'×',orange,36,50)
 if i==17 and 0<t<1:
  x=round(center(15)-540*smooth(t));y=round(774-65*math.sin(math.pi*t))
  d.rounded_rectangle((x-26,y-26,x+26,y+26),9,fill=mint)
  say(d,x,y,'16',ink,34,48)
 if v==7 and 37<=i<=41:
  x2=center(7)+23
  d.line([(22,716),(x2,716)],gold,6)
  d.line([(22,709),(22,729)],gold,6);d.line([(x2,709),(x2,729)],gold,6)
  if i in (38,39,40):
   tag(d,451,122,'첫 교환은 16번째와 13번째 칸' if i<40 else f'실제 교환 {s["turns"]}회',gold,34,643)
def rack(d,row,s):
 i=s['id'];t=s['progress']
 for k,tagid in enumerate(s['labels']):
  x,y=pos(row,k)
  size=s['coords'][k*4+3]
  if i==9 and tagid==6 and size>.06:highlight(d,x,y,53,orange)
  if 13<=i<=17 and k==5 and size<.01:
   empty=round(451-83*902/1080*((.17-1.05)*math.cos(math.radians(62))+1.075*math.sin(math.radians(62))))
   highlight(d,x,empty,33,orange)
   say(d,x,empty,'×',white,35)
  if (i in (17,18,19) and tagid==16 or i==21 and tagid==17 and size>.5 or i==13 and tagid==6 and size>.25):
   highlight(d,x,y,54,mint)
  if i>=11 and size>.58 and (i!=11 or k<int(16*t)):
   hot=s['lit'][k] or tagid==17 and s['view']==4
   color=ink if hot else white
   f=face(39);num=str(tagid)
   d.text((x,y+1),num,font=f,fill=color,stroke_width=2,stroke_fill=gold if hot and s['lit'][k] else mint if hot else ink,anchor='mm')
 tokens(d,s)


def matrix(d,row,s):
 i=s['id'];t=s['progress']
 # Use the Unity tile centres. Suppress other numerals while tiles cross.
 points=[pos(row,k)for k in range(16)]
 focus=points[4]
 moving=i in (51,54,56,59,62,63,65,66)and 0<t<1
 if i>=52:
  for k in range(4):
   say(d,round(451+(k-1.5)*148),132,str(k),mint,36)
   say(d,121,round(462+(k-1.5)*142),str(k),mint,36)
  say(d,121,132,'행 / 열',white,29)
 for k,(x,y) in enumerate(points):
  if k==4:continue
  if (i!=51 or t>.015) and moving and any(j!=k and math.dist((x,y),p)<75 for j,p in enumerate(points)):continue
  show=int(8*t) if i==68 else 8 if i==69 else 0
  yes=s['rank'][k]<show
  text=str(k+1)
  say(d,x,y,text,ink if yes else white,30 if i==50 or i==51 and t<.3 else 38,71)
 x,y=focus
 highlight(d,x,y,23 if i==50 or i==51 and t<.4 else 39 if i==51 else 50)
 say(d,x,y,'5',ink,31 if i<=51 else 41,63)
 if i==57:
  # Show the last tile that wrapped to the first column.
  a,b=points[12];highlight(d,a,b,48,mint)
  d.line((670,178,227,178),mint,5);d.polygon([(210,178),(236,165),(236,191)],fill=mint)
  d.line((227,178,227,191),mint,5)
 if i in (50,51):line='숫자는 명단의 칸 번호예요'
 elif i in (56,57,58,59):line='0행은 오른쪽으로 한 칸'
 elif i in (62,63,64):line='반대로 하면 처음으로'
 elif i in (67,68,69):line='숫자는 원래 칸, 자리가 새 순위'
 else:line='5는 명단에서 다섯 번째 칸'
 tag(d,451,782,line,mint,35,815)
def crowd(d,row,s):
 v=s['view'];i=s['id'];t=s['progress']
 if i==31:
  # The voice answers the previous toss before moving to the large trial.
  assert not s['active']
  tag(d,451,158,'앞면이 막 나왔어도',mint,38,790)
  box=(238,238,664,664)
  d.pieslice(box,90,270,fill=gold)
  d.pieslice(box,-90,90,fill=mint)
  d.line((451,238,451,664),ink,5)
  for x,side in ((351,'앞면'),(551,'뒷면')):
   say(d,x,415,side,ink,44,170)
   say(d,x,486,'50%',ink,52,175)
  return
 if v==6:words=['각자 던지기','목표 2,048개']
 elif v==15:words=['순위로 두 무리 만들기','뒷면 · 2,048 ~ 4,095' if s['flip'] else '앞면 · 0 ~ 2,047']
 else:words=['4,095번 선택','제자리 제외 4,085번 교환']
 if v!=8 or i<=43:
  tag(d,451,122,words[0],mint,35,790)
  tag(d,451,771,words[1],gold,37,795)
 elif i in (44,45):
  tag(d,451,124,'시간을 넘긴 경우를 그린 예시',mint,34,695)
  d.rounded_rectangle((105,717,798,793),14,fill=ink)
  end=round(124+650*(.6*t if i==44 else .6+.4*t))
  d.rectangle((124,742,min(end,629),765),fill=mint)
  if end>629:d.rectangle((629,742,end,765),fill=orange)
  d.line((629,719,629,791),white,5)
 else:
  tag(d,451,124,'교환 수와 처리 시간은 달라요',mint,34,735)
  tag(d,451,775,'4,096칸으로 계산해 둠' if i==46 else '두 개가 더 들어오면  4,098칸',gold,34,747)

def guides(d,row,s):
 if s['mode']=='rack':rack(d,row,s)
 elif s['mode'] in ('many','work'):crowd(d,row,s)
 else:matrix(d,row,s)

def panel(folder,index,s):
 r,=trace(folder)[index]
 i=s['id']
 assert int(r['id'])==i and int(r['tick'])==s['tick'] and int(r['view'])==s['view']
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
