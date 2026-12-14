"""055. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot055 as native
import score055
marks={3: {'start': '두'}, 4: {'start': '일정하게', 'end': '뚝'}, 5: {'start': '끝에서', 'end': '멈춰요.'}, 6: {'start': '시간엔'}, 7: {'start': '뚜껑이', 'end': '있어요'}, 8: {'start': '움직임을', 'end': '볼까요?'}, 11: {'start': '뚜껑이', 'end': '그려봐요.'}, 12: {'start': '가로는', 'end': '정도예요.'}, 13: {'start': '시간을', 'end': '나눴어요.'}, 14: {'start': '같은', 'end': '직선이'}, 15: {'start': '멈추기', 'end': '그대로예요.'}, 16: {'start': '마지막엔', 'end': '움직여야겠죠?'}, 17: {'start': '출발도', 'end': '바꿔볼까요?'}, 18: {'start': '끝이', 'end': '0이에요.'}, 19: {'start': '조건에', 'end': '3차예요.'}, 20: {'start': '곡선을', 'end': '해요.'}, 23: {'start': '출발하는', 'end': '차이가'}, 24: {'start': '세게', 'end': '빨라져요.'}, 25: {'start': '바뀌는', 'end': '가속도라고'}, 26: {'start': '가속도도', 'end': '맞춰볼게요.'}, 27: {'start': '쓰면', 'end': '열리죠.'}, 28: {'start': '16', 'end': '10'}, 29: {'start': '이름은', 'end': '스무더스텝이에요'}, 32: {'start': '보상을', 'end': '반동을'}, 33: {'start': '이번엔', 'end': '놓아봐요.'}, 34: {'start': '원래', 'end': '올라요.'}, 35: {'start': '그', 'end': '1이에요.'}, 36: {'start': '이렇게', 'end': '이어붙여요.'}, 37: {'start': '바닥에', 'end': '열려요'}, 38: {'start': '튀면', 'end': '열려요'}, 39: {'start': '이게', 'end': '바운스예요.'}, 42: {'start': '중간만', 'end': '할까요?'}, 43: {'start': '절반의', 'end': '써요.'}, 44: {'start': '끝은', 'end': '열리죠.'}, 45: {'start': '빠를', 'end': '3배예요.'}, 46: {'start': '이름은', 'end': '아웃큐빅이에요.'}, 47: {'start': '모양을', 'end': '있어요'}, 48: {'start': '곡선에는', 'end': '있어요'}, 49: {'start': '고정하고', 'end': '옮겨요.'}, 50: {'start': '칸을', 'end': '남아요.'}}

def timeline_clips(name,take,limits,need):
 pts=[]
 for cut in take['cuts']:
  ref=limits['shots'][cut['window']]
  assert ref['viewport']==cut['viewport']
  assert cut['pts']==[p for p in ref['pts']if round(15360*take['start'])<=p<round(15360*take['end'])]
  pts.extend(cut['pts'])
 assert all(z-a==256 for a,z in zip(pts,pts[1:]))
 return pts

def packets(n=55):
 assert n==55
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 framing=P/'trials/055-input.json'
 assert sha(framing)=='4e05eb9d2d7239f771933283b8e3a3016573102da8ff13456dfb36e74a59ab45'
 scan=Q/'055'/read(framing)['sourceStudy']
 assert sha(scan)==read(P/'trials/055.json')['events']=='5bed1e4fa3f2c7636c58d6b95b771641fefb44bf06b69bc8a4d3dc2cd6da21d2'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[pause(r['id']) for r in group];is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['source']
   cap=sum(len(part['pts'])for part in take['cuts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,cap-sum(ticks))
   assert len(group)==2 and room>=14,(shot,room)
   # Match each second observation to the source. In G5 name the white pair before it disappears.
   transition={'G2':172,'G1':154,'G3':104,'G4':164,'G5':126,'G6':288}[shot]
   first=min(room-7,max(7,transition-ticks[0]))
   gaps=[first,room-first]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   assert takeCount==len(source),(shot,takeCount,len(source))
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   i=r['id']
   if not is_game:pad+=max(0,score055.span(i)[1]+late.get(i,0)-count)
   count+=pad
   lead=min(max(0,pad-5),{1:9,2:10,9:22,10:10,21:12,22:12,30:17,31:10,40:32,41:8,51:138,52:17}.get(i,0))
   cue=dict(id=i,shot=shot,lead=lead,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale='1/15360')
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==52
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
  for label,word in marks.get(i,{}).items():
   hits=[w for w in raw['words'] if w['text'].strip()==word]
   assert len(hits)==1,(i,label,word)
   a,b=hits[0]['timestamp'];assert 0<=a<b<=c['samples']/24000+.0001
   c['edges'][label]=c['lead']+round(60*a)
  if c['shot'].startswith('G'):continue
  if i in score055.CLOCK:
   start=c['edges']['start']
   assert start+score055.TICKS[i]<c['count'],(i,c['count'],start)
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

# Advance the simulation in whole steps. Speech marks determine the hold and reveal.
late={}
def pause(i):
 return 20 if i in score055.ENDS else 13

def pose(i,v,total,edges):
 _,last=score055.span(i)
 start=edges['start']
 stop=start+last if i in score055.CLOCK else max(start+last,edges.get('end',total-pause(i)))
 assert stop-start>=last and stop<total,(i,total,edges,last)
 u=min(stop-start,max(0,v-start))
 return score055.pose(i,last*u//(stop-start))

def make():
 timing,rows=packets()
 assert all(r in rows for r in score055.testposes())
 assert all(row['view'] in range(1,10) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,53))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts))==timing['gameFrames']==2070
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
 for name,time in [('G1',43.5),('G2',207.75),('G3',125),('G4',190),('G5',253),('G6',323)]:
  assert time*15360 in actual[name]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogChest055.cs.txt'),pilotRunner=sha(P/'pilot055.py'),shader=sha(native.editor/'DevSpatial.shader'),motion=sha(P/'easing055.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'055'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
