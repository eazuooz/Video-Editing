"""Phone-readable annotations from the exact harbor poses and Unity light texture outputs."""
from series import *
from PIL import ImageDraw,ImageFont
import functools,math
mint='#98f7e2';white='#ffffff';gold='#ffda72';navy='#101d32'
@functools.lru_cache(None)
def font(size):
 return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
@functools.lru_cache(None)
def trace(folder,expected):
 p=Path(folder)/'trace.txt';assert sha(p)==expected
 return [json.loads(v)for v in p.read_text('utf-8-sig').splitlines()]
def tag(d,x,y,s,col=mint,sz=35,maxw=760):
 while font(sz).getlength(s)>maxw:sz-=1
 assert sz>=28
 l,t,r,b=d.textbbox((0,0),s,font=font(sz))
 w=int((r-l)/2+19);assert x-w>0 and x+w<902
 d.rounded_rectangle((x-w,y-32,x+w,y+32),15,navy)
 d.text((round(x-(l+r)*.5),round(y-(t+b)*.5)),s,font=font(sz),fill=col)
from PIL import Image
import numpy as np
@functools.lru_cache(None)
def readback(folder,name,h):
 p=Path(folder)/(name+'.bin')
 assert sha(p)==h
 if name=='rail':return np.fromfile(p,'<f4').reshape(128,128)
 assert name=='rgba'
 # The plane's +z direction is toward the top of the screen.
 return np.fromfile(p,np.uint8).reshape(256,256,4)[::-1,:,:]
@functools.lru_cache(None)
def masks(folder,h):
 a=readback(folder,'rgba',h)
 return [Image.fromarray(a[46:210,46:210,j]).resize((150,150),Image.Resampling.NEAREST) for j in range(4)]
def ring(d,r,k,col,rad=30):
 p=r[k];x=round(902*p['x']);y=round(902*p['y'])
 if x-rad<3 or y-rad<3 or max(x+rad,y+rad)>899:return
 for w,c in [(11,navy),(6,col)]:
  d.ellipse((x-rad,y-rad,x+rad,y+rad),outline=c,width=w)
