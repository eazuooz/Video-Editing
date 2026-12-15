"""073. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot073 as native
import score073
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '여기', 'end': '걸어볼게요.', 'offset': 0.0}, 4: {'start': '아래가', 'end': '천이에요', 'offset': 0.0}, 5: {'start': '천이', 'end': '그으면', 'offset': 0.0}, 6: {'start': '그', 'end': '거예요', 'offset': 0.0}, 7: {'start': '선이', 'end': '동안', 'offset': 0.0}, 8: {'start': '풍차는', 'end': '멈춰요.', 'offset': 0.0}, 9: {'start': '그동안', 'end': '바뀔까요?', 'offset': 0.0}, 10: {'start': '초당', 'end': '12장이죠.', 'offset': 0.0}, 13: {'start': '그림', 'end': '보죠.', 'offset': 0.0}, 14: {'start': '1초를', 'end': '나누면', 'offset': 0.0}, 15: {'start': '약', 'end': '밀리초예요.', 'offset': 0.0}, 16: {'start': '예를', 'end': '볼게요.', 'offset': 0.0}, 17: {'start': '다른', 'end': '들어요.', 'offset': 0.0}, 18: {'start': '여기에', 'end': '쓰면', 'offset': 0.0}, 19: {'start': '한', 'end': '걸리죠', 'offset': 0.0}, 20: {'start': '다음', 'end': '거죠', 'offset': 0.0}, 21: {'start': '대체', 'end': '들어갈까요?', 'offset': 0.0}, 22: {'start': '1을', 'end': '나눠보죠', 'offset': 0.0}, 23: {'start': '모양을', 'end': '나누고', 'offset': 0.0}, 24: {'start': '이어진', 'end': '그려요', 'offset': 0.0}, 27: {'start': '바람이', 'end': '반듯했는데', 'offset': 0.0}, 28: {'start': '이제는', 'end': '밀렸죠.', 'offset': 0.0}, 29: {'start': '뼈때가', 'end': '때마다', 'offset': 0.0}, 30: {'start': '천의', 'end': '움직여요.', 'offset': 0.0}, 31: {'start': '이걸', 'end': '하죠.', 'offset': 0.0}, 32: {'start': '옛', 'end': '보여요.', 'offset': 0.0}, 33: {'start': '그래서', 'end': '거예요.', 'offset': 0.0}, 34: {'start': '이번엔', 'end': '볼게요.', 'offset': 0.0}, 35: {'start': '화면에', 'end': '선을', 'offset': 0.0}, 36: {'start': '화면', 'end': '밀어넣으면', 'offset': 0.0}, 37: {'start': '투명한', 'end': '넓어져요.', 'offset': 0.0}, 38: {'start': '여기선', 'end': '나란해요.', 'offset': 0.0}, 39: {'start': '천을', 'end': '보여요.', 'offset': 0.0}, 40: {'start': '판이', 'end': '찍고', 'offset': 0.0}, 41: {'start': '두', 'end': '되죠.', 'offset': 0.0}, 42: {'start': '옆', 'end': '써요.', 'offset': 0.0}, 43: {'start': '그래야', 'end': '생기죠.', 'offset': 0.0}, 46: {'start': '이천은', 'end': '있죠.', 'offset': 0.0}, 47: {'start': '아래쪽을', 'end': '잡으면', 'offset': 0.0}, 48: {'start': '한쪽을', 'end': '따라옵니다.', 'offset': 0.0}, 49: {'start': '자른', 'end': '쓴다면', 'offset': 0.0}, 50: {'start': '한', 'end': '합쳐요.', 'offset': 0.0}, 51: {'start': '묶음을', 'end': '방법을', 'offset': 0.0}, 52: {'start': '유니온', 'end': '해요', 'offset': 0.0}, 53: {'start': '위에', 'end': '남았죠', 'offset': 0.0}, 54: {'start': '묶음마다', 'end': '붙이고', 'offset': 0.0}, 55: {'start': '그', 'end': '이어요.', 'offset': 0.0}, 56: {'start': '점과', 'end': '메시예요.', 'offset': 0.0}, 57: {'start': '이제', 'end': '움직여요.', 'offset': 0.0}, 60: {'start': '천이', 'end': '정해져요', 'offset': 0.0}, 61: {'start': '첫', 'end': '써요.', 'offset': 0.0}, 62: {'start': '선이', 'end': '장에서', 'offset': 0.0}, 63: {'start': '6ms', 'end': '구해요.', 'offset': 0.0}, 64: {'start': '다음', 'end': '묶고', 'offset': 0.0}, 65: {'start': '그다음', 'end': '만들어요.', 'offset': 0.0}, 66: {'start': '12장이', 'end': '있어요', 'offset': 0.0}, 67: {'start': '제일', 'end': '비교해보죠.', 'offset': 0.0}, 68: {'start': '28', 'end': '줄었죠', 'offset': 0.0}, 69: {'start': '1의', 'end': '말이죠', 'offset': 0.0}, 70: {'start': '그런데', 'end': '써도', 'offset': 0.0}, 71: {'start': '다섯째', 'end': '넘어요.', 'offset': 0.0}, 74: {'start': '떨어지면서', 'end': '펄럭인다면', 'offset': 0.0}, 75: {'start': '점들이', 'end': '해요.', 'offset': 0.0}, 76: {'start': '하지만', 'end': '바꾸면', 'offset': 0.0}, 77: {'start': '처음', 'end': '감싸서', 'offset': 0.0}, 78: {'start': '부딪힐', 'end': '있죠.', 'offset': 0.0}, 79: {'start': '고무줄처럼', 'end': '건너뛰죠.', 'offset': 0.0}, 80: {'start': '이런', 'end': '해요', 'offset': 0.0}, 81: {'start': '대신', 'end': '늘어요.', 'offset': 0.0}, 82: {'start': '속이', 'end': '있고요', 'offset': 0.0}, 83: {'start': '처음', 'end': '순간과', 'offset': 0.0}, 84: {'start': '그', 'end': '재야죠', 'offset': 0.0}, 85: {'start': '처음에', 'end': '이유요?', 'offset': 0.0}, 86: {'start': '모양이', 'end': '틈에', 'offset': 0.0}, 87: {'start': '다음', 'end': '않고', 'offset': 0.0}, 88: {'start': '보여줄', 'end': '거예요', 'offset': 0.0}}
leads={1: 11, 2: 12, 11: 12, 12: 12, 25: 12, 26: 12, 44: 3, 45: 4, 58: 16, 59: 22, 72: 17, 73: 18}
switches={'G1': 160, 'G2': 159, 'G3': 157, 'G4': 54, 'G5': 136, 'G6': 115}

import frames073 as cadence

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

def packets(n=73):
 assert n==73
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/073-input.json'
 assert sha(framing)=='2dcd24a398971f779c3cbace6a8fd9ddc298298f8ac36ada653b47157a769f2b'
 scan=Q/'073'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/073.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==88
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
 return score073.TICKS[i]

def pause(i):
 return 12 if i in score073.ENDS else 7

def pose(i,v,total,edges):
 last=score073.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score073.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score073.testposes())
 assert all(row['view'] in range(1,17) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,89))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1598 and len(set(pts))==799
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(73))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames073.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogPennant073.cs.txt'),pilotRunner=sha(P/'pilot073.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score073.py'),model=sha(P/'pennant073.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'073'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
