"""087. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot087 as native
import score087
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '저도', 'end': '봤을까요?', 'offset': 0.0},
 3: {'start': '사진', 'end': '알아보죠', 'offset': 0.0},
 4: {'start': '왼쪽은', 'end': '파랑이', 'offset': 0.0},
 5: {'start': '오른쪽은', 'end': '노랑이에요.', 'offset': 0.0},
 6: {'start': '렌즈', 'end': '보세요.', 'offset': 0.0},
 7: {'start': '파랑이가', 'end': '나오자.', 'offset': 0.0},
 8: {'start': '노랑이의', 'end': '보여요.', 'offset': 0.0},
 9: {'start': '같은', 'end': '오른쪽은요?', 'offset': 0.0},
 10: {'start': '아직', 'end': '보여요.', 'offset': 0.0},
 12: {'start': '위에서', 'end': '이으면', 'offset': 0.0},
 13: {'start': '선은', 'end': '하나예요.', 'offset': 0.0},
 14: {'start': '같은', 'end': '있다면', 'offset': 0.0},
 15: {'start': '동시에', 'end': '보이겠죠?', 'offset': 0.0},
 16: {'start': '그런데', 'end': '게임에선', 'offset': 0.0},
 17: {'start': '서로', 'end': '있어요.', 'offset': 0.0},
 18: {'start': '파랑이가', 'end': '누르면', 'offset': 0.0},
 19: {'start': '내', 'end': '떠요.', 'offset': 0.0},
 20: {'start': '노랑이는', 'end': '기다리죠.', 'offset': 0.0},
 21: {'start': '처음', 'end': '놓고', 'offset': 0.0},
 22: {'start': '칸은', 'end': '장.', 'offset': 0.18},
 23: {'start': '1초에', 'end': '볼게요.', 'offset': 0.0},
 24: {'start': '이', 'end': '입력이', 'offset': 0.0},
 25: {'start': '서버에', 'end': '칸', 'offset': 0.0},
 26: {'start': '서버에서', 'end': '노랑이까지', 'offset': 0.0},
 27: {'start': '세', 'end': '걸려요.', 'offset': 0.0},
 28: {'start': '움직임을', 'end': '보여주려고', 'offset': 0.0},
 29: {'start': '한', 'end': '그려볼게요.', 'offset': 0.0},
 30: {'start': '둘에', 'end': '더', 'offset': 0.0},
 31: {'start': '6장', 'end': '차이죠', 'offset': 0.0},
 32: {'start': '시간으로는', 'end': '.1초예요.', 'offset': 0.0},
 34: {'start': '핑은', 'end': '갔다', 'offset': 0.0},
 35: {'start': '돌아오는', 'end': '시간이에요.', 'offset': 0.0},
 36: {'start': '오가는', 'end': '치고', 'offset': 0.0},
 37: {'start': '노랑이', 'end': '바꿔볼게요.', 'offset': 0.0},
 38: {'start': '왕복', 'end': '칸이면', 'offset': 0.0},
 39: {'start': '오는', 'end': '칸이죠.', 'offset': 0.0},
 40: {'start': '그러면', 'end': '보이고', 'offset': 0.0},
 41: {'start': '왕복', 'end': '12칸이면', 'offset': 0.0},
 42: {'start': '9장이나', 'end': '늦어져요.', 'offset': 0.0},
 43: {'start': '이렇게', 'end': '쪽이', 'offset': 0.0},
 44: {'start': '먼저', 'end': '이점을', 'offset': 0.0},
 45: {'start': '피커스', 'end': '해요', 'offset': 0.0},
 47: {'start': '다시', 'end': '차이에요.', 'offset': 0.0},
 48: {'start': '이번엔', 'end': '돌아가요.', 'offset': 0.0},
 49: {'start': '시계의', 'end': '되면', 'offset': 0.0},
 50: {'start': '파랑이가', 'end': '사라져요.', 'offset': 0.0},
 51: {'start': '노랑이', 'end': '보세요.', 'offset': 0.0},
 52: {'start': '아직', 'end': '보이죠?', 'offset': 0.0},
 53: {'start': '16번째', 'end': '찍어요.', 'offset': 0.0},
 54: {'start': '6칸', 'end': '보니까', 'offset': 0.0},
 55: {'start': '열에서', 'end': '남죠', 'offset': 0.0},
 57: {'start': '사진을', 'end': '신호도', 'offset': 0.0},
 58: {'start': '서버에', 'end': '필요해요', 'offset': 0.0},
 59: {'start': '19에', 'end': '땐', 'offset': 0.0},
 60: {'start': '서버에선', 'end': '뒤에요.', 'offset': 0.0},
 61: {'start': '그럼', 'end': '무효일까요?', 'offset': 0.0},
 62: {'start': '사진에', 'end': '건', 'offset': 0.0},
 63: {'start': '파랑이의', 'end': '열이에요', 'offset': 0.0},
 64: {'start': '서버까지', 'end': '걸렸으니', 'offset': 0.0},
 65: {'start': '12의', 'end': '기록했죠.', 'offset': 0.0},
 66: {'start': '두', 'end': '7칸이에요.', 'offset': 0.0},
 67: {'start': '그때', 'end': '꺼내보니', 'offset': 0.0},
 68: {'start': '흰', 'end': '보여요.', 'offset': 0.0},
 69: {'start': '사진을', 'end': '인정해줍니다.', 'offset': 0.0},
 70: {'start': '이렇게', 'end': '게', 'offset': 0.0},
 71: {'start': '지연', 'end': '예예요.', 'offset': 0.0},
 72: {'start': '그런데', 'end': '실험에서', 'offset': 0.0},
 73: {'start': '다섯', 'end': '되짚으면요.', 'offset': 0.0},
 74: {'start': '19에서', 'end': '빼면', 'offset': 0.0},
 75: {'start': '가장', 'end': '14시죠.', 'offset': 0.0},
 76: {'start': '이땐', 'end': '숨었죠', 'offset': 0.0},
 77: {'start': '같은', 'end': '탈락해요.', 'offset': 0.0},
 79: {'start': '아까', 'end': '땐', 'offset': 0.0},
 80: {'start': '표시도', 'end': '칸', 'offset': 0.0},
 81: {'start': '다섯', 'end': '들어오죠.', 'offset': 0.0},
 82: {'start': '7칸까지', 'end': '허용하면', 'offset': 0.0},
 83: {'start': '노랑이', 'end': '인정되지만', 'offset': 0.0},
 84: {'start': '아까', 'end': '파랑이는', 'offset': 0.0},
 85: {'start': '숨고', 'end': '거예요.', 'offset': 0.0},
}
leads={1: 18, 11: 34, 33: 44, 46: 32, 56: 32, 78: 40}
import timing087 as cadence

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

def packets(n=87):
 assert n==87
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/087-input-v2.json'
 assert sha(framing)=='e029db6c80dd0698c62ed2ca1cab503dcbf6120544fcd2e19ec5b7e2605c0c1a'
 scan=Q/'087'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/087.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==85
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
 return score087.TICKS[i]

def pause(i):
 if i not in score087.TICKS:
  return 0  # Each game window keeps the source length.
 if i==85:
  return 12
 path=Q/'087/blind-d8ea062334a3fb64eed2/audit.json'
 assert sha(path)=='8d324c3a929972b54a5b23855ef2c15693d8e180e076d9caf5d759ced1d76eb5'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in score087.ENDS else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score087.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score087.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==3187 and all(r in rows for r in score087.testposes())
 assert all(row['view'] in range(1,38) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,86))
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
  source=read(planpath(87))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing087.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogCorner087.cs.txt'),pilotRunner=sha(P/'pilot087.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'score087.py'),model=sha(P/'corner087.py'),route=sha(P/'snackmesh078.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'087'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
