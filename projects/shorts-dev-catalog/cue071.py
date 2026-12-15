"""071. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot071 as native
import score071
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '위에서', 'end': '같죠?', 'offset': 0.0}, 4: {'start': '카메라를', 'end': '내리면', 'offset': 0.0}, 5: {'start': '두', 'end': '보이죠', 'offset': 0.0}, 6: {'start': '게임은', 'end': '구별할까요?', 'offset': 0.0}, 7: {'start': '이', 'end': '있어요', 'offset': 0.0}, 8: {'start': '첫', 'end': '11개와', 'offset': 0.0}, 9: {'start': '두', 'end': '비교해요', 'offset': 0.0}, 10: {'start': '이렇게', 'end': '66쌍이죠.', 'offset': 0.0}, 11: {'start': '50개면', 'end': '1225쌍입니다.', 'offset': 0.0}, 14: {'start': '먼저', 'end': '볼게요.', 'offset': 0.0}, 15: {'start': '맨', 'end': '하나씩', 'offset': 0.0}, 16: {'start': '앞과', 'end': '그어요.', 'offset': 0.0}, 17: {'start': '위아래까지', 'end': '막으면', 'offset': 0.0}, 18: {'start': '밖을', 'end': '생겨요.', 'offset': 0.0}, 19: {'start': '안쪽', 'end': '돌려볼게요', 'offset': 0.0}, 20: {'start': '바깥선은', 'end': '않아요', 'offset': 0.0}, 21: {'start': '바닥의', 'end': '채로', 'offset': 0.0}, 22: {'start': '짐의', 'end': '따라가죠', 'offset': 0.0}, 23: {'start': '이걸', 'end': '해요.', 'offset': 0.0}, 26: {'start': '상자', 'end': '두고', 'offset': 0.0}, 27: {'start': '왼쪽', 'end': '곳과', 'offset': 0.0}, 28: {'start': '오른쪽', 'end': '봐요.', 'offset': 0.0}, 29: {'start': '두', 'end': '있으면', 'offset': 0.0}, 30: {'start': '다른', 'end': '되죠.', 'offset': 0.0}, 31: {'start': '멀리', 'end': '빼니까', 'offset': 0.0}, 32: {'start': '66쌍', 'end': '남았어요.', 'offset': 0.0}, 33: {'start': '이렇게', 'end': '걸', 'offset': 0.0}, 34: {'start': '브로드', 'end': '부릅니다.', 'offset': 0.0}, 35: {'start': '그럼', 'end': '부딪혔을까요?', 'offset': 0.0}, 36: {'start': '비스듬한', 'end': '보세요.', 'offset': 0.0}, 37: {'start': '바깥', 'end': '있어도', 'offset': 0.0}, 38: {'start': '얇은', 'end': '지나가요', 'offset': 0.0}, 39: {'start': '긴', 'end': '이루도록', 'offset': 0.0}, 40: {'start': '자를', 'end': '놓아볼게요.', 'offset': 0.0}, 41: {'start': '두', 'end': '칠하면', 'offset': 0.0}, 42: {'start': '사이에', 'end': '있죠?', 'offset': 0.0}, 43: {'start': '그래서', 'end': '빠집니다.', 'offset': 0.0}, 44: {'start': '그럼', 'end': '볼까요?', 'offset': 0.0}, 45: {'start': '이', 'end': '앞뒤', 'offset': 0.0}, 46: {'start': '높이까지', 'end': '겹쳐요', 'offset': 0.0}, 47: {'start': '8쌍', 'end': '2쌍이에요.', 'offset': 0.0}, 50: {'start': '공', 'end': '볼게요.', 'offset': 0.0}, 51: {'start': '한쪽은', 'end': '30cm', 'offset': 0.0}, 52: {'start': '다른', 'end': '20cm예요', 'offset': 0.0}, 53: {'start': '두', 'end': '떨어지면', 'offset': 0.0}, 54: {'start': '여기', 'end': '만나요.', 'offset': 0.0}, 55: {'start': '한', 'end': '들어가서', 'offset': 0.0}, 56: {'start': '두', 'end': '45cm면', 'offset': 0.0}, 57: {'start': '5cm만큼', 'end': '거죠', 'offset': 0.0}, 58: {'start': '두', 'end': '방향으로', 'offset': 0.0}, 59: {'start': '그만큼', 'end': '닿아요.', 'offset': 0.0}, 60: {'start': '두', 'end': '방향', 'offset': 0.0}, 61: {'start': '겹친', 'end': '과정이', 'offset': 0.0}, 62: {'start': '바로', 'end': '단계예요.', 'offset': 0.0}, 63: {'start': '이제야', 'end': '생겨요.', 'offset': 0.0}, 66: {'start': '창고', 'end': '감쌌더니', 'offset': 0.0}, 67: {'start': '들어갈', 'end': '막혔어요.', 'offset': 0.0}, 68: {'start': '안에서', 'end': '골라도', 'offset': 0.0}, 69: {'start': '이은', 'end': '볼록하죠.', 'offset': 0.0}, 70: {'start': '입구', 'end': '어떤가요?', 'offset': 0.0}, 71: {'start': '빈', 'end': '지나가죠.', 'offset': 0.0}, 74: {'start': '공이나', 'end': '캡슐처럼', 'offset': 0.0}, 75: {'start': '단순한', 'end': '있어요', 'offset': 0.0}, 76: {'start': '여기선', 'end': '댈게요.', 'offset': 0.0}, 77: {'start': '이제', 'end': '들어가고', 'offset': 0.0}, 78: {'start': '안쪽', 'end': '멈추죠.', 'offset': 0.0}, 79: {'start': '바깥', 'end': '찾고', 'offset': 0.0}, 80: {'start': '벽의', 'end': '결정합니다.', 'offset': 0.0}}
leads={1: 30, 2: 14, 12: 44, 13: 20, 24: 23, 25: 11, 48: 26, 49: 12, 64: 34, 65: 16, 72: 39, 73: 18}
switches={'G1': 109, 'G2': 160, 'G3': 99, 'G4': 165, 'G5': 153, 'G6': 156}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(1000*take['start'])<=p<round(1000*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==1000 and len(pts)==need
 assert all(z-a in (16,17) for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=71):
 assert n==71
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/071-input-v2.json'
 assert sha(framing)=='8dc006468f7d5bb0ad04b3418592041498706f74de4f5ffcad4e19c337ca7f56'
 scan=Q/'071'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/071.json')['events']==read(framing)['studySha']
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
   if not is_game:pad+=max(0,8+span_ticks(i)+round(60*marks[i]["offset"])-count)
   count+=pad
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==80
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
  assert c['edges']['start']<=c['edges']['end']<c['count']
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def span_ticks(i):
 return score071.TICKS[i]

def pause(i):
 return 20 if i in score071.ENDS or i in (7,17,19,29,32,38,42,53,56,60,69,77) else 13

def pose(i,v,total,edges):
 last=score071.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score071.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score071.testposes())
 assert all(row['view'] in range(1,15) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,81))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1674
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(len(list(g))==1 for _,g in groupby(pts)) and pts==sorted(pts)
  assert all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
  assert max(abs((v-pts[0])*60-j*1000) for j,v in enumerate(pts))<500
 actual={key:[q for c in cues if c['shot']==key for q in c['sourcePts']] for key in sorted({c['shot'] for c in cues if 'sourcePts' in c})}
 for name,pts in actual.items():
  assert pts==read(planpath(71))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogWarehouse071.cs.txt'),pilotRunner=sha(P/'pilot071.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score071.py'),model=sha(P/'parcels071.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'071'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
