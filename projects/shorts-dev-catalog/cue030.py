"""030. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math
import pilot030 as native
from score030 import pose as shot
marks={4: {'start': '빨간'}, 5: {'start': '오른쪽으로'}, 7: {'start': '위에서'}, 9: {'start': '똑같이'}, 10: {'start': '다가가면'}, 13: {'start': '뒤로도'}, 14: {'start': '카메라로'}, 15: {'start': '같은'}, 21: {'start': '세'}, 27: {'start': '두'}, 31: {'start': '6방향으로'}, 33: {'start': '손잡이는'}, 34: {'start': '들어온'}, 35: {'start': '옆으로'}, 37: {'start': '빛이'}, 39: {'start': '비치는'}, 40: {'start': '화면'}, 42: {'start': '흐려도'}}
from fractions import Fraction
from bisect import bisect_right

def timeline_clips(name,take,limits,need):
 # Keep the exact PTS cadence of each continuous interval. One source image
 # stays visible up to the presentation time of the next one at 60 Hz.
 cuts=take['cuts'][-2:]
 for cut in cuts:
  r=next(c for c in limits['items'] if c['shot']==cut['window'])
  t=cut['pts'];assert t==[n for n in r['pts'] if t[0]<=n<=t[-1]]
  assert cut['square']==r['square'] and all(b-a in (33,34) for a,b in zip(t,t[1:]))
 caps=[math.floor((c['pts'][-1]-c['pts'][0]+33)*.06) for c in cuts]
 if need>sum(caps):raise ValueError((name,need,caps))
 offset={'G1':.62,'G2':.34,'G3':.53}[name]
 n=min(caps[0],max(need-caps[1],round(need*offset)))
 result=[]
 for c,count,capacity in zip(cuts,[n,need-n],caps,strict=True):
  pts=c['pts']
  # Begin on an actual frame. Trim the head for the opening and the side profile.
  j=0
  if c['window'] in ('right','check'):
   while j+1<len(pts) and pts[-1]-pts[j+1]+33>=count*1000/60:j+=1
  values=[pts[bisect_right(pts,pts[j]+Fraction(1000*i,60))-1] for i in range(count)]
  assert values[-1]-pts[j]+33>=1000*(count-1)/60
  unique=list(dict.fromkeys(values))
  assert unique==pts[j:j+len(unique)]
  assert all(1<=len(list(g))<=3 for _,g in groupby(values))
  result+=values
 assert len(result)==need
 return result

def packets(n=30):
 assert n==30
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/030-game.json')['passes'][-1];scan=Q/'030'/choice['path']
 assert sha(scan)==choice['sha256']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/1000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   cap=sum(math.floor((c['pts'][-1]-c['pts'][0]+33)*.06)for c in take['cuts'][-2:])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   source=timeline_clips(shot,take,data,takeCount)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==44
 def pic(row):

  key=(row['id'],row['t'])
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
   c['edges'][label]=round(60*a)
  if c['shot'].startswith('G'):continue
  c['views']=[]
  for v in range(c['count']):
   row=pose(i,v,c['count'],c['edges'])
   c['views'].append([c['shot'],v,pic(row)])
 return dict(plan=h,voice=pin,audit=sha(auditPath),frames=index,engineFrames=demo,nativeImages=len(score),gameFrames=index-demo,cues=result,shortages=short),score

motion={4,5,7,9,10,14,15,27,31,33,34,35,37,39,40,42}
def pose(i,v,total,edges):
 if i not in motion:return shot(i,.5)
 a=edges.get('start',0);b=edges.get('end',total-10)
 if i==27:b=a+25
 assert 0<=a<b<total,(i,a,b,total)
 frame=min(b-a,max(0,v-a))
 return shot(i,round(frame/(b-a),6),frame)

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,45))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and pts==sorted(pts)
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and 1.9<len(pts)/len(set(pts))<2.1
  assert all(1<=len(list(g))<=3 for _,g in groupby(pts))
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogMirror030.cs.txt'),pilotRunner=sha(P/'pilot030.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'030'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
