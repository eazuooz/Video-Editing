"""Do not carry zero-duration or nonfinite ASR output into the teaching script."""
from extract import *
import math
def audit():
 data=read(P/'reference-checkpoint.json');assert data['available']==len(codes)
 checks={}
 for k in codes:
  assert valid(k) and sha(tr(k))==data['items'][k]['asr']
  x=read(tr(k));bad=[]
  for i,w in enumerate(x['words']):
   a,b=w['timestamp']
   if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in (a,b)) or a<0 or b<=a or a>=source(k)['duration']+.05:bad.append(i)
  if bad or not x['words']:
   checks[k]=dict(n=next(n for n,r in scope.items() if k in r['refs']),sha=sha(tr(k)),firstBadIndex=min(bad,default=None),count=len(bad),total=len(x['words']),requiresSourceListening=True)
 store(P/'reference-flags.json',dict(total=len(codes),referenceAsrComplete=True,flagged=checks,rule='Keep raw. Exclude suspect words and repeated tails. Check audio and image before using the associated explanation. All narration timing comes from the approved new voice.'))
 print(len(checks),sum(v['count'] for v in checks.values()))
if __name__=='__main__':audit()
