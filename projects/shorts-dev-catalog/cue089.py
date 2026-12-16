"""089. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot089 as native
import score089
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '그럼', 'end': '올리면요.', 'offset': 0.0},
 3: {'start': '벽', 'end': '등이', 'offset': 0.0},
 4: {'start': '저쪽', 'end': '있죠.', 'offset': 0.0},
 5: {'start': '어느', 'end': '흐려질까요?', 'offset': 0.0},
 6: {'start': '온실에서', 'end': '해보죠.', 'offset': 0.0},
 7: {'start': '공간을', 'end': '나누어요.', 'offset': 0.0},
 8: {'start': '이런', 'end': '해요.', 'offset': 0.0},
 9: {'start': '칸마다', 'end': '적어요.', 'offset': 0.0},
 10: {'start': '여기는', 'end': '들어가요.', 'offset': 0.0},
 11: {'start': '딱', 'end': '열면요?', 'offset': 0.0},
 12: {'start': '열린', 'end': '건너가죠.', 'offset': 0.0},
 13: {'start': '이번엔', 'end': '비워봐요.', 'offset': 0.0},
 14: {'start': '뒤에', 'end': '보이죠?', 'offset': 0.0},
 16: {'start': '이런', 'end': '그리려면', 'offset': 0.0},
 17: {'start': '두', 'end': '풀어요', 'offset': 0.0},
 18: {'start': '어느', 'end': '있을까?', 'offset': 0.0},
 19: {'start': '그', 'end': '가릴까?', 'offset': 0.0},
 20: {'start': '빛부터', 'end': '볼게요.', 'offset': 0.0},
 21: {'start': '화면에', 'end': '찍고', 'offset': 0.0},
 22: {'start': '눈에서', 'end': '지나', 'offset': 0.0},
 23: {'start': '등까지', 'end': '그어요.', 'offset': 0.0},
 24: {'start': '선을', 'end': '가며', 'offset': 0.0},
 25: {'start': '안개가', 'end': '읽어요', 'offset': 0.0},
 26: {'start': '이걸', 'end': '해요.', 'offset': 0.0},
 27: {'start': '텅', 'end': '와요.', 'offset': 0.0},
 28: {'start': '이', 'end': '지나면', 'offset': 0.0},
 29: {'start': '빛이', 'end': '줄죠.', 'offset': 0.0},
 30: {'start': '한', 'end': '지나면', 'offset': 0.0},
 31: {'start': '남은', 'end': '줄어들죠.', 'offset': 0.0},
 32: {'start': '37쯤', 'end': '남네요.', 'offset': 0.0},
 34: {'start': '가장', 'end': '읽으면', 'offset': 0.0},
 35: {'start': '가장자리에', 'end': '생겨요.', 'offset': 0.0},
 36: {'start': '두', 'end': '중간이라면', 'offset': 0.0},
 37: {'start': '양쪽', 'end': '섞어요.', 'offset': 0.0},
 38: {'start': '위아래와', 'end': '섞으면', 'offset': 0.0},
 39: {'start': '모서리가', 'end': '부드러워져요.', 'offset': 0.0},
 40: {'start': '너무', 'end': '매끈하다고요?', 'offset': 0.0},
 41: {'start': '여기저기', 'end': '바꿔요.', 'offset': 0.0},
 42: {'start': '이', 'end': '흘려보내면', 'offset': 0.0},
 43: {'start': '안개가', 'end': '일렁여요.', 'offset': 0.0},
 44: {'start': '그럼', 'end': '갈까요?', 'offset': 0.0},
 45: {'start': '아까', 'end': '돌아가죠.', 'offset': 0.0},
 46: {'start': '가까운', 'end': '등이에요.', 'offset': 0.0},
 47: {'start': '그런데', 'end': '있죠.', 'offset': 0.0},
 48: {'start': '출발점은', 'end': '0점', 'offset': 0.0},
 49: {'start': '옆으로', 'end': '점', 'offset': 0.0},
 50: {'start': '위아래로는', 'end': '줘요.', 'offset': 0.0},
 51: {'start': '벽', 'end': '건너뛰고', 'offset': 0.0},
 52: {'start': '한', 'end': '더해요.', 'offset': 0.0},
 53: {'start': '점수가', 'end': '칸부터', 'offset': 0.0},
 54: {'start': '다음', 'end': '거예요.', 'offset': 0.0},
 55: {'start': '더', 'end': '바꿔요.', 'offset': 0.0},
 56: {'start': '이게', 'end': '알고리즘이에요', 'offset': 0.0},
 58: {'start': '온실에서', 'end': '안개는', 'offset': 0.0},
 59: {'start': '열린문', 'end': '돌아가요.', 'offset': 0.0},
 60: {'start': '노란', 'end': '7칸.', 'offset': 0.0},
 61: {'start': '두', 'end': '14점이죠.', 'offset': 0.0},
 62: {'start': '파란', 'end': '더', 'offset': 0.0},
 63: {'start': '모두', 'end': '점이죠', 'offset': 0.0},
 64: {'start': '그래서', 'end': '흐려져요.', 'offset': 0.0},
 66: {'start': '똑같은', 'end': '비교해보죠.', 'offset': 0.0},
 67: {'start': '양쪽', 'end': '240칸이에요.', 'offset': 0.0},
 68: {'start': '넓으면', 'end': '퍼져요.', 'offset': 0.0},
 69: {'start': '가로로', 'end': '갔네요.', 'offset': 0.0},
 70: {'start': '좁은', 'end': '막혀있죠.', 'offset': 0.0},
 71: {'start': '그래서', 'end': '양인데도', 'offset': 0.0},
 72: {'start': '통로를', 'end': '가요', 'offset': 0.0},
 74: {'start': '가려진', 'end': '보려면요.', 'offset': 0.0},
 75: {'start': '긴', 'end': '비워요.', 'offset': 0.0},
 76: {'start': '한', 'end': '나죠.', 'offset': 0.0},
 77: {'start': '한', 'end': '불면요', 'offset': 0.0},
 78: {'start': '한', 'end': '비워요.', 'offset': 0.0},
 79: {'start': '바람을', 'end': '차죠.', 'offset': 0.0},
 80: {'start': '어디에', 'end': '따라', 'offset': 0.0},
 81: {'start': '보이는', 'end': '달라져요.', 'offset': 0.0},
}
leads={1: 23, 15: 36, 33: 31, 57: 30, 65: 25, 73: 22}
import timing089 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(60000*take['start'])<=p<round(60000*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==60000 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=89):
 assert n==89
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/089-input-v2.json'
 assert sha(framing)=='a3f8e7f18ec9893530e36ae1df69e212a2ada119c12ed1cc0992427fbc0b7099'
 scan=Q/'089'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/089.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/60000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==81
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
 return score089.TICKS[i]

def pause(i):
 if i not in score089.TICKS:
  return 0  # Each game window keeps the source length.
 if i==81:
  return 12
 path=Q/'089/blind-f42470d4fccec191b21e/audit.json'
 assert sha(path)=='c6c584955b75180fa80e01ac3d8ab25dfd42dca447942145dac30af61a413aeb'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score089.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score089.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score089.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2811 and all(r in rows for r in score089.testposes())
 assert all(row['view'] in range(1,51) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,82))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==948 and len(set(pts))==948
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(89))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing089.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogMist089.cs.txt'),pilotRunner=sha(P/'pilot089.py'),shader=sha(native.editor/'Mist089.shader'),motion=sha(P/'score089.py'),model=sha(P/'mist089.py'),route=sha(P/'farm089.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'089'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
