"""083. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot083 as native
import score083
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '보석도', 'end': '모으되', 'offset': 0.0},
 3: {'start': '가는', 'end': '하려면요.', 'offset': 0.0},
 4: {'start': '보석', 'end': '날려볼게요.', 'offset': 0.0},
 5: {'start': '같은', 'end': '보내면', 'offset': 0.0},
 6: {'start': '보석이', 'end': '보여요.', 'offset': 0.0},
 7: {'start': '길을', 'end': '할까요?', 'offset': 0.0},
 8: {'start': '점', 'end': '돼요.', 'offset': 0.0},
 10: {'start': '우리', 'end': '상자에서', 'offset': 0.0},
 11: {'start': '이', 'end': '보내죠.', 'offset': 0.0},
 12: {'start': '양끝은', 'end': '고정해요', 'offset': 0.0},
 13: {'start': '가운데', 'end': '올려요.', 'offset': 0.0},
 14: {'start': '선을', 'end': '손잡이에요', 'offset': 0.0},
 15: {'start': '여길', 'end': '없죠.', 'offset': 0.0},
 16: {'start': '그럼', 'end': '지날까요?', 'offset': 0.0},
 17: {'start': '절반부터', 'end': '볼게요.', 'offset': 0.0},
 18: {'start': '옆에', 'end': '이으면', 'offset': 0.0},
 19: {'start': '선이', 'end': '생겨요.', 'offset': 0.0},
 20: {'start': '각각', 'end': '절반에', 'offset': 0.0},
 21: {'start': '파란', 'end': '찍어보죠.', 'offset': 0.0},
 22: {'start': '점이', 'end': '줄었죠?', 'offset': 0.0},
 23: {'start': '절반보다', 'end': '가볼까요?', 'offset': 0.0},
 24: {'start': '처음부터', 'end': '%', 'offset': 0.0},
 25: {'start': '첫', 'end': '위로', 'offset': 0.0},
 26: {'start': '그', 'end': '오른쪽으로', 'offset': 0.0},
 27: {'start': '마지막은', 'end': '가요.', 'offset': 0.0},
 28: {'start': '선의', 'end': '2배라면', 'offset': 0.0},
 29: {'start': '가는', 'end': '2배죠.', 'offset': 0.0},
 31: {'start': '파란', 'end': '있고', 'offset': 0.0},
 32: {'start': '기울어진', 'end': '선에서도', 'offset': 0.0},
 33: {'start': '똑같이', 'end': '%', 'offset': 0.0},
 34: {'start': '초록', 'end': '둘남아요.', 'offset': 0.0},
 35: {'start': '이', 'end': '이으면', 'offset': 0.0},
 36: {'start': '이젠', 'end': '하나죠.', 'offset': 0.0},
 37: {'start': '같은', 'end': '더', 'offset': 0.0},
 38: {'start': '마지막', 'end': '금빛점이', 'offset': 0.0},
 39: {'start': '바로', 'end': '위치예요.', 'offset': 0.0},
 40: {'start': '손잡이보다', 'end': '있죠?', 'offset': 0.0},
 42: {'start': '우린', 'end': '바꿔서', 'offset': 0.0},
 43: {'start': '보석을', 'end': '움직일게요.', 'offset': 0.0},
 44: {'start': '비율을', 'end': '돌리면', 'offset': 0.0},
 45: {'start': '상자에서', 'end': '출발해서', 'offset': 0.0},
 46: {'start': '100', 'end': '순간', 'offset': 0.0},
 47: {'start': '주머니에', 'end': '닿아요', 'offset': 0.0},
 48: {'start': '시간을', 'end': '나눠도', 'offset': 0.0},
 49: {'start': '가운데', 'end': '넓죠?', 'offset': 0.0},
 50: {'start': '속력까지', 'end': '않아요', 'offset': 0.0},
 51: {'start': '4점을', 'end': '줄이는', 'offset': 0.0},
 52: {'start': '이', 'end': '방법을', 'offset': 0.0},
 53: {'start': '드', 'end': '해요.', 'offset': 0.0},
 54: {'start': '그렇게', 'end': '자리를', 'offset': 0.0},
 55: {'start': '쭉', 'end': '선이', 'offset': 0.0},
 56: {'start': '배지어', 'end': '곡선이에요', 'offset': 0.0},
 58: {'start': '새', 'end': '보려면', 'offset': 0.0},
 59: {'start': '두', 'end': '옮겨보죠.', 'offset': 0.0},
 60: {'start': '높게', 'end': '낮게', 'offset': 0.46},
 61: {'start': '위에서', 'end': '옆으로도', 'offset': 0.0},
 62: {'start': '세', 'end': '나뉘어요.', 'offset': 0.0},
 63: {'start': '출발할', 'end': '번만', 'offset': 0.0},
 64: {'start': '두', 'end': '골라요.', 'offset': 0.0},
 65: {'start': '중간에', 'end': '튀어요', 'offset': 0.0},
 67: {'start': '이젠', 'end': '보이죠?', 'offset': 0.0},
 68: {'start': '같은', 'end': '출발해도', 'offset': 0.0},
 69: {'start': '가는', 'end': '달라졌어요', 'offset': 0.0},
 70: {'start': '끝점은', 'end': '그대로니까', 'offset': 0.0},
 71: {'start': '모두', 'end': '들어가요', 'offset': 0.0},
}
leads={1: 18, 9: 32, 30: 41, 41: 32, 57: 31, 66: 26}
import timing083 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(12800*take['start'])<=p<round(12800*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==12800 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=83):
 assert n==83
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/083-input-v3.json'
 assert sha(framing)=='9e3b1e3a51c0849c57032534079a88ae048cca74042d5104957ad9fad445c57f'
 scan=Q/'083'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/083.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/12800')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==71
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
 return score083.TICKS[i]

def pause(i):
 if i not in score083.TICKS:
  return 0  # Each game window keeps the source length.
 if i==71:
  return 12
 path=Q/'083/blind-3e6980a454adaffe2490/audit.json'
 assert sha(path)=='7a77777e118af34278559c58e542ac249ce94372de2fe3ebb3df908960d9ddd3'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score083.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score083.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score083.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2829 and all(r in rows for r in score083.testposes())
 assert all(row['view'] in range(1,24) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,72))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==816 and len(set(pts))==340
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(83))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing083.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogGems083.cs.txt'),pilotRunner=sha(P/'pilot083.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score083.py'),model=sha(P/'gems083.py'),route=sha(P/'pouch083.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'083'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
