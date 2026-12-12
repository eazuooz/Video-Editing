"""Mark each courier state in the client, server or paired piers at the exact recorded step."""
from series import *
from PIL import ImageDraw,ImageFont
import functools,math
mint='#98f7e2';white='#ffffff';gold='#ffda72';navy='#101d32'
@functools.lru_cache(None)
def font(size):
 return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
def tag(d,x,y,s,col=mint,sz=35,maxw=760):
 while font(sz).getlength(s)>maxw:sz-=1
 assert sz>=28
 l,t,r,b=d.textbbox((0,0),s,font=font(sz))
 w=int((r-l)/2+19);assert x-w>0 and x+w<902
 d.rounded_rectangle((x-w,y-32,x+w,y+32),15,navy)
 d.text((round(x-(l+r)*.5),round(y-(t+b)*.5)),s,font=font(sz),fill=col)

import csv
red='#ffa398'
@functools.lru_cache(None)
def trace(folder,expected):
 p=Path(folder)/'trace.csv';assert sha(p)==expected
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
@functools.lru_cache(None)
def recorded(name,h):
 p=W/name;assert sha(p)==h
 return [json.loads(row)for row in p.read_text('utf8').splitlines()]
def grid(pic,i,n,engine):
 cfg=engine['inputs'];folder=engine['folder'];row=trace(folder,engine['trace'])[n]
 h=cfg['score'];r=recorded('score-'+h[:20]+'.csv',h)[n]
 assert r['frame']==n==int(row['frame']) and r['cue']==i==int(row['cue'])
 turn=r['queries'];assert turn==int(row['queries'])
 t=r['t'];s=r['state'];d=ImageDraw.Draw(pic)
 if r['mode']==1:
  if i==3:
   tag(d,451,84,'배달부 둘  ·  열쇠 하나',white,41)
  elif i<=6:
   tag(d,451,81,'각자 보낸 결과만 믿으면?',white)
   a=s[0]
   if a>0:tag(d,267,218,'내가 먼저!',gold,34)
   if a>1:tag(d,629,218,'내가 먼저!',mint,34)
   if i>=5:tag(d,451,780,'열쇠 1개  →  2개?' if i==5 else '실제로 집었는지 확인 불가',red,40)
  else:
   tag(d,451,81,'서버  ·  남은 열쇠  '+str(1-s[1])+'개',white,40)
   if i==7:
    if s[4]>.04:tag(d,265,202,'요청 1',gold)
    if s[5]>.04:tag(d,638,202,'요청 2')
   else:
    tag(d,264,202,'받음' if s[1] else '거리 확인',gold)
    tag(d,638,202,'마감' if s[2] else '다음 차례',red if s[2]else mint)
    tag(d,451,780,'이미 가져간 열쇠예요' if s[2]else '서버가 순서대로 판정',red if s[2]else white)
 elif r['mode']==2:
  if i<=12:
   tag(d,451,70,'위  ·  답을 기다려요',gold)
   tag(d,451,835,{10:'누른 순간부터 비교해 볼까요?',11:'아래는 다음 실험에서 움직여요',12:'아래  ·  즉시 예측'}[i],mint)
   if i==12 and r['local']>=9:
    delta=min(12,r['local']-9)
    for y,u,col in [(239,delta,gold),(535,12,mint)]:
     d.rounded_rectangle((302,y,598,y+23),11,navy)
     if u:d.rounded_rectangle((307,y+5,307+u*23,y+18),6,col)
   if i in (11,12):
    tag(d,451,157,'예시   12프레임  =  0.2초 대기' if i==11 else '같은 입력   ·   12프레임 차이',white,34)
  else:
   tag(d,451,72,'위  ·  서버에서 닫힌 문' if s[0]else '위  ·  서버 위치',gold)
   tag(d,451,835,{13:'아래  ·  내 화면에선 통과',14:'보라색  ·  예상한 도착점',15:'문 앞까지 되돌리기',16:'나중에 누른 ↑만 다시 적용',17:'문 앞에서 ↑ 입력을 살렸어요'}[i],mint)
   if i==15 and s[1]:tag(d,451,158,'서버가 확인한 위치',white)
 elif r['mode']==3:
  assert int(row['guests'])==400
  tag(d,451,66,'두 컴퓨터에 각각 200명' if i==20 else '같은 조를 오른쪽 선착장으로' if i==21 else (f'공통 차례   {turn}' if turn else '시작 전'),white,40)
  tag(d,451,839,'20명 × 10줄' if i==20 else '위와 아래에 같은 명령' if i==21 else '2번 차례부터 이동' if i==22 or turn<2 else '두 조가 같은 자리에 도착' if s[5]==17 else '똑같은 규칙으로 각자 계산',gold if i<23 or turn<2 else mint)
 elif r['mode']==4:
  if i==24:
   tag(d,451,88,'두 번째 상자를 열어 볼까요?',white)
  if i==25:
   tag(d,451,88,'같은 상자  ·  다른 보상',red)
  if i in (26,27):
   tag(d,451,73,'공통 숫자표    3    →    8    →    1',white,37)
   tag(d,451,185,'7 이상이면 보상 두 개' if i==26 else '두 번째 수는 양쪽 모두 8',gold)
  if i==28:
   tag(d,451,72,'오른쪽만 새소리에 8을 썼어요',gold)
   tag(d,220,194,'다음 수   8',mint)
   tag(d,682,194,'다음 수   1',red)
  if i==29:
   tag(d,451,72,'두 번째 뽑기 전으로 되감기' if .405<t<=.55 else '소리용 표를 따로 분리' if s[3] else '같은 표에서 소리까지 고르면?',mint if s[3] else gold)
   tag(d,451,188,'소리 7    ·    보상은 양쪽 8' if s[3] else '왼쪽 8    ·    오른쪽 1',white)
  if s[0]>0:
   for side in (0,1):tag(d,224+side*454,806,f'보상 {s[side]}개',mint if s[side]==2 else red,39)
 elif r['mode']==5:
  wait=not s[0]
  tag(d,451,68,(f'공통 차례   {turn}' if turn else '시작 전'),red if wait else white,41)
  if i==32:text='2번 차례에 출발 예약' if turn<2 else '같은 차례에 같은 명령'
  elif i==33:text='명령 도착 전' if turn<2 else '두 쪽 모두 2에서 대기' if wait else '명령 도착  ·  함께 출발'
  else:text='위치 대신 조 단위로 명령 전송'
  tag(d,451,842,text,red if wait else mint,36)
 else:raise ValueError(i)
 return pic
