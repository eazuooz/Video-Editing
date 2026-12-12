"""Make a deterministic per-frame camera score for the native Subnautica UI comparison, at 60 Hz."""
from narrate import *
from itertools import groupby
import math
def ease(x):
 u=max(0,min(1,x));return u*u*(3-2*u)
def frame(i,j,count):
 # cue id, local video frame, full length including natural pause
 sc=1 if i<8 else 2 if i<12 else 3 if i<18 else 4 if i<23 else 5
 variant,air,yaw,alarm,bubbles,refill=0,14,0,False,False,False
 # Keep the experiment fully visible while the narrator names its components.
 t=j/60
 if sc==1:
  variant=int(i==7 and j>=count-46)
 elif sc==2:
  refill=(i==9 and j>14)
  air=14 if i==8 else round(14+85*ease((j-14)/max(1,count-42))) if i==9 else 99
  variant=0 if air<99 else 1 if i==9 or (i==10 and j<22) else 2
 elif sc==3:
  variant=0 if i==14 else 1 if i==15 else 2
  air=68 if i<16 else round(68-54*ease(j/48)) if i==16 else 14
 else:
  # The last three pans replay the same trajectory at the same speed.
  if i==20:air=round(47-33*ease(j/max(1,count-16)))
  elif i in (21,22,23,24):
   j0={21:0,22:34,23:0,24:0}[i]
   turn=119+j if i==24 else max(0,j-j0)
   t=turn/60;yaw=49*ease((t-.25)/1.42)
   variant=int(i>=22);alarm=bool(variant and air<20)
   bubbles=i>=23
 return [sc,variant,air,round(yaw,5),int(alarm),int(bubbles),int(refill),round(t,6)]
def score(lines):
 out=[];clock=0;last=None
 for c in lines:
  i=c['id'];name=c['shot']
  if name.startswith('G'):continue
  if name!=last:clock=0
  last=name
  for j in range(c['count']):
   row=frame(i,j,c['count'])
   assert name=='D'+str(row[0])
   # Continuous reef motion across adjacent cues except intentional A/B resets.
   if i<=20:row[-1]=round(clock/60,6)
   if i==24:row[-1]=round(clock/60,6)
   out.append([c['start']+j,i,j]+row);clock+=1
 return out
def validate(score):
 g={i:list(a) for i,a in groupby(score,key=lambda r:r[1])}
 assert list(g)==[*range(4,12),*range(14,18),*range(20,25)]
 assert all(a[0]<b[0] for a,b in zip(score,score[1:]))
 assert g[4][0][4]==0 and g[7][-1][4]==1 and g[8][0][5]==14
 assert g[9][-1][5]==99 and all(r[4]<2 for r in g[9]) and g[10][-1][4]==2
 assert all(a[5]<=b[5] for a,b in zip(g[9],g[9][1:]))
 assert g[14][0][4]==0 and g[15][0][4]==1 and g[16][-1][5]==14
 for a,b,c in zip(g[21][:120],g[22][34:154],g[23][:120],strict=True):
  assert a[5:7]==b[5:7]==c[5:7] and a[-1]==b[-1]==c[-1]
  assert a[7:9]==[0,0] and b[7:9]==[1,0] and c[7:9]==[1,1]
 assert g[21][119][6]==49 and all(r[7]==int(r[1]>=22) for r in score)
def make():
 x,h=locked(13);doc=verify(13,h);pin=sha(proofpath(13,h))
 b=Q/'013';dest=b/('timing-'+pin[:20]+'.json')
 assert [l['id'] for l in x['lines']]==list(range(1,27))
 cues=[];at=0;short=[]
 for name,group in groupby(doc['items'],key=lambda r:r['shot']):
  rows=list(group);counts=[math.ceil(i['samples']/400) for i in rows]
  gaps=[12]*len(rows)
  if name.startswith('G'):
   cut=x['gameShots'][name];cap=cut['outExclusive']-cut['inFrame']
   if sum(counts)>cap:
    short.append((name,sum(counts),cap))
   # Never shorten or stretch any spoken syllable or any gameplay.
   budget=max(0,min(sum(gaps),cap-sum(counts)))
   gaps=[budget//len(rows)+int(j<budget%len(rows)) for j in range(len(rows))]
  if name=='G5':gaps[-1]=min(27,cap-sum(counts)) if sum(counts)<=cap else 0
  before=at
  for v,t,pad in zip(rows,counts,gaps):
   cue=dict(id=v['id'],shot=name,file=v['file'],sha256=v['sha256'],start=at,count=t+pad,samples=v['samples'],silence=(t+pad)*400-v['samples'])
   if name.startswith('G'):
    cue['sourceFirst']=cut['inFrame']+round((at-before)*1000/1001)
    cue['sourceLast']=cut['inFrame']+round((at-before+t+pad-1)*1000/1001)
    if sum(counts)<=cap:assert cue['sourceLast']<cut['outExclusive']
   cues.append(cue);at+=t+pad
 rows=score(cues);validate(rows)
 key=hashlib.sha256(json.dumps(rows).encode()).hexdigest()
 data=''.join(','.join(map(str,r))+'\n' for r in rows).encode()
 target=W/('score-'+key[:20]+'.csv')
 if not target.exists():target.write_bytes(data)
 assert target.read_bytes()==data
 output=dict(plan=h,voice=pin,frames=at,engineFrames=len(rows),gameFrames=at-len(rows),cues=cues,score=target.name,scoreSha=sha(target),shortages=short,final=False)
 if dest.exists() and read(dest)!=output:raise RuntimeError('Timing changed, use a separate revision')
 store(dest,output)
 print('Raw timing',dest.name,at,len(rows),short)
 return dest,output
if __name__=='__main__':make()
