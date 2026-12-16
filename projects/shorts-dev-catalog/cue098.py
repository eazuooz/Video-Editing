"""098. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot098 as native
import score098
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={2: {'start': '피아노는', 'end': '앞인데', 'offset': 0.0}, 3: {'start': '왜', 'end': '들릴까요?', 'offset': 0.0}, 4: {'start': '제가', 'end': '볼게요.', 'offset': 0.0}, 5: {'start': '위쪽을', 'end': '정할게요.', 'offset': 0.0}, 6: {'start': '피아노까지', 'end': '재면', 'offset': 0.0}, 7: {'start': '거리는', 'end': '4m예요.', 'offset': 0.0}, 8: {'start': '양쪽에', 'end': '틀어요.', 'offset': 0.0}, 10: {'start': '아까처럼', 'end': '보면', 'offset': 0.0}, 11: {'start': '소리가', 'end': '그대로죠.', 'offset': 0.0}, 12: {'start': '벽은', 'end': '찾을까요?', 'offset': 0.0}, 13: {'start': '두', 'end': '이어요.', 'offset': 0.0}, 14: {'start': '가운데서', 'end': '막혀요', 'offset': 0.0}, 15: {'start': '우선', 'end': '볼게요.', 'offset': 0.0}, 16: {'start': '작아도', 'end': '또렷하죠?', 'offset': 0.0}, 17: {'start': '이번엔', 'end': '소리를', 'offset': 0.0}, 18: {'start': '더', 'end': '줄여볼게요.', 'offset': 0.0}, 19: {'start': '같은', 'end': '먹먹하죠?', 'offset': 0.0}, 20: {'start': '벽에', 'end': '효과예요.', 'offset': 0.0}, 21: {'start': '두', 'end': '비교해보세요.', 'offset': 0.0}, 23: {'start': '아직', 'end': '같아요', 'offset': 0.0}, 24: {'start': '어디로', 'end': '할까요?', 'offset': 0.0}, 25: {'start': '소리는', 'end': '퍼져요.', 'offset': 0.0}, 26: {'start': '열린', 'end': '지나면', 'offset': 0.0}, 27: {'start': '소리가', 'end': '퍼져요.', 'offset': 0.0}, 28: {'start': '같은', 'end': '볼게요', 'offset': 0.0}, 29: {'start': '낮은', 'end': '멀어요.', 'offset': 0.0}, 30: {'start': '이', 'end': '해요.', 'offset': 0.0}, 31: {'start': '문', 'end': '길죠?', 'offset': 0.0}, 32: {'start': '높은', 'end': '좁아요.', 'offset': 0.0}, 33: {'start': '낮은', 'end': '덮어지죠', 'offset': 0.0}, 34: {'start': '모서리', 'end': '걸', 'offset': 0.0}, 35: {'start': '회절이라고', 'end': '해요.', 'offset': 0.0}, 36: {'start': '그런데', 'end': '때마다', 'offset': 0.0}, 37: {'start': '이', 'end': '계산하면요', 'offset': 0.0}, 38: {'start': '방이', 'end': '벅차겠죠.', 'offset': 0.0}, 40: {'start': '두', 'end': '통로죠.', 'offset': 0.0}, 41: {'start': '문이', 'end': '찾죠', 'offset': 0.0}, 42: {'start': '건반에서', 'end': '그어요', 'offset': 0.0}, 43: {'start': '이제', 'end': '이어요.', 'offset': 0.0}, 44: {'start': '소리는', 'end': '볼게요', 'offset': 0.0}, 45: {'start': '마지막', 'end': '보면', 'offset': 0.0}, 46: {'start': '어디를', 'end': '가리키죠?', 'offset': 0.0}, 47: {'start': '오른쪽', 'end': '문이죠.', 'offset': 0.0}, 48: {'start': '오른쪽', 'end': '볼게요.', 'offset': 0.0}, 49: {'start': '이제', 'end': '들리죠?', 'offset': 0.0}, 51: {'start': '두', 'end': '더하면', 'offset': 0.0}, 52: {'start': '5미터가', 'end': '넘네요', 'offset': 0.0}, 53: {'start': '멀어진', 'end': '틀죠.', 'offset': 0.0}, 54: {'start': '먹먹한', 'end': '낼까요?', 'offset': 0.0}, 55: {'start': '문에서', 'end': '꺾이죠?', 'offset': 0.0}, 56: {'start': '높은', 'end': '퍼졌죠?', 'offset': 0.0}, 57: {'start': '그래서', 'end': '줄여요.', 'offset': 0.0}, 59: {'start': '피아노는', 'end': '두고', 'offset': 0.0}, 60: {'start': '문으로', 'end': '걸어갈게요.', 'offset': 0.0}, 61: {'start': '문이', 'end': '보이죠?', 'offset': 0.0}, 62: {'start': '소리도', 'end': '옮겨가요.', 'offset': 0.0}, 63: {'start': '문을', 'end': '볼게요', 'offset': 0.0}, 64: {'start': '이젠', 'end': '왼쪽이죠?', 'offset': 0.0}, 65: {'start': '길이', 'end': '바뀌었어요.', 'offset': 0.0}, 66: {'start': '높은', 'end': '돌아와요.', 'offset': 0.0}, 67: {'start': '처음엔', 'end': '돌아왔죠.', 'offset': 0.0}, 68: {'start': '이젠', 'end': '와요.', 'offset': 0.0}, 69: {'start': '두', 'end': '들어보세요.', 'offset': 0.0}}
leads={1: 18, 9: 49, 22: 49, 39: 49, 50: 49, 58: 46}
import timing098 as cadence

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

def packets(n=98):
 assert n==98
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/098-input-v3.json'
 assert sha(framing)=='39f165b24bda79ecba0f2973e02636892d010c487d7121bda595aa24402721ea'
 scan=Q/'098'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/098.json')['events']==read(framing)['studySha']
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
   if not is_game:
    needed=round(60*marks[i]["offset"])+span_ticks(i)+2
    pad=max(pad,needed-count)+score098.tail(i)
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
   c['clockFrames'].append(row['tick'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
def span_ticks(i):
 return score098.BODY[i]

def pause(i):
 if i not in score098.TICKS:
  return 0  # Each game window keeps the source length.
 if i==69:
  return 12
 path=Q/'098/blind-c997bae03f9582658f7f/audit.json'
 assert sha(path)=='91ec3c7285118f05f23d1fa53f089ad95869a8099e9fde8a45dd919e8bb1face'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score098.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 start=edges['start']
 stop=max(start+span_ticks(i),edges['end'])
 return score098.pose(i,score098.tick_for(i,v,total,start,stop))


def make():
 timing,rows=packets()
 assert len(rows)==3795 and all(r in rows for r in score098.testposes())
 assert all(row['view'] in range(1,42) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,70))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==1152 and len(set(pts))==576
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(98))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 from notes098 import events
 strikes=[note for c in cues for note in events(c)]
 assert len(strikes)==19
 for note in strikes:
  c=cues[note['cue']-1]
  idx=note['offset']
  for j in range(note['frames']):
   row=rows[c['views'][idx+j][2]]
   assert row['beat']==j and row['hz']==note['hz'] and row['id']==note['cue']
   assert row['press']>0 or j>=15
  assert note['start']==idx+c['start']
  assert note['start']+note['frames']<=c['start']+c['count']-9
 timing.update(piano=strikes,tone=sha(P/'tone098.py'),notes=sha(P/'notes098.py'))
 timing['clock']=sha(P/'timing098.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogRoom098.cs.txt'),pilotRunner=sha(P/'pilot098.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score098.py'),model=sha(P/'portal098.py'),route=sha(P/'room098.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'098'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
