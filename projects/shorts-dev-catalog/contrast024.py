"""Compare the A13 reference with the encoded result, only in private QA material."""
from edit024 import *
from fractions import Fraction
import av
# A reference range may be explained at two different points, never imply a 1:1 retiming.
ranges={'A13':[
 (0,4,[1,2],1),(4,15,list(range(3,9)),7),(15,25,[9,10,11,12],12),(25,30,[13],13),
 (30,43,list(range(14,21)),19),(43,52.5,[21,22,23,24],21),
 (52.5,59,[25,26,27,28,29],29),(59,67.8,[30,31,32],32),(67.8,73.033333,[33,34],34)]}
def map_cuts():
 out=[];seen=set()
 for k,rows in ranges.items():
  assert len(rows)==len(plan['refmap'][k]) and rows[0][0]==0 and rows[-1][1]==source(k)['duration']
  assert all(a[1]==b[0] for a,b in zip(rows,rows[1:]))
  for j,(a,z,ids,target)in enumerate(rows):
   assert target in ids;seen.update(ids)
   out.append(dict(source=k,ref=[a,z],cues=ids,cutFrames=[[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']]for i in ids],note=plan['refmap'][k][j],sample=(a+z)*.5,frame=cues[target-1]['start']+(cues[target-1]['count']//2 if target in (33,34) else round(cues[target-1]['count']*.72))))
 assert seen==set(range(1,35))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name]
  assert clip['start']<=row['sourcePts']/15360<clip['end']
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,kind=clip['kind'],first=row['frame'],startMs=round(row['sourcePts']*1000/15360,5),scale='1/15360',firstPts=row['sourcePts']))
  windows[-1].update(last=row['frame'],lastMs=round(row['sourcePts']*1000/15360,5),lastPts=row['sourcePts'])
 assert len(windows)==4 and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
 return out,windows
def compare():
 doc=read(qa/'validation.json');assert sha(dest/'captioned.mp4')==doc['files']['captioned.mp4']
 notes=read(b/'reference-survey.json')['A13'];table,windows=map_cuts()
 sheet=Image.new('RGB',(3*402,3*380),navy);d=ImageDraw.Draw(sheet)
 orig={}
 with av.open(str(dest/'captioned.mp4'))as z:
  u=z.streams.video[0];u.thread_count=2
  for k in ranges:
   ref=refs/source(k)['local'];orig[k]=sha(ref)
   assert orig[k]==notes['source'] and sha(b/f'ref-{k}-64.jpg')==notes['sheet']
   with av.open(str(ref)) as a:
    s=a.streams.video[0];s.thread_count=2
    for j,r in enumerate(table):
     if r['source']!=k:continue
     n=r['frame'];x,y=j%3*402,j//3*380
     for stream,file,sec,left in [(s,a,r['sample'],0),(u,z,n/60,194)]:
      file.seek(int(sec/stream.time_base),stream=stream)
      frame=next(q for q in file.decode(stream) if q.time>=sec-.000001)
      if left:assert round(60*frame.time)==n
      else:assert r['ref'][0]<=frame.time<r['ref'][1]
      sheet.paste(frame.to_image().resize((189,336),Image.Resampling.LANCZOS),(x+left,y))
      d.text((x+left+4,y+340),('024  ' if left else k+'  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game['decision'],original=orig,result=doc['files']['captioned.mp4'],sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-024'):compare()
