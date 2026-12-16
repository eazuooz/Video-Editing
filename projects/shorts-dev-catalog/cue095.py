"""095. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot095 as native
import score095
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '그런데', 'end': '보이잖아요', 'offset': 0.0},
 3: {'start': '안', 'end': '할까요?', 'offset': 0.0},
 4: {'start': '작은', 'end': '볼게요', 'offset': 0.0},
 5: {'start': '왼쪽은', 'end': '써요.', 'offset': 0.0},
 6: {'start': '오른쪽은', 'end': '써요.', 'offset': 0.0},
 7: {'start': '완성된', 'end': '똑같아요.', 'offset': 0.0},
 8: {'start': '저장한', 'end': '같을까요?', 'offset': 0.0},
 10: {'start': '방금', 'end': '볼게요.', 'offset': 0.0},
 11: {'start': '수를', 'end': '볼게요', 'offset': 0.0},
 12: {'start': '화면에', 'end': '둘게요', 'offset': 0.0},
 13: {'start': '길과', 'end': '그려요.', 'offset': 0.0},
 14: {'start': '네모를', 'end': '가르면', 'offset': 0.0},
 15: {'start': '삼각형이', 'end': '나오죠', 'offset': 0.0},
 16: {'start': '회색', 'end': '칠해도', 'offset': 0.0},
 17: {'start': '여러', 'end': '칠해져요.', 'offset': 0.0},
 18: {'start': '휴대폰', 'end': '때마다', 'offset': 0.0},
 19: {'start': '칩', 'end': '적어요.', 'offset': 0.0},
 20: {'start': '먼저', 'end': '칠하고', 'offset': 0.0},
 21: {'start': '그', 'end': '그어요', 'offset': 0.0},
 22: {'start': '마지막으로', 'end': '올려요', 'offset': 0.0},
 23: {'start': '한', 'end': '3번이죠.', 'offset': 0.0},
 25: {'start': '앞에', 'end': '아까울까요?', 'offset': 0.0},
 26: {'start': '휴대폰에서', 'end': '건', 'offset': 0.0},
 27: {'start': '색을', 'end': '일이에요', 'offset': 0.0},
 28: {'start': '특히', 'end': '때요', 'offset': 0.0},
 29: {'start': '칩', 'end': '어떨까요?', 'offset': 0.0},
 30: {'start': '문제는', 'end': '거예요.', 'offset': 0.0},
 31: {'start': '딱', 'end': '들어간다면요?', 'offset': 0.0},
 32: {'start': '가로', 'end': '4점씩', 'offset': 0.0},
 33: {'start': '작은', 'end': '나눠요.', 'offset': 0.0},
 35: {'start': '어느', 'end': '할까요?', 'offset': 0.0},
 36: {'start': '차를', 'end': '조각은요', 'offset': 0.0},
 37: {'start': '닿는', 'end': '적어요.', 'offset': 0.0},
 38: {'start': '여기선', 'end': '적었죠.', 'offset': 0.0},
 39: {'start': '왼쪽', 'end': '열어볼게요.', 'offset': 0.0},
 40: {'start': '적어둔', 'end': '불러요', 'offset': 0.0},
 41: {'start': '이', 'end': '흰색으로', 'offset': 0.0},
 42: {'start': '다시', 'end': '바뀌죠.', 'offset': 0.0},
 43: {'start': '아직', 'end': '않았어요.', 'offset': 0.0},
 44: {'start': '16점의', 'end': '나서', 'offset': 0.0},
 45: {'start': '마지막', 'end': '내보내요.', 'offset': 0.0},
 46: {'start': '다', 'end': '비우고', 'offset': 0.0},
 47: {'start': '거기에', 'end': '그려요.', 'offset': 0.0},
 48: {'start': '네', 'end': '끝이에요.', 'offset': 0.0},
 49: {'start': '이걸', 'end': '불러요', 'offset': 0.0},
 50: {'start': '왼쪽은', 'end': '64번.', 'offset': 0.0},
 51: {'start': '흰', 'end': '16번씩이죠.', 'offset': 0.0},
 52: {'start': '합해서', 'end': '썼죠.', 'offset': 0.0},
 53: {'start': '반면에', 'end': '64번이죠.', 'offset': 0.0},
 54: {'start': '그만큼', 'end': '쓸까요?', 'offset': 0.0},
 55: {'start': '목록을', 'end': '들죠.', 'offset': 0.0},
 57: {'start': '조건을', 'end': '볼게요.', 'offset': 0.0},
 58: {'start': '도로만', 'end': '필요하다면요?', 'offset': 0.0},
 59: {'start': '먼저', 'end': '저장해요.', 'offset': 0.0},
 60: {'start': '다', 'end': '번.', 'offset': 0.0},
 61: {'start': '64개를', 'end': '저장하니', 'offset': 0.0},
 62: {'start': '오히려', 'end': '128번이죠', 'offset': 0.0},
 64: {'start': '매번', 'end': '달라지죠', 'offset': 0.0},
 65: {'start': '색을', 'end': '있으니', 'offset': 0.0},
 66: {'start': '실제', 'end': '있어요.', 'offset': 0.0},
 67: {'start': '같은', 'end': '그리려면', 'offset': 0.0},
 68: {'start': '계산한', 'end': '마세요.', 'offset': 0.0},
 69: {'start': '가려질', 'end': '쓰는지', 'offset': 0.0},
 70: {'start': '이', 'end': '세어보세요', 'offset': 0.0},
}
leads={1: 6, 9: 21, 24: 15, 34: 24, 56: 18, 63: 21}
import timing095 as cadence

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(1000*take['start'])<=p<round(1000*take['end'])]
  pts.extend(cut['pts'])
 assert limits["scale"]==1000 and len(pts)==len(set(pts))
 out=cadence.expand(pts)
 cadence.validate(pts,out)
 assert len(out)==need
 return out

def packets(n=95):
 assert n==95
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/095-input-v1.json'
 assert sha(framing)=='3c407b501a2ca353a90b0c75dfa37932994d15702330dda8d3508234f3ae2f2c'
 scan=Q/'095'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/095.json')['events']==read(framing)['studySha']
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/1000')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==70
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
 return score095.TICKS[i]

def pause(i):
 if i not in score095.TICKS:
  return 0  # Each game window keeps the source length.
 if i==70:
  return 12
 path=Q/'095/blind-fe08934370b0ea0634ae/audit.json'
 assert sha(path)=='df7e6984afe530b5ccec04fed2eb73999b213b1b6de7e1c7990f8bbdec8f3f09'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score095.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score095.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score095.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2808 and all(r in rows for r in score095.testposes())
 assert all(row['view'] in range(1,45) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,71))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==910 and len(set(pts))==455
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(95))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing095.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogTiles095.cs.txt'),pilotRunner=sha(P/'pilot095.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score095.py'),model=sha(P/'tiles095.py'),route=sha(P/'street095.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'095'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
