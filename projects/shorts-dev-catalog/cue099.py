"""099. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot099 as native
import score099
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={2: {'start': (0, '쓰레기는'), 'end': (1, '줄고'), 'offset': 0.0}, 3: {'start': (0, '보물은'), 'end': (3, '낚이죠.'), 'offset': 0.0}, 4: {'start': (0, '그런데'), 'end': (3, '붙여도'), 'offset': 0.0}, 5: {'start': (0, '왜'), 'end': (3, '하나뿐일까요?'), 'offset': 0.0}, 7: {'start': (0, '무엇을'), 'end': (3, '때'), 'offset': 0.0}, 8: {'start': (0, '세'), 'end': (3, '나눠요.'), 'offset': 0.0}, 9: {'start': (0, '물고기,'), 'end': (2, '보물이에요.'), 'offset': 0.0}, 10: {'start': (0, '보물이'), 'end': (4, '물에서'), 'offset': 0.0}, 11: {'start': (0, '다른'), 'end': (4, '볼게요'), 'offset': 0.0}, 12: {'start': (0, '처음엔'), 'end': (3, '100장이에요'), 'offset': 0.0}, 13: {'start': (0, '물고기가'), 'end': (1, '85장'), 'offset': 0.0}, 14: {'start': (0, '쓰레기가'), 'end': (1, '10장'), 'offset': 0.0}, 15: {'start': (0, '보물이'), 'end': (2, '장이에요.'), 'offset': 0.0}, 16: {'start': (0, '표가'), 'end': (3, '뽑혀요.'), 'offset': 0.0}, 17: {'start': (0, '이'), 'end': (4, '불러요.'), 'offset': 0.0}, 18: {'start': (0, '무작위로'), 'end': (3, '뽑아볼게요.'), 'offset': 0.0}, 19: {'start': (0, '62번째'), 'end': (2, '보세요.'), 'offset': 0.0}, 20: {'start': (0, '파란'), 'end': (2, '물고기죠.'), 'offset': 0.0}, 21: {'start': (0, '아흔'), 'end': (2, '쓰레기예요'), 'offset': 0.0}, 23: {'start': (0, '바다의'), 'end': (4, '올려볼게요.'), 'offset': 0.0}, 24: {'start': (0, '물고기는'), 'end': (3, '빼고'), 'offset': 0.0}, 25: {'start': (0, '쓰레기도'), 'end': (2, '빼요.'), 'offset': 0.0}, 26: {'start': (0, '보물은'), 'end': (4, '넣어요.'), 'offset': 0.0}, 27: {'start': (0, '세'), 'end': (2, '올리면'), 'offset': 0.0}, 28: {'start': (0, '이제'), 'end': (2, '11장이죠.'), 'offset': 0.0}, 29: {'start': (0, '그럼'), 'end': (2, '11번일까요?'), 'offset': 0.0}, 30: {'start': (0, '한'), 'end': (4, '줄잖아요'), 'offset': 0.0}, 31: {'start': (0, '전체가'), 'end': (1, '97장이에요.'), 'offset': 0.0}, 32: {'start': (0, '97장'), 'end': (2, '11장'), 'offset': 0.0}, 33: {'start': (0, '약'), 'end': (3, '%죠.'), 'offset': 0.0}, 34: {'start': (0, '처음엔'), 'end': (2, '쓰레기였어요'), 'offset': 0.0}, 35: {'start': (0, '이젠'), 'end': (3, '들어가요.'), 'offset': 0.0}, 36: {'start': (0, '잠깐'), 'end': (2, '바꿔볼게요.'), 'offset': 0.0}, 37: {'start': (0, '기본'), 'end': (3, '없애볼까요?'), 'offset': 0.0}, 38: {'start': (0, '보물은'), 'end': (2, '5장인데'), 'offset': 0.0}, 39: {'start': (0, '남은'), 'end': (2, '90장이라'), 'offset': 0.0}, 40: {'start': (0, '뽑힐'), 'end': (3, '올라요.'), 'offset': 0.0}, 41: {'start': (0, '바다의'), 'end': (2, '3단계까지예요'), 'offset': 0.0}, 42: {'start': (0, '계산만'), 'end': (2, '늘려보면'), 'offset': 0.0}, 43: {'start': (0, '쓰레기'), 'end': (3, '사라져요.'), 'offset': 0.0}, 45: {'start': (0, '이번엔'), 'end': (2, '광석이에요.'), 'offset': 0.0}, 46: {'start': (0, '알맞은'), 'end': (1, '곡괭이로'), 'offset': 0.0}, 47: {'start': (0, '섬세한'), 'end': (4, '볼게요.'), 'offset': 0.0}, 48: {'start': (0, '나오는'), 'end': (2, '다이아몬드예요'), 'offset': 0.0}, 49: {'start': (0, '이젠'), 'end': (3, '뽑죠.'), 'offset': 0.0}, 50: {'start': (0, '행운'), 'end': (1, '3단계에서'), 'offset': 0.0}, 51: {'start': (0, '표마다'), 'end': (3, '같아요.'), 'offset': 0.0}, 52: {'start': (0, '앞에'), 'end': (8, '넷이에요.'), 'offset': 0.0, 'second': (1, '두'), 'third': (6, '둘,'), 'fourth': (7, '셋,'), 'release': (8, '넷이에요.')}, 53: {'start': (0, '하나가'), 'end': (4, '있죠?'), 'offset': 0.0}, 54: {'start': (0, '5장'), 'end': (2, '2장이에요.'), 'offset': 0.0}, 55: {'start': (0, '하나만'), 'end': (4, '%예요.'), 'offset': 0.0}, 56: {'start': (0, '5장의'), 'end': (4, '11.'), 'offset': 0.0}, 57: {'start': (0, '다섯으로'), 'end': (4, '.2개죠.'), 'offset': 0.0}, 58: {'start': (0, '매번'), 'end': (3, '않아요.'), 'offset': 0.0}, 60: {'start': (0, '표는'), 'end': (4, '1개죠.'), 'offset': 0.0}, 61: {'start': (0, '운을'), 'end': (5, '있을까요?'), 'offset': 0.0}, 62: {'start': (0, '이번엔'), 'end': (3, '규칙이에요.'), 'offset': 0.0}, 63: {'start': (0, '100장에서'), 'end': (2, '뽑고'), 'offset': 0.0}, 64: {'start': (0, '다시'), 'end': (3, '뽑아요.'), 'offset': 0.0}, 65: {'start': (0, '보물,'), 'end': (3, '순으로'), 'offset': 0.0}, 66: {'start': (0, '더'), 'end': (4, '남겨요.'), 'offset': 0.0}, 67: {'start': (0, '쓰레기를'), 'end': (6, '해요.'), 'offset': 0.0}, 68: {'start': (0, '10분의'), 'end': (3, '곱하면'), 'offset': 0.0}, 69: {'start': (0, '확률은'), 'end': (2, '%예요.'), 'offset': 0.0}, 70: {'start': (0, '보물은'), 'end': (4, '돼요.'), 'offset': 0.0}, 71: {'start': (0, '첫째가'), 'end': (3, '5줄.'), 'offset': 0.0}, 72: {'start': (0, '둘째가'), 'end': (3, '5줄.'), 'offset': 0.0}, 73: {'start': (0, '겹친'), 'end': (2, '빼면'), 'offset': 0.0}, 74: {'start': (0, '보물은'), 'end': (3, '%예요.'), 'offset': 0.0}, 75: {'start': (0, '낚시는'), 'end': (3, '개수를'), 'offset': 0.0}, 76: {'start': (0, '마지막엔'), 'end': (3, '늘렸어요'), 'offset': 0.0}}
leads={1: 5, 6: 29, 22: 33, 44: 32, 59: 34}
import timing099 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(90000*take['start'])<=p<round(90000*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==90000 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=99):
 assert n==99
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/099-input-v1.json'
 assert sha(framing)=='6d465a50f6023f69d0225a2b83b09c83e525e88687239a4cfe31c88a47bd1cd9'
 scan=Q/'099'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/099.json')['events']==read(framing)['studySha']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   raw_count=sum(len(part['pts'])for part in take['cuts'])
   cap=cadence.ticks(raw_count)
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/90000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==76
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
  for label in (("start","second","third","fourth","end","release") if i==52 else ("start","end") if i in marks else ()):
   wordIndex,word=marks[i][label]
   hit=raw['words'][wordIndex]
   assert hit['text'].strip()==word and None not in hit['timestamp'] and word.strip('.,!?')
   a,b=hit['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   if label=='start':assert a==marks[i]['offset']
   c['edges'][label]=c['lead']+round(60*(b if label=='release' else a))
  if c['shot'].startswith('G'):continue
  assert c['edges']['start']<=c['edges']['end']<c['count']
  c['views']=[];c['clockFrames']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['clockFrames'].append(row['tick'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def span_ticks(i):
 return score099.TICKS[i]

def pause(i):
 if i not in score099.TICKS:
  return 0  # Each game window keeps the source length.
 if i==76:
  return 12
 path=Q/'099/blind-1226584b86cef9d87675/audit.json'
 assert sha(path)=='049a38e87fea5fae0740bd5ed72cdf1cffa563e91861cd80193236b28c994009'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score099.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score099.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 if i==52:
  # Highlight each card at its spoken cue, holding the pose before the next reveal.
  beats=[(edges[k],t)for k,t in zip(('start','second','third','fourth','end','release'),(0,8,15,22,29,36),strict=True)]
  assert beats[-1][0]<total and last==36
  tick=0
  for (f,beg),(to,end) in zip(beats,beats[1:]):
   assert to-f>=end-beg
   if v>=f:tick=min(end-1 if v<to else end,beg+max(0,v-f)//min(2,(to-f)//(end-beg)))
  if v>=beats[-1][0]:tick=last
 else:tick=score099.tick_for(i,v,total,start,stop)
 return score099.pose(i,tick)

def make():
 timing,rows=packets()
 assert len(rows)==2627 and all(r in rows for r in score099.testposes())
 assert all(row['view'] in range(1,42) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,77))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1080 and len(set(pts))==540
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(99))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing099.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogDock099.cs.txt'),pilotRunner=sha(P/'pilot099.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score099.py'),model=sha(P/'rewards099.py'),route=sha(P/'dock099.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'099'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
