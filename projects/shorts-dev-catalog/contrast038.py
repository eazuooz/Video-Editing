"""Align all 31 chapters of the two source clips to the final frames."""
from edit038 import *
import av
notes=read(P/'trials/038-reference-listening.json')
mapped=read(P/'trials/038-framing.json')['comparison']
aim={'A33':[4,6,10,14,16,20,21,23,26,29,33,35,59],
     'C46':[51,2,7,12,15,19,34,37,39,40,45,48,50,52,53,55,56,60]}
ranges={k:list(zip(a[:-1],a[1:],mapped[k],aim[k],strict=True)) for k,a in notes['edges'].items()}
def map_cuts():
 assert plan['refmap']==read(P/'drafts/038-preflight.json')['refmap']
 assert plan['refmap']==notes['timing']
 out=[];seen=set()
 for k,rows in ranges.items():
  assert len(rows)==len(plan['refmap'][k]) and rows[0][0]==0 and rows[-1][1]=={'A33':1329668,'C46':1861312}[k]/24000 and abs(source(k)['duration']-rows[-1][1])<.1
  assert all(a[1]==b[0] for a,b in zip(rows,rows[1:]))
  for j,(a,z,ids,target) in enumerate(rows):
   assert target in ids
   seen.update(ids)
   cue=cues[target-1]
   fraction=.76 if target in (6,12,14,19,20,23,26,33,34,39,40,45,51,55,59) else .5
   out.append(dict(source=k,ref=[a,z],cues=ids,
    cutFrames=[[cues[i-1]['start'],cues[i-1]['start']+cues[i-1]['count']]for i in ids],
    note=plan['refmap'][k][j],sample=(a+z)*.5,frame=cue['start']+round(cue['count']*fraction)))
 assert seen==set(range(1,61))
 windows=[]
 for row in game['frames']:
  name=row['shot'];clip=plan['gameShots'][name]
  assert clip['start']<=row['sourcePts']/30000<clip['end']
  name=next(p['window'] for p in clip['cuts'] if row['sourcePts'] in p['pts'])
  if not windows or windows[-1]['window']!=name:windows.append(dict(window=name,kind=clip['observation'],first=row['frame'],startMs=round(row['sourcePts']*1000/30000,5),scale='1/30000',firstPts=row['sourcePts']))
  windows[-1].update(last=row['frame'],lastMs=round(row['sourcePts']*1000/30000,5),lastPts=row['sourcePts'])
 assert len(windows)==5 and sum(g['last']-g['first']+1 for g in windows)==timeline['gameFrames']
 return out,windows
def compare():
 doc=read(qa/'validation.json');assert sha(dest/'captioned.mp4')==doc['files']['captioned.mp4']
 notes=read(b/'reference-survey.json');table,windows=map_cuts()
 sheet=Image.new('RGB',(3*402,11*380),navy);d=ImageDraw.Draw(sheet)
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
     n=r['frame'];x,y=j%3*402,j//3*380
     for stream,file,sec,left in [(s,a,r['sample'],0),(u,z,n/60,194)]:
      file.seek(int(sec/stream.time_base),stream=stream)
      frame=next(q for q in file.decode(stream) if q.time>=sec-.000001)
      if left:assert round(60*frame.time)==n
      else:assert r['ref'][0]<=frame.time<r['ref'][1]
      sheet.paste(frame.to_image().resize((189,336),Image.Resampling.LANCZOS),(x+left,y))
      d.text((x+left+4,y+340),('038  ' if left else k+'  ')+f'{frame.time:.3f}s',font=font(18),fill=white)
 sheet.save(qa/'compare.jpg',quality=96)
 store(qa/'compare.json',dict(referenceMap=table,sourceWindows=windows,cut=game['decision'],original=orig,result=doc['files']['captioned.mp4'],sheet=sha(qa/'compare.jpg'),realtime=False))
 print(sha(qa/'compare.json'))
if __name__=='__main__':
 with reserve('compare-038'):compare()
