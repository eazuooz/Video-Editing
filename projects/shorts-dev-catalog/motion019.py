"""Compare actual car movement on decoded 60 Hz frames. Never infer a clock from editorial race text."""
from verify019 import *
from grid019 import trace
def inspect():
 encoded=validate_encoded()
 source=dest/'captioned.mp4'
 job=read(qa/'validation.json')
 assert sha(source)==job['files']['captioned.mp4']==encoded['files']['captioned.mp4']
 log=trace(engine['folder'],engine['trace'])
 observations={}
 with av.open(str(source))as movie:
  st=movie.streams.video[0];st.thread_count=2
  for i in [6,23,26,29]:
   c=cues[i-1]
   ids=list(range(c['start'],c['start']+c['count']))
   if i!=29:
    first=next(n for n in ids if int(log[n]['extra'])==1)-1
    ids=list(range(first,first+61))
    assert [int(log[k]['extra']) for k in ids]==list(range(61))
   else:ids=[n for n in ids if int(log[n]['extra'])==1]
   movie.seek(round(ids[0]/60/st.time_base),stream=st)
   rows=[];flag=None;deltas=[]
   for frame in movie.decode(st):
    n=round(frame.time*60)
    if n<ids[0]:continue
    assert n==ids[len(rows)]
    rgb=frame.to_ndarray(format='rgb24')[478:1380,89:991,:]
    mask=rgb.copy()
    if i==29:
     # Compare the same flag inset over time while both vehicles wait.
     patch=rgb[11:149,328:541,:].astype(np.int16)
     if flag is not None:deltas.append(round(float(np.abs(patch-flag).mean()),3))
     flag=patch
    r,g,b=mask.transpose(2,0,1)
    red=(r>186)&(g<84)&(b<92)
    mint=(r<65)&(g>149)&(b>139)
    def center(m):
     y,x=np.where(m)
     assert len(x)>1000,(n,len(x))
     return round(float(x.mean()),2)
    rows.append([n,center(red[191:408]),center(mint[487:777])])
    if n==ids[-1]:break
   assert len(rows)==len(ids)
   values=np.asarray(rows)[:,1:]
   delta=np.diff(values,axis=0)
   counts=np.sum(abs(delta)>3,axis=0).tolist()
   expect={6:[60,30],23:[60,50],26:[60,30],29:[0,0]}[i]
   print(i,'displacements over 3 px',counts,'expected',expect,'start and end',rows[0],rows[-1],flush=True)
   assert counts==expect
   if i==29:
    assert float(np.ptp(values,axis=0).max())<2 and np.median(deltas)>0
   observations[str(i)]=dict(frames=rows,moveCounts=counts,flagDiff=deltas)
 # The two cars have different meshes. Measure within-lane changes of position.
 def travel(i):
  rows=observations[str(i)]['frames']
  a,b=np.asarray(rows[-1][1:])-np.asarray(rows[0][1:])
  return round(float(a-b),3)
 assert abs(travel(23)-10*.142*902/13.55)<3 and abs(travel(26))<3
 output=qa/'motion.json'
 obj=dict(source=sha(source),inputs=sha(qa/'validation.json'),tool=sha(Path(__file__)),observations=observations,relativeOffsetPixels=[travel(23),travel(26)],humanApproved=False)
 if output.exists():assert read(output)==obj
 else:store(output,obj)
 print(sha(output),obj['relativeOffsetPixels'])
if __name__=='__main__':
 with reserve('decoded-motion-019'):inspect()
