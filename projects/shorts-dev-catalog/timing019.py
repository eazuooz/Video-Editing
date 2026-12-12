"""Exact arithmetic for the example in 019. This is a fixture for the Unity pilot, not a game trace."""
from decisions import *
from fractions import Fraction as F
def simulate():
 d=read(planpath(19));check(19,d,inventory())
 assert '사분의 일' in d['lines'][13]['ko']
 state=[F(5,2)*i for i in range(3)]
 draw=[int(x+F(1,2)) for x in state]
 assert draw==[0,3,5] and int(F(5,2)+F(1,2))*2!=draw[-1]
 frames=[]
 for i in range(61):
  fixed={str(hz):int(F(hz*i,60)) for hz in (50,60)}
  normalized={str(hz):int(F(hz*i,60))*60//hz for hz in (30,60)}
  frames.append(dict(boundary=i,worldTime=f'{i}/60',fixed=fixed,elapsed=normalized))
 assert frames[-1]['fixed']=={'50':50,'60':60}
 assert frames[-1]['elapsed']=={'30':60,'60':60}
 assert all(f['elapsed']['30']==f['elapsed']['60'] for f in frames[::2])
 dt=F(1,60);start,end=F(-1),F(3)
 fraction=(0-start)/(end-start);crossing=dt*fraction
 assert crossing==F(1,240) and start+(end-start)*fraction==0
 return dict(plan=sha(planpath(19)),type='synthetic constant-speed example',gameMeasured=False,engineCapture=False,
  D1=dict(intervalMs=round(float(1000*dt),4)),D2=dict(internal=list(map(str,state)),displayHalfUp=draw),
  D3=dict(startMeters=int(start),endMeters=int(end),crossingFraction=str(fraction),crossingMs=round(float(1000*crossing),4)),
  D4=dict(meaning='60 display intervals, endpoints included. 50 and 60 updates at one unit per update. 30 and 60 updates at 60 units per second.',timeline=frames))
if __name__=='__main__':
 result=simulate()
 store(P/'fixtures/019-timing.json',result)
 print(result['D3'],result['D4']['timeline'][-1])
