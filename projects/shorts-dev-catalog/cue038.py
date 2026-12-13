"""038. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot038 as native
import score038
marks={6:{'start':'접어서'},9:{'start':'옆으로'},14:{'end':'보여요.'},16:{'end':'거리가'},19:{'end':'얇아요.'},20:{'start':'두께를'},23:{'start':'흰점을'},26:{'nearest':'옆','end':'가까워졌어요.'},28:{'end':'생겨요.'},33:{'start':'둥근'},34:{'start':'가장자리를'},40:{'start':'한'},44:{'thin':'67','end':'67'},45:{'thick':'14','end':'남아요.'},47:{'start':'점에서'},49:{'start':'해만'},51:{'start':'관측소를'},55:{'start':'하늘빛만'},56:{'stars':'이제'},59:{'end':'있어요.'}}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref=limits['shots'][name]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport'][:3]==ref['crop']
 assert pts==ref['pts'] and all(b-a==1001 for a,b in zip(pts,pts[1:]))
 assert 0<need<=len(pts)*2
 # Use the real 1/30000 timebase. Center each contiguous excerpt inside its reviewed window.
 pos=(len(pts)-(need+1)//2)//2
 result=[pts[pos+(v*500+500)//1001] for v in range(need)]
 assert len(set(result))==(need+1)//2
 return result

def packets(n=38):
 assert n==38
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'038'/read(P/'trials/038-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/038.json')['events']=='a329065477a05afa3c427f9d6323137b9a6c21da92ae27cb9238c2bd97509c2e'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[9]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=2*len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/30000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==60
 def pic(row):

  key=tuple(sorted(row.items()))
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

# Within each take the engine interpolates motion, never the speech or gameplay.
pilot={}
for row in score038.testposes():pilot.setdefault(row['id'],[]).append(row['tick'])
static={7,8,10,15,24,25,31,32,37,38,42,48,50,52,53,54,56,58}
def pose(i,v,total,edges):
 if i in static:
  values=pilot[i]
  tick=values[min(len(values)-1,len(values)*v//total)]
 else:
  left,right=edges.get('start',3),edges.get('end',total-11)
  if i==26 and 'nearest' in edges:
   # The closest point switches at tick 49. Keep the word cue on that event.
   pivot=edges['nearest']
   assert left<pivot<right
   tick=min(48,max(0,round(49*(v-left)/(pivot-left)))) if v<pivot else 49 if v==pivot else min(100,50+round(50*(v-pivot-1)/(right-pivot-1)))
  else:
   assert right-left>=20,(i,left,right)
   tick=round(100*max(0,min(1,(v-left)/(right-left))))
   if v==(left+right)//2:tick=50
 return score038.pose(i,tick)

def make():
 timing,rows=packets()
 assert all(r in rows for r in score038.testposes())
 assert all(row['view'] in range(1,8) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,61))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and all(1<=len(list(g))<=2 for _,g in groupby(pts))
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(1<=len(list(g))<=2 for _,g in groupby(pts)) and pts==sorted(pts)
  assert pts[::2]==list(range(pts[0],pts[-1]+1,1001)) and pts[1::2]==pts[::2][:len(pts)//2]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCloud038.cs.txt'),pilotRunner=sha(P/'pilot038.py'),shader=sha(P/'Cloud038.shader.txt'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'038'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
