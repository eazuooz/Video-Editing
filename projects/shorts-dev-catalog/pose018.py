"""Market camera blocking and pose score, built from the same queries used in the narration."""
from market018 import *
from math import atan2, degrees, floor
@lru_cache(maxsize=1)
def dataset():
 e=read(P/'trials/018-source-notes.json')['experiment']
 assert sha(P/'market018.py')==e['sha256'] and sha(W/e['result'])==e['resultSha']
 a=read(W/e['result'])
 assert a==json.loads(json.dumps(verify_market()))
 return a
def ease(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def blend(a,b,t):return a+(b-a)*t
def angle(a,b):return degrees(atan2(b[0]-a[0],b[1]-a[1]))
def circ(r,d):
 a=6
 d=d%(4*a+2*pi*r)
 if d<2*a:return [-r,a-d,180.]
 d-=2*a
 if d<pi*r:
  q=d/r
  return [-r*cos(q),-a-r*sin(q),180-degrees(q)]
 d-=pi*r
 if d<2*a:return [r,d-a,0.]
 q=(d-2*a)/r
 return [r*cos(q),a+r*sin(q),-degrees(q)]
def row(num,i,local,sec,t):
 j=dataset();guests=[];marks=[];cells=[]
 def guest(who,x,z,direction,phase,color=0,far=False,still=False,scale=1):
  guests.append(dict(id=who,x=x,z=z,yaw=direction,phase=phase%1,color=color,far=bool(far),idle=bool(still),size=scale))
 def mark(a,b,k,col,weight=1):
  marks.append(dict(x=a[0],z=a[1],u=b[0],v=b[1],shape=k,color=col,w=weight))
 cam=[0,12,-10,0,0,0,42];queries=0;mode=1;turn=0
 if i<=13:
  # Four closed lanes. Mesh detail, position and question rate are separate variables.
  wide=0 if i<=6 else ease(t) if i==7 else 1 if i<=10 else 1-ease(t*2) if i==11 else 0
  cheap=i>=9
  due=j['D1'][int(cheap)]['timeline'][local%60]['queries']
  asks=dict(due);queries=len(due)
  n=0
  for lane,count in enumerate([16,22,28,34]):
   r=1.55+lane*1.6;length=24+2*pi*r
   for a in range(count):
    d=length*(a+.23*lane)/count+sec*1.13+2
    x,z,h=circ(r,d)
    if n==0:
     rad=h*pi/180
     dx,dz=sin(rad),cos(rad)
     # Look back at the walker across the inside edge. Track the subject as the camera rises.
     cam=[blend(x+dx*1.1-dz*1.53,0,wide),blend(2.38,34.5,wide),blend(z+dz*1.1+dx*1.53,-15,wide),x*(1-wide),.87*(1-wide),z*(1-wide),blend(60,48,wide)]
     mark([x+.15, z],[x+.15+dx*.8,z+dz*.8],1,1)
    lod=(i==8 and t>=.46 or i>=9) and (wide>.5 or n!=0 and dist((x,z),(guests[0]['x'],guests[0]['z']))>4)
    guest(n,x,z,h,d/1.28+.167*n,1 if not n else 0,lod)
    if i>=12 and not lod:asks[n]=ask(n,local)
    if i in (6,9,10,12,13) and n in asks:mark([x,z],[x,z],2,2,.75)
    n+=1
  queries=len(asks)
 elif i<=19:
  mode=2;cam=[.27*sin(sec*.45),11.1,-6.7,0,0,-.82,49]
  turn=0 if i<18 else 120*(ease(t) if i==18 else 1)
  guest(4,0,0,180-turn,sec/2,4,False,True)
  # Equal radii at ±39 degrees, then near vs far and a new facing direction.
  def spoke(angle,r):return [sin(angle*pi/180)*r,-cos(angle*pi/180)*r]
  if i in (15,16):cases=[(-44,3,True),(44,3,False)]
  elif i==17:cases=[(-35,3,True),(35,5.7,True)]
  else:cases=[(-15,3,True),(112,3.4,True),(-60,3.95,True)]
  for k,(ang,r,cur) in enumerate(cases):
   plan=reaction(r,ang-turn,cur)
   elapsed=t*180 if i in (16,17) else 180 if i==19 else 0
   if i==19:elapsed=t*180
   u=ease((elapsed-(plan['delayFrames'] or 0))/95)
   # Put floor marks in metres. Stop before reaching the performer.
   progress=u*min(r-1.35,plan['displacement'])
   start=spoke(ang,r);end=spoke(ang,r-min(r-1.35,plan['displacement']))
   x,z=spoke(ang,r-progress)
   col=1 if plan['move']=='approach' else 3 if plan['move']=='detour' else 5
   phase=progress/1.28 if 0<u<1 else sec/2
   if i==19 and plan['move']=='pass':
    z+=1.12*t;phase=t*.875
    guest(k+1,x,z,0,phase,col)
   else:guest(k+1,x,z,angle(start,[0,0])+(180 if progress<0 else 0),phase,col,False,not(0<u<1))
   if elapsed>0 and plan['move']!='pass':mark(start,end,1,col)
   if i in (15,17):mark([0,0],start,0,col,.45)
   if i==19 and plan['move']=='pass':mark([x,z],[x,z],2,5,1.28)
 elif i<=23:
  mode=3;cam=[.27*sin(sec*.4),12.7,-7.9,0,0,.33,46]
  shared=i>=22
  u=(.38*t if i==20 else .38+.62*t) if not shared else (.44*t if i==22 else .44+.56*t)
  if i==22: u=.44*ease(t)
  run=j['D3'][int(shared)];pts=run['trajectories'];q=min(480,round(u*480))
  queries=len(run['decisions']);cx,cz=run['walker'][q]
  guest(5,cx,cz,0,1.25*u/1.28,5)
  for k,(x,z) in enumerate(pts[q]):
   h=angle(pts[max(0,q-2)][k],pts[min(480,q+2)][k])
   col=1 if run['targets'][k]==1 else 3
   guest(k,x,z,h,u*7/1.28+k*.21,col,False,False,.85 if k>=2 else 1)
   for b in range(0,q,8):mark(pts[b][k],pts[min(b+8,q)][k],0,col,.46)
   if abs(z-cz)<1.48:mark([cx,cz],[x,z],0,2,.48)
 else:
  mode=4;cam=[0,15.8,-5.9,0,0,-.15,43]
  rerouted=i>=28
  data=j['D4'][int(rerouted)]
  def world(node):return ((node[0]-3)*1.42,(node[1]-3)*1.42)
  wave=(floor(t*11.5) if i==25 else floor(t*31) if i==28 else -1 if i==24 else 40)
  for x,z,d,nx,nz in data['layers']:
   if i==27 and (x,z)==(3,3):continue
   cells.append(dict(x=x,z=z,d=d,nx=nx,nz=nz,seen=d<=wave))
  for x,z in data['stalls']:
   mark(world((x,z)),world((x,z)),3,3 if (x,z)==(3,3) else 0)
  if i==27:mark(world((3,3)),world((3,3)),3,3)
  paths=data['paths'] if i in (24,29) else [data['reroute']]
  for k,path in enumerate(paths):
   u={24:.23*t,25:0,26:t,27:0,28:max(0,(t-.28)/.72),29:(9.8,6,8)[k]*t/(len(path)-1)}[i]
   a=(len(path)-1)*u
   b=min(len(path)-2,floor(a));ab=world(path[b]);cd=world(path[b+1])
   x,z=[blend(p,q,a-b)for p,q in zip(ab,cd)]
   guest(k,x,z,angle(ab,cd),a*1.42/1.28 if i not in (25,27) else sec/2,[1,4,2][k],False,i in (25,27),.65)
   if i in (26,27,28,29):
    for l,(p1,p2) in enumerate(zip(path,path[1:])):
     if i==27 and l:break
     if i==28 and (len(path)-1-l)>wave:continue
     mark(world(p1),world(p2),1,3 if i==27 else [1,4,2][k],1.58 if i==27 else .78)
 assert len(guests)==(100 if mode==1 else 5 if mode==3 else len(guests))
 def rnd(x):
  if isinstance(x,float):return round(x,5)
  if isinstance(x,(list,tuple)):return [rnd(v) for v in x]
  if isinstance(x,dict):return {k:rnd(v) for k,v in x.items()}
  return x
 state=rnd(dict(frame=num,cue=i,local=local,sec=sec,t=t,mode=mode,cam=cam,turn=turn,queries=queries,actors=guests,marks=marks,cells=cells))
 return json.dumps(state,separators=(',',':'))+'\n'
