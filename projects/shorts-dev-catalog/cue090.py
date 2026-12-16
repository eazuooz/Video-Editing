"""090. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot090 as native
import score090
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '우리도', 'end': '만들다가', 'offset': 0.0},
 3: {'start': '한', 'end': '걸렸어요.', 'offset': 0.0},
 4: {'start': '벽까지', 'end': '세웠는데', 'offset': 0.0},
 5: {'start': '뒤쪽', 'end': '흔들려요.', 'offset': 0.0},
 6: {'start': '풀을', 'end': '치우고', 'offset': 0.0},
 7: {'start': '종이', 'end': '써보죠.', 'offset': 0.0},
 8: {'start': '바람을', 'end': '설정하면', 'offset': 0.0},
 9: {'start': '모든', 'end': '가요.', 'offset': 0.0},
 10: {'start': '파란', 'end': '보세요.', 'offset': 0.0},
 11: {'start': '벽을', 'end': '걸까요?', 'offset': 0.0},
 12: {'start': '아니요,', 'end': '있었죠.', 'offset': 0.0},
 13: {'start': '그런데도', 'end': '밀릴까요?', 'offset': 0.0},
 15: {'start': '그럼', 'end': '쪽으로', 'offset': 0.0},
 16: {'start': '얼마나', 'end': '휘일까요?', 'offset': 0.0},
 17: {'start': '화살표로', 'end': '그려볼게요.', 'offset': 0.0},
 18: {'start': '뾰족한', 'end': '방향', 'offset': 0.0},
 19: {'start': '길이는', 'end': '뜻해요.', 'offset': 0.0},
 20: {'start': '이게', 'end': '벡터예요.', 'offset': 0.0},
 21: {'start': '잎이', 'end': '자리에서', 'offset': 0.0},
 22: {'start': '방향과', 'end': '읽어와요.', 'offset': 0.0},
 23: {'start': '어디서나', 'end': '주면', 'offset': 0.0},
 24: {'start': '벽', 'end': '없죠.', 'offset': 0.0},
 26: {'start': '밀이삭을', 'end': '세우죠', 'offset': 0.0},
 27: {'start': '뿌리는', 'end': '고정하고', 'offset': 0.0},
 28: {'start': '끝부분은', 'end': '움직여요.', 'offset': 0.0},
 29: {'start': '다', 'end': '시작하니까', 'offset': 0.0},
 30: {'start': '다', 'end': '같죠?', 'offset': 0.0},
 31: {'start': '순서를', 'end': '섞어볼까요?', 'offset': 0.0},
 32: {'start': '어느', 'end': '헷갈리죠?', 'offset': 0.0},
 33: {'start': '그래서', 'end': '순서대로', 'offset': 0.0},
 34: {'start': '시작을', 'end': '늦췄어요.', 'offset': 0.0},
 35: {'start': '한', 'end': '4칸', 'offset': 0.0},
 36: {'start': '1초에', 'end': '지나가면', 'offset': 0.0},
 37: {'start': '끝은', 'end': '움직여요.', 'offset': 0.0},
 38: {'start': '이삭이', 'end': '옮겨갔을까요?', 'offset': 0.0},
 39: {'start': '뿌리는', 'end': '달라요', 'offset': 0.0},
 41: {'start': '딱', 'end': '주려면요.', 'offset': 0.0},
 42: {'start': '여기', 'end': '그리죠.', 'offset': 0.0},
 43: {'start': '반지름은', 'end': '5미터죠.', 'offset': 0.0},
 44: {'start': '바깥쪽', 'end': '그대로예요.', 'offset': 0.0},
 45: {'start': '노란', 'end': '잎은', 'offset': 0.0},
 46: {'start': '송풍기까지', 'end': '같아요', 'offset': 0.0},
 47: {'start': '두', 'end': '안쪽이라', 'offset': 0.0},
 48: {'start': '똑같이', 'end': '밀립니다.', 'offset': 0.0},
 49: {'start': '그런데', 'end': '앞에는', 'offset': 0.0},
 50: {'start': '벽이', 'end': '있잖아요.', 'offset': 0.0},
 51: {'start': '거리', 'end': '재고', 'offset': 0.0},
 52: {'start': '벽을', 'end': '거죠.', 'offset': 0.0},
 54: {'start': '송풍기에서', 'end': '바라보면', 'offset': 0.0},
 55: {'start': '노란', 'end': '보이죠?', 'offset': 0.0},
 56: {'start': '위에서', 'end': '쉬워요.', 'offset': 0.0},
 57: {'start': '송풍기에서', 'end': '끝으로', 'offset': 0.0},
 58: {'start': '선을', 'end': '뻗어보세요.', 'offset': 0.0},
 59: {'start': '뒤쪽에', 'end': '생겨요.', 'offset': 0.0},
 60: {'start': '여기엔', 'end': '와요', 'offset': 0.0},
 61: {'start': '원', 'end': '있어도', 'offset': 0.0},
 62: {'start': '그림자', 'end': '해요', 'offset': 0.0},
 63: {'start': '파란', 'end': '멈추고', 'offset': 0.0},
 64: {'start': '노란', 'end': '밀리네요.', 'offset': 0.0},
 65: {'start': '그런데', 'end': '방법은', 'offset': 0.0},
 66: {'start': '바람을', 'end': '있어요', 'offset': 0.0},
 67: {'start': '벽을', 'end': '하려면요?', 'offset': 0.0},
 68: {'start': '벽', 'end': '갈래로', 'offset': 0.0},
 69: {'start': '벽을', 'end': '안쪽으로', 'offset': 0.0},
 70: {'start': '화살표', 'end': '바꿔요.', 'offset': 0.0},
 71: {'start': '잎이', 'end': '돌아가죠', 'offset': 0.0},
 73: {'start': '이', 'end': '찾을까요?', 'offset': 0.0},
 74: {'start': '바닥을', 'end': '나누고', 'offset': 0.0},
 75: {'start': '칸마다', 'end': '저장해둬요.', 'offset': 0.0},
 76: {'start': '이', 'end': '벡터장이에요.', 'offset': 0.0},
 77: {'start': '가까운', 'end': '섞고', 'offset': 0.0},
 78: {'start': '조금', 'end': '읽어요.', 'offset': 0.0},
 79: {'start': '벽을', 'end': '바꿔야죠.', 'offset': 0.0},
 80: {'start': '처음에', 'end': '돌아가죠.', 'offset': 0.0},
 81: {'start': '위에서는', 'end': '막아요.', 'offset': 0.0},
 82: {'start': '아래쪽', 'end': '돌아오네요.', 'offset': 0.0},
}
leads={1: 21, 14: 41, 25: 21, 40: 16, 53: 26, 72: 17}
import timing090 as cadence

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

def packets(n=90):
 assert n==90
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/090-input-v2.json'
 assert sha(framing)=='1668be9181e45e94947c5a12b1cf59338a36e635bb4c75a8dae19b2332cccb15'
 scan=Q/'090'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/090.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==82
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
 return score090.TICKS[i]

def pause(i):
 if i not in score090.TICKS:
  return 0  # Each game window keeps the source length.
 if i==82:
  return 12
 path=Q/'090/blind-30d7b94c0f569bd26680/audit.json'
 assert sha(path)=='32e993af5887b48580f2ebfc24f0efa4bdad5f13a372f975a85779827bc698ba'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score090.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score090.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score090.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3292 and all(r in rows for r in score090.testposes())
 assert all(row['view'] in range(1,50) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,83))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==984 and len(set(pts))==984
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(90))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing090.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogWind090.cs.txt'),pilotRunner=sha(P/'pilot090.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score090.py'),model=sha(P/'wind090.py'),route=sha(P/'farm090.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'090'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
