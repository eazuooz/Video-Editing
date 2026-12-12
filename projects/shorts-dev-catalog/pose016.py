"""Fixed-time staging for the courier experiment. Emitted samples are camera/animation inputs only."""
from fit016 import *
import math
from functools import lru_cache
def ease(v):
 a=min(1,max(0,v));return a*a*(3-2*a)
def section(t,a,b):return ease((t-a)/(b-a))
@lru_cache(None)
def plan():return read(planpath(16))
def pose(i,t,side):
 assert 0<=t<=1 and side in (-1,1)
 shot=plan()['lines'][i-1]['shot']
 assert shot in ['D1','D2','D3']
 # Local crown scale, cap visibility, fringe source, lateral hair, yaw in degrees.
 phase=i+t;cap=0;lift=0;scale=1;fringe=0;short=1;longEars=0;turn=0
 comparison=0;head='curly';matrix=0;selected=1
 if shot=='D1':
  cap=1;lift=1-section(t,.05,.71) if i==3 else 0
  if i==4:turn=108*section(t,.13,.83)
  if i==5:turn=108-44*section(t,.14,.82);lift=.6*math.sin(t*math.pi)**2
  if i==6:turn=64*(1-section(t,.12,.82));comparison=section(t,.47,.84)
  if i==7:
   comparison=1
   # The cartesian product expands first by hair, then by hat.
   rows=1+round(19*section(t,.02,.47));cols=1+round(29*section(t,.47,.88))
   matrix=rows*cols
  if i in (8,9):
   comparison=1;longEars=int(side==1)
   selected=int(side==-1 or (i==8 and t<.66))
   cap=selected;turn=side*24*section(phase,8,9.5)
 elif shot=='D2':
  head='curly' if side==-1 else 'straight';comparison=1;cap=1
  turn=side*(18+17*math.sin(phase*math.pi*.63))
  if i<=13:
   lift=1-section(t,.08,.64) if i==12 else 0
   if i==13 or t>=.45:scale=short=0
  else:
   # First show the two originals, then put the same cap/fringe on both.
   at=14.50 if i==14 else 15.40;span=.28 if i==14 else .13
   lift=1-section(phase,at-span,at+span)
   if 14.53<=phase<14.95 or phase>=15.43:scale=short=0;fringe=1
   if 14.95<=phase<15.27:cap=0
 elif shot=='D3':
  comparison=1;turn=side*(31+22*math.sin((phase-18)*math.pi/2))
  if i==18:
   if side==-1:
    scale=0 if t>=.48 else 1;cap=int(t>=.70)
  elif i==19:
   if side==-1:cap=1;scale=0
   else:
    scale=1-.48*section(t,.12,.6);cap=int(t>=.73)
  else:
   # 20 -> 21 intentionally hide ONLY the cap; 22 resets both in a single frame.
   cap=int((i==20 and t<.59) or (i==22 and t<.61) or (i==23 and .13<=t<.59))
   scale=(0 if side==-1 else .52) if i in (20,21) or cap else 1
 # These motions are in head coordinates, not a deformation of rendered samples.
 return dict(cap=cap,lift=round(lift,6),crown=round(scale,6),sides=short,artificial=fringe,style=head,
  longEars=longEars,turn=round(turn,5),comparison=round(comparison,5),choices=matrix,selected=selected)
def test():
 fit=measure();assert fit==read(P/'fixtures/016-fit.json')
 trials={}
 for item in plan()['lines']:
  i=item['id']
  if item['shot'][0]=='G':continue
  trials[str(i)]={str(j):[pose(i,j/100,s)for s in (-1,1)] for j in (0,20,40,45,48,50,53,57,58,59,60,61,65,70,73,75,80,100)}
 for s in (-1,1):
  assert pose(3,0,s)['lift']==1 and pose(3,1,s)['lift']==0
  assert pose(4,1,s)['turn']==108
  assert [pose(7,u,s)['choices'] for u in (0,.47,1)]==[1,20,600]
  assert pose(8,1,s)['selected']==int(s==-1)
  assert not pose(13,.5,s)['sides'] and not pose(13,.5,s)['crown']
  assert pose(15,0,s)['cap']==0 and pose(15,.8,s)['artificial']==1
  assert pose(19,1,s)['cap']==1
  assert pose(20,.58,s)['cap']==1 and pose(20,.59,s)['cap']==0
  assert pose(21,.5,s)['crown']==(0 if s==-1 else .52)
  for i in (22,23):
   for j in range(101):
    p=pose(i,j/100,s)
    assert p['sides']==1
    assert p['crown']==((0 if s==-1 else .52) if p['cap'] else 1)
 return dict(plan=sha(planpath(16)),asset=fit['sha256'],source=sha(Path(__file__)),sampleSha=hashlib.sha256(json.dumps(trials,sort_keys=True).encode()).hexdigest(),
  shots=list(trials),samples=len(trials)*18*2,captured=False,observations=['D1 정면에서 108도 뒤쪽까지 돌아간다. 조합 수는 1, 20, 600으로 늘린다.','D2 원래 두 머리에서 같은 앞머리로 교체한다.','D3 모자만 사라지는 경우와 동시에 복원되는 경우를 같은 시점에서 비교한다. 얼굴과 머리의 실제 가림은 Unity에서 확인한다.'])
if __name__=='__main__':
 x=test();p=P/'fixtures/016-poses.json'
 assert not p.exists() or read(p)==x
 store(p,x);print(x['samples'],sha(p))
