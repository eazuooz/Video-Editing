"""Native 60 Hz courier shot list. The game time axis is derived from video PTS, never its average FPS."""
from narrate import *
from itertools import groupby
import math,bisect,pilot016
from fractions import Fraction
def ease(t):
 a=max(0,min(1,t));return a*a*(3-2*a)
def packets(n=16):
 x,h=locked(n);doc=verify(n,h);k=f'{n:03}';pin=sha(proofpath(n,h))
 ptsdoc=read(Q/k/'game-pts.json');result=[];index=0;short=[];score=[]
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==ptsdoc['sha256']
   data=next(rec for a,rec in ptsdoc['samples'].items() if float(a)<=take['start'] and rec['pts'][-1]*float(Fraction(rec['scale']))>=take['end'])
   scale=float(Fraction(data['scale']))
   i=bisect.bisect_left(data['pts'],(take['start']-.00001)/scale)
   j=bisect.bisect_left(data['pts'],(take['end']-.00001)/scale)
   source=data['pts'][i:j];cap=2*len(source)
   assert max(abs((v-source[0])*scale-u/30) for u,v in enumerate(source))<.0011
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)+(10 if shot=='G3' else 0)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   # Two output frames per source frame. Never slow the hat swap or interpolate a screen.
   if (sum(ticks)+sum(gaps))%2:
    if sum(ticks)+sum(gaps)<cap:gaps[-1]+=1
    elif gaps[-1]>0:gaps[-1]-=1
    else:short.append((shot,'odd',sum(ticks)))
   takeCount=(sum(ticks)+sum(gaps))//2
   if shot=='G2':source=source[-takeCount:]
   else:source=source[:takeCount]
   source=[v for v in source for _ in range(2)]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:
    cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:
    score.extend([[index+v,i,v,round((index+v)/60,6),round(v/max(1,count-1),7)] for v in range(count)])
   index+=count;result.append(cue)
 return dict(plan=h,voice=pin,frames=index,engineFrames=len(score),gameFrames=index-len(score),cues=result,shortages=short),score
def make():
 timing,rows=packets()
 assert len(timing['cues'])==23 and len(set(r[0] for r in rows))==len(rows)
 pts=[ts for c in timing['cues'] for ts in c.get('sourcePts',[])]
 assert not timing['shortages'],timing['shortages']
 assert pts[::2]==pts[1::2] and 2*len(set(pts))==len(pts)==timing['gameFrames']
 assert all(0<=v<=1 and i in pilot016.cues for _,i,_,_,v in rows)
 data=''.join(pilot016.row(*r) for r in rows).encode()
 key=hashlib.sha256(data).hexdigest();target=W/('score-'+key[:20]+'.csv')
 if not target.exists():target.write_bytes(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key)
 dest=Q/'016'/('timing-'+timing['voice'][:20]+'-'+key[:10]+'.json')
 assert not dest.exists() or read(dest)==timing
 store(dest,timing);print('016 timing',timing['frames'],timing['engineFrames'],timing['gameFrames'])
 return dest,timing
if __name__=='__main__':make()
