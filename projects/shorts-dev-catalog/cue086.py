"""086. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot086 as native
import score086
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '길도', 'end': '할까요?', 'offset': 0.0},
 3: {'start': '여기', 'end': '있어요.', 'offset': 0.0},
 4: {'start': '도착지는', 'end': '창고예요.', 'offset': 0.0},
 5: {'start': '땅을', 'end': '나눠서', 'offset': 0.0},
 6: {'start': '상하좌우로만', 'end': '갈게요.', 'offset': 0.0},
 7: {'start': '저기', 'end': '창고죠?', 'offset': 0.0},
 8: {'start': '벽에', 'end': '막혔네요.', 'offset': 0.0},
 10: {'start': '이번엔', 'end': '셉니다.', 'offset': 0.0},
 11: {'start': '창고까지', 'end': '0칸', 'offset': 0.0},
 12: {'start': '바로', 'end': '걸음', 'offset': 0.0},
 13: {'start': '그다음은', 'end': '걸음', 'offset': 0.0},
 14: {'start': '벽을', 'end': '않고', 'offset': 0.0},
 15: {'start': '문을', 'end': '퍼져요.', 'offset': 0.0},
 16: {'start': '15칸을', 'end': '해요.', 'offset': 0.0},
 17: {'start': '바로', 'end': '14예요.', 'offset': 0.0},
 18: {'start': '숫자가', 'end': '쪽에', 'offset': 0.0},
 19: {'start': '화살표', 'end': '놓아볼게요.', 'offset': 0.0},
 20: {'start': '나머지', 'end': '그려주고', 'offset': 0.0},
 21: {'start': '창고만', 'end': '비워둬요.', 'offset': 0.0},
 22: {'start': '한', 'end': '볼까요?', 'offset': 0.0},
 23: {'start': '창고는', 'end': '멀어졌는데', 'offset': 0.0},
 24: {'start': '문까지는', 'end': '줄었죠?', 'offset': 0.0},
 25: {'start': '모퉁이를', 'end': '돌아서', 'offset': 0.0},
 26: {'start': '숫자가', 'end': '끝', 'offset': 0.0},
 28: {'start': '한', 'end': '있어요.', 'offset': 0.0},
 29: {'start': '이', 'end': '지도를', 'offset': 0.0},
 30: {'start': 'FlowField라고', 'end': '합니다.', 'offset': 0.0},
 31: {'start': '각자', 'end': '찾으면요.', 'offset': 0.0},
 32: {'start': '첫', 'end': '칸을', 'offset': 0.0},
 33: {'start': '뒤따라온', 'end': '살펴요', 'offset': 0.0},
 34: {'start': '같은', 'end': '세니까', 'offset': 0.0},
 35: {'start': '합쳐서', 'end': '1940번이에요.', 'offset': 0.0},
 36: {'start': '반대로', 'end': '시작하면', 'offset': 0.0},
 37: {'start': '딱', 'end': '봐요.', 'offset': 0.0},
 38: {'start': '그래도', 'end': '때마다', 'offset': 0.0},
 39: {'start': '그', 'end': '해요.', 'offset': 0.0},
 40: {'start': '모두', 'end': '걸음이에요.', 'offset': 0.0},
 42: {'start': '에이지', 'end': '4', 'offset': 0.0},
 43: {'start': '개발팀은', 'end': '재봤을까요?', 'offset': 0.0},
 44: {'start': '기병', 'end': '10명으로', 'offset': 0.0},
 45: {'start': '다시', 'end': '늘렸어요', 'offset': 0.0},
 46: {'start': '1명과', 'end': '비교하면', 'offset': 0.0},
 47: {'start': '지도', 'end': '4배반.', 'offset': 0.0},
 48: {'start': '각자', 'end': '데는', 'offset': 0.0},
 49: {'start': '다', 'end': '70배였어요.', 'offset': 0.0},
 51: {'start': '두', 'end': '몰립니다.', 'offset': 0.0},
 52: {'start': '파란', 'end': '들어가면', 'offset': 0.0},
 53: {'start': '노란', 'end': '기다려요', 'offset': 0.0},
 54: {'start': '방향을', 'end': '일은', 'offset': 0.0},
 55: {'start': '서로', 'end': '일이에요.', 'offset': 0.0},
 56: {'start': '가다가', 'end': '밀리면요.', 'offset': 0.0},
 57: {'start': '원래', 'end': '돌아갈까요?', 'offset': 0.0},
 58: {'start': '옮겨간', 'end': '보세요.', 'offset': 0.0},
 59: {'start': '창고까지', 'end': '이어져요.', 'offset': 0.0},
 60: {'start': '하지만', 'end': '막으면', 'offset': 0.0},
 61: {'start': '예전', 'end': '막혀요.', 'offset': 0.0},
 62: {'start': '다시', 'end': '없죠.', 'offset': 0.0},
 64: {'start': '지도를', 'end': '할까요?', 'offset': 0.0},
 65: {'start': '한', 'end': '남겨볼게요', 'offset': 0.0},
 66: {'start': '창고', 'end': '있다면', 'offset': 0.0},
 67: {'start': '출발한', 'end': '도착점', 'offset': 0.0},
 68: {'start': '딱', 'end': '돼요.', 'offset': 0.0},
 69: {'start': '새', 'end': '만들면', 'offset': 0.0},
 70: {'start': '여전히', 'end': '109칸이에요.', 'offset': 0.0},
 71: {'start': '그래서', 'end': '건', 'offset': 0.0},
 72: {'start': '목적지가', 'end': '같을까?', 'offset': 0.0},
 73: {'start': '모두', 'end': '있나?', 'offset': 0.0},
 74: {'start': '그렇다면', 'end': '장을', 'offset': 0.0},
 75: {'start': '스무드에', 'end': '있죠', 'offset': 0.0},
}
leads={1: 18, 9: 34, 27: 44, 41: 32, 50: 32, 63: 40}
import timing086 as cadence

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

def packets(n=86):
 assert n==86
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/086-input-v3.json'
 assert sha(framing)=='7b548f4d9866e8a80cebb465e0c9c3dd07943e9b11b498baf42bf7c5bb45fcf0'
 scan=Q/'086'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/086.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==75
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
 return score086.TICKS[i]

def pause(i):
 if i not in score086.TICKS:
  return 0  # Each game window keeps the source length.
 if i==75:
  return 12
 path=Q/'086/blind-ca1e89bb9ac4d8f5ecfe/audit.json'
 assert sha(path)=='5531d40df2c4fa67b4c464311cefb358fe2ba3dc7e7fa5a3cb4dbf117423220b'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score086.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score086.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score086.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3501 and all(r in rows for r in score086.testposes())
 assert all(row['view'] in range(1,35) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,76))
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
  source=read(planpath(86))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing086.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogYard086.cs.txt'),pilotRunner=sha(P/'pilot086.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score086.py'),model=sha(P/'field086.py'),route=sha(P/'cart086.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'086'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
