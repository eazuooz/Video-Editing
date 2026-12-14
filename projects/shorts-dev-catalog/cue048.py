"""048. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot048 as native
import score048
marks={2: {'action': '계단을'}, 3: {'action': '한'}, 5: {'action': '단만'}, 7: {'action': '올리면'}, 8: {'action': '걷는'}, 10: {'action': '바닥을'}, 12: {'action': '아래로'}, 15: {'action': '무릎을'}, 17: {'action': '발목'}, 19: {'action': '무릎을'}, 22: {'action': '원을'}, 24: {'action': '입체로'}, 26: {'action': '방향을'}, 28: {'action': '앞발을'}, 32: {'action': '내리면'}, 36: {'action': '나란하게'}, 38: {'action': '내딛는'}, 43: {'action': '놓고'}, 44: {'action': '1mm도'}, 47: {'action': '딛는'}, 48: {'action': '절차적'}, 25: {'action': '무릎'}, 41: {'action': '대고'}}

def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref=limits['shots'][cut['window']]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport']==ref['viewport']
 assert pts==ref['pts'] and len(pts)==need and all(z-a in (16,17) for a,z in zip(pts,pts[1:]))
 # Hold the camera cut through the first step, the split stance and the descent.
 return pts

def packets(n=48):
 assert n==48
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'048'/read(P/'trials/048-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/048.json')['events']=='08ec7f3abf4c0bc57890dfe6e973333ea6a19b4d4c89d27fdba0f3a548bdc710'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   lead=min(pad,{'G1':9,'G2':36,'G3':79}.get(shot,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==48
 def pic(row):

  key=json.dumps(row,sort_keys=True)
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
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def pause(i):
 # Leave comparison shots visible after the action.
 if i in (4,6,7,8,11,13,15,20,23,25,26,30,32,33,35,36,38,42,43,44,47,48):return 22
 if i in (3,5,10,12,17,19,22,24,28,31,37,40,41,46):return 14
 return 9

breaks={2: 34, 3: 28, 5: 8, 7: 12, 8: 22, 10: 35, 12: 5, 15: 18, 17: 19, 19: 12, 22: 7, 24: 11, 26: 23, 28: 9, 32: 14, 36: 20, 38: 9, 43: 14, 44: 77, 47: 8, 48: 62, 25: 48, 41: 14}
def pose(i,v,total,edges):
 a,b=score048.span(i)
 if not b:return score048.pose(i,0)
 start=edges.get('start',0)
 stop=edges.get('end',total-pause(i))
 assert stop-start>=b-a,(i,total,edges,a,b)
 knots=[(start,a)]
 if 'action' in edges:
  knots.append((edges['action'],breaks[i]))
 knots.append((stop,b))
 for (l,x),(r,y) in zip(knots,knots[1:]):
  assert r-l>=max(1,y-x),(i,knots)
  if v<=r:
   return score048.pose(i,x+(y-x)*max(0,v-l)//(r-l))
 return score048.pose(i,b)

def make():
 timing,rows=packets()
 assert all(r in rows for r in score048.testposes())
 assert all(row['view'] in range(1,9) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,49))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==462 and pts==sorted(pts)
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*1000) for j,v in enumerate(pts))<=60
 actual={c['shot']:c['sourcePts'] for c in cues if c['shot'].startswith('G')}
 for name,time in [('G1',198000),('G2',199850),('G3',206000)]:
  assert time in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogStep048.cs.txt'),pilotRunner=sha(P/'pilot048.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'048'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
