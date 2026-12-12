"""Annotation layer. Use actual pixels from the lamp, never an unrelated placeholder texture."""
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import math
gold='#ffdc75';mint='#69edd1';white='#f8fbfe';navy='#101d32';red='#ff796e'
@lru_cache(None)
def font(size):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
def tag(d,x,y,s,size,color):
 f=font(size);l,t,r,b=d.textbbox((0,0),s,font=f);x=round(x);y=round(y)
 w=(r-l)//2+15;h=(b-t)//2+12
 d.rounded_rectangle((x-w,y-h,x+w,y+h),10,fill=navy)
 d.text((round(x-(r+l)/2),round(y-(t+b)/2)),s,color,font=f)
def line(d,a,b,color,width=7):
 d.line([a,b],fill=navy,width=width+5)
 d.line([a,b],fill=color,width=width)
def arrow(d,a,b,color=gold):
 x,y=b;v=math.atan2(y-a[1],x-a[0])
 line(d,a,b,color)
 for add in [-.52,.52]:line(d,(x-22*math.cos(v+add),y-22*math.sin(v+add)),b,color)
def tile(d,x,y,step,c):
 d.rectangle((x-2,y-2,x+step+2,y+step+2),outline=navy,width=6)
 d.rectangle((x,y,x+step,y+step),outline=c,width=4)
def grid(im,i,j,n):
 u=j/max(1,n-1)
 if i in (3,4,5,6,7,8,9,10,11):
  # Sample a contiguous 16 by 12 region on the frame rather than downsampling the image.
  if i==3 and u<.4:
   d=ImageDraw.Draw(im)
   d.rectangle((531,226,592,287),outline=gold,width=5)
   arrow(d,(420,328),(522,273))
   return im
  shift=round(24*(1-u)) if i==3 else 0
  cx,cy=535+shift,273-shift
  src=im.crop((cx-8,cy-6,cx+8,cy+6))
  if i in (3,4,5):
   stage=Image.new('RGB',(902,902),navy);d=ImageDraw.Draw(stage)
   stage.paste(im.resize((326,326),Image.Resampling.LANCZOS),(288,4))
   ax=288+round(326*cx/902);ay=4+round(326*cy/902)
   d.rectangle((ax-8,ay-6,ax+8,ay+6),outline=gold,width=4)
   for p,q in [((ax-8,ay+6),(108,350)),((ax+8,ay+6),(792,350))]:line(d,p,q,gold,3)
   if i!=5:tag(d,450,287,'등불 가장자리 확대',32,gold)
   step=42;x,y=115,351
   stage.paste(src.resize((16*step,12*step),Image.Resampling.NEAREST),(x,y))
   for r in range(13):d.line((x,y+step*r,x+16*step,y+step*r),fill=navy,width=2)
   for col in range(17):d.line((x+step*col,y,x+step*col,y+step*12),fill=navy,width=2)
   tile(d,x+8*step,y+5*step,step,mint)
   if i==4:
    arrow(d,(683,738),(500,615),mint);tag(d,670,790,'픽셀 하나',37,mint)
   if i==5:
    d.rectangle((0,0,901,350),fill=navy)
    tag(d,450,96,'1920 × 1080',54,white)
    if u>.48:tag(d,450,221,'2,073,600칸',51,gold)
   return stage
  # Compare a grid representation of the entire lamp to the new blue-tint output.
  stage=Image.new('RGB',(902,902),navy);d=ImageDraw.Draw(stage)
  patch=im.crop((428,202,700,406)).resize((16,12),Image.Resampling.BOX)
  step=27;x=235;w=step*16
  for k,y in enumerate([23,552]):
   target=patch.copy()
   if k:target.putdata([(a,b,min(255,c+31)) for a,b,c in patch.getdata()])
   big=target.resize((w,step*12),Image.Resampling.NEAREST);stage.paste(big,(x,y))
   if k:
    if i==6:
     written=int(64*u);r,col=divmod(written,16)
     if r<11:d.rectangle((x,y+(r+1)*step,x+w,y+step*12),fill='#20334b')
     d.rectangle((x+col*step,y+r*step,x+w,y+(r+1)*step),fill='#20334b')
    elif i==7 or (i==8 and u<.28):
     d.rectangle((x,y,x+w,y+step*12),fill='#20334b')
     stage.paste(big.crop((step*7,step*5,step*8,step*6)),(x+step*7,y+step*5))
   for r in range(13):d.line((x,y+step*r,x+w,y+step*r),fill=navy,width=2)
   for col in range(17):d.line((x+step*col,y,x+step*col,y+step*12),fill=navy,width=2)
   tag(d,111,y+154,'원본' if k==0 else '결과',41,white if k==0 else mint)
  if i==6:
   px=x+step*(int(64*u)%16)
   for z in (23,552):tile(d,px,z+step*(int(64*u)//16),step,gold)
   arrow(d,(px+14,357),(px+14,538),gold);tag(d,451,441,'한 칸씩 옮기면?',40,white)
  elif i==9:
   tile(d,x+step*7,552+5*step,step,mint)
   d.rectangle((x+step*8,552+5*step,x+step*9,552+6*step),fill=navy)
   tile(d,x+step*8,552+5*step,step,red)
   tag(d,451,422,'옆 칸은 아직 계산 중?',39,red)
   arrow(d,(571,492),(467,671),red);tag(d,733,680,'미완성',32,red)
  else:
   many=i==11 or i==8 and u>=.28 or i==10 and u>=.38
   for col in (range(0,16,2) if many else [7]):
    px=x+step*col+13
    arrow(d,(px,357),(px,535),mint)
   for z in (23,552):tile(d,x+step*7,z+5*step,step,gold)
   tag(d,451,442,{7:'한 칸의 규칙',8:'여러 칸을 동시에',10:'원본을 읽고 결과에 쓰기',11:'픽셀 셰이더'}[i],39,gold)
  return stage
 d=ImageDraw.Draw(im)
 if i in (12,13):
  tag(d,450,819,'같은 자리  +  파란색',39,mint)
 elif i in (15,16):
  # Actual Unity phase 2 reads x+2 from a 16-column comparison grid.
  y=713
  for u0 in range(17):d.line((round(u0*902/16),533,round(u0*902/16),901),fill='#a1bdd8',width=2)
  for x in (8,10):tile(d,round(x*902/16),y,56,mint if x==8 else gold)
  if i==16 or u>.45:
   arrow(d,(590,686),(478,686))
   tag(d,684,821,'원본 위치',32,gold);tag(d,344,821,'새 위치',32,mint)
  else:tag(d,450,818,'반사된 등불',37,gold)
 elif i in (17,18):
  line(d,(24,526),(878,526),mint,4)
  if i==18:tag(d,193,467,'위는 고정',32,white)
  tag(d,230,829,'줄마다 다른 거리',33,mint)
 elif i==19:tag(d,450,827,'흰 무늬를 옅게 겹치기',35,white)
 elif i in (20,21):
  if i==20:
   line(d,(322,253),(527,253),gold,4)
   for x in (321,424,527):d.ellipse((x-9,244,x+9,262),fill=gold,outline=navy,width=2)
   tag(d,291,194,'멀리',30,white);tag(d,529,194,'가까이',30,gold)
  tag(d,450,822,'가까울수록 노란빛을 더 많이',34,gold)
 return im
