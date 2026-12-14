"""052. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot052 as native
import score052
marks={4: {'start': '실수하면', 'end': '있을까요?'}, 5: {'start': '체력을', 'end': '잡아볼게요.'}, 6: {'start': '50칸씩', 'end': '비어요.'}, 9: {'start': '직접', 'end': '모드가'}, 10: {'start': '켜면', 'end': '20'}, 11: {'start': '50칸', 'end': '아끼는'}, 12: {'start': '두', 'end': '남아요'}, 13: {'start': '한번', 'end': '어떻게'}, 14: {'start': '20에서', 'end': '올라가요.'}, 15: {'start': '50칸에서', 'end': '39칸이죠.'}, 16: {'start': '두', 'end': '남아요.'}, 19: {'start': '그냥', 'end': '어떨까요?'}, 20: {'start': '장애물이'}, 21: {'start': '가까우면'}, 22: {'start': '잘', 'end': '볼까요'}, 23: {'start': '방식을', 'end': '불러요.'}, 24: {'start': '시합에선', 'end': '볼게요.'}, 25: {'start': '선수가', 'end': '앞서'}, 26: {'start': '초속'}, 27: {'start': '앞선수가', 'end': '있겠죠'}, 28: {'start': '노란', 'end': '아이템을'}, 29: {'start': '2m씩'}, 30: {'start': '4m를'}, 31: {'start': '원래'}, 32: {'start': '노란'}, 33: {'start': '노란'}, 34: {'start': '잘', 'end': '느끼겠죠.'}, 35: {'start': '벌어진', 'end': '러버밴딩이라고'}, 37: {'start': '2개를', 'end': '놓았어요.'}, 38: {'start': '나서'}, 39: {'start': '가니까'}, 40: {'start': '같은'}, 41: {'start': '간격을', 'end': '바꿨어요.'}, 42: {'start': '이번엔'}, 43: {'start': '출발선만', 'end': '볼게요'}, 44: {'start': '줄지만'}, 45: {'start': '올', 'end': '구분해야겠죠'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=52):
 assert n==52
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'052'/read(P/'trials/052-input.json')['sourceStudy']
 assert sha(scan)==read(P/'trials/052.json')['events']=='59cf7914d759a6352b47569303fd5242de1c45a9d98e2c83f8d8838f39a32e69'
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
   if shot in ('G1','G3','G4'):
    head={'G1':35,'G3':121,'G4':80}[shot]
    assert head<room
    gaps=[head,room-head]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score052.span(i)[1]-count)
   count+=pad
   lead=min(max(0,pad-4),{1:8,2:32,3:76,7:117,8:4,17:73,18:16,36:57,46:10,47:6}.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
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
  if i in score052.CLOCK:
   start=c['edges']['start']
   assert start+score052.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def pause(i):
 return 20 if i in score052.ENDS else 13

def pose(i,v,total,edges):
 _,last=score052.span(i)
 start=edges['start']
 stop=start+last if i in score052.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score052.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score052.testposes())
 assert all(row['view'] in range(1,11) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,48))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2250
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a==256 for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*15360) for j,v in enumerate(pts))==0
 actual={key:[q for c in cues if c['shot']==key for q in c['sourcePts']] for key in sorted({c['shot'] for c in cues if 'sourcePts' in c})}
 for name,time in [('G1',585),('G2',595),('G3',258),('G4',383),('G5',144),('G6',424)]:
  assert time*15360 in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogRace052.cs.txt'),pilotRunner=sha(P/'pilot052.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'052'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
