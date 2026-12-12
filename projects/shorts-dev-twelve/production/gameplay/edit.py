from newvoice import *
import take,film,check,master,av
from take import stamp,sf,np,Image
from film import txt,ImageDraw,gold,mint
from functools import lru_cache
# first v1 cue after each block, source ranges (seconds), dialogue boundaries
plans={
'01':([1,8,12],[3,8],[('01_4',14.8,25.8),('01_4',35.2,52.8),('01_4',59,71.6)]),
'02':([1,7,11],[3,6],[('02_0',38,56),('02_0',204,229),('02_0',425,454)]),
'03':([1,4,10],[4,7],[('03d_3',116.4,138),('03d_0',34.6,46.6),('03d_3',181,206)]),
'04':([1,5,7],[3,6],[('04b_2',0,11.8),('04b_2',11.8,24),('04b_2',24.5,37.95)]),
'05':([2,4,10],[2,6],[('05c_5',3.8,11.2),('05c_5',11.2,24.7),('05c_5',25,33.4)]),
'06':([2,5,10],[3,6],[('06b_1',8,16.6),('06b_1',16.6,25.7),('06b_1',30.15,44.65)]),
'07':([1,6,9],[3,6],[('07b_0',135,147),('07b_0',147,159),('07b_0',159,172)]),
'08':([1,5,9],[3,6],[('08c_0',12.45,22),('08_1',75,87),('08c_0',22,34.7)]),
'09':([3,6,10],[3,6],[('09c_1',87.5,98.5),('09c_1',98.5,109.5),('09c_1',109.5,121.5)]),
'10':([1,10,11],[4,8],[('10c_0',.7,16.1),('10d_3',52,77),('10d_3',83,99)]),
'11':([1,4,11],[4,7],[('11_0',42,69),('11_0',149,169),('11_0',202,227)]),
'12':([2,5,7],[3,6],[('12b_0',54.4,68.6),('12b_0',71,89.85),('12b_0',89.85,102.9)])}
omit={'02':[5]}
film.H=X;film.W=B/'work'
for module in [check,master]:
 module.H=X;module.A=A;module.W=W;module.O=O;module.Q=Q
def chunk(c):
 path=A/(c['key']+'.wav')
 x,sr=sf.read(path,dtype='float32');assert sr==24000 and x.ndim==1
 a=x[:len(x)//960*960].reshape(-1,960)
 assert len(a)>2 and np.isfinite(x).all() and abs(x).max()>.01
 db=10*np.log10(np.mean(a*a,axis=1)+1e-10)
 act=db[db>db.max()-25];med=float(np.median(act))
 diff=float(np.median(act[len(act)//2:])-np.median(act[:len(act)//2]))
 gain=min(10,max(-10,-21.5-med),-1-20*math.log10(abs(x).max()))
 c.update(samples=len(x),source=sha(path),gain=round(gain,2),halfDeltaDb=round(diff,2),count=math.ceil(len(x)/400))
 return x*10**(gain/20)
def prep(k,trial=False):
 ep=read(H/f'timeline-{k}.json');old=ep['cues'];target=ep['frames']
 prev,sr=sf.read(B/'audio'/f'{k}-voice.wav',dtype='float32')
 assert len(prev)==target*400 and sr==24000
 idx,ends,shots=plans[k];defs=extra[k];new=defs['cues']
 blocks=[];xs={};meta=[]
 for b,(a,z) in enumerate(zip([0]+ends,ends+[len(new)])):
  src,at,stop=shots[b];m=read(G/(src+'.json'))
  assert stop<=float(m['probe']['format']['duration'])
  meta.append(m)
  group=[]
  for i in range(a,z):
   if i in omit.get(k,[]):continue
   c=dict(new[i],kind='game',block=b,tag=defs['tags'][b],src=src,game=({'10c_0':'GTA 바이스 시티 · reVC','10d_3':'GTA V'}.get(src,defs['game'])))
   if (A/(c['key']+'.wav')).exists():xs[i]=chunk(c)
   elif trial:c.update(count=0)
   else:raise ValueError(c)
   group.append((i,c))
  blocks.append(group)
 caps=[round((z-a)*60) for _,a,z in shots]
 mins=[sum(c['count'] for _,c in g) for g in blocks]
 if trial:
  print(k,mins,caps,'left',target-sum(mins),'delta',[x-y for x,y in zip(caps,mins)],'lengths',[c['count'] for g in blocks for _,c in g]);return
 assert min(c-m for c,m in zip(caps,mins))>=0 and sum(mins)<=target<=sum(caps),(k,mins,caps,target)
 lens=mins[:]
 for j in range(target-sum(lens)):
  b=min((i for i in range(3) if lens[i]<caps[i]),key=lambda i:((lens[i]-mins[i])/len(blocks[i]),i))
  lens[b]+=1
 n=0;track=[];tl=[];sources=[]
 for i,orig in enumerate(old):
  if i in idx:
   b=idx.index(i);src,at,stop=shots[b];g=blocks[b];rest=lens[b]-mins[b]
   if (k,b) in [('04',2),('06',1)]:at=stop-lens[b]/60
   offset=0;m=meta[b]
   assert sha(G/m['name'])==m['sha256']
   sources.append(dict(src=src,start=n,count=lens[b],inTime=at,outTime=at+lens[b]/60,**{t:m[t] for t in ['url','author','title','sha256','license','name']}))
   for j,(u,c) in enumerate(g):
    nf=c['count']+rest//len(g)+(j<rest%len(g))
    if (k,b)==('06',2):nf+=[35,31,-27,-39][j]
    c.update(start=n,count=nf,sourceStart=at+offset/60,offset=offset,span=lens[b],inTime=at)
    track.append(np.pad(xs[u],(0,nf*400-len(xs[u]))));tl.append(c);n+=nf;offset+=nf
  st=orig['start'];nf=orig['count']
  track.append(prev[st*400:(st+nf)*400]);tl.append(dict(orig,start=n,kind='unity',old_i=i,originalStart=st));n+=nf
 assert n==2*target
 ep.update(frames=n,cues=tl,sources=sources,originalFrames=target,gameFrames=target,unityFrames=target,publicUseConfirmed=False)
 d=O/k;d.mkdir(exist_ok=True)
 sf.write(A/f'{k}-voice.wav',np.concatenate(track),24000,subtype='FLOAT')
 for lang in ['ko','en']:
  (d/(lang+'.srt')).write_text(''.join(f"{i+1}\n{stamp(c['start'])} --> {stamp(c['start']+c['count'])}\n{c[lang]}\n\n" for i,c in enumerate(tl)),'utf8')
 save(X/f'timeline-{k}.json',ep)
 for i in range(len(tl)):film.label(k,i)
 print(k,lens,n,'new levels',[(c['key'],c['gain'],c['halfDeltaDb']) for c in tl if c['kind']=='game' and (abs(c['gain'])>6 or c['halfDeltaDb']<-5)],flush=True)
if __name__=='__main__':
 for k in sys.argv[2:] or episodes:prep(k,sys.argv[1]=='trial')
