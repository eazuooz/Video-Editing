"""045. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot045 as native
import score045
marks={3: {'action': '하나를'}, 4: {'start': '절벽을'}, 5: {'start': '여기선', 'action': '있죠.'}, 8: {'action': '3개로'}, 9: {'start': '다리만'}, 10: {'start': '발판', 'end': '재게'}, 13: {'start': '다리로', 'action': '가면'}, 14: {'start': '한', 'action': '떨어져서', 'end': '빈손'}, 15: {'action': '3개를'}, 17: {'start': '다리가'}, 18: {'start': '말하는'}, 20: {'action': '주머니에'}, 21: {'action': '실패해도'}, 23: {'action': '주머니는'}, 24: {'action': '다'}, 25: {'action': '내'}, 28: {'start': '적을', 'action': '뛰어넘어도'}, 29: {'action': '지나가면'}, 30: {'start': '옆에', 'end': '그대로예요.'}, 31: {'action': '밟으면'}, 32: {'action': '판을'}, 33: {'start': '거꾸로'}, 34: {'start': '기회는'}, 35: {'start': '다리가'}, 37: {'start': '하나를'}, 38: {'action': '다리가'}, 40: {'start': '가까이'}, 42: {'action': '체력을'}, 43: {'start': '가까이', 'action': '나도'}, 44: {'start': '번을'}, 47: {'start': '착지해야', 'action': '돌아올'}, 48: {'start': '보석', 'action': '발판도'}}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref=limits['shots'][cut['window']]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport']==ref['viewport']
 assert pts==ref['pts'] and all(z-a in (16,17) for a,z in zip(pts,pts[1:]))
 assert 0<need<=len(pts),(name,need,len(pts))
 # Hold back the score until G3. Resume the same jump on the next frame after G2.
 if name=='G1':pos=max(0,sum(ts<258875 for ts in pts)-need)
 elif name=='G2':pos=len(pts)-need
 elif name=='G3':pos=0
 else:pos=max(0,sum(ts<446600 for ts in pts)-need)
 return pts[pos:pos+need]

def packets(n=45):
 assert n==45
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'045'/read(P/'trials/045-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/045.json')['events']=='d7dcfa4edbd9ec7de3ad35a9db37ce57d4731944450385db5f9e8e2210f2915a'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),{'G1':35,'G2':50,'G3':76,'G4':42}[shot]))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   lead=min(pad,{'G1':16,'G2':18,'G3':44,'G4':17}.get(shot,0))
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
 # Reading time after a change in the tally, the clock or the rule.
 if i in (6,11,15,18,25,31,38,44,48):return 30
 if i in (5,8,12,13,14,17,21,24,29,33,35,36,37,41,42,43,47):return 18
 return 9

breaks={3: 16, 5: 34, 8: 8, 13: 27, 14: 32, 15: 32, 20: 19, 21: 16, 23: 19, 24: 18, 25: 34, 28: 18, 29: 22, 31: 27, 32: 21, 38: 45, 42: 36, 43: 18, 47: 22, 48: 22}
def pose(i,v,total,edges):
 a,b=score045.span(i)
 if not b:return score045.pose(i,0)
 start=edges.get('start',0)
 stop=edges.get('end',total-pause(i))
 assert stop-start>=b-a,(i,total,edges,a,b)
 knots=[(start,a)]
 if 'action' in edges:knots.append((edges['action'],breaks[i]))
 knots.append((stop,b))
 for (l,x),(r,y) in zip(knots,knots[1:]):
  assert r-l>=max(1,y-x),(i,knots)
  if v<=r:
   return score045.pose(i,round(x+(y-x)*max(0,v-l)/(r-l)))
 return score045.pose(i,b)

def make():
 timing,rows=packets()
 assert all(r in rows for r in score045.testposes())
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
 for name in ('G1','G2','G3','G4'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*1000) for j,v in enumerate(pts))<=60
 actual={c['shot']:c['sourcePts'] for c in cues if c['shot'].startswith('G')}
 assert 257800 in actual['G1'] and max(actual['G1'])<259100
 assert actual['G2'][-1]==149083 and actual['G3'][0]==149100
 assert 151600 in actual['G3'] and actual['G3'][-1]>=152000
 assert 445400 in actual['G4'] and 445800 in actual['G4']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCliff045.cs.txt'),pilotRunner=sha(P/'pilot045.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'045'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
