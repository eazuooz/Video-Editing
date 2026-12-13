"""Display the count of stones and spans from the actual recorded step."""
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
  for side,x in enumerate((230,672)):
   col=gold if side else white
   a,b,c,hand=s[4*side:4*side+4]
   assert a+b+hand==10 and hand==r['actors'][side]['load']
   if i<=4:txt=('수레'if side else'맨손')+'  ·  돌 10개'
   elif i<=6:txt=('한 번에 2개'if side else'한 번에 1개')
   else:txt=f'도착  {b} / 10'
   tag(d,x,847,txt,col,38,390)
 elif r['mode']==2:
  assert s[0]+s[1]+int(s[5]>=0)==10
  tag(d,451,57,f'자동 운반  ·  도착한 돌 {s[1]}개',gold,36)
  if i>9:tag(d,624,820,'경로 선택' if s[4] else '표지판으로 이동',mint,37,390)
 elif r['mode']==3:
  if i<=14:txt=f'상자에 {s[1]}개  ·  옮길 일은 남았어요'
  elif i==15:txt='상자를 빼고 가공 장치를 연결'
  else:txt=f'직접 연결  ·  가공품 {s[2]}개'
  tag(d,451,118,txt,gold if i!=15 else white,40)
  if i in (14,16):tag(d,451,815,'상자에 보관' if i==14 else '다음 기계에 자동 투입',mint)
 elif r['mode']==4:
  if i==19:txt='다리를 짓기 싫다면?'
  elif i==20:txt='배까지 가는 길이 하나라면'
  elif i==21:txt='반드시 왕복 10번'
  elif i==22:txt='한 곳으로 가는 두 가지 길'
  elif i==23:txt='오른쪽  ·  발판을 뛰어 건너기'
  elif i==24:txt='왼쪽  ·  다리 짓기' if s[1]<5 else '왼쪽  ·  완성된 다리로 건너기'
  else:txt='어느 쪽을 택해도 같은 부두'
  tag(d,451,830,txt,red if i<22 else mint if i==23 else gold,40)
 elif r['mode']==5:
  assert s[1]==s[5]
  for side,x in enumerate((230,672)):
   if i<=27:txt='두 개마다 한 칸' if side else '열 개 모아 한 번에'
   elif i in (28,29):txt=f'도착한 돌 {s[1]}개'
   else:txt=f'완성  {s[2+4*side]} / 5칸'
   tag(d,x,847,txt,mint if side else white,38,390)
 else:raise ValueError('unexpected experiment')
 return pic
