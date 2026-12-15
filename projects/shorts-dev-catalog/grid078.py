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



from score078 import pose, TICKS, VIEWS, project
labels={}
for line in """3 위에서 치즈를 찾아보세요|왼쪽은 쥐|오른쪽은 치즈
4 시점을 쥐의 눈높이까지 내리면|위에서|옆에서
5 쥐에게도 보일까요?|쥐의 눈|앞을 막는 상자
6 같은 자리에 불을 켜 볼게요|쥐가 있던 자리|전등으로 교체
7 이번엔 빛이 막혔어요|전등에서 본 모습|치즈는 그늘
8 시야와 그림자의 공통점은?|쥐의 눈|전등의 빛
11 어디까지 보일까요?|내려다본 실험실|쥐의 방향
12 우선 위에서 그려 보죠|한 높이에서|옆으로 펼쳐요
13 눈에서 출발하는 선|시작점|쥐의 눈
14 보는 방향마다 선을 그어요|같은 높이|여러 방향
15 높은 벽을 세우면|벽 옆은 통과|정면은 막힘
16 벽까지 닿은 선은 여기까지|시작점은 눈|끝점은 벽
17 끝점을 순서대로 이어 보죠|하늘색 선|보이는 경계
18 벽 뒤까지 닿는 선은 없죠|선 안은 보임|벽 뒤는 가려짐
19 높은 벽을 빼 볼게요|막힌 선이|다시 길어짐
20 이번엔 상자가 낮아요|벽을 치운 뒤|더 낮은 장애물
21 선은 상자 너머까지 가요|위에서 본 선|통과
22 정말 치즈가 보일까요?|선은 통과|치즈는 어디에?
23 같은 장면을 옆에서 보면|위에서|옆에서
24 선은 눈높이로만 지나가요|수평 방향|상자 위를 통과
25 찾아야 할 건 아래에 있어요|초록 선은 높고|치즈는 낮아요
26 치즈 쪽으로 시선을 내리면|눈높이는 통과|아래쪽은 막힘
29 어느 높이까지 보일까요?|좌우 방향|위아래 방향
30 위아래도 함께 봐요|상자가 가린 곳|그 너머는?
31 아래 화면이 쥐의 시야예요|쥐가 보는 것|주황색 상자
32 눈앞에 투명한 판을 세워요|눈과 상자 사이|투명한 판
33 판을 여러 칸으로 나누면|칸 크기는 확대|방향마다 한 칸
34 칸마다 먼저 닿는 곳이 달라요|가운데 칸부터|왼쪽 칸까지
35 가운데 칸은 상자가 먼저|가운데 칸|상자
36 왼쪽 칸은 상자 옆으로|왼쪽 칸|바닥
37 옆으로 이동한 만큼은 빼고|앞으로만 측정|단위는 한 걸음
38 칸에 첫 표면까지의 깊이를 적죠|앞으로 8걸음|앞으로 3걸음
39 앞으로 잰 거리가 깊이예요|바닥까지 8|상자까지 3
40 가까운 곳은 밝게|밝은 상자|앞으로 3걸음
41 먼 곳은 어둡게|어두운 바닥|앞으로 8걸음
42 깊이를 밝기로 바꾼 지도|어두우면 멂|밝으면 가까움
45 이번엔 점 하나만 따라가요|위에서 고른 점|치즈 앞면
46 쥐에게 이 점이 보일까요?|보일까요?|가려질까요?
47 노란 점을 기억하세요|시선의 목표|치즈의 한 점
48 점에서 눈까지 실을 연결해요|노란 점에서|눈으로
49 막힌 곳도 지나가는 가상의 실|실이 지나는 곳|하늘색 판
50 실이 판을 지나는 칸을 찾고|판을 지난 실|아래의 같은 칸
51 이 칸에 적힌 숫자는 얼마죠?|지도의 숫자|앞으로 3걸음
52 처음 만난 건 상자예요|처음 닿은 곳|3걸음
53 노란 점은 두 배 거리예요|상자 3걸음|노란 점 6걸음
54 한 칸에 겹쳐 있는 두 점|먼저 만난 3|더 멀리 있는 6
55 더 먼 쪽은 볼 수 없어요|3보다 먼 6|상자에 가려짐
58 상자는 움직이지 않아요|고정한 상자|쥐의 눈만 이동
59 눈을 조금씩 올려 볼게요|점점 높아지는 눈|같은 노란 점
60 앞 모서리를 넘긴 순간|앞쪽은 통과|윗면에 닿음
61 꼭대기가 보여도 점은 가려져요|치즈 윗부분|점은 아직 뒤에
62 상자에는 두께가 있거든요|앞 끝에서|뒤 끝까지
63 뒤쪽 끝까지 넘어서면|높이를 더 올려요|첫 표면이 바뀜
64 이번엔 치즈가 먼저예요|첫 표면은 치즈|노란 점이 보여요
65 두 깊이가 같으면 보이죠|지도 6걸음|노란 점 6걸음
66 바로 아래로 선을 하나 더|노란 점은 치즈|파란 점은 바닥
67 바닥의 파란 점도 보일까요?|두 점의 차이|바닥은 더 낮아요
68 바닥 쪽은 아직 막혀요|치즈는 보임|바닥은 가려짐
69 같은 자리에 전등을 놓으면|눈 대신 빛|같은 방향
70 높이도 그대로예요|높이 2.40|위치 고정
71 치즈 앞면까지 빛이 닿아요|노란 점|빛이 닿음
72 바닥 쪽은 빛이 막혀요|파란 점|아직 그늘
73 전등을 올리면 그늘이 줄어요|줄어드는 그늘|그림자의 끝
74 파란 점까지 밝아졌어요|노란 점도|파란 점도 밝아요
75 아래는 빛이 본 깊이예요|전등에서 측정|가장 가까운 면
76 빛이 본 깊이를 담은 그림자 맵|깊이를 비교해요|빛일까 그늘일까
79 방에서 보던 변화의 원리|게임은 관찰|실험은 별도 모형
80 쥐와 치즈로 비교한 두 시점|우리 시점|쥐의 시점
81 눈에서 가장 먼저 만난 표면은?|출발점은 눈|앞을 막는 상자
82 눈이 볼 수 있는 곳을 알죠|상자는 보이고|점은 가려져요
83 같은 질문을 빛에서 하면?|출발점은 전등|가려지면 그늘
84 빛이 닿을 곳도 알 수 있어요|눈으로 보면 시야|빛으로 보면 그림자""".splitlines():
 key,rest=line.split(' ',1)
 labels[int(key)]=rest.split('|')
