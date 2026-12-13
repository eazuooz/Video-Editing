"""036. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot036 as native
from score036 import state,check_route
marks={5:{'color':'빨갛게'},6:{'swap':'바꾸면'},12:{'hide':'가리면'},13:{'light':'켜볼게요.'},
       14:{'flight':'새만'},21:{'move':'입구로'},23:{'giant':'상대에게'},27:{'split':'나뉘면'},
       29:{'bridge':'다리'},32:{'red':'발판은'}}

def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref,=[w for w in limits['items'] if w['shot']==name]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport']==ref['viewport']
 assert pts==ref['pts'] and all(b-a==512 for a,b in zip(pts,pts[1:]))
 assert limits['scale']=='1/15360' and 0<need<=len(pts)*2,(name,need,len(pts)*2)
 # The source is a silent native 30 fps stream. Repeat each image only for 60 fps presentation.
 head={'G1':230.8,'G2':220.0,'G3':149.0,'G4':239.90}[name]
 pos=min(len(pts)-(need+1)//2,min(range(len(pts)),key=lambda idx:abs(pts[idx]-head*15360)))
 result=[pts[pos+j//2] for j in range(need)]
 assert len(set(result))==(need+1)//2
 return result

def packets(n=36):
 assert n==36
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'036/windows-4f6ded092f369f9a.json'
 assert sha(scan)==read(P/'trials/036.json')['events']=='cdc77019084d5692fec4432fa3d59952be2251068677cad9bccca25285aca55d'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/15360'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   cap=2*len(take['cuts'][0]['pts'])
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   if shot=='G3':
    # The failed attempt ends in a cut at 151.03s. Give the second jump room to start.
    # Start line 16 at 153.10 s, so the 1.58 s word edge for the catch meets the hand.
    gaps=[246-ticks[0],27]
    assert 0<gaps[0]<115 and sum(ticks)+sum(gaps)<=cap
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
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==32
 def pic(row):

  key=tuple(sorted(row.items()))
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

def pose(i,v,total,edges):
 # Dialogue holds remain still when the point of the shot is a before/after comparison.
 def span(a,b,left=0,right=None):
  if right is None:right=total-10
  assert 0<=left<right
  return a+round((b-a)*max(0,min(1,(v-left)/(right-left))))
 def change(name,before,after):
  return before if v<edges[name] else after
 if i==3:return state(1,span(0,65))
 if i==4:return state(1,span(65,89))
 if i==5:return state(1,change('color',89,90))
 if i==6:return state(1,change('swap',134,135))
 if i==9:return state(2,span(0,62))
 if i==10:return state(2,span(62,154))
 if i==11:return state(2,span(154,179))
 if i==12:return state(2,change('hide',179,180))
 if i==13:return state(2,219 if v<edges['light'] else span(220,269,edges['light']))
 if i==14:return state(2,270 if v<edges['flight'] else span(282,360,edges['flight']))
 if i==17:return state(3,span(0,44))
 if i==18:return state(3,span(44,79))
 if i==19:return state(3,span(80,126,0,total//2))
 if i==20:return state(3,span(126,174,0,total//2))
 if i==21:return state(3,change('move',174,175))
 if i==22:return state(3,span(204,304))
 if i==23:return state(3,304 if v<edges['giant'] else span(305,360,edges['giant']))
 if i==26:return state(4,span(0,49))
 if i==27:return state(4,49 if v<edges['split'] else span(50,112,edges['split']))
 if i==28:return state(4,span(112,179))
 if i==29:return state(4,179 if v<edges['bridge'] else span(180,221,edges['bridge']))
 if i==30:return state(4,span(221,367))
 if i==31:return state(4,367)
 if i==32:
  a=edges['red']
  return state(4,span(370,381,0,a) if v<a else span(382,420,a,total-13))
 raise ValueError(i)

def make():
 timing,rows=packets()
 check_route()
 def take(i):return [rows[frame[2]] for frame in timing['cues'][i-1]['views']]
 for i,field,old,new in [(5,'flag',0,-1),(6,'flag',-1,1),(12,'tree',0,1),(13,'light',0,1),
                       (21,'reward',1,2),(23,'reward',2,3),(29,'merge',0,1)]:
  assert take(i)[0][field]==old and take(i)[-1][field]==new
 assert take(14)[-1]['bird']==1 and all(r['light']==0 for r in take(14))
 assert take(27)[-1]['split']==1 and take(30)[-1]['walk']==1
 assert all(row['view'] in (1,2,3,4) for row in rows)
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,33))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and all(1<=len(list(g))<=2 for _,g in groupby(pts))
 assert all(len(c.get('views',[]))+len(c.get('sourcePts',[]))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and all(1<=len(list(g))<=2 for _,g in groupby(pts)) and pts==sorted(pts)
  assert pts[::2]==list(range(pts[0],pts[-1]+1,512)) and pts[1::2]==pts[::2][:len(pts)//2]
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogFork036.cs.txt'),pilotRunner=sha(P/'pilot036.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'036'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
