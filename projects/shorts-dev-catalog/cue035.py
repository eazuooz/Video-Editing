"""035. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
import math
import pilot035 as native
from score035 import ride, WIDTH, verify as measure_projection

marks={6:{'shift':'3미터'},17:{'flip':'앞뒤로'},24:{'release':'닿을'}}

def timeline_clips(name,take,limits,need):
 cut,=take['cuts']
 ref,=[w for w in limits['items'] if w['shot']==name]
 pts=cut['pts']
 assert cut['window']==name and cut['viewport']==ref['viewport']
 assert pts==ref['pts'] and all(b-a in (16,17) for a,b in zip(pts,pts[1:]))
 assert limits['scale']=='1/1000' and 0<need<=len(pts),(name,need,len(pts))
 # Stay on actual presentation timestamps. A step varies by 1ms with this container.
 opening={'G1':40333,'G2':458800,'G3':438000,'G4':130600}[name]
 pos=min(len(pts)-need,min(range(len(pts)),key=lambda idx:abs(pts[idx]-opening)))
 result=pts[pos:pos+need]
 assert len(set(result))==need and max(abs(ts-result[0]-j*1000/60) for j,ts in enumerate(result))<1.5
 return result

def packets(n=35):
 assert n==35
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 scan=Q/'035/windows-8fa2f3a3d0ed4ee1.json'
 assert sha(scan)==read(P/'trials/035.json')['events']=='c9ef7fee1f38a6bb8cf98e156ac7163f997288f67dd30ffc2d2d45cbfa94b0bb'
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/1000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   cap=len(take['cuts'][0]['pts'])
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
 # The 6 m/s comparison runs in actual ticks across the cut between lines 8 and 9.
 # For slower explanations use one tick from the SAME roll in both panels.
 def linear(a,b,start=0,end=None):
  if end is None:end=total-9
  assert start<end
  return a+round((b-a)*min(1,max(0,(v-start)/(end-start))))
 if i<=7:
  row=ride(1,{3:linear(0,48),4:linear(48,68),5:linear(68,80),6:80,7:80}[i])
  if i<=5:row['lower']=row['upper']
  if i==6:
   a=edges['shift'];u=min(1,max(0,(v-a)/max(1,min(42,total-a-10))))
   row['lower']=round(row['bike']+3*u*u*(3-2*u),6)
  return row
 if i==8:
  assert total>91
  return ride(1,max(0,v+91-total))
 if i==9:return ride(1,min(134,91+v))
 if i in (10,11):return ride(1,134)
 if i==12:
  assert total>100
  return ride(1,min(99,max(0,v-8)),9)
 if i==13:
  # Start the new comparison slowly, then increase speed while widening the lead.
  assert total>115
  if v<=60:return ride(1,v,3)
  row=ride(1,min(v-30,85),6)
  if v<84:row['lower']=round(row['bike']+1.5+1.5*(v-60)/24,6)
  return row
 if i==14:return ride(1,linear(85,119))
 if i==16:return ride(2,linear(0,56))
 if i==17:return ride(2,linear(26,43,edges['flip'],total-12))
 if i==18:return ride(2,linear(0,30))
 if i==19:return ride(2,linear(30,56))
 if i==20:return ride(2,linear(56,109))
 if i==22:return ride(3,linear(0,60))
 if i==23:return ride(3,linear(60,95))
 if i==24:
  a=edges['release']
  tick=linear(95,100,0,a) if v<a else min(148,100+v-a)
  return ride(3,tick)
 if i==25:return ride(4,linear(0,12))
 if i==26:return ride(4,linear(12,30))
 if i==27:return ride(4,linear(30,48))
 if i==28:return ride(4,linear(48,72))
 if i==29:return ride(4,linear(72,98))
 if i==30:return ride(4,linear(98,110))
 raise ValueError(i)

def make():
 timing,rows=packets()
 measure_projection()
 def take(i):return [rows[frame[2]] for frame in timing['cues'][i-1]['views']]
 assert [r['tick'] for r in take(8)[-91:]+take(9)[:44]]==list(range(135))
 assert all(row['width']==WIDTH and 1<=row['view']<=4 for row in rows)
 assert take(24)[-1]['tick']==148 and take(30)[-1]['tick']==110

 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,33))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==timing['gameFrames'] and len(set(pts))==len(pts)
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for name in ('G1','G2','G3','G4'):
  pts=[ts for c in cues if c['shot']==name for ts in c['sourcePts']]
  assert len(pts)>30 and len(set(pts))==len(pts) and pts==sorted(pts)
  assert all(len(list(g))==1 for _,g in groupby(pts))
 timing['uniqueGameFrames']=len(set(pts0 for c in cues for pts0 in c.get('sourcePts',[])))
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogRide035.cs.txt'),pilotRunner=sha(P/'pilot035.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'035'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