titles={k:words[0] for k,words in labels.items()}
assert titles.keys()==VIEWS.keys() and all(len(w)==3 for w in labels.values())

def xy(s,p):
 return tuple(round(x*902/1080) for x in project(s,p))

def ring(d,p,col,u,r=26):
 x,y=p
 a=round(r+5*math.sin(u*math.pi))
 for outline,sz,k in ((ink,10,0),(col,5,2)):
  t=a-k
  d.ellipse((x-t,y-t,x+t,y+t),outline=outline,width=sz)

def point(d,p,q,t,col):
 x,y=[round(a+(b-a)*t) for a,b in zip(p,q)]
 d.ellipse((x-11,y-11,x+11,y+11),fill=col,outline=ink,width=3)

def cell(d,x,y,col,label=None):
 for c,k,w in ((ink,39,10),(col,37,5)):
  d.rounded_rectangle((x-k,y-k,x+k,y+k),9,outline=c,width=w)
 if label:tag(d,x,y,label,col,36,61)

def guide(im,s):
 d=ImageDraw.Draw(im)
 i=s['id'];u=s['progress'];eye=s['eye']
 h,row,near,clear,ground,dist,lit,front=s['stats']
 start=xy(s,(0,eye,0))
 goal=xy(s,(0,.4,6))
 stop=xy(s,s['stop'])
 base=xy(s,(0,0,5.9))
 aim=lambda y:(451,round((519+y-480)*902/1080))
 if i in (3,4,79,80):
  ring(d,xy(s,(0,.25,6.36)),gold,u,42)
  ring(d,start,mint,u,20)
  if i in (3,79,80):tag(d,454,708,'위에서 본 모형' if i==3 else '원리 시연',white)
 if i in (5,6,7,8,26,30,31,81,82,83):
  ring(d,stop,orange,u,21)
  point(d,start,stop,u,cyan if i in (5,26,30,31,81,82) else gold)
  if s['split']:
   tag(d,188,737,'전등의 시점' if i in (7,8,83) else '쥐의 시점',white)
   if i in (5,7,8,31,82,83):ring(d,aim(row),orange,u,28)
  elif i==6:tag(d,713,674,'그늘',gold)
 if 11<=i<=22:
  if i<=14: ring(d,start,mint,u,28)
  if i in (11,12,13):
   x,y=start
   end=x+round(76+u*112)
   d.line((x+32,y,end,y),fill=cyan,width=9)
   d.polygon([(end+23,y),(end-2,y-14),(end-2,y+14)],fill=cyan)
  if i in (15,16,17,18):
   edge=xy(s,(0,eye,4))
   if i in (15,16):point(d,start,edge,u,orange)
   if i==17:
    a=s['fan'];j=min(15,int(u*16))
    point(d,xy(s,a[3*j:3*j+3]),xy(s,a[3*j+3:3*j+6]),16*u-j,cyan)
   if i==18:ring(d,goal,gold,u,36)
   else:ring(d,edge,orange,u,31)
  if i in (19,20,21,22):
   if i==20:ring(d,xy(s,(0,1,3.125)),orange,u,58)
   if i==21:point(d,start,xy(s,(0,eye,7)),u,mint)
   if i==22:ring(d,goal,gold,u,38)
 if i in (23,24,25,29):
  if i in (24,25):point(d,start,xy(s,(0,eye,7)),u,mint)
  ring(d,goal if i==25 else start,gold if i==25 else mint,u)
  if i==25:tag(d,672,614,'더 낮은 점',gold)
 if 32<=i<=38:
  if i in (32,33):ring(d,xy(s,(0,eye,1.28)),cyan,u,57)
  a,b=aim(row);left=round(a-192*902/1080)
  if i in (33,34,35,38):cell(d,a,b,gold,'3' if i==38 else None)
  if i in (34,36,37,38):cell(d,left,b,cyan,'8' if i==38 else None)
  if i>=35:
   end=xy(s,s['marks'][-3:]);col=gold if i==35 else cyan
   point(d,start,end,u,col)
   if i==35 or i==36:ring(d,end,col,u,19)
   if i in (37,38):
    # The ruler is projected along world +Z, ignoring sideways distance.
    for j in range(9):
     a,b=xy(s,(0,1.6,j))
     x=round(a);y=365
     d.line((x,y-11,x,y+11),fill=gold if j==3 else white,width=4)
     if j:
      d.line((prev,y,x,y),fill=cyan,width=4)
     if j in (0,3,8):tag(d,x,y+36,str(j),gold if j==3 else cyan,29)
     prev=x
 if 39<=i<=42:
  x,y=aim(row)
  if i in (39,40,42):cell(d,x,y,gold,'3')
  if i in (39,41,42):cell(d,x-160,y,cyan,'8')
  if i in (40,41):tag(d,450,730,'가까워서 밝아요' if i==40 else '멀어서 어두워요',gold if i==40 else cyan)
 if 45<=i<=49:
  ring(d,goal,gold,u,27)
  if i in (46,47):ring(d,start,cyan,u,19)
  if i==48:point(d,goal,start,u,gold)
  if i==49:ring(d,xy(s,(0,eye-1.2*1.28/6,1.28)),cyan,u,26)
 if 50<=i<=55:
  if i<52:ring(d,xy(s,(0,eye-1.2*1.28/6,1.28)),cyan,u,23)
  if i>=52:
   ring(d,stop,orange,u,20)
   if i>=53:ring(d,goal,gold,u,21)
   for n in ([0,3] if i==52 else [0,3,6]):tag(d,xy(s,(0,0,n))[0],408,str(n),gold if n==6 else orange if n else white,28)
  if i==50:ring(d,aim(row),cyan,u,24)
  else:cell(d,*aim(row),orange,'3')
  tag(d,451,711,'쥐의 깊이 맵' if i<54 else '상자 3  <  노란 점 6',white)
 if i in (60,61,62):
  # Uniform scale in z and y. The front edge clears by only 0.025.
  d.rounded_rectangle((340,89,835,230),18,fill=ink,outline=white,width=4)
  tag(d,413,156,'확대',white,34)
  def zoom(z,y):return (round(578+600*(z-3)),round(157+600*(1.2-y)))
  a=zoom(3,1.2);b=zoom(3.25,1.2)
  d.rectangle((a[0],a[1],b[0],225),fill='#ca6946')
  d.line((a,b),fill='#ffc295',width=6)
  hit=zoom(front,1.2)
  nearEnd=zoom(2.85,h+(.4-h)*2.85/6)
  d.line((nearEnd,hit),fill=gold,width=6)
  for j in range(6):
   z=front+.04*j
   d.line((zoom(z,h+(.4-h)*z/6),zoom(z+.018,h+(.4-h)*(z+.018)/6)),fill=white,width=4)
  ring(d,hit,orange,u,13)
  if i==60:point(d,nearEnd,hit,u,gold)
  if i==62:point(d,a,b,u,white)
 if 58<=i<=76 or i==84:
  if i in (58,59,63,69,70,73,84):
   tag(d,640,142,('전등' if i>=69 else '눈')+f' 높이 {h:.2f}',white,32)
   ring(d,start,gold if i>=69 else mint,u,23)
  if i in (60,61,62):
   ring(d,stop,orange,u,24)
   d.line((stop[0]+10,stop[1]-20,578,230),fill=white,width=3)
  if i in (59,63,64,65,71):point(d,start,stop,u,mint if clear else gold)
  if i in (66,67,68,72,73,74,84):point(d,start,xy(s,s['floorStop']),u,cyan)
  if i in (66,67,68,72,74):
   ring(d,base,cyan,u,20)
  if i<=65 or i in (69,70,71,75,76):
   ring(d,aim(row),mint if clear else orange,u,20)
  else:ring(d,aim(ground),cyan if lit else orange,u,18)
  if i in (60,61,62):msg={60:'앞쪽은 통과',61:'노란 점은 아직 뒤에',62:'윗면에 걸려요'}[i]
  elif i in (65,):msg='첫 표면 6  =  노란 점 6'
  elif i in (66,67):msg='바닥 쪽으로 더 아래'
  elif i in (68,72,73,74,84):msg=('바닥까지 도착' if lit else '상자에서 멈춤')
  elif i>=75:msg='빛의 깊이 맵'
  elif i in (69,70,71):msg='전등의 시점'
  else:msg=('치즈' if clear else '상자')+f'까지 {near:.2f}'
  tag(d,451,742,msg,white,32,555)
 return labels[i][1:]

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
