"""076. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot076 as native
import score076
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '연못에서', 'end': '볼게요', 'offset': 0.0}, 4: {'start': '줄을', 'end': '오리', 'offset': 0.0}, 5: {'start': '다', 'end': '돌아요.', 'offset': 0.0}, 6: {'start': '길을', 'end': '걸까요?', 'offset': 0.0}, 7: {'start': '오리', 'end': '있어요', 'offset': 0.0}, 8: {'start': '한', 'end': '살피면', 'offset': 0.0}, 9: {'start': '한', 'end': '17번', 'offset': 0.0}, 10: {'start': '다', 'end': '306번이죠.', 'offset': 0.0}, 11: {'start': '날개도', 'end': '찾죠.', 'offset': 0.0}, 12: {'start': '매번', 'end': '느려지겠죠?', 'offset': 0.0}, 13: {'start': '한', 'end': '실험에선', 'offset': 0.0}, 14: {'start': '5천마리면', 'end': '.2초.', 'offset': 0.0}, 15: {'start': '1초에', 'end': '그려요.', 'offset': 0.0}, 16: {'start': '각자', 'end': '100마리까지만', 'offset': 0.0}, 17: {'start': '20m', 'end': '골랐어요.', 'offset': 0.0}, 18: {'start': '거리와', 'end': '거죠.', 'offset': 0.0}, 21: {'start': '우리', 'end': '둘이에요', 'offset': 0.0}, 22: {'start': '두', 'end': '와도', 'offset': 0.0}, 23: {'start': '자리를', 'end': '마리만', 'offset': 0.0}, 24: {'start': '따로', 'end': '했어요.', 'offset': 0.0}, 25: {'start': '왼쪽', 'end': '거리죠?', 'offset': 0.0}, 26: {'start': '칸에', 'end': '세고', 'offset': 0.2}, 27: {'start': '남은', 'end': '더해요.', 'offset': 0.0}, 28: {'start': '이', 'end': '살펴요.', 'offset': 0.0}, 29: {'start': '이게', 'end': '에이스타예요.', 'offset': 0.0}, 30: {'start': '그럼', 'end': '오리들은요?', 'offset': 0.0}, 31: {'start': '목적지가', 'end': '같다면', 'offset': 0.0}, 32: {'start': '길', 'end': '돼요', 'offset': 0.0}, 35: {'start': '먼저', 'end': '나눠요.', 'offset': 0.0}, 36: {'start': '목표', 'end': '0이에요.', 'offset': 0.0}, 37: {'start': '바로', 'end': '1', 'offset': 0.0}, 38: {'start': '2칸은', 'end': '3', 'offset': 0.0}, 39: {'start': '바위를', 'end': '세요.', 'offset': 0.0}, 40: {'start': '하나', 'end': '그리면', 'offset': 0.0}, 41: {'start': '모두', 'end': '있죠', 'offset': 0.0}, 42: {'start': '이게', 'end': '필드예요.', 'offset': 0.0}, 43: {'start': '곧장', 'end': '8칸인데', 'offset': 0.0}, 44: {'start': '중간에', 'end': '있죠.', 'offset': 0.0}, 45: {'start': '화살표를', 'end': '돌면', 'offset': 0.0}, 46: {'start': '12칸', 'end': '도착해요.', 'offset': 0.0}, 49: {'start': '두', 'end': '오면', 'offset': 0.0}, 50: {'start': '화살표도', 'end': '똑같아요.', 'offset': 0.0}, 51: {'start': '그래서', 'end': '가요.', 'offset': 0.0}, 52: {'start': '이젠', 'end': '볼까요?', 'offset': 0.0}, 53: {'start': '파란', 'end': '있는', 'offset': 0.0}, 54: {'start': '세', 'end': '볼게요.', 'offset': 0.0}, 55: {'start': '멀리', 'end': '빼고요', 'offset': 0.0}, 56: {'start': '첫째', 'end': '떨어져요', 'offset': 0.0}, 57: {'start': '오른쪽', 'end': '붙었으니', 'offset': 0.0}, 58: {'start': '왼쪽으로', 'end': '비켜요.', 'offset': 0.0}, 59: {'start': '둘째,', 'end': '보고', 'offset': 0.0}, 60: {'start': '그', 'end': '돌려요.', 'offset': 0.0}, 61: {'start': '세', 'end': '멀어지면', 'offset': 0.0}, 62: {'start': '가운데로', 'end': '다가가요.', 'offset': 0.0}, 63: {'start': '이', 'end': '게', 'offset': 0.0}, 64: {'start': '바로', 'end': '보이드에요.', 'offset': 0.0}, 65: {'start': '갈', 'end': '보고', 'offset': 0.0}, 66: {'start': '비킬', 'end': '정하죠', 'offset': 0.0}, 69: {'start': '맨', 'end': '빼볼게요', 'offset': 0.0}, 70: {'start': '좀비', 'end': '처음에', 'offset': 0.0}, 71: {'start': '곡선', 'end': '그렸어요.', 'offset': 0.0}, 72: {'start': '여기선', 'end': '그릴게요.', 'offset': 0.0}, 73: {'start': '한', 'end': '6마리씩', 'offset': 0.0}, 74: {'start': '시차를', 'end': '출발시키면', 'offset': 0.0}, 75: {'start': '길을', 'end': '따라오죠', 'offset': 0.0}, 76: {'start': '다시', 'end': '보죠', 'offset': 0.0}, 77: {'start': '곡선', 'end': '닿으면', 'offset': 0.0}, 78: {'start': '거기서부터', 'end': '읽고', 'offset': 0.0}, 79: {'start': '옆', 'end': '헤엄쳐요.', 'offset': 0.0}, 80: {'start': '이제', 'end': '2칸', 'offset': 0.0}, 81: {'start': '그런데', 'end': '돌죠?', 'offset': 0.0}, 82: {'start': '빈자리가', 'end': '없어요.', 'offset': 0.0}, 85: {'start': '연못에선', 'end': '비자', 'offset': 0.0}, 86: {'start': '그제야', 'end': '찾아요.', 'offset': 0.0}, 87: {'start': '왼쪽', 'end': '두', 'offset': 0.0}, 88: {'start': '도착해서', 'end': '펴죠.', 'offset': 0.0}, 89: {'start': '처음에', 'end': '보이죠?', 'offset': 0.0}, 90: {'start': '가까워도', 'end': '기다려요.', 'offset': 0.0}, 91: {'start': '빈자리가', 'end': '생겨야', 'offset': 0.0}, 92: {'start': '노란', 'end': '찾죠.', 'offset': 0.0}}
leads={1: 15, 2: 14, 19: 15, 20: 14, 33: 15, 34: 14, 47: 15, 48: 14, 67: 15, 68: 14, 83: 15, 84: 14}
switches={'G1': 159, 'G2': 123, 'G3': 126, 'G4': 158, 'G5': 149, 'G6': 143}

import frames076 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==15360 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=76):
 assert n==76
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/076-input-v3.json'
 assert sha(framing)=='e7ef6cf2200971b6356dcb75d855f2042c3db3524093a166ebf845bb9b95ee48'
 scan=Q/'076'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/076.json')['events']==read(framing)['studySha']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   raw_count=sum(len(part['pts'])for part in take['cuts'])
   cap=raw_count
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==92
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
 return score076.TICKS[i]

def pause(i):
 if i not in score076.TICKS:
  return 0  # The two cues share their original game window, below.
 if i==92:
  return 12
 path=Q/'076/blind-973d283af9124002867e/audit.json'
 assert sha(path)=='4d6806374e5b0bc4ecb2a73af7ce50f9faf18fd9c2fa894d3bf7c04849d17f25'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score076.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score076.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score076.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score076.testposes())
 assert all(row['view'] in range(1,22) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,93))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1786 and len(set(pts))==1786
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(76))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames076.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogPond076.cs.txt'),pilotRunner=sha(P/'pilot076.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score076.py'),model=sha(P/'flock076.py'),route=sha(P/'pond076.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'076'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
