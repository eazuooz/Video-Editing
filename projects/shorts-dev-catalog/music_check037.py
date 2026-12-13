"""Measure alignment against the decoded master in stereo before mono monitoring."""
from edit037 import *
import av

def audit():
 check_inputs()
 levels=read(qa/'levels.json')
 assert sha(media/'master.m4a')==levels['aac']
 with av.open(str(media/'master.m4a'))as f:
  signal=np.concatenate([block.to_ndarray() for block in f.decode(audio=0)],axis=1).mean(axis=0)
 trackRoot=b/read(P/'trials/037-sound-comparison.json')['music']
 examples=[]
 for row in levels['isolated']:
  c=cues[row['line']-1]
  f=trackRoot.with_name(row['track']+'.wav')
  assert sha(f)==row['original']
  x,sr=sf.read(f)
  assert sr==48000 and (c['start']+c['exampleStart'])*800==row['begin']
  assert len(x)==row['end']-row['begin']==c['exampleFrames']*800
  a=row['begin'];y=signal[a:row['end']].astype('float64')
  def correlation(r):
   return float((x*r).sum()/np.sqrt((x*x).sum()*(r*r).sum()))
  lag=max(range(-12,13),key=lambda offset:correlation(signal[a+offset:a+offset+len(x)]))
  val=round(correlation(y),6)
  print(c['id'],val,lag)
  assert lag==0 and val>.99
  examples.append(dict(line=c['id'],file=sha(f),correlation=val,peakLag=lag,frame=a//800,frames=len(x)//800))
 assert sum(z['frames'] for z in examples)==1500
 r=dict(source=sha(Path(__file__)),aac=levels['aac'],tracks=examples,calculation='48 kHz sample alignment within +/-12 samples, channel average',heard=False)
 f=qa/'music-check.json'
 if not f.exists():store(f,r)
 assert read(f)==r
if __name__=='__main__':
 with reserve('music-audit-037'):audit()
