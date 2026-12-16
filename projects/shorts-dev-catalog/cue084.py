"""084. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot084 as native
import score084
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '브레이드에선', 'end': '되감고', 'offset': 0.0},
 3: {'start': '다시', 'end': '있죠.', 'offset': 0.0},
 4: {'start': '그런데', 'end': '틀면', 'offset': 0.0},
 5: {'start': '점프를', 'end': '있을까요?', 'offset': 0.0},
 6: {'start': '공', 'end': '볼게요.', 'offset': 0.0},
 7: {'start': '공의', 'end': '닿으면', 'offset': 0.0},
 8: {'start': '저', 'end': '열려요.', 'offset': 0.0},
 10: {'start': '이', 'end': '보세요.', 'offset': 0.0},
 11: {'start': '공이', 'end': '때', 'offset': 0.0},
 12: {'start': '뭐가', 'end': '다를까요?', 'offset': 0.0},
 13: {'start': '높이만', 'end': '똑같지만', 'offset': 0.0},
 14: {'start': '속도', 'end': '보세요.', 'offset': 0.0},
 15: {'start': '위로', 'end': '가죠', 'offset': 0.4},
 16: {'start': '공의', 'end': '속도를', 'offset': 0.0},
 17: {'start': '고리에', 'end': '시각과', 'offset': 0.0},
 18: {'start': '묶어서', 'end': '적을게요.', 'offset': 0.0},
 19: {'start': '기록을', 'end': '따라가면', 'offset': 0.0},
 20: {'start': '열렸던', 'end': '닫혀요.', 'offset': 0.0},
 21: {'start': '그런데', 'end': '60번씩', 'offset': 0.0},
 22: {'start': '전부', 'end': '적으면', 'offset': 0.0},
 23: {'start': '기록이', 'end': '쌓여요.', 'offset': 0.0},
 24: {'start': '점프', 'end': '기록하면요.', 'offset': 0.0},
 25: {'start': '처음', 'end': '같다면', 'offset': 0.0},
 26: {'start': '결과도', 'end': '같아요.', 'offset': 0.0},
 27: {'start': '그런데', 'end': '업데이트로', 'offset': 0.0},
 28: {'start': '점프가', 'end': '약해졌다면요?', 'offset': 0.0},
 29: {'start': '똑같이', 'end': '눌렀는데', 'offset': 0.0},
 30: {'start': '고리에', 'end': '닿아요.', 'offset': 0.0},
 31: {'start': '문도', 'end': '있죠.', 'offset': 0.0},
 33: {'start': '공이', 'end': '동안', 'offset': 0.0},
 34: {'start': '이', 'end': '남겨볼게요', 'offset': 0.0},
 35: {'start': '둘을', 'end': '이어보면', 'offset': 0.0},
 36: {'start': '둥근', 'end': '지나가요', 'offset': 0.0},
 37: {'start': '원래는', 'end': '휘어서', 'offset': 0.0},
 38: {'start': '공이', 'end': '있었죠.', 'offset': 0.0},
 39: {'start': '직선은', 'end': '놓쳐요.', 'offset': 0.0},
 40: {'start': '결국', 'end': '남죠.', 'offset': 0.0},
 42: {'start': '문이', 'end': '중이라면', 'offset': 0.0},
 43: {'start': '그', 'end': '해요.', 'offset': 0.0},
 44: {'start': '그럼', 'end': '있을까요?', 'offset': 0.0},
 45: {'start': '돌기둥은', 'end': '있죠', 'offset': 0.0},
 46: {'start': '처음에', 'end': '두면', 'offset': 0.0},
 47: {'start': '또', 'end': '없죠.', 'offset': 0.0},
 48: {'start': '고리에서', 'end': '불꽃은요?', 'offset': 0.0},
 49: {'start': '12개를', 'end': '할까요?', 'offset': 0.0},
 50: {'start': '방향과', 'end': '계산을', 'offset': 0.0},
 51: {'start': '같은', 'end': '시작해요', 'offset': 0.0},
 52: {'start': '그', 'end': '알면', 'offset': 0.0},
 53: {'start': '같은', 'end': '있어요', 'offset': 0.0},
 55: {'start': '브레이드도', 'end': '정해놓고', 'offset': 0.0},
 56: {'start': '거기서', 'end': '기록했어요.', 'offset': 0.0},
 57: {'start': '우리', 'end': '번씩', 'offset': 0.0},
 58: {'start': '값을', 'end': '저장해요.', 'offset': 0.0},
 59: {'start': '그', 'end': '아니라', 'offset': 0.0},
 60: {'start': '기준이', 'end': '비교해요.', 'offset': 0.0},
 61: {'start': '옆으로', 'end': '같고', 'offset': 0.0},
 62: {'start': '높이는', 'end': '달라졌죠?', 'offset': 0.0},
 63: {'start': '달라진', 'end': '적어요.', 'offset': 0.0},
 64: {'start': '돌아갈', 'end': '꺼내', 'offset': 0.0},
 65: {'start': '달라진', 'end': '채워요.', 'offset': 0.0},
 66: {'start': '공이', 'end': '놓죠.', 'offset': 0.0},
 67: {'start': '그', 'end': '그대로죠.', 'offset': 0.0},
 68: {'start': '기록을', 'end': '넣어도', 'offset': 0.0},
 69: {'start': '이', 'end': '크기가', 'offset': 0.0},
 70: {'start': '4분의', 'end': '줄었어요', 'offset': 0.0},
 71: {'start': '브레이드는', 'end': '어땠을까요?', 'offset': 0.0},
 72: {'start': '게임', 'end': '따르면', 'offset': 0.0},
 73: {'start': '엑스박스', 'end': '360에서는', 'offset': 0.0},
 74: {'start': '약', 'end': '40메가바이트로', 'offset': 0.0},
 75: {'start': '짧게는', 'end': '30분', 'offset': 0.0},
 76: {'start': '길면', 'end': '기록했어요.', 'offset': 0.0},
 77: {'start': '기록할', 'end': '많을수록', 'offset': 0.0},
 78: {'start': '더', 'end': '차니까요.', 'offset': 0.0},
 80: {'start': '다시', 'end': '돌려서', 'offset': 0.0},
 81: {'start': '이번에는', 'end': '뛰어보죠.', 'offset': 0.0},
 82: {'start': '문이', 'end': '남죠', 'offset': 0.0},
 83: {'start': '그', 'end': '되살렸으니까', 'offset': 0.0},
 84: {'start': '다른', 'end': '있어요', 'offset': 0.0},
}
leads={1: 12, 9: 30, 32: 19, 41: 15, 54: 12, 79: 72}
import timing084 as cadence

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

def packets(n=84):
 assert n==84
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/084-input-v2.json'
 assert sha(framing)=='54c1ec06b5440fbc6073b772b4625be63b56aaf7e274efd55c12d44fe80e6f6e'
 scan=Q/'084'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/084.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==84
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
 return score084.TICKS[i]

def pause(i):
 if i not in score084.TICKS:
  return 0  # Each game window keeps the source length.
 if i==84:
  return 12
 path=Q/'084/blind-d97bdf0086795b463559/audit.json'
 assert sha(path)=='9ca00268cc81a143a15e6cef9beaf34f75dd2f13a7b31c84952ada491ea77c6f'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score084.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score084.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score084.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3870 and all(r in rows for r in score084.testposes())
 assert all(row['view'] in range(1,33) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,85))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==864 and len(set(pts))==864
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(84))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing084.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogRewind084.cs.txt'),pilotRunner=sha(P/'pilot084.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score084.py'),model=sha(P/'rebound084.py'),route=sha(P/'rewind084.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'084'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
