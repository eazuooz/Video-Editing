"""Native 60 Hz lamp shot list. The game time axis is derived from video PTS, never its average FPS."""
from narrate import *
from itertools import groupby
import math,bisect
from fractions import Fraction
def ease(t):
 a=max(0,min(1,t));return a*a*(3-2*a)
def stage(i,j,n):
 # Time, stage, strength and camera are independent. Hold projection constant for all A/B shots.
 q=j/max(1,n-1);cam=0;mode=0;amount=1
 if i==2:
  cam=1-ease(q*1.9);mode=5;amount=ease(q*1.75)
 elif i==3:cam=.38*ease(q)
 elif 4<=i<=11:cam=.38
 elif i==12:mode=1;amount=ease((q-.31)/.48)
 elif i==13:mode=1
 elif i==15:mode=2;amount=ease((q-.49)/.32)
 elif i==16:mode=2
 elif i in [17,18]:mode=3;amount=ease(q*3) if i==17 else 1
 elif i==19:mode=4;amount=ease((q-.12)*1.8)
 elif i==20:mode=5;amount=ease((q-.24)*1.8)
 elif i==21:mode=5
 return mode,round(amount,6),round(cam,6)
def packets(n=14):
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
   source=data['pts'][i:j];cap=len(source)
   assert max(abs((v-source[0])*scale-u/60) for u,v in enumerate(source))<.0011
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)+(10 if shot=='G3' else 0)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:
    cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:
    score.extend([[index+v,i,v,round((index+v)/60,6),*stage(i,v,count)] for v in range(count)])
   index+=count;result.append(cue)
 return dict(plan=h,voice=pin,frames=index,engineFrames=len(score),gameFrames=index-len(score),cues=result,shortages=short),score
def make():
 timing,rows=packets()
 assert len(timing['cues'])==23 and len(set(r[0] for r in rows))==len(rows)
 pts=[ts for c in timing['cues'] for ts in c.get('sourcePts',[])]
 assert not timing['shortages'],timing['shortages']
 assert len(set(pts))==len(pts)==timing['gameFrames']
 assert all((s==2 and v==1 and cam==0) for _,i,_,_,s,v,cam in rows if i==16)
 data=''.join(','.join(map(str,r))+'\n' for r in rows).encode()
 key=hashlib.sha256(data).hexdigest();target=W/('score-'+key[:20]+'.csv')
 if not target.exists():target.write_bytes(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key)
 dest=Q/'014'/('timing-'+timing['voice'][:20]+'-'+key[:10]+'.json')
 assert not dest.exists() or read(dest)==timing
 store(dest,timing);print('014 timing',timing['frames'],timing['engineFrames'],timing['gameFrames'])
 return dest,timing
if __name__=='__main__':make()
