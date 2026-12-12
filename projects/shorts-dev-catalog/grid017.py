"""Phone-readable annotations from the exact 017 poses. No synthetic depth buffer."""
from series import *
from PIL import ImageDraw,ImageFont
import functools,math
mint='#98f7e2';white='#ffffff';gold='#ffda72';navy='#101d32'
@functools.lru_cache(None)
def font(size):
 return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
@functools.lru_cache(None)
def trace(folder,expected):
 p=Path(folder).parent/'trace.txt';assert sha(p)==expected
 return [json.loads(v)for v in p.read_text('utf8').splitlines()if v.startswith('[')]
def tag(d,x,y,s,col=mint,sz=35,maxw=760):
 while font(sz).getlength(s)>maxw:sz-=1
 assert sz>=28
 l,t,r,b=d.textbbox((0,0),s,font=font(sz))
 w=int((r-l)/2+19);assert x-w>0 and x+w<902
 d.rounded_rectangle((x-w,y-32,x+w,y+32),15,navy)
 d.text((round(x-(l+r)*.5),round(y-(t+b)*.5)),s,font=font(sz),fill=col)
def grid(pic,i,n,engine):
 row=trace(engine['folder'],engine['trace'])[n]
 index,cue,t,r=row;assert (index,cue)==(n,i)
 d=ImageDraw.Draw(pic)
 if i<=9:
  tag(d,237,49,'연속적인 밝기',mint)
  tag(d,666,49,'두 가지 밝기',gold)
  x=round(451+4.6*r['sun'])
  d.line((128,143,774,143),fill='#314a5c',width=5)
  for k in range(8):
   a=k*math.pi/4
   d.line((x+26*math.cos(a),143+26*math.sin(a),x+36*math.cos(a),143+36*math.sin(a)),fill='#ac5707',width=5)
  d.ellipse((x-19,124,x+19,162),fill=gold,outline='#ac5707',width=4)
  if i in (4,5,6,7):
   a=math.radians(r['sun'])
   v=max(0,.80831*math.cos(a)+.54903*math.sin(a))
   # Truncate this example dot product so 0.419 never displays as a lit 0.42.
   vShown=math.floor(100*v)/100
   assert (vShown>=.42)==(v>=.42)
   tag(d,233,819,'볼이 빛을 향한 정도  '+f'{vShown:.2f}',white,31,375)
   tag(d,670,819,('0.42 이상  ·  밝게' if v>=.42 else '0.42 미만  ·  어둡게'),gold if v>=.42 else '#ebbdff',32,360)
  else:tag(d,451,819,'같은 인형과 조명' if i==3 else '부드러운 빛과 끊어지는 빛' if i==8 else '보라색에서 주황색으로',white)
 elif i in (10,11,12):
  tag(d,451,68,'물결 한 겹' if i==10 or (i==11 and t<.13) else '두 방향의 무늬를 더하면',white,37)
 elif i in (21,22):
  tag(d,451,842,'그늘 적용' if r['shaded'] else '빛이 막혀도 환한 얼굴' if r['hit'] else '빛이 닿는 얼굴',gold)
 else:
  label={14:'겹쳐 놓고 뒷면만 남기기',15:'턱은 얇게   ·   옷깃은 굵게',16:'멀수록 더 크게 덧씌워요',17:'옆 칸과 비교' if r['outline']>.5 else '겉 테두리만',18:'깊이 차이 또는 표면 방향 차이',19:'코 주변까지 생긴 선',20:'얼굴에만 따로 주는 빛',23:'눈만 살짝 보이게' if t>.53 else '앞머리와 이마의 그림자',24:'피부의 붉은색과 금속의 파란색',25:'작은 반사점과 긴 빛띠',26:'빛으로 강조한 가장자리'}[i]
  tag(d,451,54,label)
 return pic
