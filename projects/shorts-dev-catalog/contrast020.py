"""Compare the A09 reference with the encoded result, only in private QA material."""
from edit020 import *
from fractions import Fraction
import av
# A reference range may be explained at two different points, never imply a 1:1 retiming.
ranges={'A09':[(0,6,[1,2,3,4],1),(6,16,[5,6,7,8,9,10],7),(16,25,[11,12,13,14],13),(25,36,[15,16,17,18,19,20],18),(36,42,[21,22],22),(42,51,[23,24,25,26,27,28],28),(51,58,[29,30],30),(58,65,[31,32,33,34],32),(65,74,[35],35),(74,79.766667,[36,37],37)]}
def map_cuts():
 out=[];seen=set()
 for k,rows in ranges.items():
  assert len(rows)==len(plan['refmap'][k]) and rows[0][0]==0 and rows[-1][1]==source(k)['duration']
  assert all(a[1]==b[0] for a,b in zip(rows,rows[1:]))
  for j,(a,z,ids,target)in enumerate(rows):
   assert target in ids;seen.update(ids)
   out.append(dict(source=k,ref=[a,z],cues=ids,cutFrames=[[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']]for i in ids],note=plan['refmap'][k][j],sample=(a+z)*.5,frame=cues[target-1]['start']+round(cues[target-1]['count']*.72)))
 assert seen==set(range(1,38))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name]
  assert clip['start']<=row['sourcePts']/1000<clip['end']
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,kind=clip['kind'],first=row['frame'],startMs=row['sourcePts']))
  windows[-1].update(last=row['frame'],lastMs=row['sourcePts'])
 assert len(windows)==4 and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
 return out,windows
def compare():
 doc=read(qa/'validation.json');assert sha(dest/'captioned.mp4')==doc['files']['captioned.mp4']
 notes=read(P/'trials/020-source-notes.json')['proof'];table,windows=map_cuts()
 sheet=Image.new('RGB',(2*402,5*380),navy);d=ImageDraw.Draw(sheet)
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
     n=r['frame'];x,y=j%2*402,j//2*380
     for stream,file,sec,left in [(s,a,r['sample'],0),(u,z,n/60,194)]:
      file.seek(int(sec/stream.time_base),stream=stream)
      frame=next(q for q in file.decode(stream) if q.time>=sec-.000001)
      if left:assert round(60*frame.time)==n
      else:assert r['ref'][0]<=frame.time<r['ref'][1]
      sheet.paste(frame.to_image().resize((189,336),Image.Resampling.LANCZOS),(x+left,y))
      d.text((x+left+4,y+340),('020  ' if left else k+'  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game['decision'],original=orig,result=doc['files']['captioned.mp4'],sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-020'):compare()
