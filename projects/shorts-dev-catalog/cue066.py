"""066. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot066 as native
import score066
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'end': '빵집이에요', 'offset': 0.0, 'start': '이번엔'},
 4: {'end': '그대로죠?', 'offset': 0.0, 'start': '빵을'},
 5: {'end': '생길까요?', 'offset': 0.0, 'start': '어떻게'},
 8: {'end': '보여줄게요', 'offset': 0.0, 'start': '손님에게'},
 9: {'end': '맞췄어요.', 'offset': 0.0, 'start': '카메라는'},
 10: {'end': '내밀었어요.', 'offset': 0.3, 'start': '쭉'},
 11: {'end': '당겨도', 'offset': 0.0, 'start': '손을'},
 12: {'end': '가리죠.', 'offset': 0.0, 'start': '빵이'},
 13: {'end': '어떨까요?', 'offset': 0.0, 'start': '손님'},
 14: {'end': '볼게요.', 'offset': 0.32, 'start': '코앞으로'},
 15: {'end': '건데', 'offset': 0.0, 'start': '보여주려고'},
 16: {'end': '불편하죠.', 'offset': 0.0, 'start': '오히려'},
 19: {'end': '씁니다.', 'offset': 0.0, 'start': '그래서'},
 20: {'end': '몸이에요', 'offset': 0.0, 'start': '이쪽은'},
 21: {'end': '팔이에요.', 'offset': 0.0, 'start': '그리고'},
 22: {'end': '볼게요.', 'offset': 0.3, 'start': '같은'},
 23: {'end': '올려볼게요.', 'offset': 0.46, 'start': '팔을'},
 24: {'end': '움직이죠.', 'offset': 0.0, 'start': '화면용'},
 25: {'end': '어떨까요?', 'offset': 0.36, 'start': '한쪽만'},
 26: {'end': '올라가고', 'offset': 0.86, 'start': '빵이'},
 27: {'end': '있어요.', 'offset': 0.0, 'start': '벽의'},
 28: {'end': '팔을', 'offset': 0.0, 'start': '눈앞을'},
 29: {'end': '해요', 'offset': 0.0, 'start': '뷰모델이라고'},
 30: {'end': '멈춰두고', 'offset': 0.0, 'start': '이제'},
 31: {'end': '볼게요', 'offset': 0.0, 'start': '빵만'},
 34: {'end': '둘게요', 'offset': 0.0, 'start': '빵의'},
 35: {'end': '해요.', 'offset': 0.0, 'start': '한'},
 36: {'end': '두고', 'offset': 0.0, 'start': '벽을'},
 37: {'end': '넓혀볼게요.', 'offset': 0.38, 'start': '보는'},
 38: {'end': '90도로요.', 'offset': 0.0, 'start': '55도에서'},
 39: {'end': '담기죠', 'offset': 0.0, 'start': '화면'},
 40: {'end': '좁아져요.', 'offset': 0.0, 'start': '빵의'},
 41: {'end': '그대로예요.', 'offset': 0.0, 'start': '그런데'},
 42: {'end': '볼게요.', 'offset': 0.0, 'start': '시점을'},
 43: {'end': '있고', 'offset': 0.0, 'start': '여기'},
 44: {'end': '가려요.', 'offset': 0.52, 'start': '든'},
 45: {'end': '생기죠.', 'offset': 0.0, 'start': '그래서'},
 46: {'end': '껐어요', 'offset': 0.94, 'start': '그림자는'},
 47: {'end': '만들면', 'offset': 0.12, 'start': '벌'},
 48: {'end': '보이니까요.', 'offset': 0.0, 'start': '빵이'},
 51: {'end': '그려볼게요', 'offset': 0.0, 'start': '전신까지'},
 52: {'end': '있어요.', 'offset': 0.0, 'start': '두'},
 53: {'end': '숨겨요.', 'offset': 0.44, 'start': '화면에서만'},
 54: {'end': '두죠.', 'offset': 0.0, 'start': '그래도'},
 55: {'end': '남아있죠.', 'offset': 0.0, 'start': '제'},
 56: {'end': '있을까요?', 'offset': 0.0, 'start': '그럼'},
 57: {'end': '보여요.', 'offset': 0.0, 'start': '손님한테는'},
 58: {'end': '보이고요.', 'offset': 0.0, 'start': '눈앞에'},
 59: {'end': '있죠', 'offset': 0.0, 'start': '아직'},
 62: {'end': '맞춰볼게요.', 'offset': 0.0, 'start': '빵집에서'},
 63: {'end': '하나를', 'offset': 0.36, 'start': '올리라는'},
 64: {'end': '전달합니다.', 'offset': 0.0, 'start': '두'},
 65: {'end': '작죠.', 'offset': 0.0, 'start': '제'},
 66: {'end': '올라갔죠?', 'offset': 0.0, 'start': '손님'},
 67: {'end': '올라가요.', 'offset': 0.0, 'start': '벽에'}}
leads={1: 5, 2: 11, 6: 9, 7: 8, 17: 26, 18: 31, 32: 5, 33: 4, 49: 32, 50: 31, 60: 12, 61: 16}
switches={'G1': 119, 'G2': 116, 'G3': 117, 'G4': 82, 'G5': 149, 'G6': 117}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==15360 and len(pts)==need
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=66):
 assert n==66
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/066-input.json'
 assert sha(framing)=='436c0c10b8f50ecbf97db63e257d4402b9d8f6f47809afa87619d5c686028717'
 scan=Q/'066'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/066.json')['events']==read(framing)['studySha']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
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
   if not is_game:pad+=max(0,span_ticks(i)+round(60*marks[i]["offset"])-count)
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
 return score066.TICKS[i]

def pause(i):
 return 20 if i in score066.ENDS else 13

def pose(i,v,total,edges):
 last=score066.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score066.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score066.testposes())
 assert all(row['view'] in range(1,12) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,68))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1620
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
 for name,pts in actual.items():
  assert pts==read(planpath(66))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogBakery066.cs.txt'),pilotRunner=sha(P/'pilot066.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score066.py'),model=sha(P/'bakery066.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'066'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
