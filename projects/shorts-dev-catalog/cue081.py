"""081. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot081 as native
import score081
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 3: {'start': '두', 'end': '보세요.', 'offset': 0.0},
 4: {'start': '파랑이', 'end': '움직이고', 'offset': 0.0},
 5: {'start': '노랑은', 'end': '출발했는데', 'offset': 0.0},
 6: {'start': '왜', 'end': '맞을까요?', 'offset': 0.0},
 9: {'start': '오스에선', 'end': '할지', 'offset': 0.0},
 10: {'start': '두', 'end': '알려져요.', 'offset': 0.0},
 11: {'start': '우리가', 'end': '로봇은요?', 'offset': 0.0},
 12: {'start': '누른때는', 'end': '달라도', 'offset': 0.0},
 13: {'start': '박수', 'end': '맞춰볼게요.', 'offset': 0.0},
 14: {'start': '늦게', 'end': '눌러도', 'offset': 0.0},
 15: {'start': '정답으로', 'end': '걸까요?', 'offset': 0.0},
 16: {'start': '여긴', 'end': '없어요.', 'offset': 0.0},
 17: {'start': '손만', 'end': '보세요.', 'offset': 0.0},
 18: {'start': '이번엔', 'end': '속도예요.', 'offset': 0.0},
 19: {'start': '파랑이', 'end': '때', 'offset': 0.0},
 20: {'start': '노랑은', 'end': '있죠?', 'offset': 0.0},
 21: {'start': '노랑만', 'end': '움직이면', 'offset': 0.0},
 22: {'start': '두', 'end': '닿아요.', 'offset': 0.0},
 23: {'start': '속도를', 'end': '하죠?', 'offset': 0.0},
 26: {'start': '우리도', 'end': '다음박이', 'offset': 0.0},
 27: {'start': '언제', 'end': '해요.', 'offset': 0.0},
 28: {'start': '이', 'end': '그려볼게요.', 'offset': 0.0},
 29: {'start': '소리가', 'end': '솟죠?', 'offset': 0.0},
 30: {'start': '1분동안', 'end': '120번이면', 'offset': 0.0},
 31: {'start': '1초엔', 'end': '2번', 'offset': 0.0},
 32: {'start': '한', 'end': '.5초예요.', 'offset': 0.0},
 33: {'start': '박자가', 'end': '일정하니까', 'offset': 0.0},
 34: {'start': '다음', 'end': '있어요.', 'offset': 0.0},
 35: {'start': '파랑은', 'end': '눌렀어요.', 'offset': 0.0},
 36: {'start': '노랑은', 'end': '.15초', 'offset': 0.0},
 37: {'start': '어디쯤일까요?', 'end': '어디쯤일까요?', 'offset': 0.0},
 38: {'start': '한', 'end': '.5초니까', 'offset': 0.0},
 39: {'start': '1', 'end': '나눠보면', 'offset': 0.0},
 40: {'start': '두', 'end': '칸하고도', 'offset': 0.0},
 41: {'start': '한', 'end': '3이에요.', 'offset': 0.0},
 42: {'start': '다음은', 'end': '끝!', 'offset': 0.0},
 43: {'start': '1', 'end': '.5초죠.', 'offset': 0.0},
 44: {'start': '두', 'end': '목표예요.', 'offset': 0.0},
 47: {'start': '우리도', 'end': '정했어요', 'offset': 0.0},
 48: {'start': '누르는', 'end': '순간부터', 'offset': 0.0},
 49: {'start': '바로', 'end': '움직여요.', 'offset': 0.0},
 50: {'start': '파란', 'end': '남았고', 'offset': 0.0},
 51: {'start': '노랑은', 'end': '남았죠?', 'offset': 0.0},
 52: {'start': '1', 'end': '.5에서', 'offset': 0.0},
 53: {'start': '1', 'end': '빼면', 'offset': 0.0},
 54: {'start': '0', 'end': '.35초예요.', 'offset': 0.0},
 55: {'start': '1초에', 'end': '60장이면', 'offset': 0.0},
 56: {'start': '반초', 'end': '걸쳐', 'offset': 0.0},
 57: {'start': '손을', 'end': '모아요', 'offset': 0.0},
 58: {'start': '노랑에겐', 'end': '장뿐이죠.', 'offset': 0.0},
 59: {'start': '30을', 'end': '나누면', 'offset': 0.0},
 60: {'start': '약', 'end': '.43배', 'offset': 0.0},
 61: {'start': '이제', 'end': '맞네요.', 'offset': 0.0},
 62: {'start': '더', 'end': '누르면요.', 'offset': 0.0},
 63: {'start': '15장이', 'end': '남으면', 'offset': 0.0},
 64: {'start': '두', 'end': '해요', 'offset': 0.0},
 67: {'start': '시간도', 'end': '붙이면', 'offset': 0.0},
 68: {'start': '어떻게', 'end': '될까요?', 'offset': 0.0},
 69: {'start': '딱', 'end': '남겨볼게요', 'offset': 0.0},
 70: {'start': '무려', 'end': '빨라져요.', 'offset': 0.0},
 71: {'start': '잘', 'end': '보였나요?', 'offset': 0.0},
 72: {'start': '한', 'end': '넘겨보면', 'offset': 0.0},
 73: {'start': '손을', 'end': '다음에', 'offset': 0.0},
 74: {'start': '벌써', 'end': '있어요', 'offset': 0.0},
 75: {'start': '중간', 'end': '보이죠.', 'offset': 0.0},
 76: {'start': '그래서', 'end': '넣었어요', 'offset': 0.0},
 77: {'start': '최소한', 'end': '줄게요.', 'offset': 0.0},
 78: {'start': '15장은', 'end': '가고', 'offset': 0.0},
 79: {'start': '14장', 'end': '이하라면', 'offset': 0.0},
 80: {'start': '한', 'end': '줘요.', 'offset': 0.0},
 81: {'start': '출발은', 'end': '그대로예요.', 'offset': 0.0},
 82: {'start': '한', 'end': '아까는요.', 'offset': 0.0},
 83: {'start': '30장을', 'end': '더해서', 'offset': 0.0},
 84: {'start': '이제', 'end': '31장.', 'offset': 0.0},
 85: {'start': '보통보다', 'end': '느려져요.', 'offset': 0.0},
 86: {'start': '팔을', 'end': '보이죠?', 'offset': 0.0},
 89: {'start': '조명이', 'end': '따라가도', 'offset': 0.0},
 90: {'start': '같은', 'end': '써볼까요?', 'offset': 0.0},
 91: {'start': '왼쪽부터', 'end': '출발하고', 'offset': 0.0},
 92: {'start': '노랑은', 'end': '켜요.', 'offset': 0.0},
 93: {'start': '남은', 'end': '맞춰', 'offset': 0.0},
 94: {'start': '속도를', 'end': '정했더니', 'offset': 0.0},
 95: {'start': '한가운데서', 'end': '만나죠', 'offset': 0.0},
 96: {'start': '따로', 'end': '건', 'offset': 0.0},
 97: {'start': '출발은', 'end': '맡기고', 'offset': 0.0},
 98: {'start': '도착을', 'end': '거예요.', 'offset': 0.0},
}
leads={1: 6, 2: 6, 7: 0, 8: 3, 24: 13, 25: 5, 45: 3, 46: 4, 65: 1, 66: 3, 87: 20, 88: 7}
switches={'G1': 102, 'G2': 83, 'G3': 93, 'G4': 86, 'G5': 78, 'G6': 128}
import timing081 as cadence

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

def packets(n=81):
 assert n==81
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/081-input-v2.json'
 assert sha(framing)=='b50297b26c1b93ef7315f9af2399b1167f066f1018a9e6d78f7f4e23d0d0ce7c'
 scan=Q/'081'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/081.json')['events']==read(framing)['studySha']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   raw_count=sum(len(part['pts'])for part in take['cuts'])
   cap=raw_count*2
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==98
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
 return score081.TICKS[i]

def pause(i):
 if i not in score081.TICKS:
  return 0  # The two cues share their original game window, below.
 if i==98:
  return 12
 path=Q/'081/blind-196bbe59291288cab4ac/audit.json'
 assert sha(path)=='09e5fbb20dd69264846239d011957b545b0c521711bd97f1f6be98c9711e7673'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score081.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score081.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=start+dist if i in score081.LIVE else max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score081.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score081.testposes())
 assert all(row['view'] in range(1,29) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,99))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1256 and len(set(pts))==628
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(81))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 import sound081
 timing['soundEvents']=[list(x) for x in sound081.events(cues)]
 timing['soundDesign']=sha(P/'sound081.py')
 assert all(0<=s<s+len(getattr(sound081,kind)())<=timing['frames']*800 for s,kind,i,f in timing['soundEvents'])
 timing['clock']=sha(P/'timing081.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogClap081.cs.txt'),pilotRunner=sha(P/'pilot081.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score081.py'),model=sha(P/'beat081.py'),route=sha(P/'snackmesh078.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'081'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
