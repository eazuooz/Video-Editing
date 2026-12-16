"""092. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot092 as native
import score092
# Exact blind tokens. Numeric words keep the notation of the recognizer.
marks={
 2: {'start': '비슷한', 'end': '봤어요.', 'offset': 0.0},
 3: {'start': '불꽃', 'end': '틀면', 'offset': 0.0},
 4: {'start': '공이', 'end': '타요', 'offset': 0.0},
 5: {'start': '이번엔', 'end': '보세요.', 'offset': 0.0},
 6: {'start': '공이', 'end': '떨어지죠.', 'offset': 0.0},
 7: {'start': '잠시', 'end': '살펴볼까요?', 'offset': 0.0},
 8: {'start': '왜', 'end': '생길까요?', 'offset': 0.0},
 10: {'start': '불꽃을', 'end': '대신', 'offset': 0.0},
 11: {'start': '주변의', 'end': '봐요', 'offset': 0.0},
 12: {'start': '계산할', 'end': '감싸요', 'offset': 0.0},
 13: {'start': '가로로', 'end': '나누고', 'offset': 0.0},
 14: {'start': '위아래로도', 'end': '나누어요.', 'offset': 0.0},
 15: {'start': '뒤쪽까지', 'end': '나누면', 'offset': 0.0},
 16: {'start': '작은', 'end': '생기죠', 'offset': 0.0},
 17: {'start': '한', 'end': '들여다볼게요.', 'offset': 0.0},
 18: {'start': '열은', 'end': '있는지', 'offset': 0.0},
 19: {'start': '탈', 'end': '남았는지', 'offset': 0.0},
 20: {'start': '공기가', 'end': '가는지는', 'offset': 0.0},
 21: {'start': '화살표로', 'end': '표시해요.', 'offset': 0.0},
 22: {'start': '연기', 'end': '적어요.', 'offset': 0.0},
 23: {'start': '맨', 'end': '넣어요.', 'offset': 0.0},
 24: {'start': '연료가', 'end': '생겨요.', 'offset': 0.0},
 25: {'start': '아직은', 'end': '밝죠.', 'offset': 0.0},
 26: {'start': '뜨거운', 'end': '밀어요.', 'offset': 0.0},
 27: {'start': '화살표를', 'end': '옮겨가요.', 'offset': 0.0},
 28: {'start': '매초', 'end': '반복해요.', 'offset': 0.0},
 29: {'start': '그런데', 'end': '덩어리', 'offset': 0.0},
 30: {'start': '불', 'end': '않죠?', 'offset': 0.0},
 31: {'start': '옆으로', 'end': '섞어보죠.', 'offset': 0.0},
 32: {'start': '곧던', 'end': '시작하죠', 'offset': 0.0},
 34: {'start': '우리도', 'end': '남겨봐요', 'offset': 0.0},
 35: {'start': '화면에', 'end': '코드를', 'offset': 0.0},
 36: {'start': 'shader라고', 'end': '해요.', 'offset': 0.0},
 37: {'start': '뜨거운', 'end': '칠해요.', 'offset': 0.0},
 38: {'start': '뒤쪽', 'end': '더하면', 'offset': 0.0},
 39: {'start': '이제', 'end': '보이죠?', 'offset': 0.0},
 40: {'start': '처음에', 'end': '보내볼게요.', 'offset': 0.0},
 41: {'start': '공이', 'end': '비워요.', 'offset': 0.0},
 42: {'start': '공기는', 'end': '해요.', 'offset': 0.0},
 43: {'start': '저', 'end': '줄었다가', 'offset': 0.0},
 44: {'start': '밑에서', 'end': '올라오면', 'offset': 0.0},
 45: {'start': '틈이', 'end': '메워지죠.', 'offset': 0.0},
 47: {'start': '이번엔', 'end': '냄비에요.', 'offset': 0.0},
 48: {'start': '냄비가', 'end': '막으면', 'offset': 0.0},
 49: {'start': '냄비', 'end': '퍼지죠?', 'offset': 0.0},
 50: {'start': '양', 'end': '올라와요.', 'offset': 0.0},
 51: {'start': '고기를', 'end': '놓으면요', 'offset': 0.0},
 52: {'start': '낮은', 'end': '닿아서', 'offset': 0.0},
 53: {'start': '양쪽', 'end': '달라져요.', 'offset': 0.0},
 54: {'start': '모양만', 'end': '달라지죠.', 'offset': 0.0},
 56: {'start': '불만', 'end': '어색할까요?', 'offset': 0.0},
 57: {'start': '보세요.', 'end': '밝기예요.', 'offset': 0.0},
 58: {'start': '빛나는', 'end': '그려요.', 'offset': 0.0},
 59: {'start': '밝을수록', 'end': '생각해보죠.', 'offset': 0.0},
 60: {'start': '그', 'end': '곳에', 'offset': 0.0},
 61: {'start': '작은', 'end': '둡니다.', 'offset': 0.0},
 62: {'start': '점에', 'end': '정해요.', 'offset': 0.0},
 63: {'start': '오른쪽으로', 'end': '보내볼게요.', 'offset': 0.0},
 64: {'start': '불도', 'end': '쏠려요.', 'offset': 0.0},
 65: {'start': '그럼', 'end': '할까요?', 'offset': 0.0},
 66: {'start': '1초에', 'end': '그리려면', 'offset': 0.0},
 67: {'start': '한', 'end': '밀리초예요.', 'offset': 0.0},
 68: {'start': '참고한', 'end': '결과예요.', 'offset': 0.0},
 69: {'start': '불에만', 'end': '들었대요.', 'offset': 0.0},
 70: {'start': '장비와', 'end': '달라요.', 'offset': 0.0},
 72: {'start': '모닥불', 'end': '보세요.', 'offset': 0.0},
 73: {'start': '공이', 'end': '나면', 'offset': 0.0},
 74: {'start': '돌까지', 'end': '보이죠?', 'offset': 0.0},
}
leads={1: 16, 9: 27, 33: 24, 46: 24, 55: 26, 71: 17}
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

def packets(n=92):
 assert n==92
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/092-input-v3.json'
 assert sha(framing)=='2bebabd9a04d8eec448a0632b0ad7a80514ee6476a2a42b0e182def45cde492d'
 scan=Q/'092'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/092.json')['events']==read(framing)['studySha']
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==74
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
 return score092.TICKS[i]

def pause(i):
 if i not in score092.TICKS:
  return 0  # Each game window keeps the source length.
 if i==74:
  return 12
 path=Q/'092/blind-28274be052a48bfbc265/audit.json'
 assert sha(path)=='2bd4e69984a9109a289dd63f249b4f8b2ff3661021d5cd7b3dd7005d921632c0'
 current,following=read(path)['items'][i-1:i+1]
 assert current['id']==i and following['id']==i+1
 end=math.ceil(round(current['seconds']*24000)/400)*1000/60
 natural=round(end-current['lastActiveMs']+following['firstActiveMs'])
 minimum,target=(3,218) if i in {end for _,end in score092.SCENES} else (1,133)
 return max(minimum,math.ceil((target-natural)*.06))

def pose(i,v,total,edges):
 last=score092.TICKS[i]
 start=edges['start']
 dist=span_ticks(i)
 stop=max(start+dist,edges['end'])
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score092.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert len(rows)==2788 and all(r in rows for r in score092.testposes())
 assert all(row['view'] in range(1,53) for row in rows)
 assert timing['frames']<=10800,timing['frames']
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,75))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames']==894 and len(set(pts))==894
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['lead']*400<=c['silence'] for c in cues)
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4','G5','G6'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  source=read(planpath(92))['gameShots'][name]['cuts'][0]['pts']
  cadence.validate(source,pts)
 timing['clock']=sha(P/'timing089.py')
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogHearth092.cs.txt'),pilotRunner=sha(P/'pilot092.py'),shader=sha(native.editor/'Hearth092.shader'),motion=sha(P/'score092.py'),model=sha(P/'flame092.py'),route=sha(P/'cook092.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'092'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
