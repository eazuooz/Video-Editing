from base import *
from PIL import Image,ImageDraw,ImageColor
import random
G=W/'sprites';G.mkdir(exist_ok=True)
rng=random.Random(12)
ink='#141830';sun='#ffd471';lt='#fff8d9';red='#ff6567';aqua='#55edcc'
def new(w,h):
 global im,d
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
def out(s):im.save(G/(s+'.png'))
def box(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),c)
def ell(x,y,w,h,c,edge=None,b=1):d.ellipse((x-w,y-h,x+w,y+h),c,outline=edge,width=b)
def line(ps,c,w=1):d.line(ps,c,width=w,joint='curve')
def poly(ps,c):d.polygon(ps,c)
def scene(name,colors):
 new(540,540)
 for y in range(540):
  a,b=[ImageColor.getrgb(v) for v in colors];box(0,y,540,1,tuple(int(i+(j-i)*y/540) for i,j in zip(a,b)))
 for j in range(130):
  x=rng.randrange(540);y=rng.randrange(370);box(x,y,rng.choice([1,1,2]),1,'#ffedba')
 ell(391,128,62,62,'#ffe4a6');ell(389,128,53,53,'#ffedbf')
 for j in range(14):
  x=rng.randrange(540);y=rng.randrange(120,280)
  for a in range(3):box(x-rng.randrange(60),y+a*4,rng.randrange(15,100),2,'#ffd4ac')
 if name=='city':
  for k,c in enumerate(['#847ca1','#534877','#29365b']):
   for x in range(-10,540,34):
    h=rng.randrange(95,278)-k*36;w=rng.randrange(27,51)
    box(x,430-h,w,h+160,c);box(x+4,424-h,w//2,8,c);box(x+8,407-h,1,24,c)
    for a in range(3,w-6,8):
     for b in range(440-h,520,12):
      if rng.random()<.35:box(x+a,b,4,6,rng.choice([sun,'#c2a6ac','#fbab79']))
 else:
  for k,c in enumerate(['#517594','#245677','#18354e']):
   for x in range(-100,640,55):
    y=rng.randrange(185,275)+48*k
    poly([(x-90,450),(x,y),(x+120,456)],c)
    poly([(x,y),(x+15,y+95),(x+120,456)],['#426081','#1e445c','#142f49'][k])
  box(0,368,540,172,'#184e6d')
  for _ in range(270):
   box(rng.randrange(540),rng.randrange(376,540),rng.randrange(3,36),2,rng.choice(['#33798c','#286079','#3ba295']))
 out(name)
scene('city',['#373771','#ff9864']);scene('lake',['#122554','#69dfd0'])
new(220,120)
box(3,9,214,111,'#21203d')
for x in range(9,200,30):
 for y in range(30,119,28):
  box(x,y,21,21,'#121733');box(x+2,y+2,16,15,'#49577e');box(x+3,y+3,14,3,'#f6b15c')
box(0,0,220,18,ink);box(1,1,218,6,sun);box(3,7,214,6,'#cd6759')
for x in range(7,217,18):box(x,8,2,5,ink)
out('roof')
new(520,100)
box(0,4,520,96,ink);box(0,4,520,22,'#40867d');box(0,4,520,6,'#75e8aa')
for x in range(0,520,16):
 box(x,2,8,5,'#9df9ad');box(x+5,0,2,4,'#7ecd9d');box(x+8,20,rng.randrange(1,8),rng.randrange(7,28),'#2b6059')
for _ in range(165):box(rng.randrange(520),rng.randrange(46,100),7,4,'#2e3752')
out('grass')
new(24,24);ell(12,12,11,11,'#ffb94d',ink,2);ell(12,12,8,8,'#fffabc');out('coin')
new(32,32);ell(16,16,15,15,'#7bedff',ink);ell(16,16,12,12,'#2875e8');ell(16,16,9,9,'#113688')
poly([(18,3),(7,18),(15,17),(12,28),(24,12),(17,13)],lt);out('orb')
new(40,40);poly([(20,0),(25,14),(39,20),(26,25),(20,39),(14,25),(0,20),(14,14)],sun);poly([(20,5),(23,16),(32,20),(23,23),(20,34),(17,23),(7,20),(17,16)],lt);out('star')
new(40,40);ell(12,19,10,10,sun,ink,2);ell(12,19,4,4,ink);box(20,16,20,7,ink);box(20,17,18,5,sun);box(28,20,4,7,sun);box(35,20,3,8,sun);out('key')
new(64,64);ell(32,46,13,17,'#ffd896',ink,2);ell(32,45,10,15,lt)
for x in [27,37]:ell(x,48,1,3,ink)
ell(32,27,30,15,'#753452',ink,2);ell(32,22,28,21,'#fa6258',ink,2)
for x,y,w in [(18,18,5),(36,10,6),(50,22,4),(30,31,3)]:ell(x,y,w,w-1,lt)
out('cap')
new(64,64)
for x in (17,47):ell(x,25,14,9,'#87e7e6',lt,2)
ell(32,34,11,15,sun,ink,2);ell(32,37,8,10,'#ffffbb');ell(32,24,8,7,ink);out('fly')
for j in range(6):
 new(48,56)
 # Running pose, separate contact, flight, landing and tucked roll silhouettes.
 v=[-7,-3,3,7,0,0][j]
 for k in (-1,1):
  x=24+v*k;y=53-(4 if v*k<0 else 0)
  line([(24,39),(x,y-2)],ink,6);box(x-3,y-3,10,5,ink);box(x-2,y-3,7,2,sun)
 box(13,25,21,21,ink);box(15,28,17,15,'#3187ad');box(17,38,12,4,'#61d1ce')
 box(6,28,10,14,ink);box(7,30,7,9,'#b85640');box(7,30,7,4,sun)
 line([(24,33),(25-v,39)],ink,6);ell(26-v,39,3,3,lt,ink)
 for x in [13,30]:
  poly([(x-4,18),(x,0),(x+9,12)],ink);poly([(x,13),(x+1,5),(x+6,13)],'#ffab87')
 ell(24,19,16,12,lt,ink,2);ell(31,23,9,5,'#fbd6a0')
 for x in (26,35):box(x,16,3,5,ink)
 box(32,22,3,2,ink);box(18,22,5,2,red)
 box(12,28,22,5,'#ff534d');line([(15,30),(6,26+j%3),(0,29-j%2)],red,4)
 out('runner'+str(j))
# 16×16 indexed sprite. Only slot 3 changes, including in the actual game.
rows=['0000000000000000','0000000011100000','0000011133310000','0000133333331000','0001333333333100','0013355333333310','0013553333333310','0133333133331310','0133333133331310','0133333331133310','0133366333336610','0133333333333310','0013333333333100','0001111111111000','0000000000000000','0000000000000000']
colors=['#00000000',ink,lt,'#ff595e',sun,'#ffe5ca','#ffab9f','#514486','#3098fb','#adf678','#92fcde','#4388a1','#cb7dff','#ffa54b','#ededff','#d7a371']
save(G/'grid.json',dict(rows=rows,colors=colors))
for j,c in enumerate([colors[3],colors[8],colors[9]]):
 new(16,16)
 for y,row in enumerate(rows):
  for x,a in enumerate(row):box(x,y,1,1,c if a=='3' else colors[int(a)])
 out('slime'+str(j))
new(4,4);box(0,0,4,4,'white');out('white')
