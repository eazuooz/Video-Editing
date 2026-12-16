"""096. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot096 as native
import score096
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '이제', 'end': '멈춰볼게요.', 'offset': 0.0},
 3: {'start': '어떻게', 'end': '걸까요?', 'offset': 0.0},
 4: {'start': '제가', 'end': '볼게요.', 'offset': 0.0},
 5: {'start': '아래쪽', 'end': '숨겨도', 'offset': 0.0},
 6: {'start': '두', 'end': '도착해요', 'offset': 0.0},
 8: {'start': '길부터', 'end': '때문이에요.', 'offset': 0.0},
 9: {'start': '그', 'end': '놓아요.', 'offset': 0.0},
 10: {'start': '수레가', 'end': '따라가요', 'offset': 0.0},
 11: {'start': '그럼', 'end': '알죠?', 'offset': 0.0},
 12: {'start': '아래로', 'end': '내려봐요.', 'offset': 0.0},
 13: {'start': '바닥에', 'end': '거예요.', 'offset': 0.0},
 14: {'start': '앞뒤에', 'end': '내려요.', 'offset': 0.0},
 15: {'start': '앞이', 'end': '기울어요.', 'offset': 0.0},
 16: {'start': '두', 'end': '올라가면', 'offset': 0.0},
 17: {'start': '수레도', 'end': '올라가요.', 'offset': 0.0},
 19: {'start': '위에서는', 'end': '미끄러지죠.', 'offset': 0.0},
 20: {'start': '앞을', 'end': '빼먹었네요.', 'offset': 0.0},
 21: {'start': '앞쪽을', 'end': '돌려요.', 'offset': 0.0},
 22: {'start': '이제', 'end': '돌려야겠죠?', 'offset': 0.0},
 23: {'start': '바퀴가', 'end': '않게', 'offset': 0.0},
 24: {'start': '지나온', 'end': '굴려요.', 'offset': 0.0},
 25: {'start': '노란', 'end': '보세요.', 'offset': 0.0},
 26: {'start': '이', 'end': '2m예요.', 'offset': 0.0},
 27: {'start': '그만큼', 'end': '바퀴죠.', 'offset': 0.0},
 29: {'start': '굽은', 'end': '찍고', 'offset': 0.0},
 30: {'start': '꺾임', 'end': '연결해요', 'offset': 0.0},
 31: {'start': '이런', 'end': '해요', 'offset': 0.0},
 32: {'start': '뒷칸은', 'end': '위에', 'offset': 0.0},
 33: {'start': '일정한', 'end': '놓아요', 'offset': 0.0},
 34: {'start': '그런데', 'end': '어떨까요?', 'offset': 0.0},
 35: {'start': '새로', 'end': '무시해버려요', 'offset': 0.0},
 36: {'start': '앞바퀴가', 'end': '들어갔네요.', 'offset': 0.0},
 37: {'start': '바닥', 'end': '적용하면요.', 'offset': 0.0},
 38: {'start': '상자까지', 'end': '올라가죠.', 'offset': 0.0},
 39: {'start': '바퀴는', 'end': '올리고', 'offset': 0.0},
 40: {'start': '짐', 'end': '달아요.', 'offset': 0.0},
 41: {'start': '먼저', 'end': '눌리고', 'offset': 0.0},
 42: {'start': '상자는', 'end': '올라와요.', 'offset': 0.0},
 44: {'start': '뒤쪽', 'end': '나서도', 'offset': 0.0},
 45: {'start': '짐은', 'end': '출렁이죠.', 'offset': 0.0},
 46: {'start': '스프링이', 'end': '때', 'offset': 0.0},
 47: {'start': '반대로', 'end': '줄여요.', 'offset': 0.0},
 48: {'start': '먼저', 'end': '골랐죠', 'offset': 0.0},
 49: {'start': '바퀴는', 'end': '돌렸고요', 'offset': 0.0},
 50: {'start': '순서를', 'end': '어떨까요?', 'offset': 0.0},
 51: {'start': '이번에는', 'end': '개를', 'offset': 0.0},
 52: {'start': '각각', 'end': '볼게요.', 'offset': 0.0},
 53: {'start': '앞이', 'end': '때도', 'offset': 0.0},
 54: {'start': '뒤쪽은', 'end': '남아있죠', 'offset': 0.0},
 55: {'start': '땅과', 'end': '확인해요.', 'offset': 0.0},
 56: {'start': '바닥에서', 'end': '바퀴는', 'offset': 0.0},
 57: {'start': '아무리', 'end': '밀어요.', 'offset': 0.0},
 58: {'start': '바퀴가', 'end': '밀면', 'offset': 0.0},
 59: {'start': '바닥이', 'end': '밀어요', 'offset': 0.0},
 60: {'start': '평지에서', 'end': '볼게요.', 'offset': 0.0},
 61: {'start': '같은', 'end': '출발하는데', 'offset': 0.0},
 62: {'start': '짐을', 'end': '2배죠', 'offset': 0.0},
 63: {'start': '속도를', 'end': '나란해요.', 'offset': 0.0},
 64: {'start': '이번엔', 'end': '밀어요.', 'offset': 0.0},
 65: {'start': '가벼운', 'end': '빨라지죠.', 'offset': 0.0},
 66: {'start': '두', 'end': '세우고', 'offset': 0.0},
 67: {'start': '2초동안', 'end': '밀어볼게요.', 'offset': 0.0},
 68: {'start': '빈', 'end': '때', 'offset': 0.0},
 69: {'start': '질량이', 'end': '가죠', 'offset': 0.0},
 71: {'start': '지나가는', 'end': '필요하다면', 'offset': 0.0},
 72: {'start': '정해둔', 'end': '돼요.', 'offset': 0.0},
 73: {'start': '짐에', 'end': '한다면', 'offset': 0.0},
 74: {'start': '힘과', 'end': '구해요.', 'offset': 0.0},
 75: {'start': '처음', 'end': '이유요?', 'offset': 0.0},
 76: {'start': '점이', 'end': '움직였거든요.', 'offset': 0.0},
}
leads={1: 6, 7: 33, 18: 42, 28: 45, 43: 30, 70: 32}
import timing096 as cadence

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

def packets(n=96):
 assert n==96
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/096-input-v1.json'
 assert sha(framing)=='0fc70477bcc84d0d9ea35dd2930270ec42645476ff64d7d99ed0adefa36976bd'
 scan=Q/'096'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/096.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/30000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==76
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
 return score096.TICKS[i]

def pause(i):
 if i not in score096.TICKS:
  return 0  # Each game window keeps the source length.
 if i==76:
  return 12
 path=Q/'096/blind-cd3df952186b5534ec40/audit.json'
 assert sha(path)=='3c00141adff1e6624c77621645b13151838434870be6c05fd172c1e9c4761342'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score096.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score096.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score096.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3974 and all(r in rows for r in score096.testposes())
 assert all(row['view'] in range(1,44) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,77))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1056 and len(set(pts))==528
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(96))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing096.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCart096.cs.txt'),pilotRunner=sha(P/'pilot096.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score096.py'),model=sha(P/'rail096.py'),route=sha(P/'wagon096.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'096'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
