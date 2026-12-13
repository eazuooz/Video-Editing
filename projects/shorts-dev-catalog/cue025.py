"""025. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math
import pilot025 as native
from score025 import shot
marks={
 3:{'sit':'의자에'},4:{'shoe':'신발도'},5:{'heel':'구두로'},6:{'under':'바닥'},
 7:{'rise':'통째로'},8:{'sit':'아까처럼'},9:{'gap':'틈이'},
 10:{'miss':'이제'},11:{'bend':'다시'},12:{'chair':'의자에'},
 13:{'clap':'손뼉을'},14:{'lift':'구두를'},15:{'test':'두','miss':'지금은'},
 16:{'knee':'무릎을'},17:{'raise':'발목만'},18:{'joint':'발목까지'},
 19:{'short':'34cm예요.'},20:{'sit':'앉으면','hand':'손도'},
 22:{'tilt':'기울면'},23:{'toe':'발끝이'},24:{'fix':'발끝부터','knee':'무릎은'},
 25:{'back':'보폭도'}
}
def packets(n=25):
 assert n==25
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/025-game.json')['windows'];scan=Q/'025'/choice['file']
 assert sha(scan)==choice['sha256']
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/15360'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   proposal=x['gameCandidates'][shot]
   orig=next(z for z in data['items'] if z['shot']==shot)
   lo,hi=orig['rangeMs']
   assert [lo,hi]==[round(1000*take[k])for k in ('start','end')]
   assert orig['rangeMs']==[lo,hi] and take['ptsSha']==sha(scan)
   source=orig['pts']
   assert all(lo*15360<=pts*1000<hi*15360 for pts in source)
   cap=len(source)
   assert cap==round((hi-lo)*.06) and take['crop']==orig['square']
   assert all(b-a==256 for a,b in zip(source,source[1:]))
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)

   offset=max(0,cap-takeCount-(39 if shot=='G1' else 10))
   source=source[offset:offset+takeCount]
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==27
 def pic(row):
  row={key:round(value,7) for key,value in row.items()}
  key=tuple(row.values())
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
 def smooth(t):
  t=max(0,min(1,t))
  return t*t*(3-2*t)
 def go(mark,span=55):
  return smooth((v-edges[mark])/min(span,max(1,total-edges[mark]-10)))
 def on(mark):
  return v>=edges[mark]
 def seat(sit,heel=0,lift=0,shorten=0):
  return shot(i,0,-16,88,220,21,6,heel,lift,shorten,sit)
 def foot(h,lift,shorten=0):
  return shot(i,1,6,13,53,heel=h,lift=lift,shorten=shorten)
 def hip(lift,shorten):
  return shot(i,2,-27,41,105,6,1,8,lift,shorten,sit=1)
 def handle(lift=0,bend=0,shorten=0,reach=1):
  return shot(i,3,22,112,72,heel=lift,lift=lift,shorten=shorten,action=bend,phase=reach)
 def leg(h):
  return shot(i,1,5,29,75,heel=h,lift=h,shorten=h)
 def detail(h,toe):
  return shot(i,6,7,10,43,heel=h,lift=h,shorten=h,toe=toe)
 if i==3:return seat(go('sit',66))
 if i==4:return shot(i,0,-16,68,172,15,5,sit=1)
 if i==5:
  if not on('heel'):return seat(1-smooth(v/60))
  return foot(8,0)
 if i==6:return foot(8,0)
 if i==7:return foot(8,8*go('rise',65))
 if i==8:return seat(go('sit',68),8,8)
 if i==9:return hip(8,0)
 if i==10:
  if v<67:return shot(i,3,8,102,166,8,3,phase=smooth(v/50))
  return handle(8*go('miss',40))
 if i==11:return handle(8,go('bend',45))
 if i==12:return hip(8,0)
 if i==13:return shot(i,4,0,88,221,phase=.1+.9*go('clap',42))
 if i==14:
  h=8*go('lift',55)
  return shot(i,4,0,128,120,heel=h,lift=h,phase=1)
 if i==15:return shot(i,4,0,137,51,heel=8,lift=8,phase=1)
 if i==16:
  # At the start only the root has moved. Return it with the knee.
  return shot(i,0,-12,89,212,10,2,8,8,8*go('knee'))
 if i==17:return leg(8*go('raise'))
 if i==18:return leg(0)
 if i==19:return leg(8*go('short',41))
 if i==20:
  if on('hand'):return shot(i,3,14,106,127,0,0,8,8,8,phase=smooth((v-edges['hand'])/34))
  h=8*go('sit',51)
  return hip(8,h)
 if i==21:return shot(i,5,0,86,214,18,5,phase=(v%62)/62)
 if i==22:return detail(8*go('tilt',70),0)
 if i==23:return detail(8,0)
 if i==24:
  if not on('knee'):return detail(8,go('fix',32))
  return shot(i,7,3,47,116,heel=8,lift=8,shorten=8,step=-15+30*go('knee',92),toe=1)
 if i==25:return shot(i,8,-9,44,121,heel=8,lift=8,shorten=8,step=-38+6*go('back',55),toe=1)
 raise ValueError(i)

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,28))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert pts==sorted(set(pts)) and len(pts)==timing['gameFrames']
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 assert min(pts)<round(346.5*15360) and max(cues[1]['sourcePts'])>=round(347.22*15360)
 assert cues[9]['edges']['miss']>=67
 assert cues[23]['edges']['knee']-cues[23]['edges']['fix']>=32
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogFitting025.cs.txt'),pilotRunner=sha(P/'pilot025.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'025'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
