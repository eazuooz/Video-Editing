"""Hand-authored moving layer diagram for the forehead example."""
from PIL import Image,ImageDraw,ImageFont
import math
from functools import lru_cache
import numpy as np
INK='#131e35'; GOLD='#f8d77f'; MINT='#78e1cc'; CORAL='#ff897e'; WHITE='#f5f6f5'
@lru_cache(None)
def font(size,bold=True):
 f=ImageFont.truetype('C:/Windows/Fonts/'+('malgunbd.ttf' if bold else 'NotoSansKR-VF.ttf'),size)
 if not bold:f.set_variation_by_name('Medium')
 return f
def label(d,x,y,text,size,color=WHITE,bold=True,stroke=0):
 f=font(size,bold);l,t,r,b=d.textbbox((0,0),text,font=f,stroke_width=stroke)
 d.text((round(x-(l+r)/2),round(y-(t+b)/2)),text,fill=color,font=f,stroke_width=stroke,stroke_fill=INK)
 return r-l
def ease(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def tile(im,part,x,y):
 im.paste(part,(round(x),round(y)),part)
def curved(a,*segments):
 pts=[a]
 for b,c,d in segments:
  x,y=pts[-1]
  for k in range(1,27):
   t=k/26;s=1-t
   pts.append((s**3*x+3*s*s*t*b[0]+3*s*t*t*c[0]+t**3*d[0],s**3*y+3*s*s*t*b[1]+3*s*t*t*c[1]+t**3*d[1]))
 return pts
@lru_cache(None)
def art(part):
 # Uniform coordinates across every layer. Hidden area stays underneath the fringe until it slides.
 n=3
 im=Image.new('RGBA',(640*n,640*n));d=ImageDraw.Draw(im)
 def points(p):return [(round(x*n),round(y*n)) for x,y in p]
 def path(p,fill,edge=INK,w=7):
  d.polygon(points(p),fill)
  if edge:d.line(points(p+[p[0]]),edge,w*n,joint='curve')
 def line(p,fill,w=6):d.line(points(p),fill,w*n,joint='curve')
 def oval(x,y,rx,ry,fill,edge=None,w=5):d.ellipse(((x-rx)*n,(y-ry)*n,(x+rx)*n,(y+ry)*n),fill,edge,w*n)
 if part=='base':
  path(curved((64,469),((59,180),(150,67),(320,58)),((510,46),(595,169),(578,459)),((547,551),(72,551),(64,469))),'#27415e')
  path(curved((104,624),((118,491),(189,479),(261,469)),((265,478),(373,478),(380,469)),((457,482),(521,511),(538,624))), '#358888')
  path([(258,443),(382,443),(379,517),(321,562),(258,518)],'#f3b68d')
  path([(209,489),(260,480),(320,540),(276,588),(194,515)],'#fdf3dc')
  path([(431,489),(380,480),(320,540),(364,588),(446,515)],'#fdf3dc')
  oval(320,575,23,25,GOLD,INK)
  for x in [126,514]: oval(x,353,48,56,'#ffccac',INK,7)
  path(curved((113,300),((113,59),(526,59),(527,300)),((548,474),(402,519),(320,519)),((238,519),(97,474),(113,300))), '#ffdaaf')
  path(curved((124,318),((122,96),(520,122),(516,321)),((503,471),(417,504),(320,504)),((203,504),(135,448),(124,318))), '#ffe6c8',None)
  for x in [175,465]:
   oval(x,402,37,17,'#ffb5a6')
   for dx in [-12,0,12]:line([(x+dx-4,408),(x+dx+4,395)],'#ed8e87',3)
  for x in [230,410]:
   line(curved((x-35,292),((x-12,280),(x+12,280),(x+33,290))), '#8b5051',7)
  line(curved((308,393),((311,398),(321,398),(328,394))), '#de936f',4)
  path(curved((286,431),((302,436),(339,436),(354,431)),((349,483),(293,483),(286,431))), '#942955',INK,5)
  oval(320,454,19,7,'#ff9899')
  path(curved((113,235),((71,263),(52,436),(152,453)),((132,404),(134,282),(169,250))), '#255a79')
  path(curved((527,235),((569,263),(588,436),(488,453)),((508,404),(506,282),(471,250))), '#255a79')
 if part=='gap':
  for y in range(5):
   for x in range(6):d.rectangle(((192+x*19)*n,(175+y*19)*n,(211+x*19)*n,(194+y*19)*n),['#384561','#99a5b9'][(x+y)%2])
 if part.startswith('eyes'):
  for x in [230,410]:
   if x==410 and part=='eyes-wink':
    line(curved((x-42,365),((x-13,332),(x+21,332),(x+46,353))),INK,12);continue
   oval(x,349,42,48,'white')
   oval(x,350,35,46,'#16334a');oval(x,362,27,30,'#15949a');oval(x,345,18,31,'#101d35')
   oval(x-11,329,13,12,'white');oval(x+16,368,7,7,'#bcfff1')
   line(curved((x-48,347),((x-35,298),(x+31,292),(x+49,341))),INK,11)
   line([(x-37,320),(x-53,311)] if x==230 else [(x+37,320),(x+53,311)],INK,8)
 if part=='fringe':
  path(curved((88,302),((51,100),(210,21),(326,44)),((470,15),(589,174),(553,309)),
              ((500,300),(415,249),(379,177)),((389,229),(395,244),(428,266)),
              ((368,266),(345,237),(326,210)),((332,246),(330,263),(312,282)),
              ((275,266),(253,222),(252,177)),((247,257),(216,281),(173,283)),
              ((182,266),(188,254),(187,232)),((168,266),(129,291),(88,302))), '#236180')
  path(curved((95,266),((104,90),(228,40),(320,57)),((409,35),(515,99),(538,246)),((495,209),(461,180),(448,139)),((457,179),(462,189),(471,200)),((400,155),(354,130),(339,94)),((333,119),(331,134),(315,149)),((312,126),(296,101),(283,95)),((279,116),(244,141),(224,143)),((234,126),(234,122),(233,109)),((185,182),(129,201),(95,266))), '#347e95',None)
  line(curved((133,182),((175,113),(229,98),(253,95))), '#70bfbc',14)
  line(curved((278,91),((290,89),(304,88),(315,89))), '#70bfbc',13)
  line(curved((353,89),((402,94),(440,114),(465,144))), '#5baab2',12)
  for dx in [0,30]:
   line([(444+dx,191),(475+dx,163)],INK,16);line([(444+dx,191),(475+dx,163)],GOLD,9)
 out=im.resize((640,640),Image.Resampling.LANCZOS)
 if part=='gap':
  from PIL import ImageChops,ImageFilter
  out.putalpha(ImageChops.multiply(out.getchannel('A'),art('fringe').getchannel('A').filter(ImageFilter.MinFilter(7))))
 return out
@lru_cache(None)
def background():
 im=Image.new('RGB',(984,984),'#101d29');d=ImageDraw.Draw(im)
 for j in range(12,985,40):
  d.line((12,j,972,j),fill='#182936');d.line((j,12,j,972),fill='#182936')
 d.ellipse((130,136,854,860),fill='#193541',outline='#2c5660',width=2)
 return im
def arrow(d,x1,y,x2,color):
 d.line((x1,y,x2,y),color,8)
 d.polygon([(x2+10,y),(x2-14,y-15),(x2-14,y+15)],color)
def draw(t,exploded=False):
 im=background().copy();d=ImageDraw.Draw(im)
 if not exploded:
  stage=t<5.42;gap=stage
  amount=ease((t-.42)/1.16)*(1-ease((t-4.85)/.73)) if stage else ease((t-7.22)/1.14)
  x,y=172,179
  tile(im,art('base'),x,y)
  tile(im,art('eyes'),x,y)
  if gap:tile(im,art('gap'),x,y)
  tile(im,art('fringe'),x+amount*166,y)
  accent=CORAL if stage else MINT
  msg='앞머리만 옆으로 옮기면' if t<1.62 else '이마 자리에 빈칸이 생겨요' if stage else '가려진 이마도 미리 그려 두면' if t<7.42 else '앞머리가 움직여도 빈틈이 없어요'
  label(d,492,80,'이마를 비워 둔 경우' if stage else '이마를 채워 둔 경우',44,accent)
  if .15<amount<.97:arrow(d,426,163,573,GOLD)
  if amount>.92:
   d.rounded_rectangle((354,345,483,456),18,outline=accent,width=7)
   d.line((354,405,257,405,211,353),accent,5)
   d.rounded_rectangle((59,282,232,357),22,fill=accent)
   label(d,145,318,'빈칸' if stage else '이마',39,INK)
  label(d,492,907,msg,42)
 else:
  # Same portrait, with the movable pieces pulled apart on the viewer's plane.
  progress=ease((t-.1)/1.18)*(1-ease((t-4.04)/1.07))
  x=172;y=177
  tile(im,art('base'),x,y+progress*30)
  if t<3.12:tile(im,art('gap'),x,y+progress*30)
  tile(im,art('eyes-wink' if t>5.19 else 'eyes'),x,y+progress*40)
  tile(im,art('fringe'),x+progress*50,y-progress*155)
  if progress>.7:
   for pos,word,y1,x1,where in [(62,'앞머리',167,271,1),(922,'눈',569,651,-1),(62,'이마',423,390,1)]:
    co=MINT if word!='이마' or t>3.12 else CORAL
    d.line((pos+62*where,y1,x1,y1),co,5)
    d.ellipse((x1-8,y1-8,x1+8,y1+8),fill=co)
    label(d,pos+27*where,y1-36,word,36,co)
  label(d,492,907,'따로 움직일 부분을 분리' if t<3.1 else '가려진 곳을 채운 뒤 다시 겹치기',40,GOLD)
 return im
