"""039. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot039 as native
import score039
marks={2: {'notice': '뺏겼네요.'}, 3: {'end': '어떻게'}, 5: {'end': '온라인'}, 7: {'end': '방울을'}, 10: {'start': '바로', 'end': '보여요.'}, 13: {'start': '시간을'}, 14: {'server': '서버엔'}, 18: {'end': '걸려요.'}, 22: {'start': '입력으로'}, 26: {'start': '지금', 'end': '않아요'}, 28: {'end': '볼게요.'}, 29: {'start': '벽', 'end': '도착해요.'}, 32: {'press': '눌러볼까요?'}, 8: {'end': '누르면'}, 16: {'press': '눌렀어요.'}, 20: {'result': '놓쳤어요.'}, 24: {'result': '잡았어요'}, 33: {'result': '놓쳐요.'}}
def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref=limits['shots'][name]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport'][:3]==ref['crop']
 assert pts==ref['pts'][:len(pts)] and all(z-a==256 for a,z in zip(pts,pts[1:]))
 assert 0<need<=len(pts),(name,need,len(pts))
 # Stay in the observed shot. End on the tail notice, the visible tail, or the yellow platform.
 pos=(len(pts)-need)//2 if name=='G3' else len(pts)-need
 return pts[pos:pos+need]

def packets(n=39):
 assert n==39
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'039'/read(P/'trials/039-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/039.json')['events']=='a18ab3ba09c8d0ce7f1689ecc6dce40a6807537828fe71087d9268cfbf24a436'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[9]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   if shot=='G1':
    # The alert first appears 35 frames before the end of this excerpt.
    # The final word begins 42 frames into take 2. Leave that take at natural length.
    assert ticks[-1]==77
    gaps[-1]=0
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   # Cut on the alert. Give the next shot nine silent frames before the question.
   lead=9 if i==3 else 0
   count+=lead
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==35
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
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Within each take the engine interpolates motion, never the speech or gameplay.
pilot={}
for row in score039.testposes():pilot.setdefault(row['id'],[]).append(row['tick'])
motion={3,5,7,8,10,13,18,22,26,28,29,32}
def pose(i,v,total,edges):
 ticks=pilot[i]
 if i not in motion:
  return score039.pose(i,ticks[min(len(ticks)-1,len(ticks)*v//total)])
 left=edges.get('start',2)
 right=edges.get('end',total-13)
 assert right-left>len(ticks)+6,(i,left,right)
 anchors=[(left,0),(right,100)]
 if i==32:anchors.insert(1,(edges['press'],67))
 # Force pilot poses on distinct frames, including the visibility and reply boundaries.
 knots=[]
 for (t0,p0),(t1,p1) in zip(anchors,anchors[1:]):
  sub=[tick for tick in ticks if p0<=tick<=p1]
  assert t1-t0>len(sub)
  if knots:knots.pop()
  for j,tick in enumerate(sub):
   at=round(t0+(t1-t0)*(tick-p0)/(p1-p0))
   lo=knots[-1][0]+1 if knots else t0
   knots.append((max(lo,min(at,t1-len(sub)+1+j)),tick))
 tick=0 if v<=left else 100
 for (a,p),(z,q) in zip(knots,knots[1:]):
  if a<=v<=z:
   tick=round(p+(q-p)*(v-a)/(z-a))
   break
 return score039.pose(i,tick)

def make():
 timing,rows=packets()
 assert all(r in rows for r in score039.testposes())
 assert all(row['view'] in range(1,6) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,36))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and all(len(list(g))==1 for _,g in groupby(pts))
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert pts==list(range(pts[0],pts[-1]+1,256))
 assert 1379*256 in cues[1]['sourcePts'] and cues[1]['sourcePts'][-1]==1413*256
 assert cues[1]['sourcePts'][cues[1]['edges']['notice']]==1379*256
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogBell039.cs.txt'),pilotRunner=sha(P/'pilot039.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'039'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
