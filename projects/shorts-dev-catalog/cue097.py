"""097. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot097 as native
import score097
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '왜', 'end': '겹칠까요?', 'offset': 0.0},
 3: {'start': '모두', 'end': '향하면', 'offset': 0.0},
 4: {'start': '이렇게', 'end': '모여요.', 'offset': 0.0},
 5: {'start': '제가', 'end': '볼게요', 'offset': 0.0},
 6: {'start': '불에', 'end': '되죠.', 'offset': 0.0},
 7: {'start': '이만큼', 'end': '떨어져서요.', 'offset': 0.0},
 8: {'start': '이', 'end': '돌면', 'offset': 0.0},
 9: {'start': '원이', 'end': '생겨요.', 'offset': 0.0},
 10: {'start': '그', 'end': '잡아요.', 'offset': 0.0},
 11: {'start': '간격도', 'end': '맞추죠', 'offset': 0.0},
 13: {'start': '실험에서는', 'end': '먼저예요.', 'offset': 0.0},
 14: {'start': '가장', 'end': '골랐죠.', 'offset': 0.0},
 15: {'start': '도착하고', 'end': '표시하면', 'offset': 0.0},
 16: {'start': '파랑도', 'end': '있어요', 'offset': 0.0},
 17: {'start': '그래서', 'end': '예약해요.', 'offset': 0.0},
 18: {'start': '아직은', 'end': '보여요.', 'offset': 0.0},
 19: {'start': '도착하면', 'end': '채워요', 'offset': 0.0},
 20: {'start': '나머지도', 'end': '맡으니', 'offset': 0.0},
 21: {'start': '이렇게', 'end': '둘러서죠.', 'offset': 0.0},
 22: {'start': '일곱', 'end': '왔어요.', 'offset': 0.0},
 23: {'start': '여섯', 'end': '찼네요.', 'offset': 0.0},
 24: {'start': '흰점은', 'end': '기다려요.', 'offset': 0.0},
 25: {'start': '노란', 'end': '비우면', 'offset': 0.0},
 26: {'start': '다시', 'end': '바꿔요.', 'offset': 0.0},
 27: {'start': '흰점이', 'end': '맡아요.', 'offset': 0.0},
 29: {'start': '불', 'end': '세워볼게요.', 'offset': 0.0},
 30: {'start': '두', 'end': '겹치네요.', 'offset': 0.0},
 31: {'start': '벽에', 'end': '골라요.', 'offset': 0.0},
 32: {'start': '이제', 'end': '있어요', 'offset': 0.0},
 33: {'start': '긴', 'end': '어떨까요?', 'offset': 0.0},
 34: {'start': '앞쪽만', 'end': '있다면', 'offset': 0.0},
 35: {'start': '한', 'end': '낫겠죠.', 'offset': 0.0},
 36: {'start': '둘', 'end': '가까워요.', 'offset': 0.0},
 37: {'start': '노란', 'end': '맡았으니', 'offset': 0.0},
 38: {'start': '파란', 'end': '가요.', 'offset': 0.0},
 39: {'start': '이렇게', 'end': '퍼져요.', 'offset': 0.0},
 41: {'start': '5명을', 'end': '세워볼게요.', 'offset': 0.0},
 42: {'start': '이런', 'end': '대형이에요.', 'offset': 0.0},
 43: {'start': '먼저', 'end': '그어요.', 'offset': 0.0},
 44: {'start': '사람에게', 'end': '주고', 'offset': 0.18},
 45: {'start': '줄', 'end': '이동합니다.', 'offset': 0.0},
 46: {'start': '더', 'end': '퍼지려면요.', 'offset': 0.0},
 47: {'start': '두', 'end': '넓혀요.', 'offset': 0.0},
 48: {'start': '5명이', 'end': '줄이죠.', 'offset': 0.0},
 50: {'start': '3명으로', 'end': '볼게요.', 'offset': 0.0},
 51: {'start': '위쪽에', 'end': '셋이에요.', 'offset': 0.0},
 52: {'start': '한', 'end': '골라보죠.', 'offset': 0.0},
 53: {'start': '파란점부터', 'end': '곳으로', 'offset': 0.0},
 54: {'start': '분홍은', 'end': '곳', 'offset': 0.0},
 55: {'start': '노랑은', 'end': '남았네요.', 'offset': 0.0},
 56: {'start': '다른', 'end': '가는데도', 'offset': 0.0},
 57: {'start': '파랑과', 'end': '교차하죠.', 'offset': 0.0},
 58: {'start': '왼쪽부터', 'end': '붙일게요.', 'offset': 0.0},
 59: {'start': '사람도', 'end': '똑같이요.', 'offset': 0.0},
 60: {'start': '같은', 'end': '이으면', 'offset': 0.0},
 61: {'start': '이번엔', 'end': '엇갈려요.', 'offset': 0.0},
 62: {'start': '걷는', 'end': '짧을까요?', 'offset': 0.0},
 63: {'start': '세', 'end': '더할게요.', 'offset': 0.0},
 64: {'start': '15미터가', 'end': '넘어요.', 'offset': 0.0},
 65: {'start': '그런데', 'end': '파랑이', 'offset': 0.0},
 66: {'start': '자리를', 'end': '바꿔보면요.', 'offset': 0.0},
 67: {'start': '파랑은', 'end': '해요.', 'offset': 0.0},
 68: {'start': '대신', 'end': '거리가', 'offset': 0.0},
 69: {'start': '그보다', 'end': '길어요.', 'offset': 0.0},
 70: {'start': '그래서', 'end': '남짓이죠.', 'offset': 0.0},
 71: {'start': '이렇게', 'end': '사람마다', 'offset': 0.0},
 72: {'start': '세자리까지', 'end': '적어요.', 'offset': 0.0},
 73: {'start': '한', 'end': '고르되', 'offset': 0.0},
 74: {'start': '같은', 'end': '써요', 'offset': 0.0},
 75: {'start': '그', 'end': '찾아요.', 'offset': 0.0},
 76: {'start': '헝가리', 'end': '있어요', 'offset': 0.0},
 78: {'start': '어떤', 'end': '몰라요.', 'offset': 0.0},
 79: {'start': '그럼', 'end': '않았죠?', 'offset': 0.0},
 80: {'start': '모이는', 'end': '하나지만', 'offset': 0.0},
 81: {'start': '멈출', 'end': '줬거든요', 'offset': 0.0},
}
leads={1: 15, 12: 44, 28: 30, 40: 45, 49: 39, 77: 46}
import isotiming097 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(1000*take['start'])<=p<round(1000*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==1000 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=97):
 assert n==97
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/097-input-v1.json'
 assert sha(framing)=='3452560211c9e6758dff30e4f1e8d0100b201c920cfb6b64b0276d59e3073d6f'
 scan=Q/'097'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/097.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==81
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
 return score097.TICKS[i]

def pause(i):
 if i not in score097.TICKS:
  return 0  # Each game window keeps the source length.
 if i==81:
  return 12
 path=Q/'097/blind-586ecdfc3837eb3f43de/audit.json'
 assert sha(path)=='5b03014eac9635ddfebb33b25d2fcafb8ebb89eef966342b293d64ea185a5508'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score097.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score097.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score097.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3615 and all(r in rows for r in score097.testposes())
 assert all(row['view'] in range(1,46) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,82))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1080 and len(set(pts))==1080
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(97))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'isotiming097.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCamp097.cs.txt'),pilotRunner=sha(P/'pilot097.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score097.py'),model=sha(P/'crowd097.py'),route=sha(P/'camp097.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'097'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
