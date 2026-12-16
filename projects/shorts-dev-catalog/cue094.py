"""094. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot094 as native
import score094
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '처음', 'end': '냉장고인데', 'offset': 0.0},
 3: {'start': '어디에', 'end': '알려줬을까요?', 'offset': 0.0},
 4: {'start': '우리', 'end': '실험해보죠.', 'offset': 0.0},
 5: {'start': '냉장고', 'end': '가면', 'offset': 0.0},
 6: {'start': '문', 'end': '멈춰요.', 'offset': 0.0},
 7: {'start': '냉장고에', 'end': '볼게요.', 'offset': 0.0},
 8: {'start': '어디에', 'end': '할지', 'offset': 0.0},
 9: {'start': '끝나면', 'end': '쓰죠.', 'offset': 0.0},
 10: {'start': '우선', 'end': '자리에요.', 'offset': 0.0},
 11: {'start': '문', 'end': '표시하고', 'offset': 0.0},
 12: {'start': '어느', 'end': '넣어요.', 'offset': 0.0},
 13: {'start': '그런데', 'end': '뒤', 'offset': 0.0},
 14: {'start': '냉장고만', 'end': '돌리면요.', 'offset': 0.0},
 15: {'start': '발을', 'end': '남죠.', 'offset': 0.0},
 16: {'start': '반대로', 'end': '붙이면', 'offset': 0.0},
 17: {'start': '설', 'end': '움직여요.', 'offset': 0.0},
 18: {'start': '주민은', 'end': '읽고', 'offset': 0.0},
 19: {'start': '그', 'end': '걸어가서', 'offset': 0.0},
 20: {'start': '화살표', 'end': '봐요.', 'offset': 0.0},
 21: {'start': '다음', 'end': '꺼내기예요.', 'offset': 0.0},
 22: {'start': '문을', 'end': '뻗어요.', 'offset': 0.0},
 24: {'start': '꺼내기', 'end': '빈손이죠', 'offset': 0.0},
 25: {'start': '그런데', 'end': '개라면요?', 'offset': 0.0},
 26: {'start': '빵을', 'end': '기다렸다가', 'offset': 0.0},
 27: {'start': '손에', 'end': '더해요.', 'offset': 0.0},
 28: {'start': '쪽지', 'end': '적어요', 'offset': 0.0},
 30: {'start': '여기에도', 'end': '있어요.', 'offset': 0.0},
 31: {'start': '첫', 'end': '가리켜요.', 'offset': 0.0},
 32: {'start': '똑같은', 'end': '읽었는데', 'offset': 0.0},
 33: {'start': '다른', 'end': '걷죠?', 'offset': 0.0},
 35: {'start': '손으로', 'end': '차례예요.', 'offset': 0.0},
 36: {'start': '빵을', 'end': '올려놓고', 'offset': 0.0},
 37: {'start': '접시', 'end': '옮겨요.', 'offset': 0.0},
 38: {'start': '손에', 'end': '없어요', 'offset': 0.0},
 39: {'start': '여기에', 'end': '볼게요', 'offset': 0.0},
 40: {'start': '표시된', 'end': '가서', 'offset': 0.0},
 41: {'start': '몸을', 'end': '앉아요.', 'offset': 0.0},
 42: {'start': '그때', 'end': '채워줘요.', 'offset': 0.0},
 43: {'start': '주민이', 'end': '달라졌나요', 'offset': 0.0},
 44: {'start': '표시를', 'end': '움직이고', 'offset': 0.0},
 45: {'start': '끝나면', 'end': '적용하죠.', 'offset': 0.0},
 46: {'start': '똑같은', 'end': '단계예요.', 'offset': 0.0},
 47: {'start': '물론', 'end': '동작은', 'offset': 0.0},
 48: {'start': '미리', 'end': '준비해야겠죠?', 'offset': 0.0},
 49: {'start': '그런데', 'end': '왔다면요?', 'offset': 0.0},
 50: {'start': '이번엔', 'end': '막혔어요.', 'offset': 0.0},
 51: {'start': '앉을', 'end': '그대로죠', 'offset': 0.0},
 52: {'start': '이제', 'end': '비워요.', 'offset': 0.0},
 53: {'start': '그', 'end': '앉아요.', 'offset': 0.0},
 54: {'start': '그래야', 'end': '올라요.', 'offset': 0.0},
 56: {'start': '냉장고,', 'end': '의자.', 'offset': 0.0},
 57: {'start': '각자', 'end': '있죠.', 'offset': 0.0},
 58: {'start': '반대로', 'end': '이름을', 'offset': 0.0},
 59: {'start': '하나씩', 'end': '어떨까요?', 'offset': 0.0},
 60: {'start': '다른', 'end': '때마다', 'offset': 0.0},
 61: {'start': '주민의', 'end': '길어지죠', 'offset': 0.0},
 63: {'start': '그래서', 'end': '읽고', 'offset': 0.0},
 64: {'start': '가구마다', 'end': '붙여둬요.', 'offset': 0.0},
}
leads={1: 8, 23: 29, 29: 24, 34: 40, 55: 38, 62: 37}
import timing094 as cadence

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

def packets(n=94):
 assert n==94
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/094-input-v2.json'
 assert sha(framing)=='914dbb764fb80dd127ffa260c89a8f0028b0b23bfc070048d1567d1a90805128'
 scan=Q/'094'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/094.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==64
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
 return score094.TICKS[i]

def pause(i):
 if i not in score094.TICKS:
  return 0  # Each game window keeps the source length.
 if i==64:
  return 12
 path=Q/'094/blind-36061cf747f8bfd380fc/audit.json'
 assert sha(path)=='c206a390bd4dcf649ec169106e810d8936b647e156d92bbd2f2f2e3e1466490c'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score094.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score094.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score094.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2466 and all(r in rows for r in score094.testposes())
 assert all(row['view'] in range(1,44) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,65))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==858 and len(set(pts))==429
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(94))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing094.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogPantry094.cs.txt'),pilotRunner=sha(P/'pilot094.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score094.py'),model=sha(P/'slots094.py'),route=sha(P/'kitchen094.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'094'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
