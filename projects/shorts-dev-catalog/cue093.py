"""093. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot093 as native
import score093
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '직접', 'end': '볼게요.', 'offset': 0.0},
 3: {'start': '가운데서', 'end': '켜졌어요.', 'offset': 0.0},
 4: {'start': '빛이', 'end': '남았는데', 'offset': 0.0},
 5: {'start': '점수는', 'end': '1점이에요.', 'offset': 0.0},
 6: {'start': '이제', 'end': '줄여볼까요?', 'offset': 0.0},
 7: {'start': '두', 'end': '지났죠', 'offset': 0.0},
 8: {'start': '빛이', 'end': '주면', 'offset': 0.0},
 9: {'start': '한', 'end': '있어요.', 'offset': 0.0},
 11: {'start': '건반', 'end': '보세요.', 'offset': 0.0},
 12: {'start': '어느', 'end': '알려줘요.', 'offset': 0.0},
 13: {'start': '노란', 'end': '길이에요', 'offset': 0.0},
 14: {'start': '5', 'end': '적죠.', 'offset': 0.0},
 15: {'start': '점들을', 'end': '돼요.', 'offset': 0.0},
 16: {'start': '지난', 'end': '남기면', 'offset': 0.0},
 17: {'start': '꼬리가', 'end': '사라져요.', 'offset': 0.0},
 18: {'start': '200', 'end': '늘리면', 'offset': 0.0},
 19: {'start': '아까보다', 'end': '남죠?', 'offset': 0.0},
 20: {'start': '점의', 'end': '정하죠?', 'offset': 0.0},
 21: {'start': '이쪽', 'end': '잡고', 'offset': 0.0},
 22: {'start': '정한', 'end': '곱해요.', 'offset': 0.0},
 23: {'start': '같은', 'end': '빠르면', 'offset': 0.0},
 24: {'start': '간', 'end': '돼요.', 'offset': 0.0},
 25: {'start': '이제', 'end': '돌아옵니다.', 'offset': 0.0},
 27: {'start': '컴퓨터가', 'end': '점을', 'offset': 0.0},
 28: {'start': '두', 'end': '어떨까요?', 'offset': 0.0},
 29: {'start': '처음엔', 'end': '왼쪽에', 'offset': 0.0},
 30: {'start': '다음엔', 'end': '있네요.', 'offset': 0.0},
 31: {'start': '두', 'end': '볼게요.', 'offset': 0.0},
 32: {'start': '가운데만', 'end': '놓치겠죠?', 'offset': 0.0},
 34: {'start': '이번엔', 'end': '볼까요?', 'offset': 0.0},
 35: {'start': '처음', 'end': '밀리초죠.', 'offset': 0.0},
 36: {'start': '다음이', 'end': '200mS예요.', 'offset': 0.0},
 37: {'start': '그', 'end': '있나보죠', 'offset': 0.0},
 38: {'start': '150', 'end': '밀리초죠.', 'offset': 0.0},
 39: {'start': '100에서', 'end': '확인하니까', 'offset': 0.0},
 40: {'start': '지나간', 'end': '있죠', 'offset': 0.0},
 41: {'start': '150에서', 'end': '나눠볼까요?', 'offset': 0.0},
 42: {'start': '앞', 'end': '세요.', 'offset': 0.0},
 43: {'start': '다음', 'end': '빼요', 'offset': 0.0},
 45: {'start': '180에', 'end': '늦어요.', 'offset': 0.0},
 46: {'start': '기준', 'end': '앞뒤로', 'offset': 0.0},
 47: {'start': '20', 'end': '허용하면요.', 'offset': 0.0},
 48: {'start': '끝보다', 'end': '늦어요.', 'offset': 0.0},
 49: {'start': '누른', 'end': '그대로예요.', 'offset': 0.0},
 50: {'start': '40', 'end': '넓히면요.', 'offset': 0.0},
 51: {'start': '끝이', 'end': '들어와요.', 'offset': 0.0},
 52: {'start': '점', 'end': '똑같죠.', 'offset': 0.0},
 53: {'start': '시간의', 'end': '넓혔어요.', 'offset': 0.0},
 54: {'start': '합주할', 'end': '다르다면요?', 'offset': 0.0},
 55: {'start': '제', 'end': '성공이에요', 'offset': 0.0},
 56: {'start': '그런데', 'end': '시계가', 'offset': 0.0},
 57: {'start': '30ms', 'end': '해요', 'offset': 0.0},
 58: {'start': '제가', 'end': '더하면', 'offset': 0.0},
 59: {'start': '답은', 'end': '밀리초예요.', 'offset': 0.0},
 60: {'start': '기준', 'end': '150이죠.', 'offset': 0.0},
 61: {'start': '그러니', 'end': '거죠', 'offset': 0.0},
 62: {'start': '40', 'end': '실패죠.', 'offset': 0.0},
 63: {'start': '먼저', 'end': '점수를', 'offset': 0.0},
 64: {'start': '다', 'end': '바꿔요.', 'offset': 0.0},
 66: {'start': '다시', 'end': '길어져도', 'offset': 0.0},
 67: {'start': '점수는', 'end': '올라요.', 'offset': 0.0},
}
leads={1: 10, 10: 33, 26: 17, 33: 36, 44: 46, 65: 27}
import timing093 as cadence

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

def packets(n=93):
 assert n==93
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/093-input-v1.json'
 assert sha(framing)=='dc72cadb7e1d6a25ba46c144c9a76fcaad70ad1075f454fa5ab9b9d60fbcf3bf'
 scan=Q/'093'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/093.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==67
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
 return score093.TICKS[i]

def pause(i):
 if i not in score093.TICKS:
  return 0  # Each game window keeps the source length.
 if i==67:
  return 12
 path=Q/'093/blind-c772ce11ca469ceebd71/audit.json'
 assert sha(path)=='59f59249c89af62f16ad8f020febfd4f06e346f91d72ae421621891cd213388c'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score093.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score093.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=total-1 if i==63 else max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score093.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2573 and all(r in rows for r in score093.testposes())
 assert all(row['view'] in range(1,44) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,68))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1116 and len(set(pts))==1116
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(93))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing093.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogChime093.cs.txt'),pilotRunner=sha(P/'pilot093.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score093.py'),model=sha(P/'pulse093.py'),route=sha(P/'stage093.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'093'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
