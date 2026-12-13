"""027. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math
import pilot027 as native
from score027 import shot
marks={
 3:{'start':'연기','end':'세웠어요.'},5:{'start':'옆으로','end':'얇아집니다.'},
 7:{'start':'그림이','end':'돌아요.'},8:{'name':'빌보드예요.'},
 12:{'start':'벽에','end':'연기는'},15:{'start':'빈칸만','end':'멈춰요.'},
 16:{'start':'구멍을','end':'어떻게'},18:{'start':'높이로','end':'볼게요.'},
 20:{'start':'카메라에서','end':'그어보세요.'},21:{'start':'많이','end':'빛이'},
 24:{'name':'부피'},25:{'start':'가운데만'},27:{'start':'보면','end':'연기를'},
 17:{'start':'연기가','end':'퍼져요.'},22:{'start':'옆에서','end':'연기가'},
 23:{'start':'눈에','end':'밝아져요.'},28:{'start':'바람도'},29:{'start':'연기를','end':'필요하죠.'},
}
def packets(n=27):
 assert n==27
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/027-game.json')['passes'][-1]['sha256'];scan=Q/'027'/'windows-238e1877b35c68e1.json'
 assert sha(scan)==choice
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/60000'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   proposal=read(P/'trials/027-game.json')['candidates'][shot]
   event=Q/'027/fire-events-v1.json'
   assert sha(event)==take['eventSha']
   orig=next(z for z in data['items'] if z['shot']==proposal['window'])
   lo,hi=proposal['rangeMs']
   assert [lo,hi]==[round(1000*take[k])for k in ('start','end')]
   assert take['ptsSha']==sha(scan)
   source=[i for i in orig['pts'] if lo*60<=i<hi*60]
   assert source==[r[0] for r in next(z for z in read(event)['samples'] if z['shot']==shot)['frames']]
   cap=len(source)
   assert cap==proposal['availableSourceFrames'] and take['crop']==orig['square']
   assert all(b-a==1001 for a,b in zip(source,source[1:]))
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   if shot=='G2':gaps[-1]+=min(30,max(0,cap-sum(ticks)-sum(gaps)))
   takeCount=sum(ticks)+sum(gaps)
   def cut(pts,count):
    assert count<=len(pts) and 0<count<=500,(shot,len(pts),count)
    return [pts[round(j*1000/1001)] for j in range(count)]
   if shot=='G1':source=cut(source[max(0,cap-takeCount-65):],takeCount)
   elif shot=='G2':source=cut(source,takeCount)
   else:
    tail=[x for x in source if x>=396.55*60000]
    if takeCount<=len(tail):source=cut(tail,takeCount)
    else:
     lead=ticks[0]+gaps[0]
     early=[x for x in source if 392.25*60000<=x<395.5*60000]
     source=cut(early,lead)+cut(tail,takeCount-lead)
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
 # Keyframes describe when the visible experiment starts and ends.
 if i in (9,10,11,19,24,26):return shot(i,int(v>=(total//2)) if i>=19 else v/(total-1))
 a=edges.get('start',0);b=edges.get('end',total-10)
 assert 0<=a<b<total,(i,a,b,total)
 return shot(i,(v-a)/(b-a))

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,33))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts)) and len(pts)==timing['gameFrames']
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for shot,points in {'G1':(387.32,387.72),'G2':(740.7,),'G3':(398.2,400.6)}.items():
  present=[x for c in cues if c['shot']==shot for x in c['sourcePts']]
  assert present==sorted(present)
  assert all(min(abs(s-t*60000) for s in present)<1001 for t in points),(shot,present[0]/60000,present[-1]/60000)
  if shot=='G3':assert not any(395.5*60000<=s<396.55*60000 for s in present)
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogPlume027.cs.txt'),pilotRunner=sha(P/'pilot027.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'027'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
