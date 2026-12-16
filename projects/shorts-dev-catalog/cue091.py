"""091. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot091 as native
import score091
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '회전', 'end': '이었더니', 'offset': 0.0},
 3: {'start': '어라', 'end': '바뀌죠?', 'offset': 0.0},
 4: {'start': '오른쪽으로', 'end': '맞는데', 'offset': 0.0},
 5: {'start': '딛고', 'end': '떠버려요.', 'offset': 0.0},
 6: {'start': '왜', 'end': '생길까요?', 'offset': 0.0},
 7: {'start': '산책하는', 'end': '만들어보죠', 'offset': 0.0},
 8: {'start': '가만히', 'end': '있다가', 'offset': 0.0},
 9: {'start': '첫', 'end': '떼고', 'offset': 0.0},
 10: {'start': '쭉', 'end': '걸어가요.', 'offset': 0.0},
 11: {'start': '마지막엔', 'end': '멈춰요.', 'offset': 0.0},
 12: {'start': '동작마다', 'end': '그려서', 'offset': 0.0},
 13: {'start': '화살표로', 'end': '연결해요.', 'offset': 0.0},
 14: {'start': '앞으로', 'end': '출발하고', 'offset': 0.0},
 15: {'start': '놓으면', 'end': '해요.', 'offset': 0.0},
 17: {'start': '똑같이', 'end': '중에도', 'offset': 0.0},
 18: {'start': '왼발과', 'end': '닿죠', 'offset': 0.0},
 19: {'start': '오른쪽으로', 'end': '따지면', 'offset': 0.0},
 20: {'start': '연결할', 'end': '필요해요', 'offset': 0.0},
 22: {'start': '우린', 'end': '볼게요.', 'offset': 0.0},
 23: {'start': '두발과', 'end': '보고', 'offset': 0.0},
 24: {'start': '이어질', 'end': '찾아보죠.', 'offset': 0.0},
 25: {'start': '이게', 'end': '매칭이에요.', 'offset': 0.0},
 26: {'start': '직진하는', 'end': '하나와', 'offset': 0.0},
 27: {'start': '각도가', 'end': '회전을', 'offset': 0.0},
 28: {'start': '한', 'end': '나눠보죠.', 'offset': 0.0},
 29: {'start': '1초에', 'end': '찍으면', 'offset': 0.0},
 30: {'start': '0', 'end': '24장이에요.', 'offset': 0.0},
 31: {'start': '세', 'end': '72장이죠', 'offset': 0.0},
 32: {'start': '한', 'end': '볼게요', 'offset': 0.0},
 33: {'start': '몸에서', 'end': '떨어졌고', 'offset': 0.0},
 34: {'start': '어느', 'end': '움직이는지', 'offset': 0.0},
 35: {'start': '두', 'end': '기록해요.', 'offset': 0.0},
 36: {'start': '그', 'end': '재생해서', 'offset': 0.0},
 37: {'start': '반초', 'end': '뒤에', 'offset': 0.0},
 38: {'start': '위치와', 'end': '적어요.', 'offset': 0.0},
 39: {'start': '한', 'end': '정보가', 'offset': 0.0},
 40: {'start': '숫자', 'end': '바뀌어요.', 'offset': 0.0},
 41: {'start': '우리', 'end': '20칸이에요.', 'offset': 0.0},
 43: {'start': '우리도', 'end': '꺾어보죠', 'offset': 0.0},
 44: {'start': '왼발은', 'end': '있고', 'offset': 0.0},
 45: {'start': '오른발은', 'end': '있어요.', 'offset': 0.0},
 46: {'start': '아직', 'end': '전인데', 'offset': 0.0},
 47: {'start': '갈', 'end': '알죠?', 'offset': 0.0},
 48: {'start': '방향을', 'end': '유지하면', 'offset': 0.0},
 49: {'start': '앞으로', 'end': '있죠', 'offset': 0.0},
 50: {'start': '두발과', 'end': '경로를', 'offset': 0.0},
 51: {'start': '똑같은', 'end': '넣어요.', 'offset': 0.0},
 52: {'start': '우선', 'end': '볼게요.', 'offset': 0.0},
 53: {'start': '칸마다', 'end': '구해요.', 'offset': 0.0},
 54: {'start': '제곱해서', 'end': '뒤', 'offset': 0.0},
 55: {'start': '제곱근에', 'end': '곱하면', 'offset': 0.0},
 56: {'start': '비교가', 'end': '돼요.', 'offset': 0.0},
 57: {'start': '막대가', 'end': '비슷해요', 'offset': 0.0},
 58: {'start': '직진은', 'end': '맞지만', 'offset': 0.0},
 59: {'start': '길이', 'end': '다르죠?', 'offset': 0.0},
 60: {'start': '둘째는', 'end': '맞지만', 'offset': 0.0},
 61: {'start': '오른발부터', 'end': '닿아요', 'offset': 0.0},
 62: {'start': '셋째는', 'end': '비슷해서', 'offset': 0.0},
 63: {'start': '막대가', 'end': '짧아요.', 'offset': 0.0},
 65: {'start': '같은', 'end': '안에서도', 'offset': 0.0},
 66: {'start': '자세는', 'end': '바뀌어요.', 'offset': 0.0},
 67: {'start': '나머지', 'end': '찾아보면', 'offset': 0.0},
 68: {'start': '아까', 'end': '동작에서', 'offset': 0.0},
 69: {'start': '그때는', 'end': '있죠?', 'offset': 0.0},
 70: {'start': '길도', 'end': '낮죠.', 'offset': 0.0},
 71: {'start': '위치와', 'end': '맞추고,', 'offset': 0.0},
 72: {'start': '거기서부터', 'end': '걸어가요.', 'offset': 0.0},
 73: {'start': '오른쪽', 'end': '보세요.', 'offset': 0.0},
 74: {'start': '두', 'end': '달라요', 'offset': 0.0},
 75: {'start': '한', 'end': '말고', 'offset': 0.0},
 76: {'start': '0', 'end': '섞으면', 'offset': 0.0},
 77: {'start': '오른발이', 'end': '움직여요.', 'offset': 0.0},
 78: {'start': '그럼', 'end': '갈아탈까요?', 'offset': 0.0},
 79: {'start': '세', 'end': '중이라면', 'offset': 0.0},
 80: {'start': '점수', 'end': '3점이죠.', 'offset': 0.0},
 81: {'start': '4점보다', 'end': '바꾸면', 'offset': 0.0},
 82: {'start': '괜한', 'end': '있죠', 'offset': 0.0},
 84: {'start': '처음처럼', 'end': '맞추면', 'offset': 0.0},
 85: {'start': '갑자기', 'end': '바뀌고', 'offset': 0.0},
 86: {'start': '발까지', 'end': '볼게요', 'offset': 0.0},
 87: {'start': '보세요.', 'end': '그대로예요.', 'offset': 0.0},
}
leads={1: 26, 16: 35, 21: 25, 42: 22, 64: 30, 83: 24}
import timing091 as cadence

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

def packets(n=91):
 assert n==91
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/091-input-v1.json'
 assert sha(framing)=='0dd4daf7f059bca94fce6fdfaae88cceae25d071565346a6d73fe89ee2417c0e'
 scan=Q/'091'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/091.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==87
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
 return score091.TICKS[i]

def pause(i):
 if i not in score091.TICKS:
  return 0  # Each game window keeps the source length.
 if i==87:
  return 12
 path=Q/'091/blind-d6e7d4d928feb675a6c1/audit.json'
 assert sha(path)=='c35e8c8185e2a2330f8a7a55d2dfad6718af13d0216696c9b33cca2d730ec440'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score091.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score091.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score091.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3821 and all(r in rows for r in score091.testposes())
 assert all(row['view'] in range(1,53) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,88))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==984 and len(set(pts))==492
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(91))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing091.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogStride091.cs.txt'),pilotRunner=sha(P/'pilot091.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score091.py'),model=sha(P/'match091.py'),route=sha(P/'hingemesh088.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'091'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
