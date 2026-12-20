"""Match all B45 reference intervals to their demonstrations and extensions."""
import edit100_v2 as edition
edition.configure()
from edit100_v2 import *
key=qa.name.removeprefix('edition-')
sha_inputs=sha(qa/'inputs.json')
from layout100 import navy, white, font
from PIL import ImageDraw
import av
b=root
notes=read(P/'trials/100-reference-listening.json')
mapped={'B45':[[c['id'] for c in cues if c['shot'] in row.split(' · ')[0].split(' + ')]
                for row in plan['refmap']['B45']]}
assert sum(mapped['B45'],[])==list(range(1,71))
aim={'B45':[3,8,12,21,27,29,34,39,42,48,50,51,58,65]}
ranges={k:list(zip(a[:-1],a[1:],mapped[k],aim[k],strict=True)) for k,a in notes['edges'].items()}
def map_cuts():
 draft=P/'drafts/100-pilot.json'
 study=read(P/'trials/100-shot-study.json')
 assert study['plan']==sha(draft)==plan['priorPlanSha']
 assert game['decision']['fullFrameLog']==study['fullFrameLog']
 assert game['impl']==sha(P/'rush100.py') and game['decision']['scale']=='1/1000'
 assert notes['survey']==sha(b/'reference-survey.json')
 assert notes['fullAudioReviewedByAssistant'] and notes['refs']==['B45']
 assert all(row['sourcePts'] in plan['gameShots'][row['shot']]['cuts'][0]['pts'] for row in game['frames'])
 assert read(draft)['refmap']==plan['refmap']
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
   fraction=.88 if target!=21 else .62
   out.append(dict(source=k,ref=[a,z],cues=ids,
    cutFrames=[[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']]for i in ids],
    note=notes['timing'][k][j],extension=plan['refmap'][k][j].split(' → ')[1],sample=(a+z)*.5,frame=cue['start']+round(cue['count']*fraction)))
 assert seen==set(range(1,71))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name]
  assert round(clip['start']*1000)<=row['sourcePts']<round(clip['end']*1000)
  name=next(p['window'] for p in clip['cuts'] if row['sourcePts'] in p['pts'])
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,kind=clip['observation'],first=row['frame'],startMs=round(row['sourcePts']*1000/1000,5),scale='1/1000',firstPts=row['sourcePts']))
  windows[-1].update(last=row['frame'],lastMs=round(row['sourcePts']*1000/1000,5),lastPts=row['sourcePts'])
 assert [v['window'] for v in windows]==[f'G{i}' for i in range(1,9)] and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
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
      d.text((x+left+4,y+340),('100  ' if left else k+'  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game['decision'],impl=sha(Path(__file__)),original=orig,result=doc['files']['captioned.mp4'],sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-100'):compare()
