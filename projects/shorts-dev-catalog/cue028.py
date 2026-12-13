"""028. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math
import pilot028 as native
from score028 import shot
marks={
 4: {
  "end": "걸리죠."
 },
 5: {
  "start": "길"
 },
 6: {
  "start": "길만"
 },
 8: {
  "end": "걸리죠"
 },
 11: {
  "end": "보일까요?"
 },
 12: {
  "end": "등대가"
 },
 13: {
  "start": "산의"
 },
 16: {
  "end": "달라요."
 },
 21: {
  "end": "하겠죠."
 },
 23: {
  "end": "사이가"
 },
 24: {
  "start": "당겨서",
  "end": "줄이면요."
 },
 25: {
  "end": "닿아요."
 },
 29: {
  "start": "직접",
  "end": "살폈죠."
 },
 32: {
  "start": "명소",
  "end": "이동"
 }
}
def packets(n=28):
 assert n==28
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/028-game.json')['passes'][0]['sha256'];scan=Q/'028'/'windows-4a9ba0fa6a458b69.json'
 assert sha(scan)==choice
 data=read(scan);result=[];index=0;short=[];score=[];lookup={};demo=0
 assert data['scale']=='1/15360'
 for shot,group in groupby(doc['items'],lambda r:r['shot']):
  group=list(group);ticks=[math.ceil(r['samples']/400) for r in group]
  gaps=[12]*len(ticks);is_game=shot.startswith('G')
  if is_game:
   take=x['gameShots'][shot];assert take['sha256']==data['header']['video']
   proposal=read(P/'trials/028-game.json')['candidates'][shot]
   event=Q/'028/trail-events-v1.json'
   assert sha(event)==take['eventSha']
   orig=next(z for z in data['items'] if z['shot']==proposal['window'])
   lo,hi=proposal['rangeMs']
   assert [lo,hi]==[round(1000*take[k])for k in ('start','end')]
   assert take['ptsSha']==sha(scan)
   source=[i for i in orig['pts'] if proposal['firstPts']<=i<=proposal['lastPts']]
   assert source==[r[0] for r in next(z for z in read(event)['samples'] if z['shot']==shot)['frames'] if proposal['firstPts']<=r[0]<=proposal['lastPts']]
   cap=len(source)
   assert cap==proposal['availableSourceFrames'] and take['crop']==orig['square']
   assert all(b-a==256 for a,b in zip(source,source[1:]))
   if cap<sum(ticks):short.append((shot,cap,sum(ticks)))
   room=max(0,min(cap-sum(ticks),sum(gaps)))
   gaps=[room//len(ticks)+int(k<room%len(ticks)) for k in range(len(ticks))]
   takeCount=sum(ticks)+sum(gaps)
   target={'G1':35.40,'G2':60.6-(ticks[0]+gaps[0]+ticks[1]*.5)/60,'G3':34.0-takeCount/60}[shot]
   first=max(0,min(cap-takeCount,round(target*60)-source[0]//256))
   source=source[first:first+takeCount]
   assert len(source)==takeCount,(shot,takeCount,cap)
   start=index
  for r,count,pad in zip(group,ticks,gaps,strict=True):
   count+=pad;i=r['id']
   cue=dict(id=i,shot=shot,start=index,count=count,file=r['file'],sha256=r['sha256'],samples=r['samples'],silence=400*count-r['samples'])
   if is_game:cue.update(sourcePts=source[index-start:index-start+count],scale=data['scale'])
   else:demo+=count
   index+=count;result.append(cue)
 # Attach only positive whole-word edges to an animation. Deliberate holds keep the same native image.
 auditDir=Q/k/('blind-'+pin[:20]);auditPath=auditDir/'audit.json';audit=read(auditPath)
 assert audit['voice']==pin and audit['plan']==h and len(audit['items'])==len(result)==35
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
 if i not in (4,5,6,8,11,12,13,16,21,23,24,25,26,29,32):return shot(i,int(v>=total//2))
 a=edges.get('start',0);b=edges.get('end',total-10)
 assert 0<=a<b<total,(i,a,b,total)
 return shot(i,round((v-a)/(b-a),7))

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,36))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert len(pts)==len(set(pts)) and len(pts)==timing['gameFrames']
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for shot,points in {'G1':(35.7,38.5),'G2':(59.4,62.2),'G3':(30.,33.)}.items():
  present=[x for c in cues if c['shot']==shot for x in c['sourcePts']]
  assert all(b-a==256 for a,b in zip(present,present[1:]))
  assert all(min(abs(s-t*15360) for s in present)<256 for t in points),(shot,present[0]/15360,present[-1]/15360)
  if shot=='G2':assert present[0]>=56.8*15360
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogTrail028.cs.txt'),pilotRunner=sha(P/'pilot028.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'028'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
