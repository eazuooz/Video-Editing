"""075. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot075 as native
import score075
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '그런데', 'end': '이상하죠?', 'offset': 0.0}, 4: {'start': '정문을', 'end': '두고', 'offset': 0.0}, 5: {'start': '연문까지', 'end': '지나치더니', 'offset': 0.0}, 6: {'start': '뒷문으로', 'end': '돌아가요.', 'offset': 0.0}, 7: {'start': '정문이', 'end': '가라.', 'offset': 0.0}, 8: {'start': '그런', 'end': '줬습니다.', 'offset': 0.0}, 9: {'start': '어떻게', 'end': '걸까요?', 'offset': 0.0}, 12: {'start': '로봇한테도', 'end': '줍니다.', 'offset': 0.0}, 13: {'start': '창고', 'end': '놓기', 'offset': 0.0}, 14: {'start': '가능한', 'end': '줍니다.', 'offset': 0.0}, 15: {'start': '문', 'end': '내려놓기', 'offset': 0.0}, 16: {'start': '밖에서', 'end': '내려놓으면요', 'offset': 0.0}, 17: {'start': '배달이', 'end': '되죠', 'offset': 0.0}, 18: {'start': '상자를', 'end': '들어가서', 'offset': 0.0}, 19: {'start': '내려놔야', 'end': '끝나죠.', 'offset': 0.0}, 20: {'start': '행동마다', 'end': '있어요', 'offset': 0.0}, 21: {'start': '끝난', 'end': '순간부터', 'offset': 0.0}, 22: {'start': '거꾸로', 'end': '볼게요.', 'offset': 0.0}, 23: {'start': '마지막은', 'end': '내려놓기죠.', 'offset': 0.0}, 24: {'start': '그', 'end': '하죠?', 'offset': 0.0}, 25: {'start': '짐은', 'end': '싫었으니', 'offset': 0.0}, 26: {'start': '안으로', 'end': '들어가야죠.', 'offset': 0.0}, 27: {'start': '무는', 'end': '있어요.', 'offset': 0.0}, 30: {'start': '정문을', 'end': '지나려면', 'offset': 0.0}, 31: {'start': '문이', 'end': '있어야죠.', 'offset': 0.0}, 32: {'start': '문', 'end': '붙여요.', 'offset': 0.0}, 33: {'start': '실제로', 'end': '순서죠.', 'offset': 0.0}, 34: {'start': '문을', 'end': '내려요.', 'offset': 0.0}, 35: {'start': '다른', 'end': '있다면요?', 'offset': 0.0}, 36: {'start': '에이스타로', 'end': '찾아보죠.', 'offset': 0.0}, 37: {'start': '정해진', 'end': '비용에', 'offset': 0.0}, 38: {'start': '남은', 'end': '더해요.', 'offset': 0.0}, 39: {'start': '합이', 'end': '살펴봐요.', 'offset': 0.0}, 40: {'start': '수고를', 'end': '볼게요.', 'offset': 0.0}, 41: {'start': '옆문', 'end': '1점', 'offset': 0.0}, 42: {'start': '정문', 'end': '점이에요.', 'offset': 0.0}, 43: {'start': '그럼', 'end': '쌀까요?', 'offset': 0.0}, 44: {'start': '옆문은', 'end': '5점', 'offset': 0.0}, 45: {'start': '내려놓는데', 'end': '1점', 'offset': 0.0}, 46: {'start': '모두', 'end': '7점이네요.', 'offset': 0.0}, 47: {'start': '정문은', 'end': '이점', 'offset': 0.0}, 48: {'start': '마지막', 'end': '5점이에요.', 'offset': 0.0}, 49: {'start': '뒷길은', 'end': '9점', 'offset': 0.0}, 50: {'start': '이렇게', 'end': '정하고', 'offset': 0.0}, 51: {'start': '목표에', 'end': '걸', 'offset': 0.0}, 52: {'start': '목표지향', 'end': '행동계획', 'offset': 0.0}, 53: {'start': '줄여서', 'end': '해요.', 'offset': 0.0}, 56: {'start': '처음', 'end': '계산으로는', 'offset': 0.0}, 57: {'start': '5점짜리', 'end': '싸요.', 'offset': 0.0}, 58: {'start': '손잡이를', 'end': '돌려보니', 'offset': 0.0}, 59: {'start': '정문이', 'end': '잠겼네요.', 'offset': 0.0}, 60: {'start': '열릴', 'end': '믿었는데요.', 'offset': 0.0}, 61: {'start': '정문을', 'end': '없다고', 'offset': 0.0}, 62: {'start': '알고', 'end': '고쳐요.', 'offset': 0.0}, 63: {'start': '문', 'end': '빠지면', 'offset': 0.0}, 64: {'start': '정문도', 'end': '지나죠.', 'offset': 0.0}, 65: {'start': '남은', 'end': '보죠.', 'offset': 0.0}, 66: {'start': '연문은', 'end': '싸요', 'offset': 0.0}, 67: {'start': '버튼을', 'end': '누릅니다.', 'offset': 0.0}, 68: {'start': '셔터가', 'end': '멈추네요', 'offset': 0.0}, 71: {'start': '이', 'end': '열려요', 'offset': 0.0}, 72: {'start': '짐을', 'end': '160cm', 'offset': 0.0}, 73: {'start': '그대로는', 'end': '없어요', 'offset': 0.0}, 74: {'start': '뒷문만', 'end': '남았죠.', 'offset': 0.0}, 75: {'start': '그래서', 'end': '돌아가서', 'offset': 0.0}, 76: {'start': '상자를', 'end': '내려놓습니다.', 'offset': 0.0}, 77: {'start': '이미', 'end': '이점', 'offset': 0.0}, 78: {'start': '버튼에', 'end': '썼어요.', 'offset': 0.0}, 79: {'start': '뒷길로', 'end': '써서', 'offset': 0.0}, 80: {'start': '모두', 'end': '들었죠.', 'offset': 0.0}, 81: {'start': '목표는', 'end': '그대로예요.', 'offset': 0.0}, 82: {'start': '달라진', 'end': '조건이죠', 'offset': 0.0}, 85: {'start': '셔터', 'end': '볼게요.', 'offset': 0.0}, 86: {'start': '한', 'end': '드려서', 'offset': 0.0}, 87: {'start': '받침대를', 'end': '볼게요.', 'offset': 0.0}, 88: {'start': '높이는', 'end': '100cm', 'offset': 0.0}, 89: {'start': '셔터', 'end': '들어가겠죠?', 'offset': 0.0}, 90: {'start': '낮추고', 'end': '내려놓기', 'offset': 0.0}, 91: {'start': '남은', 'end': '7점', 'offset': 0.0}, 92: {'start': '처음부터', 'end': '열점이에요.', 'offset': 0.0}, 93: {'start': '99cm만', 'end': '열리면요.', 'offset': 0.0}, 94: {'start': '100cm도', 'end': '돌아가요.', 'offset': 0.0}, 95: {'start': '돌아갈', 'end': '정해도', 'offset': 0.0}, 96: {'start': '할', 'end': '달라지면', 'offset': 0.0}, 97: {'start': '로봇이', 'end': '거죠.', 'offset': 0.0}}
leads={1: 15, 2: 14, 10: 15, 11: 14, 28: 15, 29: 14, 54: 15, 55: 14, 69: 15, 70: 14, 83: 15, 84: 14}
switches={'G1': 151, 'G2': 148, 'G3': 138, 'G4': 134, 'G5': 134, 'G6': 131}

import frames075 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(30000*take['start'])<=p<round(30000*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==30000 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=75):
 assert n==75
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/075-input.json'
 assert sha(framing)=='0d86747d8d577cabb323793c961608282c4e2073b0bcabbe5b7f8eeb0f5cf2fb'
 scan=Q/'075'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/075.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/30000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==97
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
 return score075.TICKS[i]

def pause(i):
 if i not in score075.TICKS:
  return 0  # The two cues share their original game window, below.
 if i==97:
  return 12
 path=Q/'075/blind-9c434631c145c66c82fe/audit.json'
 assert sha(path)=='04a9bf87912ef5dfdd2b842aa3dbfff6b7fbf9e8d10832a2149a14312a25bdd5'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score075.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score075.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score075.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score075.testposes())
 assert all(row['view'] in range(1,20) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,98))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1672 and len(set(pts))==836
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(75))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames075.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogAisle075.cs.txt'),pilotRunner=sha(P/'pilot075.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score075.py'),model=sha(P/'planner075.py'),route=sha(P/'aisle075.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'075'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
