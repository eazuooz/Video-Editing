"""077. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot077 as native
import score077
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 3: {'start': '이', 'end': '심었어요', 'offset': 0.0},
 4: {'start': '목은', 'end': '멈췄는데', 'offset': 0.0},
 5: {'start': '끝은', 'end': '흔들리죠?', 'offset': 0.0},
 6: {'start': '따로', 'end': '10가닥뿐이에요.', 'offset': 0.0},
 7: {'start': '그럼', 'end': '가닥은요', 'offset': 0.0},
 8: {'start': '한', 'end': '볼게요.', 'offset': 0.0},
 9: {'start': '이렇게', 'end': '걸', 'offset': 0.0},
 10: {'start': '트렌드', 'end': '해요.', 'offset': 0.0},
 11: {'start': '점을', 'end': '찍고', 'offset': 0.0},
 12: {'start': '가늘게', 'end': '올이에요.', 'offset': 0.0},
 13: {'start': '가운데', 'end': '옮기면', 'offset': 0.0},
 14: {'start': '옮긴', 'end': '휘죠?', 'offset': 0.0},
 17: {'start': '맨', 'end': '두면', 'offset': 0.0},
 18: {'start': '목만', 'end': '돌아가버려요.', 'offset': 0.0},
 19: {'start': '뿌리가', 'end': '떠버리죠.', 'offset': 0.0},
 20: {'start': '말의', 'end': '볼게요', 'offset': 0.0},
 21: {'start': '삼각형으로', 'end': '같아요', 'offset': 0.0},
 22: {'start': '이게', 'end': '메시예요.', 'offset': 0.0},
 23: {'start': '삼각형의', 'end': '보고', 'offset': 0.0},
 24: {'start': '뿌리의', 'end': '기억해요.', 'offset': 0.0},
 25: {'start': '삼각형이', 'end': '때마다', 'offset': 0.0},
 26: {'start': '같은', 'end': '거죠.', 'offset': 0.0},
 27: {'start': '그런데', 'end': '찍나요?', 'offset': 0.0},
 28: {'start': '넓은', 'end': '많이', 'offset': 0.0},
 29: {'start': '좁은', 'end': '적게', 'offset': 0.0},
 30: {'start': '컴퓨터가', 'end': '심어요.', 'offset': 0.0},
 31: {'start': '뿌리에서', 'end': '이어요.', 'offset': 0.0},
 32: {'start': '전부', 'end': '뻗으면', 'offset': 0.0},
 33: {'start': '뻣뻣한', 'end': '보이죠', 'offset': 0.0},
 36: {'start': '부위마다', 'end': '달라요', 'offset': 0.0},
 37: {'start': '몸통에선', 'end': '아래로', 'offset': 0.0},
 38: {'start': '다리털은', 'end': '기울여요.', 'offset': 0.0},
 39: {'start': '여기선', 'end': '따라서', 'offset': 0.0},
 40: {'start': '양옆으로', 'end': '했어요', 'offset': 0.0},
 41: {'start': '그런데', 'end': '가지런하죠?', 'offset': 0.0},
 42: {'start': '뿌리는', 'end': '두고', 'offset': 0.0},
 43: {'start': '가까운', 'end': '모아볼게요.', 'offset': 0.0},
 44: {'start': '작은', 'end': '생기죠.', 'offset': 0.0},
 45: {'start': '털의', 'end': '정할까요?', 'offset': 0.0},
 46: {'start': '목에', 'end': '입혀봤어요.', 'offset': 0.0},
 47: {'start': '이', 'end': '해요', 'offset': 0.0},
 48: {'start': '뿌리가', 'end': '노란색이면', 'offset': 0.0},
 49: {'start': '그', 'end': '칠해요', 'offset': 0.0},
 50: {'start': '털만', 'end': '보이죠?', 'offset': 0.0},
 53: {'start': '이제', 'end': '돌려볼게요', 'offset': 0.0},
 54: {'start': '갈기', 'end': '고정하면', 'offset': 0.0},
 55: {'start': '끝도', 'end': '어색해요.', 'offset': 0.0},
 56: {'start': '이번엔', 'end': '붙잡고', 'offset': 0.0},
 57: {'start': '끝은', 'end': '해요.', 'offset': 0.0},
 58: {'start': '점', 'end': '않게', 'offset': 0.0},
 59: {'start': '원래', 'end': '당겨주죠.', 'offset': 0.0},
 60: {'start': '100가닥에', 'end': '6구간씩', 'offset': 0.0},
 61: {'start': '한', 'end': '600번이에요.', 'offset': 0.0},
 62: {'start': '매번', 'end': '할까요?', 'offset': 0.0},
 65: {'start': '그래서', 'end': '골라요.', 'offset': 0.0},
 66: {'start': '움직임의', 'end': '기준이라서', 'offset': 0.0},
 67: {'start': '가이드라고', 'end': '부릅니다', 'offset': 0.0},
 68: {'start': '간격을', 'end': '60번이죠.', 'offset': 0.0},
 69: {'start': '남은', 'end': '가닥은', 'offset': 0.0},
 70: {'start': '같은', 'end': '찾아요', 'offset': 0.0},
 71: {'start': '가이드가', 'end': '만큼만', 'offset': 0.0},
 72: {'start': '자기', 'end': '더해주죠.', 'offset': 0.0},
 73: {'start': '이렇게', 'end': '그려도', 'offset': 0.0},
 74: {'start': '물리를', 'end': '있어요', 'offset': 0.0},
 75: {'start': '그림까지', 'end': '않아요', 'offset': 0.0},
 78: {'start': '모두', 'end': '때에요', 'offset': 0.0},
 79: {'start': '참고작에선', 'end': '들이죠.', 'offset': 0.0},
 80: {'start': '그럼', 'end': '들까요?', 'offset': 0.0},
 81: {'start': '참고작을', 'end': 'PC에서는', 'offset': 0.0},
 82: {'start': '털이', 'end': '가닥이었어요', 'offset': 0.0},
 83: {'start': '1초에', 'end': '그리려면', 'offset': 0.0},
 84: {'start': '한', 'end': '돼요', 'offset': 0.0},
 85: {'start': '털에', 'end': '썼어요.', 'offset': 0.0},
 86: {'start': '한', 'end': '%죠', 'offset': 0.0},
 87: {'start': '처음', 'end': '볼게요.', 'offset': 0.0},
 88: {'start': '백가닥이', 'end': '흔들려도', 'offset': 0.0},
 89: {'start': '길잡이는', 'end': '충분했죠', 'offset': 0.0},
}
leads={1: 13, 2: 13, 15: 18, 16: 18, 34: 33, 35: 33, 51: 14, 52: 14, 63: 17, 64: 17, 76: 26, 77: 27}
switches={'G1': 145, 'G2': 135, 'G3': 147, 'G4': 133, 'G5': 147, 'G6': 138}
import frames077 as cadence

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

def packets(n=77):
 assert n==77
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/077-input-v2.json'
 assert sha(framing)=='e31df79a9ae5e54dbe540db34441ca26f39394f710052a90ac30e26e782b6576'
 scan=Q/'077'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/077.json')['events']==read(framing)['studySha']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   raw_count=sum(len(part['pts'])for part in take['cuts'])
   cap=raw_count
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
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==89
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
 return score077.TICKS[i]

def pause(i):
 if i not in score077.TICKS:
  return 0  # The two cues share their original game window, below.
 if i==89:
  return 12
 path=Q/'077/blind-95fec5fc0981e525eb04/audit.json'
 assert sha(path)=='080d287b1126bb06cef4a7b0cf16c5be1fd35bcf9bca616321ca09f4761afd3a'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score077.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score077.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score077.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score077.testposes())
 assert all(row['view'] in range(1,22) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,90))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1703 and len(set(pts))==1703
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(77))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'frames077.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogMane077.cs.txt'),pilotRunner=sha(P/'pilot077.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score077.py'),model=sha(P/'mane077.py'),route=sha(P/'neck077.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'077'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
