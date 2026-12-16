"""082. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot082 as native
import score082
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '좁은', 'end': '다리에선', 'offset': 0.0},
 3: {'start': '줄이', 'end': '좁아지는데', 'offset': 0.0},
 4: {'start': '어떻게', 'end': '맞출까요?', 'offset': 0.0},
 5: {'start': '한', 'end': '찾을까요?', 'offset': 0.0},
 6: {'start': '우리가', 'end': '양대로', 'offset': 0.0},
 7: {'start': '한번', 'end': '볼게요.', 'offset': 0.0},
 8: {'start': '한', 'end': '5마리씩', 'offset': 0.0},
 9: {'start': '세', 'end': '있어요', 'offset': 0.0},
 10: {'start': '가운데', 'end': '보세요.', 'offset': 0.0},
 11: {'start': '가운데에서', 'end': '옆이죠?', 'offset': 0.0},
 12: {'start': '이', 'end': '기억해두세요.', 'offset': 0.0},
 14: {'start': '우리는', 'end': '깃발까지', 'offset': 0.0},
 15: {'start': '양들을', 'end': '볼게요.', 'offset': 0.0},
 16: {'start': '한가운데', 'end': '찍죠.', 'offset': 0.26},
 17: {'start': '양은', 'end': '가려볼게요.', 'offset': 0.0},
 18: {'start': '이', 'end': '깃발까지', 'offset': 0.0},
 19: {'start': '일단', 'end': '찾아요', 'offset': 0.0},
 20: {'start': '같은', 'end': '15번', 'offset': 0.0},
 21: {'start': '찾을', 'end': '없죠.', 'offset': 0.0},
 22: {'start': '왜', 'end': '있죠?', 'offset': 0.0},
 23: {'start': '삼각형을', 'end': '켜볼게요.', 'offset': 0.0},
 24: {'start': '양이', 'end': '곳만', 'offset': 0.0},
 25: {'start': '이렇게', 'end': '뒀어요.', 'offset': 0.0},
 26: {'start': '풀밭에서', 'end': '다리로', 'offset': 0.0},
 27: {'start': '건너편까지', 'end': '이어지죠.', 'offset': 0.0},
 28: {'start': '가운데', 'end': '옮기면', 'offset': 0.0},
 29: {'start': '오른쪽', 'end': '있던', 'offset': 0.0},
 30: {'start': '빈고리도', 'end': '따라가요.', 'offset': 0.0},
 31: {'start': '나머지', 'end': '찍어볼까요?', 'offset': 0.0},
 32: {'start': '초록', 'end': '움직여도', 'offset': 0.0},
 33: {'start': '서로', 'end': '그대로예요.', 'offset': 0.0},
 34: {'start': '양들은', 'end': '따라가요', 'offset': 0.0},
 36: {'start': '그대로', 'end': '가면', 'offset': 0.0},
 37: {'start': '오른쪽', 'end': '어디일까요?', 'offset': 0.0},
 38: {'start': '저', 'end': '있죠.', 'offset': 0.0},
 39: {'start': '우리', 'end': '못해요', 'offset': 0.0},
 40: {'start': '건너편', 'end': '땅인데', 'offset': 0.0},
 41: {'start': '바로', 'end': '될까요?', 'offset': 0.0},
 42: {'start': '가운데가', 'end': '물이잖아요', 'offset': 0.0},
 43: {'start': '그래서', 'end': '전에', 'offset': 0.0},
 44: {'start': '안쪽으로', 'end': '꺾어요.', 'offset': 0.0},
 46: {'start': '이번엔', 'end': '건너요.', 'offset': 0.0},
 47: {'start': '맨', 'end': '좁혀요.', 'offset': 0.0},
 48: {'start': '다음', 'end': '따라오네요', 'offset': 0.0},
 49: {'start': '한', 'end': '빼면', 'offset': 0.0},
 50: {'start': '네,', 'end': '돌아가죠.', 'offset': 0.0},
 51: {'start': '세', 'end': '올라오면', 'offset': 0.0},
 52: {'start': '15마리', 'end': '12마리', 'offset': 0.0},
 53: {'start': '절반이', 'end': '넘어요.', 'offset': 0.0},
 54: {'start': '이', 'end': '같을까요?', 'offset': 0.0},
 56: {'start': '다리만', 'end': '넓혀보면요.', 'offset': 0.0},
 57: {'start': '한', 'end': '양끝만', 'offset': 0.0},
 58: {'start': '6마리만', 'end': '돌아가요', 'offset': 0.0},
 59: {'start': '다섯', 'end': '들어가면', 'offset': 0.0},
 60: {'start': '따로', 'end': '없어요', 'offset': 0.0},
 61: {'start': '다시', 'end': '볼게요.', 'offset': 0.0},
 62: {'start': '고리가', 'end': '닿아도', 'offset': 0.0},
 63: {'start': '양은', 'end': '있죠?', 'offset': 0.0},
 64: {'start': '앞줄부터', 'end': '가면', 'offset': 0.0},
 65: {'start': '8마리,', 'end': '4마리,', 'offset': 0.0},
 66: {'start': '마지막', 'end': '돌아와요.', 'offset': 0.0},
 68: {'start': '처음', 'end': '보세요', 'offset': 0.0},
 69: {'start': '몸은', 'end': '돌아가도', 'offset': 0.0},
 70: {'start': '고리는', 'end': '따라가죠?', 'offset': 0.0},
 71: {'start': '그래서', 'end': '옆으로', 'offset': 0.0},
 72: {'start': '다시', 'end': '있어요.', 'offset': 0.0},
}
leads={1: 21, 13: 35, 35: 38, 45: 31, 55: 34, 67: 19}
import timing082 as cadence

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

def packets(n=82):
 assert n==82
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/082-input-v2.json'
 assert sha(framing)=='96a203b080d3321bc871b6f754e5712641069735936b661aabee605a8507aa32'
 scan=Q/'082'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/082.json')['events']==read(framing)['studySha']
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
   assert len(group)==1 and room>=5,(shot,room)
   gaps=[room]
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==72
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
   hits=[w for w in raw['words'] if w['text'].strip()==word and None not in w['timestamp'] and w['timestamp'][1]>w['timestamp'][0]]
   assert len(hits)==1,(i,label,word)
   a,b=hits[0]['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   if label=='start':assert a==marks[i]['offset']
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  assert c['edges']['start']<=c['edges']['end']<c['count']
  c['views']=[];c['clockFrames']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['clockFrames'].append(row['step'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def span_ticks(i):
 return score082.TICKS[i]

def pause(i):
 if i not in score082.TICKS:
  return 0  # Each game window keeps the source length.
 if i==72:
  return 12
 path=Q/'082/blind-ac61d682abb4dc7932e7/audit.json'
 assert sha(path)=='20813801bad7735330abe95a03e8a3030f0f57af687301743d50f00505fe3abe'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score082.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score082.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score082.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2534 and all(r in rows for r in score082.testposes())
 assert all(row['view'] in range(1,25) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,73))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==944 and len(set(pts))==944
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(82))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing082.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogHerd082.cs.txt'),pilotRunner=sha(P/'pilot082.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score082.py'),model=sha(P/'herd082.py'),route=sha(P/'flockrig082.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'082'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
