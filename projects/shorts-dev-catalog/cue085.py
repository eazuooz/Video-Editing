"""085. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot085 as native
import score085
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '직접', 'end': '만들어보죠', 'offset': 0.0},
 3: {'start': '두', 'end': '같고', 'offset': 0.0},
 4: {'start': '똑같이', 'end': '59그루예요.', 'offset': 0.0},
 5: {'start': '여긴', 'end': '빽빽할까요?', 'offset': 0.0},
 6: {'start': '가까이서', 'end': '보니', 'offset': 0.0},
 7: {'start': '한', 'end': '그루죠.', 'offset': 0.0},
 9: {'start': '왼쪽', 'end': '땐', 'offset': 0.0},
 10: {'start': '심을', 'end': '뽑았어요', 'offset': 0.0},
 11: {'start': '바로', 'end': '심었죠.', 'offset': 0.0},
 12: {'start': '여긴', 'end': '몰렸는데', 'offset': 0.0},
 13: {'start': '옆은', 'end': '비어있어요.', 'offset': 0.0},
 14: {'start': '그렇다고', 'end': '맞추면', 'offset': 0.0},
 15: {'start': '숲이', 'end': '같아져요.', 'offset': 0.0},
 17: {'start': '앞이', 'end': '트이죠?', 'offset': 0.0},
 18: {'start': '그럼', 'end': '숲에서는', 'offset': 0.0},
 19: {'start': '이런', 'end': '만들죠?', 'offset': 0.0},
 20: {'start': '여기', 'end': '심어요.', 'offset': 0.0},
 21: {'start': '밑동에', 'end': '묶어요.', 'offset': 0.0},
 22: {'start': '줄', 'end': '1m예요.', 'offset': 0.0},
 23: {'start': '줄을', 'end': '잡고', 'offset': 0.0},
 24: {'start': '원을', 'end': '그려볼게요.', 'offset': 0.0},
 25: {'start': '빨간점은', 'end': '가까워요.', 'offset': 0.0},
 26: {'start': '다른', 'end': '뽑아요.', 'offset': 0.0},
 27: {'start': '이렇게', 'end': '두고', 'offset': 0.0},
 28: {'start': '무작위로', 'end': '방법이', 'offset': 0.0},
 29: {'start': '포화송', 'end': '샘플링이에요.', 'offset': 0.0},
 30: {'start': '그런', 'end': '때까지', 'offset': 0.0},
 31: {'start': '계속', 'end': '될까요?', 'offset': 0.0},
 32: {'start': '처음엔', 'end': '되지만', 'offset': 0.0},
 33: {'start': '나무가', 'end': '늘어나면', 'offset': 0.0},
 34: {'start': '자꾸', 'end': '떨어져요', 'offset': 0.0},
 35: {'start': '이', 'end': '거리를', 'offset': 0.0},
 36: {'start': '하나씩', 'end': '걸려요.', 'offset': 0.0},
 37: {'start': '다시', 'end': '탈락', 'offset': 0.0},
 38: {'start': '언제', 'end': '할까요?', 'offset': 0.0},
 40: {'start': '목록에', 'end': '초록색', 'offset': 0.0},
 41: {'start': '하나를', 'end': '칠해요', 'offset': 0.0},
 42: {'start': '고른', 'end': '빼요.', 'offset': 0.0},
 43: {'start': '바로', 'end': '뻗어가려고', 'offset': 0.0},
 44: {'start': '바깥쪽은', 'end': '잡아요.', 'offset': 0.0},
 45: {'start': '두', 'end': '보세요', 'offset': 0.0},
 46: {'start': '여기서', 'end': '뽑아요.', 'offset': 0.0},
 47: {'start': '처음', 'end': '통과했어요', 'offset': 0.0},
 48: {'start': '옆', 'end': '재볼까요?', 'offset': 0.0},
 49: {'start': '겨우', 'end': '49cm예요.', 'offset': 0.0},
 50: {'start': '여긴', 'end': '탈락이에요.', 'offset': 0.0},
 51: {'start': '가까운', 'end': '찾으려고', 'offset': 0.0},
 52: {'start': '땅을', 'end': '나눠요', 'offset': 0.0},
 53: {'start': '한', 'end': '1m예요.', 'offset': 0.0},
 54: {'start': '칸엔', 'end': '들어가요.', 'offset': 0.24},
 55: {'start': '여기서', 'end': '살펴봐도', 'offset': 0.0},
 56: {'start': '가까운', 'end': '있어요.', 'offset': 0.0},
 57: {'start': '세', 'end': '해도', 'offset': 0.0},
 58: {'start': '1m', 'end': '길어요.', 'offset': 0.0},
 59: {'start': '이번엔', 'end': '나무도', 'offset': 0.0},
 60: {'start': '1미터보다', 'end': '멀어요.', 'offset': 0.0},
 61: {'start': '이곳에', 'end': '심을게요', 'offset': 0.0},
 62: {'start': '목록에도', 'end': '추가해요', 'offset': 0.0},
 63: {'start': '이', 'end': '뽑아봐요.', 'offset': 0.0},
 64: {'start': '그런데', 'end': '주변에선', 'offset': 0.0},
 65: {'start': '30번', 'end': '실패했어요', 'offset': 0.0},
 66: {'start': '나무는', 'end': '두고', 'offset': 0.0},
 67: {'start': '목록에서', 'end': '지워요.', 'offset': 0.0},
 69: {'start': '우리', 'end': '남고', 'offset': 0.0},
 70: {'start': '목록만', 'end': '줄어들어요', 'offset': 0.0},
 71: {'start': '마지막', 'end': '사라지면', 'offset': 0.0},
 72: {'start': '더', 'end': '멈춰요.', 'offset': 0.0},
 73: {'start': '1미터보다', 'end': '쌍', 'offset': 0.0},
 74: {'start': '왼쪽은', 'end': '56쌍.', 'offset': 0.0},
 75: {'start': '오른쪽엔', 'end': '없네요.', 'offset': 0.0},
 77: {'start': '섬에서', 'end': '열면', 'offset': 0.0},
 78: {'start': '물가에', 'end': '자리를', 'offset': 0.0},
 79: {'start': '어떻게', 'end': '정할까요?', 'offset': 0.0},
 80: {'start': '무작위로만', 'end': '뽑으면', 'offset': 0.0},
 81: {'start': '출발부터', 'end': '겹치죠.', 'offset': 0.0},
 82: {'start': '100명', 'end': '두니까', 'offset': 0.0},
 83: {'start': '겹친', 'end': '사라졌죠.', 'offset': 0.0},
 84: {'start': '나무든', 'end': '출발점이든', 'offset': 0.0},
 85: {'start': '개수는', 'end': '그대로였어요.', 'offset': 0.0},
 86: {'start': '최소', 'end': '달라졌어요.', 'offset': 0.0},
}
leads={1: 12, 8: 25, 16: 18, 39: 50, 68: 21, 76: 20}
import timing085 as cadence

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

def packets(n=85):
 assert n==85
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/085-input-v2.json'
 assert sha(framing)=='1ac98f41615a1bc8fcc303bf2d7e66cf34f2b907313de383d825ff133f216375'
 scan=Q/'085'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/085.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==86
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
 return score085.TICKS[i]

def pause(i):
 if i not in score085.TICKS:
  return 0  # Each game window keeps the source length.
 if i==86:
  return 12
 path=Q/'085/blind-3fb1a909c0644b27f474/audit.json'
 assert sha(path)=='4ef46a947d1529872b8328dc14e20f473bbfdbef5c583960237a334bc40856b1'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score085.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score085.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score085.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3296 and all(r in rows for r in score085.testposes())
 assert all(row['view'] in range(1,34) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,87))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==936 and len(set(pts))==936
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(85))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing085.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogGrove085.cs.txt'),pilotRunner=sha(P/'pilot085.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score085.py'),model=sha(P/'orchard085.py'),route=sha(P/'tree085.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'085'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
