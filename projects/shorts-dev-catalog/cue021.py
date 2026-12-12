"""Attach natural-speed courier narration to the inspected source intervals and Unity positions."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math, pilot021
def packets(n=21):
 assert n==21
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/021-framing.json');scan=Q/'021'/choice['receipt']
 assert sha(scan)==choice['sha256']
 data=read(scan);result=[];index=0;short=[];score=[]
 assert data['scale']=='1/15360'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   ia,ib=[round(60*take[k])for k in ('start','end')];source=list(range(ia*256,ib*256,256));cap=len(source)
   proposal=x['gameCandidates'][shot]
   orig=next(z for z in data['items'] if z['shot']==proposal['testShot'])
   assert orig['pts'][:cap]==source and cap==proposal['frameCount'] and take['crop']==orig['square']
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)+(13 if shot=='G4' else 0)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   offset=max(0,int((cap-takeCount)*{'G1':.2,'G2':.36,'G3':.4,'G4':.52}[shot]))
   source=source[offset:offset+takeCount]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:
    cue.update(unityStart=len(score))
    for v in range(count):score.append((len(score),i,v,(index+v)/60,v/(count-1)))
   index+=count;result.append(cue)
 return dict(plan=h,voice=pin,frames=index,engineFrames=len(score),gameFrames=index-len(score),cues=result,shortages=short),score
def bind_draw(timing,rows):
 # Play the same experiment with three steps on actual whole-word boundaries.
 job=Q/'021'/('blind-'+timing['voice'][:20])
 f=job/'audit.json'
 assert sha(f)=='b90a5ecbad02d2658718958ec1df7e580865f09339f65ae4877892f594b1019e'
 raw=job/'asr/c029.json';assert sha(raw)==read(f)['files']['asr/c029.json']
 words=read(raw)['words'];c=timing['cues'][28]
 assert c['id']==29 and c['sha256']==read(raw)['audio_sha256']
 marks=[]
 for k in ['되감고','둘']:
  idx,=[j for j,w in enumerate(words)if w['text'].strip()==k]
  a,b=words[idx-1]['timestamp'];d,e=words[idx]['timestamp']
  assert 0<=a<b<=d<e<=c['samples']/24000
  marks.append(round(d*60))
 left,right=marks;end=c['count']-1
 assert 0<left<right<end
 timing['draw']={'asr':sha(raw),'rewind':left,'equal':right,'audit':sha(f)}
 def phase(i):
  if i<left:return .405*i/left
  if i<right:return .406+.144*(i-left)/(right-left)
  return .551+.449*(i-right)/(end-right)
 return [(n,i,j,t,phase(j) if i==29 else u) for n,i,j,t,u in rows]
def make():
 timing,rows=packets();rows=bind_draw(timing,rows)
 assert len(timing['cues'])==36 and [r[0]for r in rows]==list(range(len(rows)))
 pts=[ts for c in timing['cues'] for ts in c.get('sourcePts',[])]
 assert not timing['shortages'],timing['shortages']
 assert pts==sorted(pts) and len(set(pts))==len(pts)==timing['gameFrames']
 assert all(0<=v<=1 and i in pilot021.cues for _,i,_,_,v in rows)
 # This immutable score only depends on the concrete plan, voice, path tests and pose implementation.
 probe=hashlib.sha256(json.dumps([timing,sha(Path(__file__)),sha(P/'pose021.py'),sha(P/'couriers021.py')],sort_keys=True).encode()).hexdigest()
 dest=Q/'021'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if dest.exists():
  previous=read(dest)
  assert all(previous[k]==v for k,v in timing.items())
  assert sha(W/previous['score'])==previous['scoreSha']
  return dest,previous
 data=''.join(pilot021.row(*r) for r in rows).encode()
 key=hashlib.sha256(data).hexdigest();target=W/('score-'+key[:20]+'.csv')
 if not target.exists():
  with target.open('xb')as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key)
 store(dest,timing);print('021 timing',timing['frames'],timing['engineFrames'],timing['gameFrames'])
 return dest,timing
if __name__=='__main__':make()
