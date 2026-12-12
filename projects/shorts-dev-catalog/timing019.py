"""Exact arithmetic for the example in 019. This is a fixture for the Unity pilot, not a game trace."""
from decisions import *
from fractions import Fraction as F
def simulate():
 d=read(planpath(19));check(19,d,inventory())
 assert any('사분의 일' in l['ko'] and l['shot']=='D3' for l in d['lines'])
 assert all(l['shot'] in d['gameShots'] for l in d['lines'] if l['shot'].startswith('G'))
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
 # Display the same bend at 30/60 Hz. Both lanes finish after the same real second.
 samples={str(rate):[int(F(i*rate,60))*(60//rate) for i in range(61)] for rate in (30,60)}
 assert all(samples[k][-1]==60 and len(set(samples[k]))==1+int(k) for k in samples)
 assert all(samples['30'][i]==samples['60'][i]-(i%2) for i in range(61))
 # Two peers wait for steering input at step 12. Rendering continues while the simulation waits.
 late=12;lag=6
 network=[]
 step=0
 for i in range(37):
  advance=not (i==0 or late<=i<late+lag)
  if advance:step+=1
  position=[min(11,step),max(0,step-11)]
  network.append(dict(render=i,step=step,waiting=late<=i<late+lag,turnInput=i>=late+lag,peerA=position,peerB=position.copy()))
 assert [j['render'] for j in network if j['waiting']]==list(range(12,18))
 assert all(j['step']==11 and j['peerA']==[11,0] for j in network[11:18])
 assert network[18]['peerA']==[11,1] and network[18]['turnInput']
 assert network[-1]['step']==30 and all(j['peerA']==j['peerB'] for j in network)
 return dict(plan=sha(planpath(19)),type='synthetic constant-speed example',gameMeasured=False,engineCapture=False,
  D1=dict(intervalMs=round(float(1000*dt),4),interval30Ms=round(float(2000*dt),4),bendSamples=samples),D2=dict(internal=list(map(str,state)),displayHalfUp=draw,wrongRoundPerStep=[0,3,6]),
  D3=dict(startMeters=int(start),endMeters=int(end),crossingFraction=str(fraction),crossingMs=round(float(1000*crossing),4)),
  D4=dict(meaning='60 display intervals, endpoints included. 50 and 60 updates at one unit per update. 30 and 60 updates at 60 units per second.',timeline=frames),
  D5=dict(simulated=True,delayFrames=lag,renderHz=60,delayMs=100,readings=network))
if __name__=='__main__':
 result=simulate()
 store(P/'fixtures/019-timing.json',result)
 print(result['D3'],result['D4']['timeline'][-1])
