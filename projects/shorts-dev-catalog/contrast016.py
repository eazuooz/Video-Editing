"""Side by side spot checks. No reference image is included in the film or its distribution."""
from edit016 import *
from fractions import Fraction
import av
ranges=[(0,4.3,1,2),(4.3,11.2,3,5),(11.2,19.7,6,7),(19.7,32,8,9),(32,41,10,13),(41,49,14,15),(49,55.5,16,19),(55.5,60.5,20,21),(60.5,65.666,22,23)]
def map_cuts():
 result=[dict(ref=[a,z],cutFrames=[cues[i-1]['start'],cues[j-1]['start']+cues[j-1]['count']],cues=[i,j])for a,z,i,j in ranges]
 assert result[0]['cutFrames'][0]==0 and result[-1]['cutFrames'][1]==timeline['frames']
 assert all(l['cutFrames'][1]==r['cutFrames'][0] for l,r in zip(result,result[1:]))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name];scale=Fraction(cues[row['id']-1]['scale'])
  pt=float(row['sourcePts']*scale)
  assert clip['start']<=pt<clip['end']
  t=round(pt*1000,4)
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,first=row['frame'],startMs=t))
  windows[-1].update(last=row['frame'],lastMs=t)
 assert len(windows)==3 and sum(g['last']-g['first']+1 for g in windows)==1094
 return result,windows
def compare():
 doc=read(qa/'validation.json');assert sha(dest/'captioned.mp4')==doc['files']['captioned.mp4']
 notes=read(P/'trials/016-source-notes.json')
 ref=refs/source('A04')['local']
 assert sha(ref)==notes['file'] and sha(b/'ref-A04-64.jpg')==notes['visualSheet']
 table,windows=map_cuts()
 indexes=[(2.2,142),(8.1,987),(16.3,1775),(24.4,1902),(38.7,2822),(45.8,3241),(52.3,4027),(58.4,4403),(63,5013)]
 for (t,n),r in zip(indexes,table,strict=True):
  assert r['ref'][0]<=t<r['ref'][1] and r['cutFrames'][0]<=n<r['cutFrames'][1]
 sheet=Image.new('RGB',(3*402,3*380),navy);d=ImageDraw.Draw(sheet)
 with av.open(str(ref)) as a,av.open(str(dest/'captioned.mp4')) as z:
  s=a.streams.video[0];u=z.streams.video[0];s.thread_count=u.thread_count=2
  for j,(t,n) in enumerate(indexes):
   x,y=j%3*402,j//3*380
   for stream,file,sec,left in [(s,a,t,0),(u,z,n/60,194)]:
    file.seek(int(sec/stream.time_base),stream=stream)
    frame=next(q for q in file.decode(stream) if q.time>=sec-.000001)
    if left:assert round(60*frame.time)==n
    sheet.paste(frame.to_image().resize((189,336),Image.Resampling.LANCZOS),(x+left,y))
    d.text((x+left+4,y+340),('016  ' if left else 'A04  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,original=sha(ref),result=doc['files']['captioned.mp4'],samples=indexes,sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-016'):compare()
