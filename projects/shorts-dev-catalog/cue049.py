"""049. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot049 as native
import score049
marks={2: {'start': '가까운', 'end': '먼'}, 3: {'start': '뭘', 'end': '할까요?'}, 5: {'start': '빨간점을', 'end': '이어'}, 7: {'start': '기둥', 'end': '닿아요.'}, 8: {'start': '쏜선이', 'end': '닿는지'}, 10: {'start': '8개라면', 'end': '필요할까요?'}, 11: {'start': '반경', 'end': '안쪽만'}, 12: {'start': '3점을', 'end': '5개가'}, 14: {'start': '점에만', 'end': '돼요.'}, 15: {'start': '8번을', 'end': '비교해'}, 17: {'start': '잠깐', 'end': '발견한'}, 18: {'start': '동안'}, 19: {'start': '찼을'}, 20: {'start': '1초를'}, 22: {'start': '발견으로', 'end': '우리가'}, 25: {'start': '선을', 'end': '펼쳐보면요.'}, 27: {'start': '화면의', 'end': '세워요'}, 28: {'start': '앞에', 'end': '그려요'}, 30: {'start': '더', 'end': '안에서'}, 31: {'start': '그렸더니', 'end': '휘었어요.'}, 32: {'start': '비스듬히', 'end': '가운데'}, 33: {'start': '정면으로', 'end': '재볼게요.'}, 35: {'start': '높이가', 'end': '펴집니다.'}, 39: {'start': '선을', 'end': '볼게요.'}, 41: {'start': '높이', 'end': '기울기를'}, 42: {'start': '뾰족한', 'end': '양'}, 43: {'start': '가운데가', 'end': '양끝만'}, 46: {'start': '돌아와서', 'end': '봅시다.'}, 48: {'start': '바뀌니까', 'end': '곳이'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(1000*take['start'])<=p<round(1000*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a in (16,17) for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=49):
 assert n==49
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'049'/read(P/'trials/049-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/049.json')['events']=='4481ec1109d31dc3f84f6cd3e45b40248621ad7f4630c897a955539468dc02a6'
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
   lead=min(pad,{'G1':5,'G2':12,'G3':32,'G5':34}.get(shot,0))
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
 if i in (3,4,6,7,9,10,12,14,16,17,19,20,22,26,29,30,34,35,36,40,42,43,44,47,48):return 21
 return 13

def pose(i,v,total,edges):
 _,last=score049.span(i)
 if not last:return score049.pose(i,0)
 start=edges.get('start',0)
 stop=edges.get('end',total-pause(i))
 if i in (18,19,20):
  # The counter rises once per frame while there is an unobstructed view.
  stop=start+last
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score049.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score049.testposes())
 assert all(row['view'] in range(1,9) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,49))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==771
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G5'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*1000) for j,v in enumerate(pts))<=60
 actual={c['shot']:c['sourcePts'] for c in cues if c['shot'].startswith('G')}
 for name,time in [('G1',680250),('G3',631117),('G5',153750),('G2',682550)]:
  assert time in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogSight049.cs.txt'),pilotRunner=sha(P/'pilot049.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'049'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
