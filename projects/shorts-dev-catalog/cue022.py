"""Attach natural-speed quarry narration to the inspected source intervals and Unity positions."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math, pilot022
def packets(n=22):
 assert n==22
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/022-framing.json');scan=Q/'022'/choice['receipt']
 assert sha(scan)==choice['sha256']
 data=read(scan);result=[];index=0;short=[];score=[]
 assert data['scale']=='1/15360'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['config']['header']['source']
   proposal=x['gameCandidates'][shot]
   orig=next(z for z in data['items'] if z['shot']==proposal['testShot'])
   lo,hi=proposal['rangeMs']
   assert [lo,hi]==[round(1000*take[k])for k in ('start','end')]
   source=[pts for pts in orig['pts'] if lo*15360<=1000*pts<hi*15360]
   cap=len(source)
   assert cap==proposal['frameCount'] and take['crop']==orig['square']
   assert all(b-a==256 for a,b in zip(source,source[1:]))
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)+(13 if shot=='G4' else 0)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   # Coal starts the drill, the chest replaces the ghost, and the count goes from one to two.
   # Keep the unretimed footage within the marked verbs and allow for sample uncertainty.
   if shot in ('G2','G4','G5'):
    events=Q/'022/events-cd7600368a5e67c3.json'
    assert sha(events)=='6b97060724d0fb416342376d568b1fb7baa155719592a557ff9b60d2c4a91dcc'
    assert read(events)['driver']==sha(P/'pickup022.py') and read(events)['source']==take['sha256']
    assert sha(events.with_suffix('.jpg'))==read(events)['sheet']
    offset={'G2':23,'G4':10,'G5':28}[shot]
    assert 0<=offset<=cap-takeCount
   else:offset=max(0,int((cap-takeCount)*{'G1':.14,'G3':.41}[shot]))
   source=source[offset:offset+takeCount]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:
    cue.update(unityStart=len(score))
    for v in range(count):
     t=v/(count-1)
     if i==23:
      # Give every touchdown one exact frame while keeping each jump within one frame of its duration.
      endpoints=[round(j*(count-1)/6)for j in range(7)]
      leg=min(5,max(j for j,x in enumerate(endpoints)if x<=v))
      t=(leg+(v-endpoints[leg])/(endpoints[leg+1]-endpoints[leg]))/6
     score.append((len(score),i,v,(index+v)/60,t))
   index+=count;result.append(cue)
 return dict(plan=h,voice=pin,frames=index,engineFrames=len(score),gameFrames=index-len(score),cues=result,shortages=short),score
def make():
 timing,rows=packets()
 assert [int(t*6)for _,i,_,_,t in rows if i==23 and (t*6).is_integer()]==list(range(7))
 assert len(timing['cues'])==34 and [r[0]for r in rows]==list(range(len(rows)))
 pts=[ts for c in timing['cues'] for ts in c.get('sourcePts',[])]
 assert not timing['shortages'],timing['shortages']
 assert pts==sorted(pts) and len(set(pts))==len(pts)==timing['gameFrames']
 assert all(0<=v<=1 and i in pilot022.cues for _,i,_,_,v in rows)
 # This immutable score only depends on the concrete plan, voice, path tests and pose implementation.
 probe=hashlib.sha256(json.dumps([timing,sha(Path(__file__)),sha(P/'pose022.py'),sha(P/'score022.py')],sort_keys=True).encode()).hexdigest()
 dest=Q/'022'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if dest.exists():
  previous=read(dest)
  assert all(previous[k]==v for k,v in timing.items())
  assert sha(W/previous['score'])==previous['scoreSha']
  return dest,previous
 data=''.join(pilot022.row(*r) for r in rows).encode()
 key=hashlib.sha256(data).hexdigest();target=W/('score-'+key[:20]+'.csv')
 if not target.exists():
  with target.open('xb')as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key)
 store(dest,timing);print('022 timing',timing['frames'],timing['engineFrames'],timing['gameFrames'])
 return dest,timing
if __name__=='__main__':make()
