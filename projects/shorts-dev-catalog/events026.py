"""Check the entire three gameplay windows at native speed before committing cues."""
from inspect026 import *
import numpy as np,time
def check():
 inspect()
 b=Q/'026'
 f=b/'windows-36612c8e432adbfd.json'
 windows=read(f)
 out=b/'hand-events-v1.json'
 folder=D/'game'/name
 src=folder/'game.mp4'
 assert sha(src)==windows['header']['video']
 if out.exists():
  t=read(out);assert sha(f)==t['cuts'] and sha(Path(__file__))==t['source']
  return
 with reserve('026-cards'):
  samples=[]
  with av.open(str(src)) as vid:
   stream=vid.streams.video[0];stream.thread_count=2
   for item in windows['items']:
    pts=item['pts'];vid.seek(pts[0],stream=stream);prev=None
    images=(r for r in vid.decode(stream) if r.pts>=pts[0])
    batch=[];wall=None
    for ix,target in enumerate(pts):
     frame=next(images)
     assert frame.pts==target and frame.time_base==Fraction(1,15360)
     if wall is None:wall=time.perf_counter()
     wait=wall+ix/60-time.perf_counter()
     if wait>0:time.sleep(wait)
     plane=frame.planes[0];y=np.frombuffer(plane,np.uint8).reshape(-1,plane.line_size)[:1080,500:1580]
     strip=y[385:982:4,::4].astype(np.float32)
     change=float(abs(strip-prev).mean()) if prev is not None else None
     batch.append([target,round(frame.time,5),int((strip>190).sum()),round(change,3) if change is not None else None])
     prev=strip
    elapsed=time.perf_counter()-wall
    assert len(batch)==len(pts) and 0<max(r[2] for r in batch)<strip.size
    samples.append(dict(shot=item['shot'],elapsed=elapsed,frames=batch))
    print(item['shot'],len(pts),round(elapsed,3),[r[1] for r in sorted(batch[1:],key=lambda z:-z[3])[:8]])
  store(out,dict(cuts=sha(f),source=sha(Path(__file__)),samples=samples,humanPlayback=False,method='Source-paced decode. Measure card-strip luma and inter-frame motion at every timestamp. No audio on source.'))
 print(sha(out))
if __name__=='__main__':check()
