"""026. Native views, sample counts and game timestamps tied to blind words."""
from narrate import *
from itertools import groupby
from fractions import Fraction
import math
import pilot026 as native
from score026 import shot
marks={
 3:{'five':'5와'},6:{'odd':'홀수면','even':'짝수면'},
 7:{'four':'넷이'},8:{'right':'오른쪽에'},9:{'name':'입력'},10:{'first':'열쇠부터'},
 12:{'four':'넷이','open':'열리는'},13:{'stuck':'옮길'},14:{'name':'출력'},
 15:{'odds':'확률부터'},16:{'odd':'홀수는'},17:{'four':'다음'},18:{'reveal':'먼저'},
 24:{'back':'한'},25:{'discard':'고를'},26:{'play':'새로'},27:{'next':'다음'},
 30:{'one':'꼭'},31:{'odd':'홀수면','even':'짝수면'},32:{'safe':'왼쪽이'}
}
def packets(n=26):
 assert n==26
 x,h=locked(n);doc=verify(n,h);pin=sha(proofpath(n,h));k=f'{n:03}'
 choice=read(P/'trials/026-game.json')['windows'];scan=Q/'026'/'windows-36612c8e432adbfd.json'
 assert sha(scan)==choice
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
   if shot=='G2':gaps[-1]+=min(44,max(0,cap-sum(ticks)-sum(gaps)))
   takeCount=sum(ticks)+sum(gaps)

   if shot=='G1':
    offset=max(0,cap-takeCount-30)
   elif shot=='G2':
    # Keep the two discarded cards, the incoming two, and the five played cards in one take.
    offset=max(0,min(cap-takeCount,round((28.7-lo/1000)*60)-sum(ticks[:2])-sum(gaps[:2])))
   else:
    offset=max(0,min(cap-takeCount,round((51.86-lo/1000)*60)-ticks[0]-gaps[0]))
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
 # A move can have several physically distinct states. Only boundaries refer to speech.
 def ramp(a,b):
  assert a<b,(i,a,b,total)
  return min(1,max(0,(v-a)/(b-a)))
 def go(mark,duration=74):
  a=edges[mark];return ramp(a,min(a+duration,total-9))
 if i in (5,15):t=0
 elif i in (6,9,11,14,17,19,27,28,29,32,33):t=1
 elif i==3:t=go('five',78)
 elif i==4:t=ramp(0,total-15)
 elif i==7:
  at=edges['four']
  t=.72*ramp(0,at)+.28*ramp(at,min(total-8,at+34))
 elif i==8:t=go('right')
 elif i==10:t=go('first',95)
 elif i==12:
  at=edges['four'];door=edges['open']
  t=.72*ramp(0,at)+.28*ramp(door,min(total-8,door+42))
 elif i==13:t=go('stuck',68)
 elif i==16:t=go('odd',104)
 elif i==18:t=go('reveal',68)
 elif i==24:t=go('back',110)
 elif i==25:t=go('discard',94)
 elif i==26:t=go('play',113)
 elif i==30:t=go('one',74)
 elif i==31:
  t=.5*ramp(edges['odd'],edges['even']-8) if v<edges['even'] else 1
 else:raise ValueError(i)
 return shot(i,t)

def make():
 timing,rows=packets()
 assert not timing['shortages'],timing['shortages']
 cues=timing['cues'];assert [c['id'] for c in cues]==list(range(1,36))
 pts=[ts for c in cues for ts in c.get('sourcePts',[])]
 assert pts==sorted(set(pts)) and len(pts)==timing['gameFrames']
 assert all(len(c.get('views',c.get('sourcePts')))==c['count'] for c in cues)
 assert sum(len(c.get('views',[])) for c in cues)==timing['engineFrames']
 assert all(c['samples']+c['silence']==c['count']*400 for c in cues)
 assert all(c['start']+c['count']==n['start'] for c,n in zip(cues,cues[1:]))
 assert set(j for c in cues for fr in c.get('views',[]) for j in fr[2:])==set(range(len(rows)))
 for shot,points in {'G1':(18.6,21.3),'G2':(27.6,28.85,31.3,32.35),'G3':(51.8,53.1)}.items():
  present=[x for c in cues if c['shot']==shot for x in c['sourcePts']]
  assert all(present[0]<=round(t*15360)<=present[-1] for t in points),(shot,present[0]/15360,present[-1]/15360)
 data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in rows).encode()
 key=native.digest(data)
 target=W/('score-'+key[:20]+'.jsonl')
 if not target.exists():
  with target.open('xb') as fp:fp.write(data)
 assert sha(target)==key
 timing.update(score=target.name,scoreSha=key,implementation=sha(Path(__file__)),nativeSource=sha(P/'CatalogChoice026.cs.txt'),pilotRunner=sha(P/'pilot026.py'))
 probe=native.digest(json.dumps(timing,sort_keys=True).encode())
 dest=Q/'026'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
 if not dest.exists():store(dest,timing)
 assert read(dest)==timing
 return dest,timing
if __name__=='__main__':
 path,result=make()
 print(path,sha(path),{k:v for k,v in result.items() if type(v)==int})
