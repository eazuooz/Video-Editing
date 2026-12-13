"""Check the entire three gameplay windows at native speed before committing cues."""
from angles027 import *
import numpy as np,time
def check():
 b=Q/'027'
 f=b/'windows-238e1877b35c68e1.json'
 windows=read(f)
 out=b/'fire-events-v1.json'
 folder=D/'game'/name
 src=folder/'game.mp4'
 assert sha(src)==windows['header']['video']
 if out.exists():
  t=read(out);assert sha(f)==t['cuts'] and sha(Path(__file__))==t['source']
  return
 with reserve('027-smoke'):
  samples=[]
  with av.open(str(src)) as vid:
   stream=vid.streams.video[0];stream.thread_count=2
   for k,c in read(P/'trials/027-game.json')['candidates'].items():
    item=next(x for x in windows['items'] if x['shot']==c['window'])
    x=c['square'][0]
    pts=[n for n in item['pts']if c['firstPts']<=n<=c['lastPts']]
    sheet=Image.new('RGB',(6*158,174*((len(pts)+71)//72)))
    assert len(pts)==c['availableSourceFrames']
    vid.seek(pts[0],stream=stream);prev=None
    images=(r for r in vid.decode(stream) if r.pts>=pts[0])
    batch=[];wall=None
    for ix,target in enumerate(pts):
     frame=next(images)
     assert frame.pts==target and frame.time_base==Fraction(1,60000)
     if wall is None:wall=time.perf_counter()
     wait=wall+ix*1001/60000-time.perf_counter()
     if wait>0:time.sleep(wait)
     plane=frame.planes[0];y=np.frombuffer(plane,np.uint8).reshape(-1,plane.line_size)[:1080,x:x+1080]
     strip=y[:620:4,::4].astype(np.float32)
     change=float(abs(strip-prev).mean()) if prev is not None else None
     batch.append([target,round(frame.time,5),int((strip>190).sum()),round(change,3) if change is not None else None])
     if ix%12==0:
      j=ix//12;offset=(j%6*158,j//6*174)
      sheet.paste(frame.to_image().crop((x,0,x+1080,1080)).resize((157,157),Image.Resampling.LANCZOS),offset)
      ImageDraw.Draw(sheet).text((offset[0],offset[1]+157),str(round(frame.time,3)))
     prev=strip
    elapsed=time.perf_counter()-wall
    assert len(batch)==len(pts) and 0<=max(r[2] for r in batch)<strip.size
    preview=b/f'fire-{k}-v1.jpg';sheet.save(preview,quality=95)
    samples.append(dict(shot=k,preview=sha(preview),elapsed=elapsed,frames=batch))
    print(item['shot'],len(pts),round(elapsed,3),[r[1] for r in sorted(batch[1:],key=lambda z:-z[3])[:8]])
  store(out,dict(cuts=sha(f),source=sha(Path(__file__)),samples=samples,humanPlayback=False,method='Source-paced decode. Measure upper-panel luma and inter-frame motion at every timestamp. No audio on source.'))
 print(sha(out))
if __name__=='__main__':check()
