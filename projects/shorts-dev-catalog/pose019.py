"""Pilot authored in terms of display boundaries. The delivery score uses measured speech durations."""
from timing019 import simulate
from functools import lru_cache
@lru_cache(None)
def fixture():return simulate()
def scalar(start,end,t):return max(0,min(1,(t-start)/(end-start)))
def pose(i,t):
 f=fixture();p=scalar(.13,.85,t);u=round(p*60)
 if 3<=i<=8:
  b=f['D1']['bendSamples']
  return 1,b['60'][u]/60,b['30'][u]/60,u
 if 9<=i<=13:
  progress={9:p,10:1,11:1,12:1+p,13:p*2}[i]
  x=progress*2.5
  return 2,x,int(x+.5),3*progress if i==12 else -1
 if 15<=i<=20:
  # Never imply the source captured a crossing. All these coordinates belong to the lab.
  x={15:-1,16:-1,17:3,18:-1+scalar(.16,.57,t),19:0,20:-1+4*p}[i]
  return 3,x,(x+1)/4,1000*(x+1)/240
 if 21<=i<=26:
  if i==24:u=60
  v=f['D4']['timeline'][u]
  pair=(v['fixed']['60'],v['fixed']['50']) if i<=24 else (v['elapsed']['60'],v['elapsed']['30'])
  return 4,*pair,u
 if 27<=i<=30:
  j=round((11*p if i==27 else 11+6*p if i==28 else 10+26*p if i==29 else 36*p))
  v=f['D5']['readings'][j]
  assert v['peerA']==v['peerB']
  return 5,sum(v['peerA'])/30,sum(v['peerB'])/30,int(v['waiting'])
 raise ValueError(i)
def row(n,i,local,sec,t):
 return ','.join(map(str,[n,i,local,sec,t,*pose(i,t)]))+'\n'
def exercise():
 assert pose(9,1)==(2,2.5,3,-1) and pose(12,1)==(2,5,5,6)
 assert pose(16,1)[1]==-1 and pose(17,1)[1]==3
 assert pose(18,1)[1:3]==(0,.25) and abs(pose(19,.5)[3]-4.16666667)<1e-6
 assert pose(23,1)[1:]==(60,50,60) and pose(26,1)[1:]==(60,60,60)
 assert pose(28,.8)[3] and not pose(29,1)[3] and pose(29,1)[1]==1
 for i in [6,12,20,23,26,29]:
  states=[pose(i,j/100) for j in range(101)]
  assert all(a[1]<=b[1] for a,b in zip(states,states[1:]))
 return True
if __name__=='__main__':print('CPU motion cases',exercise())
