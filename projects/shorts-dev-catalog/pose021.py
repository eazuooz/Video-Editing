"""Block two views of a courier pier from the logged deterministic experiment."""
from couriers021 import *
from functools import lru_cache
from math import pi,sin,floor
@lru_cache(None)
def dataset():
 p=read(P/'trials/021-couriers.json')
 assert p['model']==sha(P/'couriers021.py') and sha(Path(p['result']))==p['resultSha']=='3d0464e3763e4829ae6eee2b0cafd7155012b25b6804a94b7ee0d46e5da77f1e'
 d=read(Path(p['result']))
 assert d==json.loads(json.dumps(tests()))
 return d
def ease(t):
 u=max(0,min(1,t));return u*u*(3-2*u)
def frame(num,i,local,sec,t):
 info=dataset();actors=[]
 def actor(id,x,z,angle,color,moving=True,size=1):
  actors.append(dict(id=id,color=color,far=False,idle=not moving,x=x,z=z,yaw=angle,phase=(sec*1.36+id*.29)%1,size=size))
 mode=1 if i<=9 else 2 if i<=17 else 3 if i<=23 else 4 if i<=29 else 5
 cam=[0,6.7,-7.8,0,.7,0,43];state=[0]*8;turn=0
 if mode==1:
  v=ease(t)if i==3 else 1
  cam[0]=1.32*(1-v);cam[2]-=1.33*(1-v)
  actor(0,-3.05+1.63*v,0,90,2,v<1)
  actor(1,3.05-1.63*v,0,-90,1,v<1)
  # The two figures report from separate views. Only one key exists on the authorised pier.
  localClaims=0 if i==3 else (int(t>.18)+int(t>.56) if i==4 else 2 if i<=6 else 0)
  first=info['requests'][1];second=info['requests'][2]
  assert first[2] and not second[2] and first[3]==second[3]=='orange'
  accepted=i==8 and t>.47 or i==9
  state=[localClaims,int(accepted),int(i==9 and t>.38),int(i==6),ease(t*2)if i==7 else 0,ease(t*2-1)if i==7 else 0,0,0]
 elif mode==2:
  d=info['correction'];assert d['after']==[1,1] and d['replayed']==[8]
  cam=[0,11,-6.9,0,0,0,46]
  wait=d['waitExample'];delay=wait['reply']-wait['pressed']
  # Cue 12 synchronises a second press on both piers. Only the lower lane predicts.
  for row in (0,1):
   z=1.96-4.05*row
   if i<=12:
    age=local-9-(0 if row and i==12 else delay)
    x=0 if i==10 or row and i==11 else min(1,max(0,age/58))
    y=0;walk=0<x<1
   else:
    x=0 if not row else 1 if i<=14 else 1-ease(t*1.8)if i==15 else 0
    y=0 if not row or i<14 else ease(t*1.9) if i==14 else 1-ease(t*1.8)if i==15 else ease((t-.44)*2.3) if i==16 else 1
    walk=0<y<1 or 0<x<1
   angle=-114 if row and i==15 and walk else 0 if y>0 or row and i>=16 else 90
   actor(2,-1.65+x*3.3,z-.64+y*1.45,angle,1 if row else 2,walk,.87)
  state=[int(i>=13 and (t>.33 or i>13)),int(i>=15 and (t>.57 or i>15)),delay,local-9,int(i>=14),int(i>=16),0,0]
 elif mode==3:
  cam=[0,24,-8,0,0,0,46]
  run=0 if i<=22 else min(t*22,21.999)
  turn=int(run);f=run-turn
  left,right=info['pairedTurns'][turn:turn+2];x0=left['lead'][0];x1=right['lead'][0]
  assert all(x['last']==[x['lead'][0]+19,9]for x in (left,right))
  state=[x0+(x1-x0)*f,int(i>=21),int(i>=22),int(x0!=x1),info['order']['turn'],x0,x1,0]
 elif mode==4:
  cam=[0,6.5,-8.25,0,.55,.25,46]
  for side in (0,1):actor(1,(2*side-1)*3.22,.36,124-248*side,0,False,1)
  bird=int(i>=28);private=i==29 and t>.55
  draws=info['bonus'];sample=2 if private else 0 if not bird else 1
  amounts=[draws[0][0][1],draws[sample][0][1]]
  if i==24:amounts=[0,0]
  if i==25:amounts=[2,1]
  if i==26:amounts=[0,0]
  if i==27 and t<.38:amounts=[0,0]
  if i==28:amounts=[0,0]
  state=[*amounts,bird,int(private),3,draws[0][1][-1]['value'],draws[sample][1][-1]['value'],0]
 else:
  cam=[0,10,-7,0,0,0,46]
  slot=min(6,int(7*t));late=i==33
  _,turn,run=info['turns']['late' if late else 'onTime'][slot]
  progress=turn+(min(1,t*7-slot) if run else 0)
  x=-3.1+max(0,progress-2)*1.13
  for row in (0,1):actor(2,x,1.85-3.7*row,90,1+row,run and progress>=2)
  state=[int(run),slot,int(late),2,int(slot>=(4 if late else 1)),progress,0,0]
 return dict(frame=num,cue=i,local=local,sec=sec,t=t,cam=cam,mode=mode,queries=turn,actors=actors,state=state)
def row(*args):
 return json.dumps(frame(*args),separators=(',',':'))+'\n'
if __name__=='__main__':
 for i in [*range(3,18),*range(20,30),32,33,34]:
  f=[frame(j,i,j,3*i+j/60,j/180)for j in range(181)]
  if i==12:
   for lane in (0,1):assert next(k for k,v in enumerate(f)if v['actors'][lane]['x']>-1.65)==10+12*(1-lane)
  if i==17:assert all(a['x']==-1.65 for a in f[-1]['actors']) and f[-1]['actors'][1]['z']>-1.4
  if i==23:assert f[0]['state'][0]==0 and f[-1]['state'][0]==17
  if i==29:assert f[0]['state'][:2]==[2,1] and f[-1]['state'][:2]==[2,2]
  if i==33:assert {v['queries']for v in f if not v['state'][0]}=={2}
 print('28 cues, 5068 states checked, logical movement only')
