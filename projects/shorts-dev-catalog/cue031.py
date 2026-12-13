"""031. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot031 as native
from score031 import pose as shot
marks={5: {'start': '노란'}, 7: {'start': '옆을'}, 8: {'start': '뒤를', 'end': '마이너스'}, 9: {'start': '두', 'end': '이'}, 12: {'start': '손님이'}, 14: {'start': '길이부터'}, 15: {'start': '정면에서'}, 16: {'start': '경계까지', 'end': '절반이에요'}, 18: {'start': '조금', 'end': '벗어납니다.'}, 19: {'start': '그런데', 'end': '보이지'}, 20: {'start': '실제로'}, 23: {'start': '파란', 'end': '발밑의'}, 24: {'start': '방에서'}, 26: {'start': '점이', 'end': '파란'}, 27: {'start': '뒷걸음으로', 'end': '방이죠.'}, 28: {'start': '문턱만', 'end': '이름은'}, 31: {'start': '다른'}, 33: {'start': '비스듬히', 'end': '한'}, 35: {'start': '빛을', 'end': '음수예요.'}, 36: {'start': '이런', 'end': '람베르트'}}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 interval=next(c for c in limits['items'] if c['shot']==cut['window'])
 pts=cut['pts']
 assert pts==[t for t in interval['pts'] if pts[0]<=t<=pts[-1]]
 assert cut['square']==interval['square'] and need<=len(pts),(name,need,len(pts))
 # Take one contiguous 60Hz interval per shot. Start with green in view, not the preceding dialogue.
 start={'G1':192.15,'G2':221.25,'G3':374.15}[name]
 ix=min(len(pts)-need,max(0,round((start-take['start'])*60)))
 selected=pts[ix:ix+need]
 assert len(selected)==need and all(t1-t0==256 for t0,t1 in zip(selected,selected[1:]))
 return selected

def packets(n=31):
 assert n==31
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/031-framing.json')['passes'][-1];scan=Q/'031'/choice['path']
 assert sha(scan)==choice['sha256']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/15360'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   cap=sum(len(c['pts'])for c in take['cuts'])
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==39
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

motion={5,7,8,9,12,14,15,16,18,19,20,23,24,26,27,28,31,33,35,36}
def pose(i,v,total,edges):
 if i not in motion:return shot(i,.5)
 a=edges.get('start',0)
 b=edges.get('end',total-12)
 assert 0<=a<b<total,(i,a,b,total)
 frame=min(b-a,max(0,v-a))
 return shot(i,round(frame/(b-a),7))

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,40))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and pts==sorted(pts)
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and len(pts)==len(set(pts))
  assert all(len(list(g))==1 for _,g in groupby(pts))
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogDot031.cs.txt'),pilotRunner=sha(P/'pilot031.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'031'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
