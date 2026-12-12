"""Track the overlay and the edit across the first three laps. No extrapolation across cuts."""
from extract import *
import av
import numpy as np
from PIL import Image, ImageDraw
root=Q/'019'
def inspect(k='A08'):
 file=refs/source(k)['local']
 assert sha(file)==q['sources'][k]['combinedSha'] and valid(k)
 assert sha(tr(k))==read(P/'reference-checkpoint.json')['items'][k]['asr']
 with av.open(str(file)) as f:
  s=f.streams.video[0];s.thread_count=2
  result=[];times=[(i+.5)*source(k)['duration']/64 for i in range(64)]
  sheet=Image.new('RGB',(8*153,8*291));pen=ImageDraw.Draw(sheet)
  for frame in f.decode(s):
   i=len(result)
   if i==64:break
   if frame.time<times[i]:continue
   result.append(round(frame.time,4));x=i%8*153;y=i//8*291
   sheet.paste(frame.reformat(153,272,'rgb24').to_image(),(x,y))
   pen.text((x+4,y+273),str(result[-1]))
  assert len(result)==64
  dst=root/f'ref-{k}-64.jpg';sheet.save(dst,quality=95)
  return dict(ref=k,source=sha(file),audio=sha(wav(k)),transcript=sha(tr(k)),times=result,sheet=sha(dst))
def scan():
 folder=D/'game'/'g8ijyQu_6ao';e=read(folder/'evidence.json')
 file=folder/e['name'];assert sha(file)==e['sha256']==read(P/'trials/019-dirt-source.json')['gameCandidate']['sha256']
 with av.open(str(file)) as v:
  s=v.streams.video[0];s.thread_count=2
  assert not v.streams.audio and (s.width,s.height)==(1920,1080)
  pts=[];diff=[];marks=[];prev=None
  windows=[(0,60,1,5,300,169),(24,27,1/6,6,213,120),(37,41,1/8,4,336,189)]
  tiles=[Image.new('RGB',(cols*w,((round((b-a)/step)+cols-1)//cols)*(h+17))) for a,b,step,cols,w,h in windows]
  samples=[[] for _ in windows]
  for frame in v.decode(s):
   if frame.time>=60:break
   small=frame.reformat(192,108,'gray').to_ndarray().astype('int16')
   if prev is not None:
    diff.append(round(float(np.abs(small-prev).mean()),3))
    if diff[-1]>35:marks.append((len(pts),round(frame.time,4),diff[-1]))
   pts.append(frame.pts);prev=small
   for i,(a,b,step,cols,w,h) in enumerate(windows):
    j=len(samples[i])
    if frame.time+1e-6<a+j*step or frame.time+1e-6>=b:continue
    tile=tiles[i];x=j%cols*w;y=j//cols*(h+17)
    tile.paste(frame.reformat(w,h,'rgb24').to_image(),(x,y))
    ImageDraw.Draw(tile).text((x+3,y+h+1),f'{frame.time:.4f}s    #{len(pts)-1}')
    samples[i].append(len(pts)-1)
  sheets={}
  for i,tile in enumerate(tiles):
   f=root/f'dirt-scan-{i}.jpg';tile.save(f,quality=94);sheets[f.name]=dict(file=sha(f),indices=samples[i])
  gaps=[(i+1,round(float((z-a)*s.time_base),6))for i,(a,z) in enumerate(zip(pts,pts[1:]))if abs(float((z-a)*s.time_base)-1/60)>.001]
  print(len(pts),s.time_base,marks[:15],gaps[:8])
  return dict(source=e['sha256'],scale=str(s.time_base),pts=pts,diff=diff,discontinuities=gaps,cutCandidates=marks,sheets=sheets)
if __name__=='__main__':
 with reserve('scan019'):
  out=root/'timeline-source.json'
  assert not out.exists()
  store(out,dict(game=scan(),reference=inspect()))
  print(sha(out))
