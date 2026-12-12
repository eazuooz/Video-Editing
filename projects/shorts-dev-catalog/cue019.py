from narrate import *
from itertools import groupby
from fractions import Fraction
import math, pilot019
def progress(i,v,count):
 # One second of actual time for the two speed tests. The explanatory steps
 # in other cues are expanded and labelled as such on screen.
 t=v/(count-1)
 if i in [6,23,26]:
  assert count>85
  start=(count-61)//2
  return .13+.72*min(1,max(0,(v-start)/60))
 if i==3:return .13+.30*t
 if i==4:return .43+.12*t
 if i==5:return .55+.30*t
 if i==7:return .13+.72*t/10
 if i==8:return .202+.648*t
 if i==13:return .49+.36*t
 if i==21:return .13+.12*t
 if i==22:return .25+.60*t
 if i==25:return .13+.72*t
 if i==29:return .13+.72*(7+19*max(0,(t-.8)/.2))/26
 return t
def packets(n=19):
 x,h=locked(n);doc=verify(n,h);k=f'{n:03}';pin=sha(proofpath(n,h))
 scan=Q/k/'timeline-source.json'
 assert sha(scan)==read(P/'trials/019-source-notes.json')['scan']
 data=read(scan)['game'];result=[];index=0;short=[];score=[]
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   ia,ib=take['frameRange'];source=data['pts'][ia:ib];cap=len(source)
   assert max(abs(float(t*Fraction(data['scale']))-(ia+j)/60) for j,t in enumerate(source))<=.0011
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)+(10 if shot=='G3' else 0)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   if shot=='G2':
    cut=2380-ia
    offset=max(0,min(cap-takeCount,cut-round(.64*takeCount)))
    source=source[offset:offset+takeCount]
    assert 39634 in source and 39750 in source
   else:source=source[:takeCount]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:score.extend([[index+v,i,v,round((index+v)/60,6),round(progress(i,v,count),8)] for v in range(count)])
   index+=count;result.append(cue)
 return dict(plan=h,voice=pin,frames=index,engineFrames=len(score),gameFrames=index-len(score),cues=result,shortages=short),score
def make():
 timing,rows=packets()
 assert len(timing['cues'])==32 and len(set(r[0] for r in rows))==len(rows)
 pts=[ts for c in timing['cues'] for ts in c.get('sourcePts',[])]
 assert not timing['shortages'],timing['shortages']
 assert pts==sorted(pts) and len(set(pts))==len(pts)==timing['gameFrames']
 assert all(0<=v<=1 and i in {q for q in range(3,31) if q!=14} for _,i,_,_,v in rows)
 data=''.join(pilot019.row(*r) for r in rows).encode()
 key=hashlib.sha256(data).hexdigest();target=W/('score-'+key[:20]+'.csv')
 if not target.exists():target.write_bytes(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key)
 dest=Q/'019'/('timing-'+timing['voice'][:20]+'-'+key[:10]+'.json')
 assert not dest.exists() or read(dest)==timing
 store(dest,timing);print('019 timing',timing['frames'],timing['engineFrames'],timing['gameFrames'])
 return dest,timing
if __name__=='__main__':make()
