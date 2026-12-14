"""047. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot047 as native
import score047
marks={3: {'action': '9칸이면'}, 4: {'action': '벽이'}, 5: {'action': '옆'}, 9: {'action': '바로'}, 11: {'action': '적은'}, 12: {'action': '빈칸을'}, 13: {'action': '거꾸로'}, 14: {'action': '길을'}, 17: {'action': '반대쪽까지'}, 21: {'action': '1칸,'}, 23: {'action': '칸,'}, 25: {'action': '합이'}, 26: {'action': '13걸음이에요.'}, 27: {'action': '31칸만'}, 30: {'action': '한'}, 31: {'action': '윗길이'}, 32: {'action': '다시'}, 33: {'action': '15걸음에'}, 35: {'action': '둘'}, 36: {'action': '열렸어요.'}, 37: {'action': '12걸음이면'}, 38: {'action': '먼저'}, 42: {'action': '하나씩'}, 43: {'action': '숫자가'}, 44: {'action': '지도를'}, 47: {'action': '경비병처럼'}, 48: {'action': '여럿이라면'}}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref=limits['shots'][cut['window']]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport']==ref['viewport']
 assert pts==ref['pts'] and all(z-a==256 for a,z in zip(pts,pts[1:]))
 assert 0<need<=len(pts),(name,need,len(pts))
 # Only cut within the reviewed 60 fps windows, without repeating the source.
 base={'G1':66.45-need/60,'G2':401-need/120,'G3':134.62-need/120}[name]
 pos=min(len(pts)-need,max(0,round((base*15360-pts[0])/256)))
 return pts[pos:pos+need]

def packets(n=47):
 assert n==47
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'047'/read(P/'trials/047-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/047.json')['events']=='6260f900322020c28c658f8c731169f9bc37696428de9f5c4825d37dc389e4bf'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),{'G1':36,'G2':38,'G3':54}[shot]))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   lead=min(pad,{'G1':12,'G2':12,'G3':19}.get(shot,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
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
 # Give viewers a beat to compare the two routes before advancing.
 if i in (4,7,12,16,18,20,22,24,26,27,28,33,35,36,38,43,46,48):return 23
 if i in (3,5,8,10,13,15,21,23,25,30,31,34,37,40,41,44,45):return 14
 return 9

breaks={3: 5, 4: 7, 5: 11, 9: 12, 11: 19, 12: 21, 13: 10, 14: 16, 17: 3, 21: 7, 23: 7, 25: 6, 26: 61, 27: 15, 30: 12, 31: 14, 32: 30, 33: 50, 35: 15, 36: 20, 37: 23, 38: 73, 42: 39, 43: 5, 44: 51, 47: 4, 48: 10}
def pose(i,v,total,edges):
 a,b=score047.span(i)
 if not b:return score047.pose(i,0)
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
   return score047.pose(i,x+(y-x)*max(0,v-l)//(r-l))
 return score047.pose(i,b)

def make():
 timing,rows=packets()
 assert all(r in rows for r in score047.testposes())
 assert all(row['view'] in range(1,9) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,49))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and all(len(list(g))==1 for _,g in groupby(pts))
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a==256 for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*15360) for j,v in enumerate(pts))<=60
 actual={c['shot']:c['sourcePts'] for c in cues if c['shot'].startswith('G')}
 for name,time in [('G1',64.75),('G2',401),('G3',134.75)]:
  assert round(time*60)*256 in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogWalk047.cs.txt'),pilotRunner=sha(P/'pilot047.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'047'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
