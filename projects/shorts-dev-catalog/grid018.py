"""Small legends bound to the engine trace. Never present the model as proprietary game code."""
from series import *
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
import csv,math
gold='#ffdc86';jade='#7cf1cd';sky='#9cd6ff';white='#ffffff';base='#101b32';coral='#ff9070'
@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def tag(d,x,y,s,color=white,n=31):
 f=font(n);l,t,r,b=d.textbbox((0,0),s,font=f)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),s,color,font=f)
@lru_cache(None)
def trace(folder,pin):
 p=Path(folder)/'trace.csv'
 assert sha(p)==pin
 with p.open(encoding='utf-8-sig') as f:return {int(r['frame']):r for r in csv.DictReader(f)}
def grid(pic,i,n,engine):
 entries=trace(engine['folder'],engine['trace']);r=entries[n];assert int(r['cue'])==i
 d=ImageDraw.Draw(pic);u=float(r['fraction']);local=int(r['local'])
 def bubble(x,y,s,color=white,scale=33):
  w=math.ceil(font(scale).getlength(s)/2)+22
  assert 4<=x-w and x+w<=898 and 30<=y<=872,(i,s,x,w)
  d.rounded_rectangle((x-w,y-30,x+w,y+30),15,base,outline=color,width=2)
  tag(d,x,y,s,color,scale)
 def top(s,col=white):bubble(451,37,s,col)
 def foot(s,col=white):bubble(451,863,s,col)
 if i<=13:
  assert int(r['guests'])==int(r['walking'])==100
  if i in (6,9,10):
   # One complete measured second, followed by the observed total.
   length=min(60,local+1)
   val=sum(int(entries[k]['queries']) for k in range(n-local,n-local+length))
   if length==60:assert val==(6000 if i==6 else 1000)
   top('100명   ×   1초에 '+('60번' if i==6 else '10번'),gold)
   foot(f'방향 확인   {length}/60장    {val:,}회',jade)
  if i==3:top('민트색 원을 따라가 보세요',jade)
  if i==4:foot('그리기     옷과 발걸음',jade)
  if i==5:top('판단     어느 쪽으로 갈까?',gold)
  if i==7:top('걷는 사람   100명 그대로',jade)
  if i==8:
   tri=int(r['triangles']);assert tri in (359653,125322)
   top('인물 삼각형   '+format(tri,',')+'개',jade if tri==125322 else gold)
   foot('간단한 모형' if int(r['low']) else '자세한 모형')
  if i==11:
   top('한 사람의 확인 간격   0.1초',gold)
   d.rounded_rectangle((79,744,823,889),20,base)
   pos=min(6,int(7*u));y=785
   for a in range(7):
    x=155+99*a;color=jade if a in [0,6] else coral if a==1 else '#8798ac'
    if a:d.line((x-99+17,y,x-17,y),fill='#93a6b0',width=5)
    d.ellipse((x-15,y-15,x+15,y+15),fill=color if a<=pos else base,outline=color,width=4)
   tag(d,451,848,'경로 확인' if pos==0 else '통로가 막힘' if pos==1 else '다음 확인을 기다림' if pos<6 else '막힌 길을 발견',jade if pos in [0,6] else coral,32)
  if i==12:top(f"자세한 모형    가까운 {100-int(r['low'])}명",jade)
  if i==13:top('어쌔신 크리드 유니티   ·   GDC 사례',sky);foot('화면은 자체 시장 실험',white)
 elif i<=19:
  if i==15:top('보라색 원    공연자',white)
  if i==16:
   bubble(220,54,'구경꾼  ·  접근',jade);bubble(682,54,'바쁜 손님  ·  우회',coral)
   foot('처음에는 같은 거리')
  if i==17:
   bubble(220,54,'가까운 손님',jade);bubble(682,54,'먼 손님',sky)
  if i==18:top('시선이 향하는 곳을 보세요',white)
  if i==19:top('초록색 범위 안에서만 반응',jade)
 elif i<=23:
  if i in (20,21):foot('목적지 선택    1명씩 4번',gold)
  if i==22:foot('목적지 선택    네 명이 함께 1번',jade)
  if i==23:foot('회색 원을 피해 각자 간격 조절',jade)
 else:
  top({24:'손님마다 길을 새로 구한다면?',25:'출구에서 한 칸씩 거꾸로',26:'4 → 3 → 2 → 1 → 0',27:'이전 화살표는 막힌 곳으로',28:'막힌 칸 제외   ·   4칸에서 8칸',29:'같은 안내도   ·   다른 출발점'}[i],coral if i==27 else gold if i==28 else white)
 return pic
