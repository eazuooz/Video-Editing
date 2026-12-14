"""050. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot050 as native
import score050
marks={2: {'start': '오른쪽', 'end': '칠해졌을까요?'}, 3: {'start': '붓을', 'end': '움직여'}, 4: {'start': '화면', 'end': '원부터'}, 5: {'start': '선을', 'end': '닿아요.'}, 9: {'start': '가운데와', 'end': '가리킬까요?'}, 10: {'start': '옆에서', 'end': '카메라가'}, 11: {'start': '눈보다', 'end': '아래에'}, 12: {'start': '위에서', 'end': '20cm'}, 13: {'start': '손에서', 'end': '그어봤어요.'}, 15: {'start': '선을', 'end': '칠해져요.'}, 16: {'start': '멀리선', 'end': '어긋남이'}, 17: {'start': '두고', 'end': '재볼게요.'}, 18: {'start': '벽에서', 'end': '20cm예요.'}, 20: {'start': '미터'}, 21: {'start': '화면에서는', 'end': '늘었어요.'}, 23: {'start': '처음부터', 'end': '칠하면'}, 24: {'start': '칸에', 'end': '표시해요.'}, 25: {'start': '붓을'}, 28: {'start': '앞에', 'end': '놓으면요.'}, 30: {'start': '색을', 'end': '이상할까요?'}, 31: {'start': '옆으로', 'end': '뚫고'}, 33: {'start': '질문을', 'end': '나눠요.'}, 34: {'start': '화면', 'end': '보이나요?'}, 35: {'start': '손에서', 'end': '걸리진'}, 37: {'start': '조금', 'end': '닿아요.'}, 38: {'start': '붓이', 'end': '닿지'}, 39: {'start': '붓이', 'end': '거리는'}, 41: {'start': '한', 'end': '입힐'}, 42: {'start': '손에서', 'end': '생겼어요.'}, 43: {'start': '손에서', 'end': '확인하는'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=50):
 assert n==50
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'050'/read(P/'trials/050-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/050.json')['events']=='11b9fd6af8d6ad287375512b5a992e2ad9df5f445b38a17385e55f3e9ece9cc6'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   lead=min(pad,{'G1':29,'G2':54,'G3':20,'G4':41,'G5':40}.get(shot,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==44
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
 if i in (4,9,12,15,19,22,26,32,33,36,37,40,41,42):return 20
 return 12

def pose(i,v,total,edges):
 _,last=score050.span(i)
 if not last:return score050.pose(i,0)
 start=edges.get('start',0)
 stop=edges.get('end',total-pause(i))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score050.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score050.testposes())
 assert all(row['view'] in range(1,9) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,45))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1170
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a==256 for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*15360) for j,v in enumerate(pts))==0
 actual={c['shot']:c['sourcePts'] for c in cues if c['shot'].startswith('G')}
 for name,time in [('G1',215),('G2',338),('G3',625),('G4',1486),('G5',1608)]:
  assert time*15360 in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogPaint050.cs.txt'),pilotRunner=sha(P/'pilot050.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'050'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
