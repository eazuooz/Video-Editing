from build3 import *
import edit,render,soundtrack
from edit import film,check,master,take,Image,np,sf,plans,av,stamp,ImageDraw,txt,gold,mint
from itertools import groupby
for m in [film,master,check,soundtrack]:
 m.H=Z;m.A=A;m.W=W;m.Q=Q;m.O=O
render.X=common.X=Z
def stages(k):
 return groupby(read(Z/f'timeline-{k}.json')['cues'],lambda c:c['stage'])
def prep(k,trial=False):
 ep=book[k];cs=ep['cues'];xs=[];n=0
 # Align the narrated observation with its original gameplay event.
 for e,stage,i in [('01','b',7),('04','b',5),('07','b',3),('12','b',3)]:
  if k==e:
   c=extra[k]['cues'][i]
   if k=='04':
    oldc=next(c for c in cs if c['stage']=='c' and c['key']=='04-05');cs.remove(oldc)
    cs.insert(next(j for j,x in enumerate(cs) if x['stage']=='c'),dict(extra[k]['cues'][6],origin=2,stage='c',tag='윤곽으로 충분할까?'))
   j=next(j for j,x in enumerate(cs) if x['stage']==stage)
   if k in ('01','04'):j=max(j for j,x in enumerate(cs) if x['stage']==stage)+1
   cs.insert(j,dict(c,tag=cs[j-1 if k in ('01','04') else j]['tag'],stage=stage,origin=2))
 if k=='06':
  c=next(c for c in cs if c['origin']==2 and c['key']=='06-06')
  cs.remove(c);cs.insert(next(j for j,v in enumerate(cs) if v['stage']=='c'),c)
  c.update(stage='c',tag='정산과 저장은 다르다')
  j=next(j for j,v in enumerate(cs) if v['stage']=='b')
  cs.insert(j,dict(extra[k]['cues'][3],stage='b',tag='저장 공간의 한계',origin=2))
 if k=='09':
  c=next(c for c in cs if c['origin']==2 and c['key']=='09-06')
  cs.remove(c);cs.insert(next(j for j,v in enumerate(cs) if v['stage']=='c'),c)
  c.update(stage='c',tag='가락은 이어진다')
 old={c['key']:c for c in read(H/f'timeline-{k}.json')['cues']}
 for i,c in enumerate(cs):
  o=c['origin']
  folder=[None,B/'audio'/old.get(c['key'],{}).get('subdir',''),V/'audio',A][o]
  path=folder/(c['key']+'.wav')
  if o==1:assert sha(path)==old[c['key']]['source']
  if trial and not path.exists():
   c.update(count=180);xs.append(np.zeros(180*400));continue
  edit.A=folder
  x=edit.chunk(c);xs.append(x)
  c['count']+=12 if i<len(cs)-1 else 27
  if k=='09':c['count']=60*math.ceil((c['count']-8)/60)
 sources=[];track=[]
 for stage,g in groupby(cs,lambda c:c['stage']):
  rows=list(g);nf=sum(c['count'] for c in rows)
  at=n
  if stage in 'abc':
   b='abc'.index(stage)
   src,start,stop=plans[k][2][b]
   if k=='06' and b==2:start=30.15
   want=read(X/f'timeline-{k}.json')['sources'][b]['count']
   if k=='09':
    for c in rows[:max(0,(want-nf)//60)]:c['count']+=60
   else:
    for i in range(min(49*len(rows),max(0,want-nf))):rows[i%len(rows)]['count']+=1
   nf=sum(c['count'] for c in rows)
   cap=round((stop-start)*60)
   if nf>cap:
    delta=nf-cap
    for j in range(delta):rows[j%len(rows)]['count']-=1
    nf=cap
   if k=='06' and b==2:
    for r,c in enumerate(rows):c['count']=[254,227,181,197][r]
    nf=sum(c['count'] for c in rows)
    start=min(start,stop-nf/60)
   assert start+nf/60<=stop+.0001
   if (k,b) in [('04',2),('06',1)]:start=stop-nf/60
   meta=read(G/(src+'.json'))
   assert stop<=float(meta['probe']['format']['duration']) and sha(G/meta['name'])==meta['sha256']
   sources.append(dict(src=src,start=n,count=nf,inTime=start,outTime=start+nf/60,**{q:meta[q] for q in ['url','author','title','sha256','license','name']}))
  for j,c in enumerate(rows):
   idx=len(track);x=xs[idx]
   assert c['count']*400>=len(x),(k,stage,nf,c['ko'],c['count'],len(x)/400)
   c.update(start=n,offset=n-at,span=nf,ordinal=j,kind='game' if stage in 'abc' else 'unity')
   if c['kind']=='game':c.update(block=b,src=src,game={'10c_0':'GTA 바이스 시티 · reVC','10d_3':'GTA V'}.get(src,ep['game']),sourceStart=start+(n-at)/60,inTime=start)
   track.append(np.pad(x,(0,c['count']*400-len(x))));n+=c['count']
 assert len(sources)==3
 gn=sum(s['count'] for s in sources)
 ep.update(frames=n,sources=sources,gameFrames=gn,unityFrames=n-gn,publicUseConfirmed=False)
 print(k,round(n/60,1),round(gn/60,1),[(c['key'],c['gain'],c['halfDeltaDb']) for c in cs if c.get('source') and c['origin']==3 and (abs(c['gain'])>6 or c['halfDeltaDb']<-5)])
 if trial:return
 d=O/k;d.mkdir(exist_ok=True)
 sf.write(A/f'{k}-voice.wav',np.concatenate(track),24000,subtype='FLOAT')
 for lang in ['ko','en']:
  (d/(lang+'.srt')).write_text(''.join(f"{i+1}\n{stamp(c['start'])} --> {stamp(c['start']+c['count'])}\n{c[lang]}\n\n" for i,c in enumerate(cs)),'utf8')
 save(Z/f'timeline-{k}.json',ep)
 for i in range(len(cs)):film.label(k,i)
def shots():
 for k in book:
  for stage,group in stages(k):
   if stage in 'abc':continue
   for c in group:yield dict(ep=int(k),i=int(stage),start=c['start'],count=c['count'],offset=c['offset'],span=c['span'],part=c['ordinal'])
if __name__=='__main__':
 for k in book:prep(k,'trial' in sys.argv)
