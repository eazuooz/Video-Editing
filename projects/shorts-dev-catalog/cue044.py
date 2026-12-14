"""044. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot044 as native
import score044
marks={2: {'start': '2대2'}, 3: {'start': '함께'}, 4: {'start': '여기', 'end': '왜'}, 6: {'start': '응답이', 'end': '늦네요.'}, 7: {'start': '지연을'}, 8: {'start': '짝을'}, 11: {'start': '방금', 'end': '차는'}, 12: {'start': '50점이'}, 16: {'start': '1점,'}, 18: {'start': '100점', 'end': '평균'}, 19: {'start': '400점', 'end': '그쳐요.'}, 22: {'start': '예상보다', 'end': '더'}, 24: {'start': '5점을'}, 25: {'start': '15점이나', 'end': '깎이죠.'}, 26: {'start': '크게'}, 30: {'start': '얼마나', 'end': '따로'}, 32: {'start': '범위가'}, 33: {'start': '이겨도', 'end': '있죠.'}, 34: {'start': '많으면'}, 35: {'start': '친구와'}, 37: {'start': '가장'}, 38: {'start': '손발도'}, 39: {'start': '팀'}, 41: {'start': '다른', 'end': '기다려요.'}, 42: {'start': '10초에'}, 43: {'start': '차가'}, 46: {'start': '3명뿐이라면'}}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref=limits['shots'][cut['window']]
 pts=cut['pts']
 assert cut['window']=={'G1':'run1','G2':'run2','G3':'run3','G4':'run5'}[name] and cut['viewport']==ref['viewport']
 assert pts==ref['pts'] and all(z-a in (16,17) for a,z in zip(pts,pts[1:]))
 assert 0<need<=len(pts),(name,need,len(pts))
 pos=(len(pts)-need)//2
 return pts[pos:pos+need]

def packets(n=44):
 assert n==44
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'044'/read(P/'trials/044-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/044.json')['events']=='ffddb02bd2a9556cf8fa3abd28f4404a586c0eed022b5880364db0b0bb1ec762'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[9]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),{'G1':35,'G2':43,'G3':30,'G4':43}[shot]))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   lead=min(pad,{'G1':16,'G2':18,'G3':12,'G4':17}.get(shot,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==47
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
breaks={}
def pose(i,v,total,edges):
 a,b=score044.span(i)
 if not b:return score044.pose(i,0)
 start=edges.get('start',0)
 stop=edges.get('end',total-10)
 assert stop-start>=b-a,(i,total,edges,a,b)
 knots=[(start,a)]
 if 'action' in edges:knots.append((edges['action'],breaks[i]))
 knots.append((stop,b))
 for (l,x),(r,y) in zip(knots,knots[1:]):
  assert r-l>=max(1,y-x),(i,knots)
  if v<=r:
   return score044.pose(i,round(x+(y-x)*max(0,v-l)/(r-l)))
 return score044.pose(i,b)

def make():
 timing,rows=packets()
 assert all(r in rows for r in score044.testposes())
 assert all(row['view'] in range(1,8) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,48))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and all(len(list(g))==1 for _,g in groupby(pts))
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*1000) for j,v in enumerate(pts))<=60
 assert all(c['sourcePts'][0]>=68500 for c in cues if c['shot'].startswith('G'))
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogLobby044.cs.txt'),pilotRunner=sha(P/'pilot044.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'044'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
