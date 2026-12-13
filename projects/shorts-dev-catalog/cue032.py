"""032. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot032 as native
from score032 import pose as shot
marks={3:{'start':'맨땅에'},4:{'start':'위에서'},5:{'change':'8포기는'},6:{'change':'8포기도'},
       7:{'start':'벽을','change':'열두'},8:{'start':'조금이라도'},
       16:{'start':'이만큼','end':'둘이'},19:{'start':'바람이'},20:{'start':'똑같이'},21:{'start':'뿌리는'},
       24:{'start':'24잎을'},25:{'start':'빈틈을'},26:{'start':'옆에서','end':'사라져요.'},27:{'start':'세'},
       29:{'start':'살짝'},31:{'start':'같은'},33:{'change':'한'}}

def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref,=[w for w in limits['items'] if w['shot']==name]
 pts=cut['pts']
 assert cut['window']==name and cut['square']==ref['square']
 assert pts==[v for v in ref['pts'] if round(take['start']*30000)<=v<round(take['end']*30000)] and all(b-a==1001 for a,b in zip(pts,pts[1:]))
 assert limits['scale']=='1/30000' and 0<need<=len(pts)*1001//500
 # One 60 Hz tick is 500 units in the source time base.
 values=[pts[tick*500//1001] for tick in range(need)]
 unique=list(dict.fromkeys(values))
 assert unique==pts[:len(unique)]
 assert all(1<=len(list(g))<=3 for _,g in groupby(values))
 return values

def packets(n=32):
 assert n==32
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'032/windows-524690c2320556f6.json'
 assert sha(scan)==read(P/'trials/032.json')['events']=='af9299c975c9f969c8237a9055562ebdf9a24a91775d3db70361784e2a8da9ba'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/30000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   cap=len(take['cuts'][0]['pts'])*1001//500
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==38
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

steps={5,6,7,33}
motion=steps|{3,4,8,13,16,19,20,21,22,24,25,26,27,28,29,30,31}
def pose(i,v,total,edges):
 if i not in motion:return shot(i,.5)
 if i==7 and v<edges['change']:
  start,end=edges['start'],edges['change']
  assert end>start
  return shot(i,round(.459*max(0,v-start)/(end-start),6))
 if i in steps:return shot(i,float(v>=edges['change']))
 a=edges.get('start',0)
 b=edges.get('end',total-10)
 assert 0<=a<b<total,(i,a,b,total)
 if i==28:
  # Pause on the edge-on view long enough to compare all three cards.
  mid=total//2
  if mid-16<=v<=mid+16:return shot(i,.5)
  if v<mid:return shot(i,round(.5*v/(mid-16),6))
  return shot(i,round(.5+.5*min(1,(v-mid-16)/(total-1-mid-16)),6))
 # Include the side view of the card and the two gust extremes exactly.
 span=b-a
 if span>=12:span-=span%4
 return shot(i,round(min(span,max(0,v-a))/span,6))

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,39))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and pts==sorted(pts)
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and 1.9<len(pts)/len(set(pts))<2.1
  assert all(1<=len(list(g))<=3 for _,g in groupby(pts))
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogGrass032.cs.txt'),pilotRunner=sha(P/'pilot032.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'032'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
