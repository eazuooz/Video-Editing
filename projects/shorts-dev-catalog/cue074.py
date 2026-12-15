"""074. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot074 as native
import score074
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '별', 'end': '잘라볼게요.', 'offset': 0.0}, 4: {'start': '겉만', 'end': '보이는데', 'offset': 0.0}, 5: {'start': '윗부분을', 'end': '들어보면', 'offset': 0.0}, 6: {'start': '속이', 'end': '비어있네요.', 'offset': 0.0}, 7: {'start': '매번', 'end': '자른다면', 'offset': 0.0}, 8: {'start': '미리', 'end': '돼요.', 'offset': 0.0}, 11: {'start': '그래서', 'end': '순간', 'offset': 0.0}, 12: {'start': '새', 'end': '해요.', 'offset': 0.0}, 13: {'start': '먼저', 'end': '밀어넣어봐요.', 'offset': 0.0}, 14: {'start': '끝없이', 'end': '일부예요.', 'offset': 0.0}, 15: {'start': '케이크', 'end': '보면', 'offset': 0.0}, 16: {'start': '작은', 'end': '있어요', 'offset': 0.0}, 17: {'start': '안쪽은', 'end': '있어요', 'offset': 0.0}, 18: {'start': '한', 'end': '잘라볼게요.', 'offset': 0.0}, 19: {'start': '판', 'end': '양수로', 'offset': 0.0}, 20: {'start': '낮은', 'end': '표시해요.', 'offset': 0.0}, 21: {'start': '3', 'end': '둬요.', 'offset': 0.0}, 22: {'start': '하나만', 'end': '있다면요?', 'offset': 0.0}, 25: {'start': '점', 'end': '위예요.', 'offset': 0.0}, 26: {'start': '판이', 'end': '지나가니까', 'offset': 0.0}, 27: {'start': '만나는', 'end': '찍어요.', 'offset': 0.0}, 28: {'start': '두', 'end': '될까요?', 'offset': 0.0}, 29: {'start': '아래는', 'end': '1개', 'offset': 0.0}, 30: {'start': '위쪽엔', 'end': '남아요.', 'offset': 0.0}, 31: {'start': '대각선을', 'end': '그으면', 'offset': 0.0}, 32: {'start': '삼각형이', 'end': '돼요', 'offset': 0.0}, 33: {'start': '어디에', 'end': '정확할까요?', 'offset': 0.0}, 34: {'start': '아래', 'end': '칸', 'offset': 0.0}, 35: {'start': '위', 'end': '있어요.', 'offset': 0.0}, 36: {'start': '넷', 'end': '하나니까', 'offset': 0.0}, 37: {'start': '이', 'end': '올라가요.', 'offset': 0.0}, 38: {'start': '겉에', 'end': '봐요', 'offset': 0.0}, 39: {'start': '여기에', 'end': '붙이면', 'offset': 0.0}, 40: {'start': '쭉', 'end': '꺾이죠.', 'offset': 0.0}, 41: {'start': '그래서', 'end': '위치도', 'offset': 0.0}, 42: {'start': '똑같이', 'end': '옮겨요', 'offset': 0.0}, 43: {'start': '빛을', 'end': '봐요.', 'offset': 0.0}, 44: {'start': '그', 'end': '법선이에요.', 'offset': 0.0}, 45: {'start': '파랑', 'end': '섞고', 'offset': 0.0}, 46: {'start': '짧아진', 'end': '늘려요.', 'offset': 0.0}, 47: {'start': '길이는', 'end': '달라지죠.', 'offset': 0.0}, 50: {'start': '케이크', 'end': '있어요', 'offset': 0.0}, 51: {'start': '옆면만', 'end': '때문이에요.', 'offset': 0.0}, 52: {'start': '이제', 'end': '막아볼게요.', 'offset': 0.0}, 53: {'start': '바닥이', 'end': '따라가면', 'offset': 0.0}, 54: {'start': '다시', 'end': '돌아와요.', 'offset': 0.0}, 55: {'start': '모퉁이가', 'end': '별이에요.', 'offset': 0.0}, 56: {'start': '3점씩', 'end': '덮어보죠.', 'offset': 0.0}, 57: {'start': '위쪽', 'end': '메워보면', 'offset': 0.0}, 58: {'start': '다른', 'end': '들어와요.', 'offset': 0.0}, 59: {'start': '이러면', 'end': '덮어버려요.', 'offset': 0.0}, 60: {'start': '바깥으로', 'end': '중에서', 'offset': 0.0}, 61: {'start': '안에', 'end': '찾아요', 'offset': 0.0}, 62: {'start': '여기는', 'end': '맞네요.', 'offset': 0.0}, 63: {'start': '삼각형', 'end': '나면', 'offset': 0.0}, 64: {'start': '남은', 'end': '9개예요.', 'offset': 0.0}, 65: {'start': '같은', 'end': '반복해요.', 'offset': 0.0}, 66: {'start': '마지막', 'end': '이었더니', 'offset': 0.0}, 67: {'start': '큰', 'end': '덮였어요.', 'offset': 0.0}, 68: {'start': '이렇게', 'end': '곳부터', 'offset': 0.0}, 69: {'start': '하나씩', 'end': '클리핑이에요.', 'offset': 0.0}, 70: {'start': '옆면의', 'end': '보세요.', 'offset': 0.0}, 71: {'start': '거기까지', 'end': '이으면', 'offset': 0.0}, 72: {'start': '가장자리도', 'end': '들어맞아요.', 'offset': 0.0}, 73: {'start': '아래', 'end': '향하게', 'offset': 0.0}, 74: {'start': '위', 'end': '덮어요.', 'offset': 0.0}, 77: {'start': '겉과', 'end': '때와', 'offset': 0.0}, 78: {'start': '속에만', 'end': '때예요.', 'offset': 0.0}, 79: {'start': '어디가', 'end': '보이죠.', 'offset': 0.0}, 80: {'start': '이제', 'end': '해요.', 'offset': 0.0}, 81: {'start': '자르기', 'end': '쓰면', 'offset': 0.0}, 82: {'start': '벌어진', 'end': '멈춰요', 'offset': 0.0}, 83: {'start': '조각마다', 'end': '감싸주면', 'offset': 0.0}, 84: {'start': '공이', 'end': '지나갑니다.', 'offset': 0.0}, 85: {'start': '그런데', 'end': '감싸면', 'offset': 0.0}, 86: {'start': '별의', 'end': '막혀요.', 'offset': 0.0}, 87: {'start': '홈으로', 'end': '통과시키려면', 'offset': 0.0}, 88: {'start': '8덩어리를', 'end': '돼요.', 'offset': 0.0}, 91: {'start': '비어있던', 'end': '입구에', 'offset': 0.0}, 92: {'start': '자르는', 'end': '만들었거든요', 'offset': 0.0}}
leads={1: 24, 2: 49, 9: 19, 10: 32, 23: 12, 24: 22, 48: 29, 49: 44, 75: 14, 76: 18, 89: 22, 90: 26}
switches={'G1': 155, 'G2': 174, 'G3': 141, 'G4': 122, 'G5': 126, 'G6': 147}

import frames074 as cadence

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

def packets(n=74):
 assert n==74
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/074-input.json'
 assert sha(framing)=='a14b4ea00a7cb1b68f355db66d74e65f6a3fd6e0e69af043f4680e93ae8e1cff'
 scan=Q/'074'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/074.json')['events']==read(framing)['studySha']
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
 return score074.TICKS[i]

# The takes already include natural breaths. Count only additional whole frames.
# Target at least 133 ms across speech runs or 218 ms at a demonstration boundary.
def pause(i):
 if i not in score074.TICKS:
  return 0  # The two cues share their original game window, below.
 if i==92:
  return 12
 path=Q/'074/blind-eb1b178190d15d090ebd/audit.json'
 assert sha(path)=='7b4a1fb4e4c07bc61e89929e7c0c95b2d197f7b1dedbe264d75cf4ca465b029d'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score074.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score074.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score074.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score074.testposes())
 assert all(row['view'] in range(1,19) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,93))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1783 and len(set(pts))==1783
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(74))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames074.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCake074.cs.txt'),pilotRunner=sha(P/'pilot074.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score074.py'),model=sha(P/'cake074.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'074'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
