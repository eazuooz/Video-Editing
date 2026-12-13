"""037. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot037 as native
from score037 import state,check_clock,slots
marks={}
scoreDoc=P/'trials/037-sound-comparison.json'
assert sha(scoreDoc)=='db0b31fc770c84e3e66e6147b6a7f6199a0cc2e86d0b76b22a46b4bb1ff6b44a'
tracks=read(scoreDoc)['tracks']
tail={'G2':11,'G5':18}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref,=[w for w in limits['items'] if w['shot']==name]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport']==[490,180,900,900]
 assert pts==ref['pts'] and all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
 cap=len(pts)-tail.get(name,0)
 assert 0<need<=cap,(name,need,cap)
 begin=min(cap-need,{'G1':20,'G3':34,'G4':102}.get(name,cap))
 return pts[begin:begin+need]

def packets(n=37):
 assert n==37
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'037/windows-639345231709b718.json'
 assert sha(scan)==read(P/'trials/037.json')['events']=='69768ccacb4d85d9595dab8108de70b04595b86589fa98c9bd4bf4e4de6e784b'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/1000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['config']['header']['source']
   cap=len(take['cuts'][0]['pts'])-tail.get(shot,0)
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   if i in slots:
    onset=count
    count+=tracks[slots[i]]['frames']+9
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:
    demo+=count
    if i in slots:
     cue.update(example=slots[i],exampleStart=onset,exampleFrames=tracks[slots[i]]['frames'])
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==32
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
  if i in slots:c['edges']['example']=c['exampleStart']
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

def pose(i,v,total,edges):
 # Keep identical geometry at every corresponding beat. The spoken recaps isolate the event.
 view=1 if i<=11 else 2 if i<=22 else 3 if i<=25 else 4
 if i in slots:
  tick=min(v-edges['example'],tracks[slots[i]]['frames']-1)
  return state(view,tick)
 span={4:(-550,-419),5:(-418,-276),6:(-275,-186),8:(0,71),9:(96,146),10:(218,264),11:(277,356),
       14:(-530,-390),15:(-389,-300),16:(-299,-190),18:(48,76),19:(-320,-186),
       21:(59,142),22:(144,235),23:(-289,-183),25:(123,204),28:(-310,-167),30:(0,163),32:(174,320)}
 a,b=span[i]
 return state(view,a+round((b-a)*v/max(1,total-1)))

def make():
 timing,rows=packets()
 check_clock()
 for i,name in slots.items():
  cue=timing['cues'][i-1];start=cue['exampleStart'];length=cue['exampleFrames']
  assert start*400-cue['samples'] in range(4800,5200) and cue['count']==start+length+9
  assert [rows[k]['tick']for _,_,k in cue['views'][start:start+length]]==list(range(length))
 assert all(p in rows for p in native.pilot_rows())
 timing['musicEvidence']=sha(scoreDoc)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,33))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and len(set(pts))==len(pts)
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and len(set(pts))==len(pts) and pts==sorted(pts)
  assert all(b-a in (16,17)for a,b in zip(pts,pts[1:]))
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogBeat037.cs.txt'),pilotRunner=sha(P/'pilot037.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'037'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
