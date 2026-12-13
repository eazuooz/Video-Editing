"""033. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot033 as native
from score033 import pose as shot
marks={5:{'start':'두께를'},8:{'change':'쏙'},11:{'start':'개를'},
 13:{'start':'딱','end':'안쪽에'},16:{'start':'둥근'},17:{'start':'단면에'},
 19:{'end':'부호가'},20:{'start':'원을','end':'그어요.'},21:{'start':'만나는','end':'찍어요.'},
 22:{'start':'점과','end':'생겨요.'},23:{'start':'듀얼'},24:{'start':'색만'},
 30:{'change':'빼볼게요'},33:{'start':'나무토막'},35:{'end':'겉면은'},37:{'change':'사라졌어요.'},
 38:{'start':'빈자리'},39:{'end':'24면이에요.'}}

def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref,=[w for w in limits['items'] if w['shot']==name]
 pts=cut['pts']
 assert cut['window']==name and cut['square']==ref['square']
 assert pts==ref['pts'] and all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
 assert limits['scale']=='1/1000' and 0<need<=len(pts),(name,need,len(pts))
 # Stay on actual presentation timestamps. A step varies by 1ms with this container.
 opening={'G1':639300,'G2':621633,'G3':673880,'G4':685300}[name]
 pos=min(len(pts)-need,min(range(len(pts)),key=lambda idx:abs(pts[idx]-opening)))
 result=pts[pos:pos+need]
 assert len(set(result))==need and max(abs(ts-result[0]-j*1000/60) for j,ts in enumerate(result))<1.5
 return result

def packets(n=33):
 assert n==33
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'033/windows-70dfadd5d81bf39d.json'
 assert sha(scan)==read(P/'trials/033.json')['events']=='0f2b258937b9e57ed354ddcf64c448c5f3ef5812f51a5f7a80d2144fa50c6bb8'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/1000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   cap=len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==41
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

steps={8,30,37}
motion=steps|{3,4,5,6,7,11,12,13,16,17,19,20,21,22,23,24,33,34,35,39}
def pose(i,v,total,edges):
 if i not in motion:return shot(i,.5)
 if i in steps:return shot(i,float(v>=edges['change']))
 a=edges.get('start',0)
 b=edges.get('end',total-10)
 assert 0<=a<b<total,(i,a,b,total)
 span=b-a
 if span>=12:span-=span%4
 return shot(i,round(min(span,max(0,v-a))/span,6))

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,42))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and len(set(pts))==len(pts)
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and len(set(pts))==len(pts) and pts==sorted(pts)
  assert all(len(list(g))==1 for _,g in groupby(pts))
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogVoxel033.cs.txt'),pilotRunner=sha(P/'pilot033.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'033'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
