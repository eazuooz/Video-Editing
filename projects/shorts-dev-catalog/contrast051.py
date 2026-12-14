"""Match the both references to their demonstrations and extensions."""
from edit051 import *
import av
notes=read(P/'trials/051-reference-listening.json')
mapped={'A46': [[1, 3, 4, 6], [18, 19], [20, 21, 22, 23, 24], [25, 26, 27, 28], [2, 4], [29, 30, 43, 44, 45], [25, 32], [6, 7, 18], [4, 5, 26], [6, 7, 26, 30], [18, 24], [5, 33, 34], [26, 27, 28, 29, 30], [31, 32], [18, 33, 34], [35], [1, 24, 50, 51]], 'C43': [[1, 2], [3], [4], [5, 6, 33], [7, 18], [18, 19, 24, 33], [24, 26, 27, 28], [8, 9], [10], [11, 12], [11], [12, 13], [36, 37, 38], [39, 40], [41], [13, 14, 15, 16, 17, 42, 43, 44, 45, 46, 47, 48, 49, 50], [2, 34, 50, 51]]}
aim={'A46': [6, 19, 23, 27, 4, 29, 32, 7, 5, 26, 18, 33, 28, 32, 34, 35, 51], 'C43': [1, 3, 4, 6, 7, 24, 28, 9, 10, 12, 11, 13, 38, 39, 41, 45, 51]}
ranges={k:list(zip(a[:-1],a[1:],mapped[k],aim[k],strict=True)) for k,a in notes['edges'].items()}
def map_cuts():
 assert plan['refmap']==read(P/'drafts/051-pilot.json')['refmap']
 assert plan['refmap']==notes['timing']
 out=[];seen=set()
 for k,rows in ranges.items():
  assert len(rows)==len(plan['refmap'][k]) and rows[0][0]==0 and abs(rows[-1][1]-notes['edges'][k][-1])<1e-6 and abs(source(k)['duration']-rows[-1][1])<.1
  assert all(a[1]==b[0] for a,b in zip(rows,rows[1:]))
  for j,(a,z,ids,target) in enumerate(rows):
   assert target in ids
   seen.update(ids)
   cue=cues[target-1]
   fraction=.94 if target in (4,5,10,11,12,23,24,27,28,29,32,33,34,35,38,39,45,51) else .54
   out.append(dict(source=k,ref=[a,z],cues=ids,
    cutFrames=[[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']]for i in ids],
    note=plan['refmap'][k][j],sample=(a+z)*.5,frame=cue['start']+round(cue['count']*fraction)))
 assert seen==set(range(1,52))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name]
  assert clip['start']<=row['sourcePts']/15360<clip['end']
  name=next(p['window'] for p in clip['cuts'] if row['sourcePts'] in p['pts'])
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,kind=clip['observation'],first=row['frame'],startMs=round(row['sourcePts']*1000/15360,5),scale='1/15360',firstPts=row['sourcePts']))
  windows[-1].update(last=row['frame'],lastMs=round(row['sourcePts']*1000/15360,5),lastPts=row['sourcePts'])
 assert [v['window'] for v in windows]==['G6','G2','G4','G5','G3','G7'] and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
 return out,windows
def compare():
 doc=read(qa/'validation.json');assert sha(dest/'captioned.mp4')==doc['files']['captioned.mp4']
 notes=read(b/'reference-survey.json');table,windows=map_cuts()
 sheet=Image.new('RGB',(4*402,math.ceil(len(table)/4)*380),navy);d=ImageDraw.Draw(sheet)
 orig={}
 with av.open(str(dest/'captioned.mp4'))as z:
  u=z.streams.video[0];u.thread_count=2
  for k in ranges:
   ref=refs/source(k)['local'];orig[k]=sha(ref)
   assert orig[k]==notes[k]['source'] and sha(b/f'ref-{k}-64.jpg')==notes[k]['sheet']
   with av.open(str(ref)) as a:
    s=a.streams.video[0];s.thread_count=2
    for j,r in enumerate(table):
     if r['source']!=k:continue
     n=r['frame'];x,y=j%4*402,j//4*380
     for stream,file,sec,left in [(s,a,r['sample'],0),(u,z,n/60,194)]:
      file.seek(int(sec/stream.time_base),stream=stream)
      frame=next(q for q in file.decode(stream) if q.time>=sec-.000001)
      if left:assert round(60*frame.time)==n
      else:assert r['ref'][0]<=frame.time<r['ref'][1]
      sheet.paste(frame.to_image().resize((189,336),Image.Resampling.LANCZOS),(x+left,y))
      d.text((x+left+4,y+340),('051  ' if left else k+'  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game['decision'],original=orig,result=doc['files']['captioned.mp4'],sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-051'):compare()
