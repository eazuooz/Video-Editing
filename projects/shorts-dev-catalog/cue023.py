"""Trackmania. Each timestamp in the comparison points to actual native views of the same experiment."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math, pilot023
def packets(n=23):
 assert n==23
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/023-framing.json');scan=Q/'023'/choice['receipt']
 assert sha(scan)==choice['sha256']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/1000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['config']['header']['source']
   proposal=x['gameCandidates'][shot]
   orig=next(z for z in data['items'] if z['shot']==proposal['testShot'])
   lo,hi=proposal['rangeMs']
   assert [lo,hi]==[round(1000*take[k])for k in ('start','end')]
   source=[pts for pts in orig['pts'] if lo<=pts<hi]
   cap=len(source)
   assert cap==proposal['frameCount'] and take['crop']==orig['square']
   assert all(b-a in (16,17) for a,b in zip(source,source[1:]))
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)+(13 if shot=='G4' else 0)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)

   offset=round((cap-takeCount)*{'G1':.17,'G2':.12,'G3':.49,'G4':.72}[shot])
   source=source[offset:offset+takeCount]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:demo+=count
   index+=count;result.append(cue)
 # Each distinct lens/time pair is rendered once. The separate presentation map preserves every pass.
 def pic(shot,t,k=0):
  key=pilot023.view(shot,t,k)
  if key not in lookup:
   lookup[key]=len(score);score.append((len(score),*key))
  return lookup[key]
 start=lambda i:result[i-1]['start']
 for c in result:
  if c['shot'].startswith('G'):continue
  i=c['id'];c['views']=[]
  for v in range(c['count']):
   n=c['start']+v
   def pair(d,t):return ['pair',t,pic(d,t),pic(d,t,1)]
   if i<=11:
    # One car length is 3.6 m. Gate counter is tied to the car centre, every 30 ticks.
    t=n-start(3);frame=pair(1,t)
   elif i<=17:
    # Two explicitly separate trials, with the camera moving for half a second in each.
    if i==14:
     t=v-c['count']-60;frame=['chase',t,pic(2,t)]
    else:
     t=n-start(15)-60 if i<=16 else v-30
     frame=pair(2,t)
   elif i<=22:
    # No view angle change until after the camera has caught up. Start both cars together.
    if i==19:t=v
    elif i==20:t=v
    elif i==21:t=v//2
    else:t=150+v
    if i==18:
     t=v
     frame=['chase',t,pic(3,t)]
    else:
     if i in (19,20,21):
      # Keep a 60° lens throughout these passes, even after recovery.
      fixed=pic(3,t,1) if t<=180 else pic(3,t)
      frame=['pair',t,pic(3,t),fixed]
     else:frame=pair(3,t)
   elif i<=28:
    # 24/26/27/28 retain fifteen exposures each second. Cue 25 steps more slowly.
    t=(v//15)*4 if i==25 else ((n-start(26) if i>=26 else v)//4)*4
    series=pilot023.streak(t)
    if i<=25:frame=['steps',t,pic(4,series[0])]
    else:frame=['exposure',t,*[pic(4,u) for u in series]]
   elif i==29:
    # Leave all four silhouettes on screen during the explanation, then play the pass.
    launch=max(102,c['count']-75)
    if v<launch:
     t=min(34,v//3);kind='trailStudy'
    else:
     t=min(60,v-launch);kind='trail'
    frame=[kind,t,pic(5,0,1),*[pic(5,max(0,t-delay),1)for delay in (11,7,4,0)]]
   elif i<=33:
    if i==30:frame=['chase',v,pic(5,v)]
    elif i==31:frame=['chase',v,pic(5,v)]
    elif i==32:
     t=max(0,min(60,v-(c['count']-60)//2))
     if v<(c['count']-60)//2-6:frame=['chase',v,pic(5,v)]
     elif v>(c['count']+60)//2+10:frame=['sideReplay',34,pic(5,34,1)]
     else:frame=['side',t,pic(5,t,1)]
    else:
     t=max(0,min(60,(v-(c['count']-180)//2)//3));frame=pair(5,t)
   else:raise AssertionError(i)
   c['views'].append(frame)
 return dict(plan=h,voice=pin,frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score
def make():
 timing,rows=packets()
 assert len(timing['cues'])==35 and [r[0]for r in rows]==list(range(len(rows)))
 pts=[ts for c in timing['cues'] for ts in c.get('sourcePts',[])]
 assert not timing['shortages'],timing['shortages']
 assert pts==sorted(pts) and len(set(pts))==len(pts)==timing['gameFrames']
 assert sum(len(c.get('views',[])) for c in timing['cues'])==timing['engineFrames']
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in timing['cues'])
 for cue in timing['cues']:
  for mode,t,*indexes in cue.get('views',[]):
   if mode=='pair':
    a,b=[rows[q] for q in indexes]
    assert a[2]==b[2]==t and a[4]==b[4]
   elif mode=='exposure':assert len(set(indexes))==7
 assert set(idx for c in timing['cues'] for fr in c.get('views',[]) for idx in fr[2:])==set(range(len(rows)))
 probe=hashlib.sha256(json.dumps([timing,sha(Path(__file__)),sha(P/'pilot023.py'),sha(P/'gates023.py')],sort_keys=True).encode()).hexdigest()
 dest=Q/'023'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if dest.exists():
  previous=read(dest)
  assert all(previous[k]==v for k,v in timing.items())
  assert sha(W/previous['score'])==previous['scoreSha']
  return dest,previous
 data=''.join(','.join(map(str,r))+chr(10) for r in rows).encode()
 key=hashlib.sha256(data).hexdigest();target=W/('score-'+key[:20]+'.csv')
 if not target.exists():
  with target.open('xb')as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key)
 store(dest,timing);print('023 timing',timing['frames'],timing['engineFrames'],timing['gameFrames'],timing['nativeImages'])
 return dest,timing
if __name__=='__main__':make()
