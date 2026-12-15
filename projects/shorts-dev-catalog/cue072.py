"""072. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot072 as native
import score072
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '산', 'end': '나르는', 'offset': 0.0}, 4: {'start': '배달', 'end': '만들어보죠', 'offset': 0.0}, 5: {'start': '갈림길에서', 'end': '고르고', 'offset': 0.0}, 6: {'start': '카드로', 'end': '늘려요.', 'offset': 0.0}, 7: {'start': '끝내', 'end': '실패하면', 'offset': 0.0}, 8: {'start': '빈손으로', 'end': '출발해요.', 'offset': 0.0}, 9: {'start': '늘', 'end': '질려요', 'offset': 0.0}, 10: {'start': '그런데', 'end': '보려면요.', 'offset': 0.0}, 11: {'start': 'seed라는', 'end': '써요', 'offset': 0.0}, 12: {'start': '이번에', 'end': '넣으면', 'offset': 0.0}, 13: {'start': '번호표도', 'end': '나와요.', 'offset': 0.0}, 16: {'start': '길과', 'end': '줄에서', 'offset': 0.0}, 17: {'start': '번호표를', 'end': '해봐요.', 'offset': 0.0}, 18: {'start': '첫표인', 'end': '직진인데', 'offset': 0.0}, 19: {'start': '카드가', 'end': '가져가면', 'offset': 0.0}, 20: {'start': '길은', 'end': '가요.', 'offset': 0.0}, 21: {'start': '줄을', 'end': '나눌게요', 'offset': 0.0}, 22: {'start': '카드를', 'end': '뽑아도', 'offset': 0.0}, 23: {'start': '길은', 'end': '쓰죠.', 'offset': 0.0}, 25: {'start': '다시', 'end': '나와요.', 'offset': 0.0}, 26: {'start': '어라', 'end': '길이에요.', 'offset': 0.0}, 27: {'start': '한', 'end': '있어서', 'offset': 0.0}, 28: {'start': '두', 'end': '닿죠.', 'offset': 0.0}, 29: {'start': '맨', 'end': '칠해봐요', 'offset': 0.0}, 30: {'start': '다음', 'end': '때만', 'offset': 0.0}, 31: {'start': '아래', 'end': '칠하죠.', 'offset': 0.0}, 32: {'start': '첫', 'end': '만들어요', 'offset': 0.0}, 33: {'start': '이제', 'end': '있죠', 'offset': 0.0}, 36: {'start': '배달카드', 'end': '중', 'offset': 0.0}, 37: {'start': '딱', 'end': '금색이에요', 'offset': 0.0}, 38: {'start': '뽑은', 'end': '넣고', 'offset': 0.0}, 39: {'start': '같은', 'end': '뽑아요.', 'offset': 0.0}, 40: {'start': '금색', 'end': '나와도', 'offset': 0.0}, 41: {'start': '금색이', 'end': '하나죠.', 'offset': 0.0}, 42: {'start': '3장씩', 'end': '뽑아봤더니', 'offset': 0.0}, 43: {'start': '2719번', 'end': '나왔어요.', 'offset': 0.0}, 44: {'start': '한', 'end': '%인데', 'offset': 0.0}, 45: {'start': '세', 'end': '%죠.', 'offset': 0.0}, 48: {'start': '짐', 'end': '줘요.', 'offset': 0.0}, 49: {'start': '두', 'end': '4장이죠.', 'offset': 0.0}, 50: {'start': '손수레만', 'end': '2배', 'offset': 0.0}, 51: {'start': '도장만', 'end': '줘요.', 'offset': 0.0}, 52: {'start': '각자', 'end': '2장.', 'offset': 0.0}, 53: {'start': '그냥', 'end': '10장인데', 'offset': 0.0}, 54: {'start': '그런데', 'end': '찍죠', 'offset': 0.0}, 55: {'start': '두', 'end': '생겨요', 'offset': 0.0}, 56: {'start': '그래서', 'end': '12장이죠.', 'offset': 0.0}, 57: {'start': '그런데', 'end': '보세요.', 'offset': 0.0}, 58: {'start': '이동', 'end': '벌고', 'offset': 0.0}, 59: {'start': '쉬면', 'end': '돌아와요.', 'offset': 0.0}, 62: {'start': '이번엔', 'end': '써요.', 'offset': 0.0}, 63: {'start': '카드도', 'end': '돌아오는데', 'offset': 0.0}, 64: {'start': '표만', 'end': '늘어나요.', 'offset': 0.0}, 65: {'start': '쉬어도', 'end': '주면', 'offset': 0.0}, 66: {'start': '연료가', 'end': '가요', 'offset': 0.0}, 67: {'start': '승률만', 'end': '알까요?', 'offset': 0.0}, 68: {'start': '예시로', 'end': '볼게요.', 'offset': 0.0}, 69: {'start': '손수레를', 'end': '%', 'offset': 0.0}, 70: {'start': '안', 'end': '%고요.', 'offset': 0.0}, 71: {'start': '그런데', 'end': '골랐네요', 'offset': 0.0}, 72: {'start': '실력별로', 'end': '나눴더니', 'offset': 0.0}, 73: {'start': '초보끼리는', 'end': '%', 'offset': 0.0}, 74: {'start': '숙련자끼리도', 'end': '%죠.', 'offset': 0.0}, 77: {'start': '배달이', 'end': '사라져도', 'offset': 0.0}, 78: {'start': '도장', 'end': '있어요.', 'offset': 0.0}, 79: {'start': '이제', 'end': '싶죠.', 'offset': 0.0}, 80: {'start': '그래서', 'end': '거예요', 'offset': 0.0}, 24: {'start': '규칙과', 'end': '선택으로', 'offset': 0.3}}
leads={1: 8, 2: 11, 14: 15, 15: 6, 34: 20, 35: 10, 46: 16, 47: 12, 60: 8, 61: 6, 75: 19, 76: 15}
switches={'G1': 154, 'G2': 158, 'G3': 150, 'G4': 138, 'G5': 162, 'G6': 136}

import frames072 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(29937*take['start'])<=p<round(29937*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==29937 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=72):
 assert n==72
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/072-input.json'
 assert sha(framing)=='1bb021e266285cc90fc5c7101dd7fe92513902c88beb40ae4bd5d91e7e2e4bdb'
 scan=Q/'072'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/072.json')['events']==read(framing)['studySha']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   raw_count=sum(len(part['pts'])for part in take['cuts'])
   cap=cadence.boundary(raw_count)
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   assert len(group)==2 and room>=6*len(group),(shot,room)
   a=switches[shot]-ticks[0]
   gaps=[a,room-a]
   assert all(g>=leads[r['id']]+5 for g,r in zip(gaps,group)),(shot,gaps)
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,8+span_ticks(i)+round(60*marks[i]["offset"])-count)
   count+=pad
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/29937')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==80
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
  for label in (("start","end") if i in marks else ()):
   word=marks[i][label]
   hits=[w for w in raw['words'] if w['text'].strip()==word and w['timestamp'][1]>w['timestamp'][0]]
   assert len(hits)==1,(i,label,word)
   a,b=hits[0]['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   if label=='start':assert a==marks[i]['offset']
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  assert c['edges']['start']<=c['edges']['end']<c['count']
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def span_ticks(i):
 return score072.TICKS[i]

def pause(i):
 return 20 if i in score072.ENDS or i in (6,8,13,18,20,23,28,32,37,41,43,49,51,53,56,59,64,71,74,78) else 13

def pose(i,v,total,edges):
 last=score072.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score072.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score072.testposes())
 assert all(row['view'] in range(1,15) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,81))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1814 and len(set(pts))==904
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(72))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames072.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCourier072.cs.txt'),pilotRunner=sha(P/'pilot072.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score072.py'),model=sha(P/'courier072.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'072'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
