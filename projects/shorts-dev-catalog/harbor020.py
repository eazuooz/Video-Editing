"""Measured reference points for the Unity harbor. CPU calculations do not substitute for a render."""
from decisions import *
from math import sqrt,dist,inf,cos,sin,radians
import numpy as np
def segment_entry(a,b,box):
 start=0.;end=1.
 for p,q,l,h in zip(a,b,*box,strict=True):
  if p==q:
   if not l<=p<=h:return None
  else:
   lo,hi=sorted(((l-p)/(q-p),(h-p)/(q-p)))
   start=max(start,lo);end=min(end,hi)
   if start>end:return None
 return start
def seen(lamp,p,boxes):
 crossings=[1.]+[v for box in boxes if (v:=segment_entry(lamp,p,box)) is not None]
 f=min(crossings)
 z=p[2]-lamp[2];assert z>0
 # Local +Z from a pinhole at the lamp. Both depths are linear view-space metres.
 return dict(firstZ=round(z*f,5),floorZ=z,shadowed=z*f+.002<z,first=tuple(round(a+f*(b-a),5)for a,b in zip(lamp,p)))
def boundary(n):
 # A slanted silhouette in a square ortho view. Nearest depth sample only.
 samples=256
 grid=(np.arange(samples)+.5)/samples
 x,z=np.meshgrid(grid,grid)
 exact=x<(z*.56+.22)
 coarse=lambda a:(np.floor(a*n)+.5)/n
 step=coarse(x)<coarse(z)*.56+.22
 return dict(size=n,cells=n*n,rawBytesRFloat=n*n*4,incorrect=int(np.count_nonzero(exact!=step)),total=samples*samples)
def levels():
 cuts=[(0,0,4),(0,0,8),(2.5,0,8)]
 lamp=(0,4.5,0)
 rail=((-1.1,0,4.3),(1.1,2.5,4.55))
 test=[seen(lamp,p,[rail]) for p in cuts]
 assert [v['shadowed']for v in test]==[False,True,False]
 assert test[1]['firstZ']==4.3 and test[1]['floorZ']==8
 res=[boundary(n)for n in [32,64]]
 assert res[0]['cells']*4==res[1]['cells'] and res[0]['incorrect']>res[1]['incorrect']
 sizes=[dict(spanM=s,texelsAcross=64,texelCM=s*100/64)for s in (8,32)]
 floating=((-1,0,5.55),(1,1.8,6.45))
 lights=[(-3,4,0),(3,4,0)];ground=(-1.5,0,8)
 static=[seen(i,ground,[rail]) for i in lights]
 dynamic=[seen(i,ground,[rail,floating])for i in lights]
 assert [i['shadowed']for i in static]==[False,True]
 # A moving hull reaches the previously lit sample.
 center=(-3,0,8)
 boat=((-3.6,.1,5.5),(-2.4,1.75,6.25))
 before=seen(lights[0],center,[rail]);after=seen(lights[0],center,[rail,boat])
 assert not before['shadowed'] and after['shadowed']
 # Four times of day represented as separate shadow masks on an ortho ground grid.
 axis=(np.arange(64)+.5)*.25-8
 x,z=np.meshgrid(axis,axis)
 masks=[]
 tower=((-.52,0,-.52),(.52,4,.52))
 for angle in (-75,-25,25,75):
  a=radians(angle)
  direction=np.array([np.sin(a),1.,np.cos(a)])
  mask=[]
  for u,v in zip(x.flat,z.flat,strict=True):
   p=np.array((u,0.,v));mask.append(segment_entry(p,p+direction*8,tower) is not None)
  masks.append(np.array(mask,np.uint8).reshape(64,64))
 rgba=np.stack(masks,axis=2)
 assert len({hashlib.sha256(p.tobytes()).hexdigest() for p in masks})==4
 mix=[rgba[:,:,:2]@np.array([1-t,t]) for t in np.linspace(0,1,11)]
 assert set(np.unique(mix[5]))=={0,.5,1}
 largest=max(abs(b-a).max()for a,b in zip(mix,mix[1:]))
 jump=abs(mix[-1]-mix[0]).max()
 assert abs(largest-.1)<1e-6 and jump==1
 return dict(light=lamp,targets=cuts,fenceVolume=rail,depth=test,aliasing=res,cascades=sizes,harborLamps=lights,static=static,
   boat=dict(sample=center,initial=before,occluder=boat,covered=after),
   rgba=dict(sha256=hashlib.sha256(rgba.tobytes()).hexdigest(),angles=[-75,-25,25,75],
    nonzero=rgba.sum(axis=(0,1)).tolist(),midMixedTexels=int((mix[5]==.5).sum()),maxJump=float(jump),maxStep=round(float(largest),4)))
def probe():
 p=planpath(20);notes=read(P/'trials/020-source-notes.json')
 if sha(p)!=notes['planDraft']:p=P/'drafts/020-preflight.json'
 assert sha(p)==notes['planDraft']
 checks=check(20,read(p),inventory())
 assert len(checks)==5 and all(x['inputsFound']for x in checks)
 files={path:sha(R/path)for item in checks for path in item['assets']}
 data=levels();proof=dict(plan=sha(p),source=sha(Path(__file__)),assets=files,measurements=data)
 f=W/('020-harbor-'+sha(Path(__file__))[:18]+'.json')
 if f.exists():assert read(f)==json.loads(json.dumps(proof))
 else:store(f,proof)
 summary=dict(n=20,plan=sha(p),cpuReference=sha(f),path=f.as_posix(),source=proof['source'],assets=files,project=unity,editor=inventory()['Unity']['version'],capture=False,accepted=False,
  firstTest='울타리에 가려진 바닥 점과 보이는 점을 실제 광원 카메라로 판별한다. 광원 깊이 좌표와 가림 표시를 같은 프레임에 확인한다. 모델의 울타리 기둥이 시험 부피와 다르면 실제로 측정한 값을 사용한다.')
 store(P/'trials/020-harbor.json',summary)
 print(data['depth'],data['aliasing'],data['rgba'])
if __name__=='__main__':probe()
