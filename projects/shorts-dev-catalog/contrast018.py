"""Side by side spot checks. No reference image is included in the film or its distribution."""
from edit018 import *
from fractions import Fraction
import av
ranges=[(0,4.8,1,2),(4.8,11,3,8),(11,18.8,4,11),(18.8,25.8,12,14),(25.8,33.4,15,17),(33.4,40,18,19),(40,49.9,20,23),(49.9,56,24,26),(56,65.7,27,29),(65.7,source('A07')['duration'],30,31)]
def map_cuts():
 result=[dict(ref=[a,z],cutFrames=[cues[i-1]['start'],cues[j-1]['start']+cues[j-1]['count']],cues=[i,j])for a,z,i,j in ranges]
 assert result[0]['cutFrames'][0]==0 and result[-1]['cutFrames'][1]==timeline['frames']
 assert set(range(1,32))=={n for _,_,i,j in ranges for n in range(i,j+1)} and all(a[1]==b[0] for a,b in zip(ranges,ranges[1:]))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name];scale=Fraction(cues[row['id']-1]['scale'])
  pt=float(row['sourcePts']*scale)
  assert clip['start']<=pt<clip['end']
  t=round(pt*1000,4)
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,first=row['frame'],startMs=t))
  windows[-1].update(last=row['frame'],lastMs=t)
 assert len(windows)==4 and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
 return result,windows
def compare():
 doc=read(qa/'validation.json');assert sha(dest/'captioned.mp4')==doc['files']['captioned.mp4']
 notes=read(P/'trials/018-source-notes.json')
 ref=refs/source('A07')['local']
 assert sha(ref)==notes['proof']['source'] and sha(b/'ref-A07-64.jpg')==notes['proof']['sheet']
 table,windows=map_cuts()
 indexes=[((a+z)/2,cues[i-1]['start']+cues[i-1]['count']//2)for (a,z,_,_),i in zip(ranges,[1,7,10,12,16,19,23,25,28,30],strict=True)]
 for (t,n),r in zip(indexes,table,strict=True):
  assert r['ref'][0]<=t<r['ref'][1] and r['cutFrames'][0]<=n<r['cutFrames'][1]
 sheet=Image.new('RGB',(3*402,4*380),navy);d=ImageDraw.Draw(sheet)
 with av.open(str(ref)) as a,av.open(str(dest/'captioned.mp4')) as z:
  s=a.streams.video[0];u=z.streams.video[0];s.thread_count=u.thread_count=2
  for j,(t,n) in enumerate(indexes):
   x,y=j%3*402,j//3*380
   for stream,file,sec,left in [(s,a,t,0),(u,z,n/60,194)]:
    file.seek(int(sec/stream.time_base),stream=stream)
    frame=next(q for q in file.decode(stream) if q.time>=sec-.000001)
    if left:assert round(60*frame.time)==n
    sheet.paste(frame.to_image().resize((189,336),Image.Resampling.LANCZOS),(x+left,y))
    d.text((x+left+4,y+340),('018  ' if left else 'A07  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game["decision"],original=sha(ref),result=doc['files']['captioned.mp4'],samples=indexes,sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-018'):compare()
