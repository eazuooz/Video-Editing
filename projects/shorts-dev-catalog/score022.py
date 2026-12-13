"""Deterministic contact and movement data shared by the quarry pilot and the recorded take."""
from pose022 import *
import math
def row(j,i,local,sec,t):
 a=action(i,t);m=a['shot'];actors=[];state=[]
 def walker(w,x,y,z,yaw=0,phase=None,kind=0,load=0,scale=.89):
  actors.append(dict(id=w,x=x,y=y,z=z,yaw=yaw,phase=(sec*.57 if phase is None else phase)%1,kind=kind,load=load,idle=phase is None,size=scale))
 if m in (1,5):
  cam=[0,14,-9.5,0,0,-.52,42]
  for side,key in enumerate(('left','right')):
   v=a[key];cart=m==1 and side==1;load=len(v['inTransit'])
   # Hold before pickup and stop the comparison at exactly five and ten deliveries.
   staged=load if i in (3,4,8) or (i==7 and t==1) or (i==26 and t==0) else 0
   load-=staged
   rest=(i==7 and t==1) or v['finished'] or i in (3,4,8,30,31)
   x=2.5 if side else -2.5
   walker(1 if side else 0,x-1.49+v['at']*2.20,0,-2.89,
          90 if cart or not v['returning'] else 270,
          None if rest else (v['at'] if cart or not v['returning'] else 1-v['at'])*2.5,
          2 if cart else 1 if load else 0,load,.86)
   state.extend([v['stock']+staged,v['delivered'],v['built'],load])
 elif m==2:
  cam=[0,12.8,-9,0,0,-.2,43]
  at=a['walk'];goods=a['belt'];active=0<at<1
  walker(0,1.12+2.18*at,0,-3.53+2.21*at,45 if active or not at else -18,at*2.4 if active else None,scale=1)
  state=[goods['stock'],goods['delivered'],goods['built'],a['clock'],int(a['choice']),goods['items'][0]['at'] if goods['items'] else -1]
 elif m==3:
  cam=[0,10.3,-9,0,.35,0,43];g=a['outlet']
  feeding=a['feed'] and not (i==14 and t==1)
  state=[a['alignment'],a['crate'],a['mill'],a['clock'],g['items'][0]['at'] if g['items']and feeding else -1,int(feeding)]
  walker(0,-3.2,0,-1.66,28,scale=.95)
 elif m==4:
  cam=[1.35,10.6,-11.9,0,0,.15,45];q=a['hop'];s=a['bridgeWalk']
  walker(0,-1.74,0,s*6-3,0,s*4.8 if 0<s<1 else None,4 if 0<s<1 else 0)
  walker(1,1.74,q['y'],q['z'],0,(q['z']+3)%1 if q['airborne']else None,3 if q['airborne']else 0)
  state=[int(a['choice']),a['built'],q['pad'],s]
 assert all(math.isfinite(x) for x in state)
 return json.dumps(dict(frame=j,cue=i,local=local,sec=sec,t=t,mode=m,queries=len(actors),actors=actors,cam=cam,state=state),separators=(',',':'))+'\n'
def check_clips():
 for i in [*range(3,12),*range(13,17),*range(19,33)]:
  for k in range(181):
   r=json.loads(row(k,i,k,k/60,k/180));a=r['actors'];s=r['state']
   if r['mode'] in (1,5):
    for j in range(2):
     assert s[4*j]+s[4*j+1]+a[j]['load']==10
     assert -4.24<a[j]['z']<-1.24 and abs(a[j]['x']-(-2.5 if j==0 else 2.5))<=1.49001
    if i in (3,4,8) or (i==7 and k==180):assert s[3]==s[7]==0
    if i==8:assert (s[1],s[5])==(5,10)
    if i in (30,31):assert s[2]==0 and s[6]==3
   if r['mode']==4:
    assert a[0]['kind']!=4 or s[1]==5
    if s[2]>=0:assert isclose(a[1]['y'],[0,.12,.18,.04,.15,.10,0][s[2]])
 return 27*181
if __name__=='__main__':print(check_clips())
