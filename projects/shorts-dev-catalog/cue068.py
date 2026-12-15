"""068. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot068 as native
import score068
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={3: {'start': '여기는', 'end': '축제장이에요.', 'offset': 0.0}, 4: {'start': '풍선', 'end': '중에서', 'offset': 0.0}, 5: {'start': '8개만', 'end': '됩니다.', 'offset': 0.0}, 6: {'start': '동전으로', 'end': '정해볼까요?', 'offset': 0.0}, 9: {'start': '축제장에서도', 'end': '빠집니다.', 'offset': 0.0}, 10: {'start': '먼저', 'end': '볼까요?', 'offset': 0.0}, 11: {'start': '풍선마다', 'end': '달고', 'offset': 0.0}, 12: {'start': '한', 'end': '적어요.', 'offset': 0.0}, 13: {'start': '6번', 'end': '빠지면', 'offset': 0.0}, 14: {'start': '명단', 'end': '생기죠.', 'offset': 0.0}, 15: {'start': '뒤를', 'end': '없어요.', 'offset': 0.0}, 16: {'start': '순서가', 'end': '때는', 'offset': 0.0}, 17: {'start': '끝', 'end': '돼요.', 'offset': 0.28}, 18: {'start': '여섯째', 'end': '있죠.', 'offset': 0.0}, 19: {'start': '풍선', 'end': '그대로에요.', 'offset': 0.0}, 20: {'start': '15개는', 'end': '나누죠', 'offset': 0.0}, 21: {'start': '하나를', 'end': '받을게요.', 'offset': 0.32}, 22: {'start': '여기서', 'end': '확정할게요.', 'offset': 0.0}, 25: {'start': '동전을', 'end': '던져요.', 'offset': 0.2}, 26: {'start': '앞면이면', 'end': '켭니다.', 'offset': 0.0}, 27: {'start': '한', 'end': '반반이죠.', 'offset': 0.0}, 28: {'start': '9개나', 'end': '켜졌어요.', 'offset': 0.32}, 29: {'start': '방금', 'end': '나왔다고', 'offset': 0.0}, 30: {'start': '다음에', 'end': '나올까요?', 'offset': 0.0}, 31: {'start': '아뇨,', 'end': '반반이에요.', 'offset': 0.0}, 32: {'start': '4096개로', 'end': '해볼게요', 'offset': 0.0}, 33: {'start': '2037개가', 'end': '켜졌어요.', 'offset': 0.44}, 34: {'start': '딱', 'end': '모자라죠', 'offset': 0.0}, 37: {'start': '명단을', 'end': '돼요.', 'offset': 0.0}, 38: {'start': '맨', 'end': '차례로', 'offset': 0.0}, 39: {'start': '남은', 'end': '골라서', 'offset': 0.0}, 40: {'start': '서로', 'end': '식이죠.', 'offset': 0.0}, 41: {'start': '이', 'end': '정답이에요', 'offset': 0.0}, 42: {'start': '풍선을', 'end': '늘렸더니', 'offset': 0.0}, 43: {'start': '자리를', 'end': '바꿨어요.', 'offset': 0.0}, 44: {'start': '흰선', 'end': '끝내면', 'offset': 0.0}, 45: {'start': '다음', 'end': '나오겠죠', 'offset': 0.0}, 46: {'start': '뒤에서', 'end': '섞어둘까요?', 'offset': 0.0}, 47: {'start': '두', 'end': '바뀌죠.', 'offset': 0.0}, 50: {'start': '명단의', 'end': '매겨볼게요.', 'offset': 0.0}, 51: {'start': '16칸을', 'end': '접어서', 'offset': 0.0}, 52: {'start': '행도', 'end': '세요.', 'offset': 0.0}, 53: {'start': '다섯째,', 'end': '0이죠.', 'offset': 0.0}, 54: {'start': '행과', 'end': '맞바꿔요.', 'offset': 0.36}, 55: {'start': '영행에서', 'end': '왔어요.', 'offset': 0.0}, 56: {'start': '오른쪽으로', 'end': '밀어요.', 'offset': 0.54}, 57: {'start': '끝을', 'end': '돌아옵니다', 'offset': 0.0}, 58: {'start': '이제', 'end': '2에요.', 'offset': 0.0}, 59: {'start': '나머지', 'end': '옮겨요.', 'offset': 0.0}, 60: {'start': '한', 'end': '옮기니까', 'offset': 0.0}, 61: {'start': '한', 'end': '없어요.', 'offset': 0.0}, 62: {'start': '거꾸로', 'end': '바꾸면', 'offset': 0.0}, 63: {'start': '원래', 'end': '나오죠.', 'offset': 0.0}, 64: {'start': '이런', 'end': '해요.', 'offset': 0.0}, 65: {'start': '바꿔가며', 'end': '반복하면', 'offset': 0.46}, 66: {'start': '다섯째', 'end': '갈까요?', 'offset': 0.0}, 67: {'start': '1행', 'end': '7이에요.', 'offset': 0.0}, 68: {'start': '7까지만', 'end': '켜면', 'offset': 0.38}, 69: {'start': '딱', 'end': '되죠', 'offset': 0.0}, 72: {'start': '실제', 'end': '있든', 'offset': 0.0}, 73: {'start': '명단에서', 'end': '돼요', 'offset': 0.0}, 74: {'start': '자기', 'end': '되죠', 'offset': 0.0}, 75: {'start': '불을', 'end': '골라요', 'offset': 0.0}, 76: {'start': '앞', 'end': '절반이에요.', 'offset': 0.64, 'flip': '뒷면이면'}, 77: {'start': '누구나', 'end': '반이에요.', 'offset': 0.0}, 78: {'start': '다만', 'end': '나와요.', 'offset': 0.0}, 79: {'start': '처음', 'end': '볼게요.', 'offset': 0.0}, 80: {'start': '4096칸에', 'end': '매겼어요.', 'offset': 0.0}, 81: {'start': '어느', 'end': '2048개입니다.', 'offset': 0.0}, 82: {'start': '딱', 'end': '골랐어요.', 'offset': 0.76}}
leads={1: 14, 2: 7, 7: 29, 8: 14, 23: 37, 24: 18, 35: 38, 36: 19, 48: 24, 49: 12, 70: 35, 71: 17}
switches={'G1': 104, 'G2': 172, 'G3': 141, 'G4': 133, 'G5': 155, 'G6': 143}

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

def packets(n=68):
 assert n==68
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/068-input.json'
 assert sha(framing)=='c1fb960a4ba7d6ef007a4a539d1e326c717c73164a8130c25c93d58c345e88fa'
 scan=Q/'068'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/068.json')['events']==read(framing)['studySha']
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
   if not is_game:pad+=max(0,1+span_ticks(i)+round(60*marks[i]["offset"])-count)
   count+=pad
   lead=min(max(0,pad-5),leads.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==82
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
  for label in (("start","flip","end") if i==76 else ("start","end") if i in marks else ()):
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
 return score068.TICKS[i]

def pause(i):
 return 20 if i in score068.ENDS else 13

def pose(i,v,total,edges):
 last=score068.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 if i==76:
  flip=edges['flip']
  assert min(flip-start,stop-flip)>=30 and last==60
  if v<=flip:return score068.pose(i,30*max(0,v-start)//(flip-start))
  return score068.pose(i,30+30*min(stop-flip,v-flip)//(stop-flip))
 u=min(stop-start,max(0,v-start))
 return score068.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score068.testposes())
 assert all(row['view'] in range(1,16) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,83))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==1731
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
  assert pts==read(planpath(68))['gameShots'][name]['cuts'][0]['pts']
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogFestival068.cs.txt'),pilotRunner=sha(P/'pilot068.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score068.py'),model=sha(P/'festival068.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'068'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
