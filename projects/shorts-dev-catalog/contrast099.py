"""Match all B44 reference intervals to their demonstrations and extensions."""
from edit099 import *
import av
notes=read(P/'trials/099-reference-listening.json')
def group(a,b):
 return list(range(a,b+1))
mapped={'B44':[group(a,z)for a,z in [(1,5),(6,11),(12,17),(18,21),(22,26),(27,35),(36,43),(44,45),(46,49),(50,53),(54,58),(59,61),(62,66),(67,76)]]}
aim={'B44':[5,9,17,21,26,35,43,45,49,52,57,61,66,74]}
ranges={k:list(zip(a[:-1],a[1:],mapped[k],aim[k],strict=True)) for k,a in notes['edges'].items()}
def map_cuts():
 draft=P/'drafts/099-pilot.json'
 framing=P/'trials/099-input-v1.json'
 assert sha(framing)==rec['sourceChecks']['gate']
 inputs=read(framing)
 assert sha(draft)==plan['priorPlanSha']==inputs['plan']
 assert sha(b/inputs['sourceStudy'])==inputs['studySha']==rec['sourceChecks']['initial']
 assert sha(b/inputs['closeups'])==inputs['closeupSha']==rec['sourceChecks']['detail']
 expected=read(draft)['refmap']
 assert plan['refmap']==expected
 for k,items in plan['refmap'].items():
  for ref,scene,ids in zip(notes['timing'][k],items,mapped[k],strict=True):
   views,description=scene.split(' · ',1)
   assert description.split(' → ')[0]==ref
   assert set(views.split(' + '))=={cues[i-1]['shot']for i in ids}
 out=[];seen=set()
 for k,rows in ranges.items():
  assert len(rows)==len(plan['refmap'][k]) and rows[0][0]==0 and abs(rows[-1][1]-notes['edges'][k][-1])<1e-6 and abs(source(k)['duration']-rows[-1][1])<.1
  assert all(a[1]==b[0] for a,b in zip(rows,rows[1:]))
  for j,(a,z,ids,target) in enumerate(rows):
   assert target in ids
   seen.update(ids)
   cue=cues[target-1]
   fraction=.88
   out.append(dict(source=k,ref=[a,z],cues=ids,
    cutFrames=[[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']]for i in ids],
    note=notes['timing'][k][j],extension=plan['refmap'][k][j].split(' → ')[1],sample=(a+z)*.5,frame=cue['start']+round(cue['count']*fraction)))
 assert seen==set(range(1,77))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name]
  assert round(clip['start']*90000)<=row['sourcePts']<round(clip['end']*90000)
  name=next(p['window'] for p in clip['cuts'] if row['sourcePts'] in p['pts'])
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,kind=clip['observation'],first=row['frame'],startMs=round(row['sourcePts']*1000/90000,5),scale='1/90000',firstPts=row['sourcePts']))
  windows[-1].update(last=row['frame'],lastMs=round(row['sourcePts']*1000/90000,5),lastPts=row['sourcePts'])
 assert [v['window'] for v in windows]==['G1','G2','G3','G4','G5'] and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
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
      d.text((x+left+4,y+340),('099  ' if left else k+'  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game['decision'],original=orig,result=doc['files']['captioned.mp4'],sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-099'):compare()
