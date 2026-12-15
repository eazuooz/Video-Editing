"""070. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot070 as native
import score070
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '바닥에', 'end': '풀고', 'offset': 0.0}, 4: {'start': '청소', 'end': '보내볼게요.', 'offset': 0.0}, 5: {'start': '양끝에', 'end': '공도', 'offset': 0.0}, 6: {'start': '매번', 'end': '할까요?', 'offset': 0.0}, 7: {'start': '4개만', 'end': '6쌍이죠.', 'offset': 0.0}, 8: {'start': '그런데', 'end': '256개면', 'offset': 0.0}, 9: {'start': '세어보니', 'end': '넘어요', 'offset': 0.0}, 12: {'start': '로봇을', 'end': '다음', 'offset': 0.0}, 13: {'start': '주변에서', 'end': '골라요.', 'offset': 0.0}, 14: {'start': '그', 'end': '겹치죠', 'offset': 0.0}, 15: {'start': '겹친', 'end': '밀어요.', 'offset': 0.0}, 16: {'start': '이제', 'end': '살펴봅니다.', 'offset': 0.0}, 17: {'start': '그런데', 'end': '찾죠?', 'offset': 0.0}, 18: {'start': '바닥에', 'end': '볼게요.', 'offset': 0.0}, 19: {'start': '하늘색', 'end': '보세요', 'offset': 0.0}, 20: {'start': '여기에', 'end': '적을게요.', 'offset': 0.0}, 21: {'start': '같은', 'end': '될까요?', 'offset': 0.0}, 22: {'start': '모서리를', 'end': '볼게요.', 'offset': 0.0}, 23: {'start': '두', 'end': '겹쳤는데', 'offset': 0.0}, 24: {'start': '중심은', 'end': '있어요', 'offset': 0.0}, 25: {'start': '대각선까지', 'end': '합니다.', 'offset': 0.0}, 28: {'start': '일단', 'end': '볼게요.', 'offset': 0.0}, 29: {'start': '한', 'end': '지름이에요', 'offset': 0.0}, 30: {'start': '여길', 'end': '봐요.', 'offset': 0.0}, 31: {'start': '그보다', 'end': '않아요', 'offset': 0.0}, 32: {'start': '그런데', 'end': '들어오면요', 'offset': 0.0}, 33: {'start': '사이에', 'end': '닿죠.', 'offset': 0.0}, 34: {'start': '이때는', 'end': '해요', 'offset': 0.0}, 35: {'start': '빈칸까지', 'end': '없어요', 'offset': 0.0}, 36: {'start': '공이', 'end': '기록합니다.', 'offset': 0.0}, 37: {'start': '가로와', 'end': '넣으면', 'offset': 0.0}, 38: {'start': '이', 'end': '있네요.', 'offset': 0.0}, 39: {'start': '이런', 'end': '해요.', 'offset': 0.0}, 40: {'start': '옆칸에', 'end': '않죠', 'offset': 0.0}, 41: {'start': '중심에서', 'end': '반지름이에요', 'offset': 0.0}, 42: {'start': '두', 'end': '볼게요.', 'offset': 0.0}, 43: {'start': '중심', 'end': '벌어지고', 'offset': 0.0}, 44: {'start': '같으면', 'end': '만납니다.', 'offset': 0.0}, 45: {'start': '더', 'end': '겹칩니다.', 'offset': 0.0}, 48: {'start': '이번엔', 'end': '켜볼게요.', 'offset': 0.0}, 49: {'start': '가운데', 'end': '공은', 'offset': 0.0}, 50: {'start': '뒤에', 'end': '골라요.', 'offset': 0.0}, 51: {'start': '앞쪽', 'end': '비추면', 'offset': 0.0}, 52: {'start': '바로', 'end': '빠져요.', 'offset': 0.0}, 53: {'start': '기다란', 'end': '만들까요?', 'offset': 0.0}, 54: {'start': '공과', 'end': '찾아요.', 'offset': 0.0}, 55: {'start': '줄을', 'end': '해요', 'offset': 0.0}, 56: {'start': '줄을', 'end': '골라요', 'offset': 0.0}, 59: {'start': '청소', 'end': '밀어요.', 'offset': 0.0}, 60: {'start': '밀린', 'end': '붙어요.', 'offset': 0.0}, 61: {'start': '1초마다', 'end': '줄이면', 'offset': 0.0}, 62: {'start': '1m', 'end': '가죠.', 'offset': 0.0}, 63: {'start': '똑같은', 'end': '겹치면', 'offset': 0.0}, 64: {'start': '10cm를', 'end': '나눌까요?', 'offset': 0.0}, 65: {'start': '양쪽에', 'end': '5cm씩', 'offset': 0.0}, 66: {'start': '이제', 'end': '사라졌죠', 'offset': 0.0}, 69: {'start': '제', 'end': '비교했어요', 'offset': 0.0}, 70: {'start': '양쪽', 'end': '찾았죠.', 'offset': 0.0}, 71: {'start': '그런데', 'end': '건', 'offset': 0.0}, 72: {'start': '모두', 'end': '676번입니다.', 'offset': 0.0}, 73: {'start': '검사', 'end': '짧아졌어요.', 'offset': 0.0}, 74: {'start': '공을', 'end': '모아볼까요?', 'offset': 0.0}, 75: {'start': '다시', 'end': '하죠.', 'offset': 0.0}, 76: {'start': '칸을', 'end': '들어요', 'offset': 0.0}, 77: {'start': '위에서는', 'end': '보이죠?', 'offset': 0.0}, 78: {'start': '옆에서', 'end': '있어요.', 'offset': 0.0}, 79: {'start': '공이', 'end': '포개지려면', 'offset': 0.0}, 80: {'start': '바닥에서', 'end': '부족해요.', 'offset': 0.0}}
leads={1: 26, 2: 13, 10: 57, 11: 27, 26: 40, 27: 19, 46: 36, 47: 17, 57: 54, 58: 26, 67: 64, 68: 30}
switches={'G1': 121, 'G2': 128, 'G3': 140, 'G4': 169, 'G5': 154, 'G6': 130}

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

def packets(n=70):
 assert n==70
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/070-input.json'
 assert sha(framing)=='a8d61fc21205e197c40ffa0c82f25d7988151a29370c4d533d42059f3581e780'
 scan=Q/'070'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/070.json')['events']==read(framing)['studySha']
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
   if not is_game:pad+=max(0,8+span_ticks(i)+round(60*marks[i]["offset"])-count)
   count+=pad
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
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
 return score070.TICKS[i]

def pause(i):
 return 20 if i in score070.ENDS or i in (7,14,32,44,56,61,71,75) else 13

def pose(i,v,total,edges):
 last=score070.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 # Three equal one-second simulation steps share one display rate.
 stop=start+60 if i in (60,61,62) else max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score070.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score070.testposes())
 assert all(row['view'] in range(1,15) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,81))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1762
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
  assert pts==read(planpath(70))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCleaner070.cs.txt'),pilotRunner=sha(P/'pilot070.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score070.py'),model=sha(P/'balls070.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'070'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
