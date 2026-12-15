"""061. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot061 as native
import score061
marks={3: {'start': '미로를', 'end': '닿으면'}, 4: {'start': '그냥', 'end': '될까요?'}, 5: {'start': '그러면', 'end': '가요.'}, 6: {'start': '길이', 'end': '할까요?'}, 7: {'start': '먼저', 'end': '볼게요.'}, 10: {'start': '고전', 'end': '판본에선'}, 11: {'start': '한', 'end': '나누어요'}, 12: {'start': '방을', 'end': '골라요?'}, 13: {'start': '남은', 'end': '정해요'}, 14: {'start': '그', 'end': '골라요.'}, 15: {'start': '방과', 'end': '이어'}, 16: {'start': '여기서', 'end': '내려가려면'}, 17: {'start': '출발할', 'end': '필요하죠'}, 18: {'start': '당시엔', 'end': '그렸어요.'}, 19: {'start': '알파벳은', 'end': '나타내고'}, 20: {'start': '기호로', 'end': '구분했어요.'}, 21: {'start': '그런데', 'end': '보세요.'}, 22: {'start': '방', 'end': '해요'}, 25: {'start': '이런', 'end': '해볼게요.'}, 26: {'start': '방', 'end': '찍어요'}, 27: {'start': '사이에', 'end': '남겨요.'}, 28: {'start': '맨', 'end': '번째예요.'}, 29: {'start': '아직', 'end': '골라요.'}, 30: {'start': '여기선', 'end': '들게요.'}, 31: {'start': '사이의', 'end': '되죠.'}, 32: {'start': '도착한', 'end': '붙여요'}, 33: {'start': '번째부터는', 'end': '번'}, 34: {'start': '왼쪽으로', 'end': '번.'}, 35: {'start': '그런데', 'end': '길이에요.'}, 36: {'start': '왼쪽으로', 'end': '벗어나요.'}, 37: {'start': '나머지', 'end': '갔잖아요.'}, 40: {'start': '아까', 'end': '곳은요'}, 41: {'start': '여기서', 'end': '없어요'}, 42: {'start': '그래서', 'end': '기억해둬요.'}, 43: {'start': '맨', 'end': '돌아가요'}, 44: {'start': '다섯', 'end': '없네요.'}, 45: {'start': '네', 'end': '어떨까요?'}, 48: {'start': '우리', 'end': '되짚어요'}, 49: {'start': '네번째', 'end': '비어있죠?'}, 50: {'start': '그쪽', 'end': '뚫어요.'}, 51: {'start': '아까', 'end': '둬요.'}, 52: {'start': '위로', 'end': '가면'}, 53: {'start': '9곳이', 'end': '이어져요.'}, 54: {'start': '그럼', 'end': '할까요?'}, 55: {'start': '이제', 'end': '돼요'}, 56: {'start': '번호와', 'end': '걷어볼게요.'}, 57: {'start': '통로를', 'end': '8개예요.'}, 58: {'start': '한', 'end': '때마다'}, 59: {'start': '벽을', 'end': '뚫었으니까요.'}, 60: {'start': '같은', 'end': '파볼까요?'}, 61: {'start': '두', 'end': '가요.'}, 62: {'start': '같은', 'end': '달라졌죠?'}, 63: {'start': '로그를', 'end': '하죠'}, 64: {'start': '지도가', 'end': '달라지면'}, 65: {'start': '익숙한', 'end': '해요'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=61):
 assert n==61
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/061-input.json'
 assert sha(framing)=='18d85e0148be17892758e6537f3c2b5ac06c736583efa6403059d31f9e09d903'
 scan=Q/'061'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/061.json')['events']=='bd9f64ae50481ebc54e28678d541a33623fb2a9e9fafbb75b0d377f901f7d57e'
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
   switch={'G1':3.3,'G2':2.0,'G3':3.88,'G4':2.78,'G5':2.12,'G6':4.1}[shot]
   a=min(room-6,max(6,round(60*switch)-ticks[0]));gaps=[a,room-a]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score061.span(i)[1]+late.get(i,0)-count)
   count+=pad
   leads={1:10,2:24,8:14,9:6,23:85,24:10,38:15,39:8,46:7,47:38,66:100,67:13}
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==67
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
  for label,word in marks.get(i,{}).items():
   hits=[w for w in raw['words'] if w['text'].strip()==word]
   assert len(hits)==1,(i,label,word)
   a,b=hits[0]['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  if i in score061.CLOCK:
   start=c['edges']['start']
   assert start+score061.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 10: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 17: 0, 18: 0, 19: 0, 20: 0, 21: 0, 22: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 0, 31: 0, 32: 0, 33: 5, 34: 0, 35: 0, 36: 0, 37: 0, 40: 0, 41: 0, 42: 0, 43: 0, 44: 0, 45: 0, 48: 0, 49: 0, 50: 0, 51: 0, 52: 0, 53: 0, 54: 0, 55: 0, 56: 0, 57: 0, 58: 0, 59: 0, 60: 0, 61: 0, 62: 0, 63: 0, 64: 0, 65: 0}
def pause(i):
 return 20 if i in score061.ENDS else 13

def pose(i,v,total,edges):
 _,last=score061.span(i)
 start=edges['start']
 stop=start+last if i in score061.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score061.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score061.testposes())
 assert all(row['view'] in range(1,10) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,68))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2172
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
  assert pts==read(planpath(61))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogMaze061.cs.txt'),pilotRunner=sha(P/'pilot061.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'maze061.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'061'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
