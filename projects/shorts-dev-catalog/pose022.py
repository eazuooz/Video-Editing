"""State for the Unity quarry. Scale shot time only after each actual recording is known."""
from quarry022 import *
from functools import lru_cache
from math import floor, isclose

@lru_cache(None)
def model():
 r=read(P/'trials/022-input.json')['experiment']
 assert sha(P/'quarry022.py')==r['source'] and sha(W/r['file'])==r['verified']
 d=read(W/r['file']);assert d==test()
 return d

def haul(kind,clock):
 # One unit going, one unit returning. Both characters have the same travel time.
 d=model()[kind];steps=d['walks']*2
 stop=min(clock,steps);leg=floor(stop)
 q=stop-leg
 at=1-q if leg%2 else q
 moved=sum(e['drop']<=clock for e in d['items'])
 hand=[e['id'] for e in d['items'] if e['pick']<=clock<e['drop']]
 pieces=sum(v<=clock for v in d['segments']) if kind!='control' else 5*int(moved==10)
 return dict(at=at,phase=(at*3.0)%1,returning=bool(leg%2),finished=clock>=steps,
             inTransit=hand,delivered=moved,stock=10-moved-len(hand),built=pieces)

def belt(clock):
 # Each piece transfers to the bridge once. No manual return leg.
 units=model()['line']['items']
 items=[dict(id=e['id'],at=clock-e['pick']) for e in units if e['pick']<=clock<e['drop']]
 count=sum(e['drop']<=clock for e in units)
 return dict(items=items,delivered=count,built=count//2,stock=10-count-len(items))

def jump(k):
 # From bank to bank via five stepping stones, one unit apart. Land on actual top planes.
 levels=[0,.12,.18,.04,.15,.10,0]
 a=min(5,floor(k));v=k-a
 top=levels[a]+(levels[a+1]-levels[a])*v
 return dict(z=k-3,y=top+4*.48*v*(1-v),airborne=0<v<1,pad=a if v==0 else a+1 if v==1 else -1)

def value(table,cue,t):
 a,b=table[cue];return a+(b-a)*t

def action(i,t):
 assert 0<=t<=1
 if 3<=i<=8:
  tick=value({3:(0,0),4:(0,0),5:(0,2),6:(2,4),7:(4,10),8:(10,10)},i,t)
  return dict(shot=1,clock=tick,left=haul('manual',tick),right=haul('cart',tick),reward=i>=6)
 if 9<=i<=11:
  tick=value({9:(0,3),10:(3,11),11:(11,20)},i,t)
  return dict(shot=2,clock=tick,belt=belt(tick),walk=min(1,max(0,(tick-3)/8)),choice=i==11 and t>.4)
 if 13<=i<=16:
  # Pause the feed and physically slide the filled crate away before aligning the inlet.
  tick=value({13:(0,2),14:(2,4),15:(4,4),16:(4,10)},i,t)
  goods=belt(tick);count=goods['delivered']
  return dict(shot=3,clock=tick,outlet=goods,crate=min(2,count),mill=max(0,count-2),
              alignment=0 if i<15 else t if i==15 else 1,feed=i!=15)
 if 19<=i<=25:
  p=value({19:(0,0),20:(0,0),21:(0,0),22:(0,0),23:(0,6),24:(6,6),25:(6,6)},i,t)
  # The first path remains open when the slow route is finished.
  return dict(shot=4,choice=i>=22,hop=jump(p),built=0 if i<24 else min(5,floor(10*t))if i==24 else 5,
              bridgeWalk=0 if i<24 else max(0,2*t-1) if i==24 else 1)
 if 26<=i<=32:
  tick=value({26:(0,2),27:(2,6),28:(6,10),29:(10,11),30:(11,11),31:(11,11),32:(11,20)},i,t)
  return dict(shot=5,clock=tick,left=haul('control',tick),right=haul('manual',tick))
 raise ValueError('Game segment')

def simulate():
 x=read(planpath(22));assert x['status']=='draft'
 trials=[(i,e['shot'])for e in x['experiments'] for i in e['cues']]
 assert len(trials)==len(set(i for i,_ in trials))==27
 for i,shot in trials:
  for j in range(181):
   a=action(i,j/180)
   assert 'D'+str(a['shot'])==shot
   if a['shot'] in (1,5):
    for k in ('left','right'):
     side=a[k];assert 0<=side['at']<=1
     assert side['stock']+side['delivered']+len(side['inTransit'])==10
    if i==5 or a['shot']==5:assert isclose(a['left']['at'],a['right']['at'])
   if a['shot'] in (2,3):
    b=a['belt' if a['shot']==2 else 'outlet']
    assert b['delivered']+len(b['items'])+b['stock']==10
    if a['shot']==3:
     assert a['crate']+a['mill']==b['delivered']
     if a['mill']:assert a['alignment']==1
   if a['shot']==4:
    if a['bridgeWalk']>0:assert a['built']==5
    assert a['hop']['y']>=0
 for i,h in enumerate([0,.12,.18,.04,.15,.10,0]):
  p=jump(i);assert isclose(p['y'],h) and p['pad']==i and not p['airborne']
 fifth=action(7,1);pause=action(29,1)
 assert [fifth[k]['delivered']for k in ('left','right')]==[5,10]
 assert action(11,1)['belt']['delivered']==10
 assert action(16,1)['mill']==3 and action(16,1)['crate']==2
 assert all(pause==action(i,u)for i in (30,31) for u in (0,.35,1))
 assert [pause[k]['built']for k in ('left','right')]==[0,3]
 assert all(action(32,1)[k]['built']==5 for k in ('left','right'))
 return dict(n=22,cues=len(trials),samples=len(trials)*181,script=sha(planpath(22)),inputs=sha(P/'trials/022-input.json'),source=sha(Path(__file__)),
             fifth=fifth,stopAtSix=pause,steps=[jump(k) for k in range(7)],scope='동작과 사건 순서의 CPU 검사. Unity에서 접촉과 가림, 손과 수레의 위치, 보행과 착지를 별도 검증한다.',captured=False)
if __name__=='__main__':
 result=simulate()
 proof=P/'trials/022-blocking.json'
 if not proof.exists():store(proof,result)
 assert read(proof)==result
 print(sha(proof),result['samples'])
