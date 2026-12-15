"""065. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot065 as native
import score065
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'end': '볼게요.', 'offset': 0.24, 'start': '동작을'},
 4: {'end': '잡네요.', 'offset': 0.68, 'start': '손이'},
 5: {'end': '찾아볼게요', 'offset': 0.0, 'start': '어디에서'},
 8: {'end': '볼게요.', 'offset': 0.0, 'start': '직접'},
 9: {'end': '30cm예요.', 'offset': 0.0, 'start': '가로대'},
 10: {'end': '잡으려면', 'offset': 0.16, 'start': '손이'},
 11: {'end': '되죠', 'offset': 0.0, 'start': '60cm'},
 12: {'end': '만들어둬요.', 'offset': 0.0, 'start': '이'},
 13: {'end': '바꿔도', 'offset': 0.0, 'start': '나무를'},
 14: {'end': '바꿔도', 'offset': 0.0, 'start': '페인트'},
 15: {'end': '같으면', 'offset': 0.18, 'start': '간격만'},
 16: {'end': '있어요.', 'offset': 0.0, 'start': '이'},
 19: {'end': '두고', 'offset': 0.0, 'start': '사람은'},
 20: {'end': '넓혀보죠.', 'offset': 0.68, 'start': '4cm만'},
 21: {'end': '가요.', 'offset': 0.0, 'start': '손은'},
 22: {'end': '68cm죠.', 'offset': 1.06, 'start': '68cm죠.'},
 23: {'end': '멈춰요.', 'offset': 0.36, 'start': '8cm'},
 24: {'end': '돌려볼게요.', 'offset': 0.0, 'start': '간격을'},
 25: {'end': '세워봐요.', 'offset': 0.36, 'start': '키가'},
 26: {'end': '볼게요.', 'offset': 0.0, 'start': '동작도'},
 27: {'end': '미쳐요.', 'offset': 0.5, 'start': '손이'},
 28: {'end': '어색해져요.', 'offset': 0.0, 'start': '팔을'},
 31: {'end': '장면이에요.', 'offset': 0.26, 'start': '8cm가'},
 32: {'end': '가깝죠?', 'offset': 0.0, 'start': '손이'},
 33: {'end': '칸이죠.', 'offset': 0.28, 'start': '위에'},
 34: {'end': '찍어요.', 'offset': 0.5, 'start': '목표점을'},
 35: {'end': '정했는데', 'offset': 0.0, 'start': '이제'},
 36: {'end': '할까요?', 'offset': 0.0, 'start': '팔꿈치를'},
 37: {'end': '돌리면', 'offset': 0.48, 'start': '어깨와'},
 38: {'end': '정해져요.', 'offset': 0.3, 'start': '위치가'},
 39: {'end': '뒤집어요.', 'offset': 0.34, 'start': '순서를'},
 40: {'end': '정하고', 'offset': 0.0, 'start': '손이'},
 41: {'end': '그대로예요.', 'offset': 0.0, 'start': '위팔과'},
 42: {'end': '구하죠.', 'offset': 0.34, 'start': '어깨와'},
 43: {'end': '해요.', 'offset': 0.0, 'start': '이걸'},
 44: {'end': '그려요.', 'offset': 0.0, 'start': '어깨에서'},
 45: {'end': '그려요.', 'offset': 0.0, 'start': '손목에선'},
 46: {'end': '군데예요.', 'offset': 0.14, 'start': '원이'},
 47: {'end': '오려면', 'offset': 0.0, 'start': '팔꿈치가'},
 48: {'end': '되죠.', 'offset': 0.0, 'start': '아래쪽'},
 49: {'end': '잡아줘요.', 'offset': 0.0, 'start': '발을'},
 52: {'end': '튀어요.', 'offset': 0.38, 'start': '손은'},
 53: {'end': '순간에', 'offset': 0.0, 'start': '한'},
 54: {'end': '움직였어요.', 'offset': 0.3, 'start': '8cm를'},
 55: {'end': '전에', 'offset': 0.0, 'start': '오른쪽은'},
 56: {'end': '정했어요.', 'offset': 0.36, 'start': '잡을'},
 57: {'end': '줄이고', 'offset': 0.0, 'start': '조금씩'},
 58: {'end': '고정해요.', 'offset': 0.0, 'start': '잡은'},
 59: {'end': '사라졌죠?', 'offset': 0.44, 'start': '튀는'},
 60: {'end': '작아지면요', 'offset': 0.34, 'start': '키가'},
 61: {'end': '있죠.', 'offset': 0.68, 'start': '원이'},
 62: {'end': '올리면', 'offset': 0.96, 'start': '몸을'},
 63: {'end': '생겨요.', 'offset': 0.2, 'start': '만나는'},
 66: {'end': '할까요?', 'offset': 0.0, 'start': '빠르게'},
 67: {'end': '벗어나', 'offset': 0.0, 'start': '한'},
 68: {'end': '미끄러지죠.', 'offset': 0.0, 'start': '양쪽'},
 69: {'end': '써요.', 'offset': 0.0, 'start': '이때는'}}
leads={1: 4, 2: 10, 6: 18, 7: 21, 17: 24, 18: 25, 29: 8, 30: 12, 50: 34, 51: 24, 64: 7, 65: 8}
switches={'G1': 141, 'G2': 134, 'G3': 161, 'G4': 158, 'G5': 155, 'G6': 132}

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

def packets(n=65):
 assert n==65
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/065-rig-input.json'
 assert sha(framing)=='99d5a8e8c7e8ced00de3dbc256ebc1a4f0a1764ae523e9b9ed4b17f493a96213'
 scan=Q/'065'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/065.json')['events']==read(framing)['studySha']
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
   if not is_game:pad+=max(0,span_ticks(i)+round(60*marks[i]["offset"])-count)
   count+=pad
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==69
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
  if i in score065.CLOCK:
   start=c['edges']['start']
   assert start+span_ticks(i)<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def span_ticks(i):
 return score065.TICKS[i]

def pause(i):
 return 20 if i in score065.ENDS else 13

def pose(i,v,total,edges):
 last=score065.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=start+dist if i in score065.CLOCK else max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score065.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score065.testposes())
 assert all(row['view'] in range(1,12) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,70))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1770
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
  assert pts==read(planpath(65))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogLadder065.cs.txt'),pilotRunner=sha(P/'pilot065.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score065.py'),model=sha(P/'climb065.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'065'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
