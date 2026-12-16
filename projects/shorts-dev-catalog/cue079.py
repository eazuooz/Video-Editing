"""079. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot079 as native
import score079
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 3: {'start': '한', 'end': '골라서', 'offset': 0.0},
 4: {'start': '살랑살랑', 'end': '보죠', 'offset': 0.0},
 5: {'start': '위치를', 'end': '적어두면', 'offset': 0.0},
 6: {'start': '매번', 'end': '빠를까요?', 'offset': 0.0},
 7: {'start': '표를', 'end': '찾는데도', 'offset': 0.0},
 8: {'start': '시간이', 'end': '들잖아요.', 'offset': 0.0},
 9: {'start': '직접', 'end': '재봤어요.', 'offset': 0.0},
 12: {'start': '위에서', 'end': '볼게요.', 'offset': 0.0},
 13: {'start': '막대', 'end': '찍어요', 'offset': 0.0},
 14: {'start': '이', 'end': '움직임에서', 'offset': 0.0},
 15: {'start': '가로', 'end': '따요', 'offset': 0.0},
 16: {'start': '종이가', 'end': '따라가면', 'offset': 0.0},
 17: {'start': '오른쪽', 'end': '느리고', 'offset': 0.0},
 18: {'start': '가운데선', 'end': '빨라지죠.', 'offset': 0.0},
 19: {'start': '이', 'end': '구할까요?', 'offset': 0.0},
 20: {'start': '첫째,', 'end': '바퀴를', 'offset': 0.0},
 21: {'start': '1024칸으로', 'end': '나누어요.', 'offset': 0.0},
 22: {'start': '칸마다', 'end': '적죠.', 'offset': 0.0},
 23: {'start': '여기', 'end': '들어오면', 'offset': 0.0},
 24: {'start': '이', 'end': '읽어요.', 'offset': 0.0},
 25: {'start': '이게', 'end': '테이블이에요', 'offset': 0.0},
 26: {'start': '둘째는', 'end': '계산이에요.', 'offset': 0.0},
 27: {'start': '각도의', 'end': '구하죠.', 'offset': 0.0},
 28: {'start': '맨', 'end': '재면', 'offset': 0.0},
 29: {'start': 'sin', 'end': '위치죠', 'offset': 0.0},
 30: {'start': '셋째,', 'end': '볼게요.', 'offset': 0.0},
 31: {'start': '반', 'end': '보면', 'offset': 0.0},
 32: {'start': '양끝은', 'end': '꼭대기죠', 'offset': 0.0},
 33: {'start': '포물선으로', 'end': '연결해요.', 'offset': 0.0},
 34: {'start': '나머지는', 'end': '붙여요', 'offset': 0.0},
 35: {'start': '세', 'end': '보면', 'offset': 0.0},
 36: {'start': '출발은', 'end': '맞아요.', 'offset': 0.0},
 37: {'start': '조금', 'end': '돌면', 'offset': 0.0},
 38: {'start': '분홍색이', 'end': '가요.', 'offset': 0.0},
 39: {'start': '꼭대기에서', 'end': '만나도', 'offset': 0.0},
 40: {'start': '그', 'end': '벌어져요.', 'offset': 0.0},
 41: {'start': '표는', 'end': '어떨까요?', 'offset': 0.0},
 42: {'start': '한', 'end': '안에서도', 'offset': 0.0},
 43: {'start': '싸인은', 'end': '바뀌는데', 'offset': 0.0},
 44: {'start': '표는', 'end': '줘요.', 'offset': 0.0},
 45: {'start': '이', 'end': '재볼게요.', 'offset': 0.0},
 48: {'start': '한', 'end': '45장씩', 'offset': 0.0},
 49: {'start': '55줄이에요.', 'end': '55줄이에요.', 'offset': 0.0},
 50: {'start': '모두', 'end': '2475장입니다.', 'offset': 0.0},
 51: {'start': '한쪽으로', 'end': '않도록', 'offset': 0.0},
 52: {'start': '출발', 'end': '했죠', 'offset': 0.0},
 53: {'start': '세', 'end': '땐', 'offset': 0.0},
 54: {'start': '그', 'end': '썼고요.', 'offset': 0.0},
 55: {'start': '화면', 'end': '계산해', 'offset': 0.0},
 56: {'start': '한', 'end': '구했어요.', 'offset': 0.0},
 57: {'start': '그리는', 'end': '빼고', 'offset': 0.0},
 58: {'start': '가로', 'end': '구했어요.', 'offset': 0.0},
 61: {'start': '표가', 'end': '있으면', 'offset': 0.0},
 62: {'start': '바로', 'end': '보지만', 'offset': 0.0},
 63: {'start': '책장에', 'end': '있다면', 'offset': 0.0},
 64: {'start': '가지러', 'end': '해요', 'offset': 0.0},
 65: {'start': '컴퓨터도', 'end': '값을', 'offset': 0.0},
 66: {'start': '가까이', 'end': '둬요.', 'offset': 0.0},
 67: {'start': '여기가', 'end': '캐시예요.', 'offset': 0.0},
 68: {'start': '없으면', 'end': '하죠.', 'offset': 0.0},
 69: {'start': '먼저', 'end': '쓰고', 'offset': 0.0},
 70: {'start': '이번엔', 'end': '복사해서', 'offset': 0.0},
 71: {'start': '한', 'end': '나눴어요.', 'offset': 0.0},
 72: {'start': '읽는', 'end': '섞었죠', 'offset': 0.0},
 73: {'start': '31번을', 'end': '재고', 'offset': 0.0},
 74: {'start': '줄을', 'end': '세웠어요.', 'offset': 0.0},
 75: {'start': '표의', 'end': '6마이크로초.', 'offset': 0.0},
 76: {'start': '100만분의', 'end': '1초를', 'offset': 0.0},
 77: {'start': '1마이크로초라고', 'end': '해요.', 'offset': 0.0},
 78: {'start': '포물선은', 'end': '36', 'offset': 0.0},
 79: {'start': '싸인', 'end': '54예요.', 'offset': 0.0},
 80: {'start': '이번엔', 'end': '흩어볼게요.', 'offset': 0.0},
 81: {'start': '이번엔', 'end': '7마이크로초에요.', 'offset': 0.0},
 82: {'start': '여전히', 'end': '1등이죠.', 'offset': 0.0},
 83: {'start': '참고한', 'end': '실험에선', 'offset': 0.0},
 84: {'start': '간단한', 'end': '이겼는데요', 'offset': 0.0},
 85: {'start': '표에', 'end': '해요', 'offset': 0.0},
 86: {'start': '캐시에', 'end': '횟수는', 'offset': 0.0},
 87: {'start': '따로', 'end': '않았어요.', 'offset': 0.0},
 88: {'start': '게임도', 'end': '빨라질까요?', 'offset': 0.0},
 89: {'start': '1초에', 'end': '그리려면', 'offset': 0.0},
 90: {'start': '한', 'end': '17000마이크로초예요.', 'offset': 0.0},
 91: {'start': '사인도', 'end': '에요', 'offset': 0.0},
 92: {'start': '1', 'end': '돼요.', 'offset': 0.0},
 93: {'start': '그림도', 'end': '하죠.', 'offset': 0.0},
 96: {'start': '짧은', 'end': '어떨까요?', 'offset': 0.0},
 97: {'start': '종이를', 'end': '좌우로', 'offset': 0.0},
 98: {'start': '120픽셀씩', 'end': '흔들었어요', 'offset': 0.0},
 99: {'start': '사인과', 'end': '순간', 'offset': 0.0},
 100: {'start': '표는', 'end': '미만.', 'offset': 0.0},
 101: {'start': '포물선은', 'end': '7픽셀', 'offset': 0.0},
 104: {'start': '제', 'end': '종이라면', 'offset': 0.0},
 105: {'start': '표', 'end': '쓸래요.', 'offset': 0.0},
 106: {'start': '가장', 'end': '빨랐고', 'offset': 0.0},
 107: {'start': '차이도', 'end': '안쪽이니까요.', 'offset': 0.0},
 108: {'start': '더', 'end': '한다면', 'offset': 0.0},
 109: {'start': '직접', 'end': '구할래요.', 'offset': 0.0},
 110: {'start': '오차와', 'end': '속도', 'offset': 0.0},
 111: {'start': '둘을', 'end': '보세요', 'offset': 0.0},
}
leads={1: 18, 2: 12, 10: 22, 11: 14, 46: 42, 47: 26, 59: 32, 60: 14, 94: 24, 95: 23, 102: 25, 103: 27}
switches={'G1': 167, 'G2': 118, 'G3': 140, 'G4': 155, 'G5': 117, 'G6': 129}
import frames079 as cadence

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

def packets(n=79):
 assert n==79
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/079-input-v2.json'
 assert sha(framing)=='9d38cdf21ada0a40bc7391169c858c8044f351d4194bf2d798915c9eac2675e2'
 scan=Q/'079'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/079.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==111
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
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def span_ticks(i):
 return score079.TICKS[i]

def pause(i):
 if i not in score079.TICKS:
  return 0  # The two cues share their original game window, below.
 if i==111:
  return 12
 path=Q/'079/blind-1e25482e1e327f57683b/audit.json'
 assert sha(path)=='2e19ec6c7f56fdb8a9fdf744063eb57209ecaba06523d7bc85463b883bcb0525'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score079.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score079.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score079.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score079.testposes())
 assert all(row['view'] in range(1,28) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,112))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1616 and len(set(pts))==1616
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(79))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames079.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogPaper079.cs.txt'),pilotRunner=sha(P/'pilot079.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score079.py'),model=sha(P/'paper079.py'),route=sha(P/'snackmesh078.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'079'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
