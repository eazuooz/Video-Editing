"""Review sample sets, with identity checks and frame times. No delivery or rights assertions."""
from extract import *
import av
from PIL import Image,ImageDraw
from fractions import Fraction
def inspect(root,k):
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
def ref(n):
 root=Q/f'{n:03}';root.mkdir(exist_ok=True)
 out=root/'reference-survey.json'
 if out.exists():
  for k,v in read(out).items():
   assert v['source']==sha(refs/source(k)['local']) and v['sheet']==sha(root/f'ref-{k}-64.jpg')
   assert v['audio']==sha(wav(k)) and v['transcript']==sha(tr(k))
  return
 with reserve(f'reference-pictures-{n}'):
  assert not out.exists() and all(not (root/f'ref-{k}-64.jpg').exists() for k in scope[n]['refs'])
  store(out,{k:inspect(root,k) for k in scope[n]['refs']})
  print(out,sha(out))
def game(n,video,start,end,step):
 assert n in scope and any(video==item['id']for f in (D/'game').glob(f'{n:03}-*.json')for item in read(f)['items'])
 folder=D/'game'/video
 e=read(folder/'evidence.json')
 src=folder/e['name']
 assert sha(src)==e['sha256'] and e['id']==video and src.resolve().is_relative_to(folder.resolve())
 jobs=[];t=Fraction(start)
 while t<Fraction(end):
  jobs.append(t);t+=Fraction(step)
 assert 0<len(jobs)<=64 and 0<=float(jobs[0])<=float(jobs[-1])<float(e['probe']['format']['duration'])
 root=Q/f'{n:03}';root.mkdir(exist_ok=True)
 key=hashlib.sha256(str([e['sha256'],jobs]).encode()).hexdigest()[:12]
 dst=root/f'survey-{video}-{key}.jpg';report=dst.with_suffix('.json')
 if report.exists():
  assert read(report)['sheet']==sha(dst) and read(report)['file']==sha(src)
  print(dst);return
 with reserve(f'game-selection-{n}'):
  assert not dst.exists() and not report.exists()
  tiles=Image.new('RGB',(4*320,(len(jobs)+3)//4*200));dr=ImageDraw.Draw(tiles)
  times=[]
  with av.open(str(src)) as f:
   track=f.streams.video[0];track.thread_count=2
   assert (track.width,track.height)==(1920,1080) and not f.streams.audio
   prior=None
   for j,t in enumerate(jobs):
    if prior is None or t-prior>=2:f.seek(int(t/track.time_base),stream=track)
    im=next(img for img in f.decode(track) if img.time+1e-6>=t)
    x=j%4*320;y=j//4*200
    tiles.paste(im.reformat(320,180,'rgb24').to_image(),(x,y))
    dr.text((x+5,y+181),f'{im.time:8.4f}s      {video}')
    times.append(dict(request=str(t),pts=im.pts,t=round(im.time,5)))
    prior=t
   scale=str(track.time_base)
  tiles.save(dst,quality=94)
  store(report,dict(id=video,file=e['sha256'],scale=scale,sheet=sha(dst),times=times,continuous=False))
  print(dst,sha(report))
if __name__=='__main__':
 action,n,*args=sys.argv[1:];n=int(n)
 assert n in scope and action in ('game','ref')
 if action=='game':game(n,*args)
 else:ref(n)
