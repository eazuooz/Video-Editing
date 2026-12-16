"""080. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot080 as native
import score080
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 3: {'start': '이런', 'end': '노리고', 'offset': 0.0},
 4: {'start': '작은', 'end': '달았죠.', 'offset': 0.0},
 5: {'start': '어라', 'end': '앞서가네요?', 'offset': 0.0},
 6: {'start': '같은', 'end': '쓰는데도', 'offset': 0.0},
 7: {'start': '왜', 'end': '어긋날까요?', 'offset': 0.0},
 8: {'start': '답은', 'end': '있어요.', 'offset': 0.0},
 11: {'start': '우리', 'end': '시작하죠', 'offset': 0.0},
 12: {'start': '물', 'end': '찍고', 'offset': 0.0},
 13: {'start': '시계를', 'end': '돌려볼게요.', 'offset': 0.0},
 14: {'start': '시간에', 'end': '만큼', 'offset': 0.26},
 15: {'start': '높이면', 'end': '되죠', 'offset': 0.0},
 16: {'start': '분홍선을', 'end': '보세요.', 'offset': 0.0},
 17: {'start': '꼭대기로', 'end': '느려지죠?', 'offset': 0.0},
 18: {'start': '그래서', 'end': '먼저', 'offset': 0.0},
 19: {'start': '움직임을', 'end': '그렸어요.', 'offset': 0.0},
 20: {'start': '가로는', 'end': '시간', 'offset': 0.0},
 21: {'start': '세로는', 'end': '높이예요.', 'offset': 0.0},
 22: {'start': '2초가', 'end': '되면', 'offset': 0.0},
 23: {'start': '3m를', 'end': '찍고', 'offset': 0.0},
 24: {'start': '다시', 'end': '돌아와요.', 'offset': 0.0},
 25: {'start': '꼭대기는', 'end': '둥글게요.', 'offset': 0.0},
 26: {'start': '매번', 'end': '대신', 'offset': 0.0},
 27: {'start': '1초', 'end': '간격으로', 'offset': 0.0},
 28: {'start': '높이를', 'end': '적어뒀어요.', 'offset': 0.0},
 29: {'start': '1초에', 'end': '1미터', 'offset': 0.0},
 30: {'start': '2초에', 'end': '3미터', 'offset': 0.0},
 31: {'start': '그런데', 'end': '.5초는', 'offset': 0.0},
 32: {'start': '표에', 'end': '없네요.', 'offset': 0.0},
 35: {'start': '바로', 'end': '보면', 'offset': 0.0},
 36: {'start': '1m에서', 'end': '멈췄다가', 'offset': 0.0},
 37: {'start': '갑자기', 'end': '튀어요.', 'offset': 0.0},
 38: {'start': '불빛이', 'end': '그랬어요', 'offset': 0.0},
 39: {'start': '물은', 'end': '올랐는데', 'offset': 0.0},
 40: {'start': '빛은', 'end': '멈춰있죠.', 'offset': 0.0},
 41: {'start': '그럼', 'end': '이으면요?', 'offset': 0.0},
 42: {'start': '시각은', 'end': '중간이니', 'offset': 0.0},
 43: {'start': '높이도', 'end': '가볼게요.', 'offset': 0.0},
 44: {'start': '처음', 'end': '1m.', 'offset': 0.0},
 45: {'start': '높이', 'end': '2m죠.', 'offset': 0.0},
 46: {'start': '그', 'end': '더하면', 'offset': 0.0},
 47: {'start': '이', 'end': '되죠.', 'offset': 0.0},
 48: {'start': '4분의', 'end': '지났다면', 'offset': 0.0},
 49: {'start': '4분의', 'end': '올라가요.', 'offset': 0.0},
 50: {'start': '선형보관이라고', 'end': '불러요.', 'offset': 0.0},
 53: {'start': '두', 'end': '이으면', 'offset': 0.0},
 54: {'start': '반듯한', 'end': '생기죠?', 'offset': 0.0},
 55: {'start': '물은', 'end': '움직였어요.', 'offset': 0.0},
 56: {'start': '처음에', 'end': '곡선을', 'offset': 0.0},
 57: {'start': '다시', 'end': '볼게요.', 'offset': 0.0},
 58: {'start': '점에선', 'end': '겹치지만', 'offset': 0.0},
 59: {'start': '중간은', 'end': '벌어지죠?', 'offset': 0.0},
 60: {'start': '다시', 'end': '.5초예요.', 'offset': 0.0},
 61: {'start': '원래', 'end': '높이는', 'offset': 0.0},
 62: {'start': '2', 'end': '였어요.', 'offset': 0.0},
 63: {'start': '자보다', 'end': '높죠', 'offset': 0.0},
 64: {'start': '둥근', 'end': '하나로', 'offset': 0.0},
 65: {'start': '잘라버렸거든요.', 'end': '잘라버렸거든요.', 'offset': 0.0},
 66: {'start': '짧은', 'end': '써볼까요?', 'offset': 0.0},
 67: {'start': '1초를', 'end': '나눠', 'offset': 0.0},
 68: {'start': '원래', 'end': '다시', 'offset': 0.0},
 69: {'start': '점을', 'end': '찍어요.', 'offset': 0.0},
 70: {'start': '양', 'end': '세면', 'offset': 0.0},
 71: {'start': '5줄이', 'end': '돼요.', 'offset': 0.0},
 72: {'start': '이젠', 'end': '.5초도', 'offset': 0.0},
 73: {'start': '표에', 'end': '있네요.', 'offset': 0.0},
 74: {'start': '여기선', 'end': '없는데', 'offset': 0.0},
 75: {'start': '다른데도', 'end': '그럴까요?', 'offset': 0.0},
 76: {'start': '처음부터', 'end': '4초까지', 'offset': 0.0},
 77: {'start': '초마다', 'end': '비교했어요.', 'offset': 0.0},
 78: {'start': '가장', 'end': '차이가', 'offset': 0.0},
 79: {'start': '약', 'end': '30cm에서', 'offset': 0.0},
 80: {'start': '5cm', 'end': '줄었죠', 'offset': 0.0},
 83: {'start': '우리도', 'end': '켜볼게요.', 'offset': 0.0},
 84: {'start': '물줄기와', 'end': '조명이', 'offset': 0.0},
 85: {'start': '높이', 'end': '써요', 'offset': 0.0},
 86: {'start': '1', 'end': '되자', 'offset': 0.0},
 87: {'start': '높이는', 'end': '.25m', 'offset': 0.0},
 88: {'start': '내려와도', 'end': '나란하죠.', 'offset': 0.0},
 91: {'start': '물이', 'end': '내려오다.', 'offset': 0.0},
 92: {'start': '정확히', 'end': '돌아오면', 'offset': 0.0},
 93: {'start': '가장자리도', 'end': '빛나요', 'offset': 0.0},
 94: {'start': '점', 'end': '좁혀서', 'offset': 0.0},
 95: {'start': '오차가', 'end': '줄었고', 'offset': 0.0},
 96: {'start': '같은', 'end': '쓰니까', 'offset': 0.0},
 97: {'start': '불빛도', 'end': '맞죠?', 'offset': 0.0},
}
leads={1: 12, 2: 9, 9: 17, 10: 13, 33: 30, 34: 23, 51: 16, 52: 13, 81: 18, 82: 14, 89: 23, 90: 18}
switches={'G1': 123, 'G2': 128, 'G3': 111, 'G4': 101, 'G5': 113, 'G6': 139}
import frames080 as cadence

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

def packets(n=80):
 assert n==80
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/080-input-v2.json'
 assert sha(framing)=='370cf740cdf15597b7c9bf472a9ad9080c6eddf8c6dd5995a7f6b42490099187'
 scan=Q/'080'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/080.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==97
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
 return score080.TICKS[i]

def pause(i):
 if i not in score080.TICKS:
  return 0  # The two cues share their original game window, below.
 if i==97:
  return 12
 path=Q/'080/blind-63bb618d5de05e554c21/audit.json'
 assert sha(path)=='5c73602932e006a1cb285fb88ddd007c77c4eb9b30db78dcfe04d6741454f649'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score080.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score080.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score080.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score080.testposes())
 assert all(row['view'] in range(1,26) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,98))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1407 and len(set(pts))==1407
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(80))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames080.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogFountain080.cs.txt'),pilotRunner=sha(P/'pilot080.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score080.py'),model=sha(P/'show080.py'),route=sha(P/'snackmesh078.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'080'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
