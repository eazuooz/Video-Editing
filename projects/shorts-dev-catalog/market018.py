"""Original, measured market experiments for 018. No claim about game internals."""
from decisions import *
from collections import deque
from itertools import combinations
from math import dist,cos,sin,pi
from functools import lru_cache

# D1 count actual queries separately from the poses presented on screen.
def ask(guest,step):
 return ((guest%10)+step//15)%2
def budget(interval):
 events=[]
 for step in range(60):
  due=[(guest,ask(guest,step))for guest in range(100) if (step-guest)%interval==0]
  events.append(dict(tick=step,poses=100,queries=due))
 return dict(requests=sum(len(e['queries']) for e in events),poses=sum(e['poses']for e in events),timeline=events)
# D2 change one parameter at a time. Local directions are measured from the performer.
def reaction(distance,turn,curious):
 visible=cos(turn*pi/180)>=.49 and distance<=6
 return dict(distance=distance,turn=turn,curious=curious,
  delayFrames=round(5+distance*6) if visible else None,move='pass' if not visible else ('approach' if curious else 'detour'),
  displacement=0 if not visible else round((7-distance)*(.5 if curious else -.28),3))
# D3 equal starting conditions. One movement cycle lasts eight seconds.
def fork(shared):
 starts=[(-.68,-2.3),(.68,-2.3),(-.68,-3.85),(.68,-3.85)]
 choices=[]
 def choose(seat):
  choices.append(seat)
  return 1 if seat%2 else -1
 lead=choose(1) if shared else None
 targets=[lead if shared else choose(i)for i in range(4)]
 frames=[];gap=1e3;obstacle=[];clearance=1e3
 for j in range(481):
  t=j/480;pts=[];walker=[0,round(-1+1.25*t,5)];obstacle.append(walker)
  for i,((x,z),target)in enumerate(zip(starts,targets)):
   u=z+7*t
   p=max(0,min(1,(u-.55)/2.6))
   lateral=x+target*3.1*(p*p*(3-2*p))
   # Local lane offset around a slower walker, no re-selection of destination.
   near=max(0,1-abs(u-walker[1])/1.65)
   offset=(.72 if x>0 else -.72)*sin(.5*pi*near)**2 *min(1,max(0,2.2-abs(lateral-walker[0])))
   pts.append([round(lateral+offset,5),round(u,5)])
  clearance=min(clearance,min(dist(a,walker)for a in pts))
  gap=min(gap,min(dist(a,b) for a,b in combinations(pts,2)))
  frames.append(pts)
 assert gap>=1.25 and clearance>1.0,(gap,clearance)
 return dict(walker=obstacle,minClearance=round(clearance,4),targets=targets,decisions=choices,trajectories=frames,minGap=round(gap,4))
# D4 a cell is one unit away regardless of direction. A new barrier only closes (3, 3).
goal=(3,6)
stalls={(1,1),(5,1),(0,3),(2,3),(4,3),(6,3),(1,5),(5,5)}
def flood(blocked):
 walls=stalls|({(3,3)} if blocked else set())
 allowed={(x,y)for x in range(7)for y in range(7)}-walls
 def neighbors(p):
  x,y=p
  return [k for k in [(x,y+1),(x-1,y),(x+1,y),(x,y-1)] if k in allowed]
 cost={goal:0};work=deque([goal])
 while work:
  a=work.popleft()
  for b in neighbors(a):
   if b in cost:continue
   cost[b]=cost[a]+1;work.append(b)
 assert set(cost)==allowed
 arrows={p:next(q for q in neighbors(p) if cost[q]==cost[p]-1) for p in allowed if p!=goal}
 def route(cell):
  points=[cell]
  while cell!=goal:
   nxt=arrows[cell]
   assert nxt not in walls and cost[nxt]==cost[cell]-1 and dist(nxt,cell)==1
   points.append(nxt);cell=nxt
  return points
 for p in sorted(allowed):assert len(route(p))==cost[p]+1
 return dict(stalls=sorted(walls),layers=[[x,y,cost[x,y],*arrows.get((x,y),(x,y))] for x,y in sorted(allowed)],
  paths=[route((x,0)) for x in [1,3,5]],reroute=route((3,2)))
def verify_market():
 regular,cheap=budget(1),budget(6)
 assert regular['requests']==regular['poses']==cheap['poses']==6000 and cheap['requests']==1000
 r=[reaction(*args)for args in [(2,0,True),(2,0,False),(5,0,True),(2,120,True),(8,0,True)]]
 assert [a['move'] for a in r]==['approach','detour','approach','pass','pass']
 assert r[2]['delayFrames']>r[0]['delayFrames'] and 0<r[2]['displacement']<r[0]['displacement']
 separate,together=fork(False),fork(True)
 assert separate['trajectories'][0]==together['trajectories'][0]
 assert len(set(separate['targets']))==2 and len(set(together['targets']))==1
 assert len(separate['decisions'])==4 and len(together['decisions'])==1
 open_,closed=flood(False),flood(True)
 assert open_['reroute'][1]==(3,3) and closed['reroute'][1]==(2,2)
 assert len(closed['reroute'])-len(open_['reroute'])==4
 return dict(D1=[regular,cheap],D2=r,D3=[separate,together],D4=[open_,closed])
if __name__=='__main__':
 data=verify_market()
 f=W/('market018-'+sha(Path(__file__))[:16]+'.json')
 normalized=json.loads(json.dumps(data))
 if f.exists():assert read(f)==normalized
 else:store(f,normalized)
 print(f.name,sha(f),[x['reroute']for x in data['D4']], [x['minGap']for x in data['D3']])
