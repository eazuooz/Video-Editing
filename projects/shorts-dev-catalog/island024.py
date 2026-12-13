"""Independent island cross-section for 024. Continuous demonstration field, not game data."""
from series import *
from math import floor,sin,exp,cos,pi,isclose
from functools import lru_cache

def connected(cells):
 todo=set(cells);q=[todo.pop()]
 while q:
  x,y=q.pop()
  for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
   if p in todo:
    todo.remove(p);q.append(p)
 return not todo

def coast():
 # Start with a two-by-two island. Each pass doubles the resolution.
 land={(2,2),(2,3),(3,2),(3,3)};n=6
 layers=[]
 for step in range(4):
  n*=2
  source={(x*2+i,z*2+j) for x,z in land for i in range(2) for j in range(2)}
  add=set();drop=set()
  for z in range(1,n-1):
   for x in range(1,n-1):
    p=x,z
    count=sum(q in source for q in [(x+1,z),(x-1,z),(x,z-1),(x,z+1)])
    # Only isolated edits on four-connected boundaries. No detached pixels or holes.
    if count in (0,4) or value(x,z,step+120)<.1:continue
    if any(max(abs(x-i),abs(z-j))<2 for i,j in add|drop):continue
    if p in source and count<=3 and connected(source-drop-{p}):drop.add(p)
    if p not in source and count>0:
     around={(x+i,z+j)for i in (-1,0,1)for j in (-1,0,1)if (i or j) and (x+i,z+j) not in source}
     if around and connected(around):add.add(p)
  if step==0:add={(8,5)};drop={(4,6)}
  land=(source-drop)|add
  assert connected(land) and connected({(x,z)for x in range(n)for z in range(n)}-land)
  assert len(add)*len(drop)>0 and not add&drop
  assert all(0<x<n-1 and 0<z<n-1 for x,z in land)
  layers.append(dict(size=n,add=sorted([list(p)for p in add]),drop=sorted([list(p)for p in drop]),land=len(land)))
 return layers,land

def climate(x,z):
 def bounded(t):return round(max(0,min(1,t)),4)
 return bounded(.5+(48-z)/42),bounded(.5+(x-48)/38)
def forest_pair(land):
 points=[(38,36),(58,36)]
 assert all(k in land for k in points)
 a,b=[climate(*p) for p in points]
 assert a[0]==b[0]>.7 and a[1]<.3<.7<b[1]
 assert all(.0<=k<=1 for k in a+b)
 return [dict(x=x,z=z,temp=climate(x,z)[0],wet=climate(x,z)[1])for x,z in points]

@lru_cache(maxsize=4096)
def value(i,j,k):
 v=hashlib.sha256(f'024/{i}/{j}/{k}'.encode()).digest()
 return int.from_bytes(v[:2],'little')/32767.5-1

def field(x,z,scale,seed):
 a=x*scale+.34;b=z*scale+.72
 i,j=floor(a),floor(b)
 def smooth(t):return t*t*(3-2*t)
 u,v=smooth(a-i),smooth(b-j)
 return sum(value(i+dx,j+dz,seed)*wx*wz for dx,wx in enumerate((1-u,u))for dz,wz in enumerate((1-v,v)))
def strata(x,z):
 return (3.5*exp(-.11*x*x-.20*z*z)+.49*field(x,z,.41,1),
         .54*field(x,z,1.23,2),.16*field(x,z,3.69,3))
def surface(x,z,layers=3,relief=1):
 return 4.3+relief*sum(strata(x,z)[:layers])

def density(x,y,z,cave):
 ground=surface(x,z)-y
 if not cave:return ground
 # Ground intersected with the outside of two distinct, enclosed negative volumes.
 chamber=((x+.55)/1.8)**2+((y-3.18)/1.43)**2+(z/1.42)**2-1
 tube=((y-(2.54+.35*sin(x*3.4)))/.39)**2+((z-.35*cos(2*x))/.56)**2+(max(0,abs(x-3.24)-1.35)/.38)**2-1
 return min(ground,chamber,tube)
def medium(x,y,z,cave):
 if density(x,y,z,cave)>0:return 'rock'
 if cave and x<1.4 and y<2.83:return 'water'
 return 'air'
def column(x,z,cave):
 # Find transition heights without relying on an exact pixel at a boundary.
 out=[];prev=None
 for j in range(231):
  h=10-j/20;a=medium(x,h,z,cave)
  if a!=prev:
   if prev is not None:
    lo,hi=h,h+.05
    for _ in range(29):
     mid=(lo+hi)/2
     if medium(x,mid,z,cave)==prev:hi=mid
     else:lo=mid
    out.append([prev,a,round((lo+hi)/2,6)])
   prev=a
 return out

def test():
 # Hardest camera first. Compare one identical surface and two different interiors.
 full=column(0,0,False);wet=column(0,0,True);dry=column(3.24,0,True)
 assert full==wet[:1] and [k[1]for k in wet]==['rock','air','water','rock']
 assert isclose(wet[2][2],2.83) and wet[1][2]-wet[3][2]>2.5
 assert [k[1]for k in dry]==['rock','air','rock'] and dry[1][2]-dry[2][2]<.8
 for j in range(-22,23):
  for i in range(-48,49):
   x,z=i/10,j/10
   h=surface(x,z)
   assert density(x,h-.08,z,True)>.0 and density(x,h+.08,z,True)<.0
   assert isclose(surface(x,z,relief=.14)-4.3,(h-4.3)*.14,abs_tol=1e-10)
 profile=[[i/20]+[round(surface(i/20,0,k),6) for k in (1,2,3)]for i in range(-96,97)]
 rough=[sum(abs(a[k]+c[k]-2*b[k])for a,b,c in zip(profile,profile[1:],profile[2:]))for k in (1,2,3)]
 assert 0<rough[0]<rough[1]<rough[2]
 changes,land=coast()
 return dict(profile=profile,roughness=rough,changes=changes,forestPair=forest_pair(land),waterLevel=2.83,
             solid=full,hollow=wet,dryTunnel=dry,verifiedTopPositions=45*97,probeXZ=[[0,0],[3.24,0]],engineCapture=False)
if __name__=='__main__':
 out=test();f=W/('island024-'+sha(Path(__file__))[:16]+'.json')
 if not f.exists():store(f,out)
 assert read(f)==out
 print(f.name,sha(f),out['solid'],out['hollow'],out['dryTunnel'],out['roughness'])
