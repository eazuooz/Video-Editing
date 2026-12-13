"""029. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math
import pilot029 as native
from score029 import shot
marks={4: {'start': '점토처럼'}, 5: {'start': '돌리면'}, 6: {'start': '얇은'}, 7: {'start': '뒤에'}, 8: {'start': '겹치면'}, 9: {'start': '관절을'}, 10: {'start': '때는'}, 11: {'start': '길이만'}, 13: {'start': '끝을'}, 15: {'start': '하나를'}, 16: {'start': '따라'}, 18: {'start': '길이가'}, 24: {'start': '멀어져'}, 25: {'start': '선을'}, 26: {'start': '조금'}, 28: {'start': '불면'}}
def packets(n=29):
 assert n==29
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/029-game.json')['passes'][0]['sha256'];scan=Q/'029'/'windows-7356284331460902.json'
 assert sha(scan)==choice
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/1000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   proposal=read(P/'trials/029-game.json')['candidates'][shot]
   event=Q/'029/hair-events-v1.json'
   assert sha(event)==take['eventSha']
   orig=next(z for z in data['items'] if z['shot']==proposal['window'])
   lo,hi=proposal['rangeMs']
   assert [lo,hi]==[round(1000*take[k])for k in ('start','end')]
   assert take['ptsSha']==sha(scan)
   source=[i for i in orig['pts'] if proposal['firstPts']<=i<=proposal['lastPts']]
   assert source==[r[0] for r in next(z for z in read(event)['samples'] if z['shot']==proposal['window'])['frames'] if proposal['firstPts']<=r[0]<=proposal['lastPts']]
   cap=len(source)
   assert cap==proposal['availableSourceFrames'] and take['crop']==orig['square']
   assert all(b-a in (16,17) for a,b in zip(source,source[1:]))
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   # Use the last part of the long zoom so we reach the shoulder before the ending.
   target={'G1':19.07,'G4':44.02,'G2':967.94,'G5':1287.87-takeCount/60,'G3':1300.38-takeCount/60}[shot]
   first=max(0,min(cap-takeCount,round(target*60)-round(source[0]*.06)))
   source=source[first:first+takeCount]
   assert len(source)==takeCount,(shot,takeCount,cap)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==32
 def pic(row):

  key=(row['id'],row['t'])
  if key not in lookup:
   lookup[key]=len(score)
   score.append(row)
  return lookup[key]
 for c,z in zip(result,audit['items'],strict=True):
  i=c['id']
  assert i==z['id'] and z['sha256']==c['sha256']
  f=auditDir/f'asr/c{i:03}.json'
  assert sha(f)==audit['files']['asr/'+f.name]
  raw=read(f);assert raw['audio_sha256']==z['sha256']
  c['edges']={}
  for label,word in marks.get(i,{}).items():
   hits=[w for w in raw['words'] if w['text'].strip()==word]
   assert len(hits)==1,(i,label,word)
   a,b=hits[0]['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   c['edges'][label]=round(60*a)
  if c['shot'].startswith('G'):continue
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

def pose(i,v,total,edges):
 # Keyframes describe when the visible experiment starts and ends.
 if i in (12,14,17,19,20,27,29):
  return shot(i,int(v>=total//2))
 a=edges.get('start',0);b=edges.get('end',total-10)
 assert 0<=a<b<total,(i,a,b,total)
 return shot(i,round((v-a)/(b-a),7))

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,33))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts)) and len(pts)==timing['gameFrames']
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G4','G2','G5','G3'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30
  idx=round(pts[0]*.06)
  assert pts==[round(t*1000/60) for t in range(idx,idx+len(pts))]
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogHair029.cs.txt'),pilotRunner=sha(P/'pilot029.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'029'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
