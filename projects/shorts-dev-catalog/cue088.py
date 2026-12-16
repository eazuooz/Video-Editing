"""088. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot088 as native
import score088
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '그런데', 'end': '게', 'offset': 0.0},
 3: {'start': '게임에선', 'end': '어렵죠?', 'offset': 0.0},
 4: {'start': '여기', 'end': '만들어봤어요', 'offset': 0.0},
 5: {'start': '어디에', 'end': '할까요?', 'offset': 0.0},
 6: {'start': '조금', 'end': '서봤어요.', 'offset': 0.0},
 7: {'start': '팔을', 'end': '닿아요.', 'offset': 0.0},
 8: {'start': '손과', 'end': '사이가', 'offset': 0.0},
 9: {'start': '11cm나', 'end': '벌어져요.', 'offset': 0.0},
 10: {'start': '그럼', 'end': '붙어볼까요?', 'offset': 0.0},
 11: {'start': '손은', 'end': '닿는데', 'offset': 0.0},
 12: {'start': '문이', 'end': '파고들어요.', 'offset': 0.0},
 13: {'start': '거기서', 'end': '물러서면', 'offset': 0.0},
 14: {'start': '몸은', 'end': '닿죠', 'offset': 0.0},
 15: {'start': '이번엔', 'end': '열어볼게요.', 'offset': 0.0},
 16: {'start': '손만', 'end': '남네요.', 'offset': 0.0},
 17: {'start': '손잡이는', 'end': '달려서', 'offset': 0.0},
 18: {'start': '원을', 'end': '움직여요.', 'offset': 0.0},
 19: {'start': '팔만', 'end': '될까요?', 'offset': 0.0},
 20: {'start': '팔', 'end': '멀어져요.', 'offset': 0.0},
 21: {'start': '몸도', 'end': '닿고', 'offset': 0.0},
 22: {'start': '지나갈', 'end': '생겨야죠.', 'offset': 0.0},
 24: {'start': '모서리를', 'end': '짚으면', 'offset': 0.0},
 25: {'start': '허공을', 'end': '보이겠죠', 'offset': 0.0},
 26: {'start': '어떻게', 'end': '맞출까요?', 'offset': 0.0},
 27: {'start': '먼저', 'end': '정해요.', 'offset': 0.0},
 28: {'start': '열기를', 'end': '누르면', 'offset': 0.0},
 29: {'start': '두', 'end': '찾고', 'offset': 0.0},
 30: {'start': '손이', 'end': '찾아가요.', 'offset': 0.0},
 32: {'start': '우리도', 'end': '맞추고', 'offset': 0.0},
 33: {'start': '미리', 'end': '열어요.', 'offset': 0.0},
 34: {'start': '문을', 'end': '떼면', 'offset': 0.0},
 35: {'start': '열린', 'end': '지나가요.', 'offset': 0.0},
 36: {'start': '그런데', 'end': '순간', 'offset': 0.0},
 37: {'start': '뒤로', 'end': '한다면요.', 'offset': 0.0},
 38: {'start': '여기선', 'end': '때까지', 'offset': 0.0},
 39: {'start': '이동', 'end': '무시해요.', 'offset': 0.0},
 40: {'start': '손은', 'end': '맞지만', 'offset': 0.0},
 41: {'start': '바로', 'end': '없죠.', 'offset': 0.0},
 43: {'start': '걷는', 'end': '살려볼게요.', 'offset': 0.0},
 44: {'start': '다리는', 'end': '그대로', 'offset': 0.0},
 45: {'start': '팔', 'end': '얹어요.', 'offset': 0.0},
 46: {'start': '먼저', 'end': '봐요.', 'offset': 0.0},
 47: {'start': '손잡이를', 'end': '잡고', 'offset': 0.0},
 48: {'start': '팔꿈치를', 'end': '정해요.', 'offset': 0.0},
 49: {'start': '먼저', 'end': '정하고', 'offset': 0.0},
 50: {'start': '거기', 'end': '굽혀요.', 'offset': 0.0},
 51: {'start': '이게', 'end': '역운동하기에요.', 'offset': 0.0},
 52: {'start': '걷는', 'end': '줄이면', 'offset': 0.0},
 53: {'start': '팔꿈치를', 'end': '닿아요.', 'offset': 0.0},
 54: {'start': '더', 'end': '놓죠.', 'offset': 0.0},
 55: {'start': '꼭', 'end': '할까요?', 'offset': 0.0},
 56: {'start': '이번엔', 'end': '누르면', 'offset': 0.0},
 57: {'start': '문이', 'end': '열려요.', 'offset': 0.0},
 58: {'start': '반대편에서', 'end': '와도', 'offset': 0.0},
 59: {'start': '같은', 'end': '열면요.', 'offset': 0.0},
 60: {'start': '문이', 'end': '오죠.', 'offset': 0.0},
 61: {'start': '어느', 'end': '보고', 'offset': 0.0},
 62: {'start': '사람한테서', 'end': '열어요.', 'offset': 0.0},
 63: {'start': '단,', 'end': '있다면', 'offset': 0.0},
 64: {'start': '그쪽도', 'end': '확인해야겠죠?', 'offset': 0.0},
 66: {'start': '무는', 'end': '어떨까요?', 'offset': 0.0},
 67: {'start': '경첩을', 'end': '하고', 'offset': 0.0},
 68: {'start': '열리는', 'end': '둬요.', 'offset': 0.0},
 69: {'start': '이젠', 'end': '없어요.', 'offset': 0.0},
 70: {'start': '몸으로', 'end': '열리죠.', 'offset': 0.0},
 71: {'start': '몸이', 'end': '받으면', 'offset': 0.0},
 72: {'start': '문이', 'end': '돌아가요.', 'offset': 0.0},
 73: {'start': '몸이', 'end': '떨어져도', 'offset': 0.0},
 74: {'start': '문짝은', 'end': '돌아가요.', 'offset': 0.0},
 75: {'start': '회전', 'end': '볼게요', 'offset': 0.0},
 76: {'start': '같은', 'end': '다가갔는데도', 'offset': 0.0},
 77: {'start': '문이', 'end': '열리죠?', 'offset': 0.0},
 79: {'start': '손끝을', 'end': '땐', 'offset': 0.0},
 80: {'start': '손잡이에', 'end': '맞추고', 'offset': 0.0},
 81: {'start': '달리는', 'end': '중요하면', 'offset': 0.0},
 82: {'start': '멈추지', 'end': '하죠.', 'offset': 0.0},
}
leads={1: 16, 23: 27, 31: 26, 42: 4, 65: 24, 78: 24}
import timing088 as cadence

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

def packets(n=88):
 assert n==88
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/088-input-v1.json'
 assert sha(framing)=='ebfe2739e9a80dae8cbde515d983bed2f81ce12e1269eb88398906846d74f9b6'
 scan=Q/'088'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/088.json')['events']==read(framing)['studySha']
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
 return score088.TICKS[i]

def pause(i):
 if i not in score088.TICKS:
  return 0  # Each game window keeps the source length.
 if i==82:
  return 12
 path=Q/'088/blind-7cf96f8dc4d22cad6db9/audit.json'
 assert sha(path)=='18844ffb8782c8f577804e94654e79b2307299b7a159111bba829da39c1a455f'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score088.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score088.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score088.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2747 and all(r in rows for r in score088.testposes())
 assert all(row['view'] in range(1,45) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,83))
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
  source=read(planpath(88))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing088.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogHinge088.cs.txt'),pilotRunner=sha(P/'pilot088.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score088.py'),model=sha(P/'swing088.py'),route=sha(P/'hingemesh088.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'088'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