def grid(pic,i,n,engine):
 f=engine['folder'];r=trace(f,engine['trace'])[n]
 assert (r['frame'],r['cue'])==(n,i)
 t=r['phase'];v=r['values'];d=ImageDraw.Draw(pic)
 if i==3:
  tag(d,451,74,'빛이 오는 쪽으로 가 볼까요?',white)
 elif i==4 or i==5 and t<.17:
  for k,col in [('pointA','#ff645b'),('pointB',mint)]:ring(d,r,k,col,38)
  tag(d,451,70,'빨간 점과 민트색 점을 기억하세요',white)
 elif i in (5,6) and (t>.82 or i==6):
  ring(d,r,'pointB',mint)
  if i==6 and t>.23:ring(d,r,'firstHit',gold,33)
  tag(d,451,66,'등대에서 보면  ·  민트색만 보여요')
  if i==6:tag(d,451,828,'빨간 점 앞에 울타리가 있어요',gold)
 elif i in (7,8):
  ring(d,r,'firstHit',gold,33)
  a=readback(f,'rail',engine['depth']['maps']['rail.bin'])
  assert abs(float(a[12,63])-4.36118)<.0001
  tag(d,451,61,'울타리 앞면의 깊이' if i==7 else '그림자 맵  ·  실제 기록 일부',white)
  # A 21×6 crop of the light buffer, projected from the same centre, not painted depth.
  stop=21 if i==8 else min(21,round(1+t*42))
  d.rounded_rectangle((66,603,834,882),18,navy)
  for y in range(6):
   for x in range(stop):
    px=94+x*34;py=625+y*30
    z=a[15-y,53+x]
    d.rectangle((px,py,px+30,py+26),gold if x==10 and y==3 else mint if z<10 else '#344963')
  s='첫 표면까지의 깊이를 저장해요' if stop<11 else '노란 칸에 기록된 울타리  4.36 m'
  tag(d,451,842,s,gold,34)
 elif i in (9,10):
  if i==10 or t>.84:ring(d,r,'firstHit',gold,30)
  tag(d,451,78,'빛의 시선으로 잰 깊이',white)
  if i==10:
   ring(d,r,'pointA','#ff6557',35)
   tag(d,451,818,'울타리  4.36 m   <   바닥  7.70 m',gold,39)
  else:tag(d,451,818,'울타리에서 빛이 막혀요',gold)
 elif i in (11,12,13,14):
  res=64 if v['x']==1 else 32
  if i in (13,14) or i==11 and t>.85:
   edge=dict(x=.575,y=.56)
   ring(d,dict(edge=edge),'edge',gold,round(98+9*math.cos(4*math.pi*t)))
  if i==14:
   # The four subcells illustrate the change in count, not four extra computed shadows.
   d.rounded_rectangle((88,525,310,748),15,navy)
   for k in range(4):
    x=104+k%2*97;y=541+k//2*97
    d.rectangle((x,y,x+92,y+92),fill=gold if k<=t*7 else '#465f71')
  s={11:'바닥의 그림자 끝을 보세요',12:'한 칸 안에선 같은 판정',13:'더 작은 칸으로 나누기',14:'한 변이 두 배면 넓이는 네 배'}[i]
  tag(d,451,61,s,white)
  tag(d,451,807,f'{res} × {res}    =    {res*res:,}칸',gold if res==32 else mint,42)
 elif i in (15,16):
  tag(d,451,72,'크기가 같은 두 울타리',white)
  if t>.3 or i==16:
   aim=dict(r['pointB']);aim.update(x=aim['x']+.042,y=aim['y']+.061)
   ring(d,dict(gap=aim),'gap',gold,48)
   tag(d,451,828,'먼 쪽의 틈은 더 작게 보여요',gold)
 elif i in (17,18,19,20):
  if i==17:tag(d,451,66,'민트색 안쪽이 가까운 곳',mint)
  if i in (18,20):tag(d,451,64,'먼 쪽   32 m ÷ 64  =  50 cm',white)
  tag(d,451,844,'가까운 쪽   8 m ÷ 64  =  12.5 cm' if i!=19 else '가로대 사이가 보이죠?',mint)
 elif i in (23,24,25,26):
  # From this camera the warm light appears on the right.
  a='주황' if v['x']>.02 else '';b='파랑' if v['y']>.02 else ''
  tag(d,451,836,' + '.join(filter(None,(b,a)))+' 조명' if a or b else '꺼진 조명 두 개',gold if a and not b else mint)
 elif i in (27,28):
  tag(d,451,834,'배의 그림자까지 새로 계산' if v['z'] else '탑의 그림자만 저장한 상태',mint if v['z']else gold)
  if v['z'] and t<.72:
   boat=r['boat'];x=int(boat['x']*902);y=int(boat['y']*902)+75
   d.line((x+25,y+116,x-12,y+34),fill=navy,width=14)
   d.polygon([(x-21,y+12),(x+16,y+43),(x-28,y+61)],fill=navy)
   d.line((x+25,y+116,x-12,y+34),fill=gold,width=6)
 elif i>=29:
  a=list(r['blend'].values());b=max(range(4),key=a.__getitem__)
  if i==29:tag(d,451,831,'태양의 방향이 바뀐다면?',gold)
  if i in (30,31,32):
   vals=masks(f,engine['depth']['maps']['rgba.bin'])
   for j in range(4):
    x=154+198*j
    c=('#ff7b77','#7ae49b','#88bdff',white)[j]
    d.rounded_rectangle((x-91,672,x+91,896),12,navy,outline=c if b==j and i!=31 else navy,width=6)
    pic.paste(c,(x-75,688,x+75,838),vals[j])
    key='RGBA'[j]
    text=key+'  '+['빨강','초록','파랑','투명도'][j] if i==31 else key+'  방향 '+str(j+1)
    d.text((x,860),text,anchor='mm',font=font(30),fill=c)
   if i==31:tag(d,451,64,'그림 한 장의 네 채널',white)
   else:tag(d,451,64,f'지금 쓰는 그림자  ·  방향 {b+1}',white)
  if i in (33,34,35,36):
   if i==35:tag(d,451,67,'바로 교체' if t<.5 else '두 장을 혼합',gold if t<.5 else mint)
   if i==36:tag(d,451,67,'저장한 네 방향의 그림자',white)
   if i<36:
    u=round(100*a[1]);cut=776-round(650*u/100)
    tag(d,451,772,f'아침  {100-u}%       낮  {u}%',white,38)
    d.rounded_rectangle((115,817,787,867),12,navy)
    d.rectangle((126,827,776,857),gold)
    if u:d.rectangle((cut,827,776,857),mint)
   else:tag(d,451,829,'지금은 방향  '+' + '.join(str(j+1)for j in range(4)if a[j]>0),mint)
 return pic
