"""Square comparisons for the v3 panel. Use recorded camera poses, never scale the car separately."""
from series import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import numpy as np
from trail023 import trail
navy='#101d32';white='#f4f7fc';gold='#edce83';mint='#79e3ce'
@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def write(draw,x,y,txt,colour,limit=860,size=36):
 while font(size).getlength(txt)>limit:size-=1
 assert size>=30,txt
 left,top,right,btm=draw.textbbox((0,0),txt,font=font(size))
 draw.text((round(x-(left+right)/2),round(y-(top+btm)/2)),txt,fill=colour,font=font(size))
def tag(panel,txt,colour=mint,left=14,top=14):
 draw=ImageDraw.Draw(panel)
 width=round(font(32).getlength(txt))+32
 assert width<440
 draw.rounded_rectangle((left,top,left+width,top+54),radius=11,fill=navy)
 write(draw,left+width/2,top+26,txt,colour,width-14,32)
def meter(first,second,idx,t,divider):
 # The narrow view must include the road ahead as well as the wheels.
 result=Image.new('RGB',(902,902),navy)
 draw=ImageDraw.Draw(result)
 for i,img in enumerate((first,second)):
  y=i*480;colour=gold if i else mint
  result.paste(img.crop((0,43,1080,875)).resize((548,422),Image.Resampling.LANCZOS),(0,y))
  draw.rounded_rectangle((558,y,901,y+421),20,fill='#1b3047')
  draw.rectangle((558,y+19,566,y+401),fill=colour)
  name=('위쪽 차','아래쪽 차')[i] if idx<8 else ('시야각 38°','시야각 75°')[i]
  write(draw,733,y+61,name,colour,316,43)
  if idx==3:
   write(draw,733,y+195,'어느 차가',white,300,46)
   write(draw,733,y+260,'더 빠를까?',white,300,46)
  else:
   write(draw,733,y+163,f'문  {t//30}개',white,302,58)
   write(draw,733,y+257,f'{t/60:.2f}초',colour,305,42)
   draw.rounded_rectangle((602,y+337,862,y+352),7,fill='#47596b')
   draw.rounded_rectangle((602,y+337,602+round((t%30)/29*260),y+352),7,fill=colour)
 write(draw,451,451,divider,white)
 return result
def pair(top,bottom,first,second,divider,origin):
 result=Image.new('RGB',(902,902),navy)
 for i,(im,msg) in enumerate(((top,first),(bottom,second))):
  strip=im.crop((0,origin,1080,origin+506)).resize((902,422),Image.Resampling.LANCZOS)
  tag(strip,msg,gold if i else mint)
  result.paste(strip,(0,480*i))
 write(ImageDraw.Draw(result),451,451,divider,white)
 return result
@lru_cache(maxsize=30)
def read_frame(path,digest):
 f=Path(path);assert sha(f)==digest
 with Image.open(f) as im:
  assert im.size==(1080,1080)
  return im.convert('RGB')
def grid(v,idx,take,ext='jpg'):
 mode,t,*samples=v
 def pic(i):
  name=f'{i:06}.jpg' if ext=='jpg' else f'{i:04}.png'
  return read_frame(str(Path(take['folder'])/name),take['hashes' if ext=='jpg' else 'frames'][name])
 src=[pic(i) for i in samples]
 if mode=='pair':
  a,b=src
  if idx<=11:
   f= '같은 시각  ·  어느 쪽이 먼저 도착할까요?' if idx==3 else '문 사이 10 m   ÷   0.5초   =   초속 20 m' if idx==6 else '초속 20 m   =   시속 72 km' if idx==7 else '같은 속도  ·  같은 길  ·  다른 시야각'
   if idx in (4,5):
    f='아래 막대 한 번  ·  문 사이 거리 10 m' if idx==5 else '파란 문을 지날 때마다 한 번씩'
   return meter(a,b,idx,t,f)
  if idx<=17:
   from gates023 import position,camera
   gap=position(t)-camera(t,'pull')
   return pair(a,b,'뒤에서 본 모습','옆에서 본 모습',f'차와 카메라 사이  {gap:.1f} m     ·     시야각  60°',300)
  if idx<=22:
   from gates023 import leave,camera,smooth
   gap=leave(t)-camera(t,'delay')
   lens=60+15*smooth((t-180)/30) if idx==22 else 60
   return pair(a,b,'동시에 출발','늦게 출발' if idx<22 else '시야 넓히기',
    f'아래  {gap:.1f} m   ·   시야각  {lens:.0f}°'+('   ·   ½배속' if idx==21 else ''),300)
  assert idx==33
  return pair(a,b,'차를 따라가기','길가에서 보기','같은 시각  ·  노란 선 통과  ·  ⅓배속',309)
 if mode=='exposure':
  assert len(src)==7
  # Integrate seven recorded poses over 1/30 s. Do not blur the overlay text.
  total=np.zeros((1080,1080,3),np.uint16)
  for im in src:total+=np.asarray(im)
  integrated=Image.fromarray(((total+3)//7).astype('uint8'))
  return pair(src[0],integrated,'순간을 포착','움직임을 누적','둘 다 초당 15장   ·   아래는 1/30초 동안 노출',369)
 if mode in ('trailStudy','trail'):
  assert len(src)==5
  image=Image.fromarray(trail(np.asarray(src[0]),[np.asarray(k) for k in src[1:]])[0])
  label='원래 속도' if mode=='trail' else '이전 위치 3곳' if t==34 else '천천히 보기'
 else:
  assert len(src)==1
  image=src[0]
  if mode=='steps':label='한 장씩 보기' if idx==25 else '초당 15장'
  elif mode=='side':label='도로 옆 고정'
  elif mode=='sideReplay':label='통과 직후  ·  정지'
  elif idx==14:label='일정한 속도'
  elif idx==18:label='정지 상태에서 출발'
  else:label='차를 따라가기'
 result=image.resize((902,902),Image.Resampling.LANCZOS)
 tag(result,label)
 return result
