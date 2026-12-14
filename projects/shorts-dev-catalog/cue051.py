"""051. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot051 as native
import score051
marks={3: {'start': '방을', 'end': '걸까요?'}, 4: {'start': '미리', 'end': '해요.'}, 5: {'start': '방과', 'end': '역할도'}, 6: {'start': '방을', 'end': '규칙도'}, 8: {'start': '문만', 'end': '될까요?'}, 9: {'start': '빵집', 'end': '볼게요.'}, 10: {'start': '오른쪽으로', 'end': '냈어요.'}, 11: {'start': '왼쪽이', 'end': '없죠.'}, 12: {'start': '왼쪽', 'end': '골라요.'}, 13: {'start': '모든', 'end': '생겼어요.'}, 14: {'start': '빵', 'end': '볼까요?'}, 15: {'start': '문을', 'end': '길이에요.'}, 16: {'start': '출구는', 'end': '이어져'}, 17: {'start': '두', 'end': '거죠.'}, 18: {'start': '이번엔', 'end': '정해볼게요'}, 19: {'start': '세로가', 'end': '4칸이에요.'}, 20: {'start': '아래로', 'end': '뽑아요.'}, 21: {'start': '번째', 'end': '내려왔어요.'}, 22: {'start': '줄도', 'end': '아래네요.'}, 23: {'start': '왼쪽'}, 24: {'start': '아래', 'end': '닿았어요'}, 26: {'start': '꺾이는', 'end': '볼게요'}, 27: {'start': '일자방을', 'end': '벽이에요.'}, 28: {'start': '들어와', 'end': '방이'}, 29: {'start': '구석에서', 'end': '옮겨'}, 30: {'start': '길은', 'end': '달라졌네요'}, 31: {'start': '문을', 'end': '붙여요.'}, 32: {'start': '늘리면', 'end': '늘어나죠.'}, 33: {'start': '하나에', 'end': '놓아요.'}, 35: {'start': '빈칸은', 'end': '남겨요.'}, 36: {'start': '정하지', 'end': '볼까요?'}, 37: {'start': '문을', 'end': '가로막네요.'}, 38: {'start': '돌아가', 'end': '골라요.'}, 39: {'start': '막힌', 'end': '있겠죠?'}, 40: {'start': '고르면', 'end': '줄어드는'}, 42: {'start': '양쪽', 'end': '이어졌을까요?'}, 43: {'start': '걸어갈', 'end': '칠해봐요.'}, 44: {'start': '상자', 'end': '색이'}, 45: {'start': '구석으로'}, 46: {'start': '출구', 'end': '볼게요.'}, 47: {'start': '뒤에', 'end': '못'}, 49: {'start': '열쇠를'}, 50: {'start': '방을', 'end': '성공해요'}, 48: {'start': '갈', 'end': '놓아요.'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=51):
 assert n==51
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'051'/read(P/'trials/051-pilot-inputs.json')['report']
 assert sha(scan)==read(P/'trials/051.json')['events']=='c3d524a1a028b8682881f0ece13570bc300466ff9174a830711eab5d83465559'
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
   i=r['id']
   if not is_game:pad+=max(0,score051.span(i)[1]-count)
   count+=pad
   lead=min(pad,{'G1':9,'G2':32,'G3':29,'G4':38,'G5':51,'G6':63}.get(shot,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==51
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
 if i in (6,11,12,15,17,21,24,28,30,33,35,37,40,41,44,45,47,49,50):return 20
 return 12

def pose(i,v,total,edges):
 _,last=score051.span(i)
 if not last:return score051.pose(i,0)
 start=edges.get('start',0)
 stop=edges.get('end',total-pause(i))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score051.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score051.testposes())
 assert all(row['view'] in range(1,10) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,52))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1590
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
 actual={c['shot']:c['sourcePts'] for c in cues if c['shot'].startswith('G')}
 for name,time in [('G1',555),('G2',411),('G3',461),('G4',472),('G5',450),('G6',628)]:
  assert time*15360 in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogBakery051.cs.txt'),pilotRunner=sha(P/'pilot051.py'),shader=sha(native.editor/'DevSpatial.shader'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'051'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
