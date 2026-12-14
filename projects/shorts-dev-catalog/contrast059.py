"""Match all A60 reference intervals to their demonstrations and extensions."""
from edit059 import *
import av
notes=read(P/'trials/059-reference-listening.json')
mapped={'A60':[[1],[2],[3,4],[5,6,7,8],[11,12,13],[14],[15,16,17,18],[26,27,28,29],[9,10,19,20,21,22],[23,24,25],
 [25,27,30,31,32,52,55,56],[35,36],[41,42,43,44,45],[37,38,39,40,42],[33,34,46,47,48],[49,50,51,52,53,54,55,56,57],
 [58],[59,60],[63],[61,62],[36,39,41,45],[58,60,62,63,64]]}
aim={'A60':[1,2,3,8,13,14,17,29,9,25,56,36,43,40,46,52,58,60,63,62,45,64]}
ranges={k:list(zip(a[:-1],a[1:],mapped[k],aim[k],strict=True)) for k,a in notes['edges'].items()}
def map_cuts():
 assert plan['refmap']==read(P/'drafts/059-pilot.json')['refmap']
 assert {k:[q.split(' → ')[0] for q in v] for k,v in plan['refmap'].items()}==notes['timing']
 out=[];seen=set()
 for k,rows in ranges.items():
  assert len(rows)==len(plan['refmap'][k]) and rows[0][0]==0 and abs(rows[-1][1]-notes['edges'][k][-1])<1e-6 and abs(source(k)['duration']-rows[-1][1])<.1
  assert all(a[1]==b[0] for a,b in zip(rows,rows[1:]))
  for j,(a,z,ids,target) in enumerate(rows):
   assert target in ids
   seen.update(ids)
   cue=cues[target-1]
   fraction=[.52,.42,.7,.83,.72,.84,.6,.95,.69,.74,.98,.87,.75,.88,.96,.49,.84,.96,.52,.85,.65,.54][j]
   out.append(dict(source=k,ref=[a,z],cues=ids,
    cutFrames=[[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']]for i in ids],
    note=notes['timing'][k][j],extension=plan['refmap'][k][j].split(' → ')[1],sample=(a+z)*.5,frame=cue['start']+round(cue['count']*fraction)))
 assert seen==set(range(1,65))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name]
  assert clip['start']<=row['sourcePts']/15360<clip['end']
  name=next(p['window'] for p in clip['cuts'] if row['sourcePts'] in p['pts'])
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,kind=clip['observation'],first=row['frame'],startMs=round(row['sourcePts']*1000/15360,5),scale='1/15360',firstPts=row['sourcePts']))
  windows[-1].update(last=row['frame'],lastMs=round(row['sourcePts']*1000/15360,5),lastPts=row['sourcePts'])
 assert [v['window'] for v in windows]==['G1','G2','G3','G4','G5','G6'] and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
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
      d.text((x+left+4,y+340),('059  ' if left else k+'  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game['decision'],original=orig,result=doc['files']['captioned.mp4'],sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-059'):compare()
