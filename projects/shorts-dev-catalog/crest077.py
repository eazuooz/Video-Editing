"""Check individual articulated hair samples against both sides of the neck and saddle."""
import numpy as np
import mane077 as m
from series import P,Q,sha,store,read

def body():
 data=(m.R/m.MODEL).read_bytes()
 idx=m.fbx_channel(data,'PolygonVertexIndex','i')
 v=m.fbx_channel(data,'Vertices','d').reshape(-1,3)
 mats=m.fbx_channel(data,'Materials','i')
 edges=np.flatnonzero(idx<0)+1
 tri=np.split(np.where(idx<0,~idx,idx),edges[:-1])
 faces=np.array([[f[0],f[j],f[j+1]] for i,f in enumerate(tri) if mats[i] in (0,1) for j in range(1,len(f)-1)])
 sample=v[faces]
 sample=sample[(sample[:,:,0].max(1)>.21)& (sample[:,:,0].min(1)<1.07)&(sample[:,:,1].max(1)>1.06)]
 return sample

def collide(frame,sample):
 a,b,c=m.turn(sample,frame['yaw']).transpose(1,0,2)
 v1=b[:,:2]-a[:,:2];v2=c[:,:2]-a[:,:2]
 det=v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0]
 det[abs(det)<1e-10]=np.nan
 loc=frame['lines'][:,1:].reshape(-1,3)
 d=loc[:,None,:2]-a[None,:,:2]
 vx=(d[:,:,0]*v2[:,1]-d[:,:,1]*v2[:,0])/det
 vy=(-d[:,:,0]*v1[:,1]+d[:,:,1]*v1[:,0])/det
 depth=a[:,2]+vx*(b[:,2]-a[:,2])+vy*(c[:,2]-a[:,2])
 ix=(vx>=0)&(vy>=0)&(vx+vy<=1)
 outside=(ix & (depth<loc[:,2,None])).sum(1)>0
 return (outside & (ix & (depth>loc[:,2,None])).any(1)).reshape(-1,6)

def run():
 parts=body()
 p=m.plant()
 rows=[]
 for f in m.simulate():
  count=int(collide(f,parts).sum())
  tips=f['lines'][:,-1]-f['target'][:,-1]
  rows.append(dict(t=f['tick'],yaw=f['yaw'],inside=count,tipGap=float(np.linalg.norm(tips,axis=1).max())))
 assert len(rows)==76 and not any(r['inside']for r in rows)
 v=dict(n=77,model=m.MODEL,modelSha=m.HASH,meta=m.META,source=sha(P/'mane077.py'),
   check=sha(P/'crest077.py'),tests=sha(P/'test_mane077.py'),triangles=len(parts),neckTriangles=len(m.crest().faces),
   perTriangle=np.bincount(p.triangle).tolist(),guides=p.guides.tolist(),assigned=np.bincount(p.assigned).tolist(),
   rate=m.HZ,frames=rows,probedPoints=76*100*6,stop=31,
   scope='직접 만든 갈기 모형의 뿌리를 제외한 6개 점을 각각 검사했다. 목과 안장 주변의 삼각형에 대해 앞뒤에서 겹치는 점을 조사했다. 선분 전체나 렌더 결과의 검증은 별도다.',
   artwork=False,pilot=False,footage=False,publicApproval=False)
 out=Q/'077'/('mane-'+v['source'][:10]+'-'+v['check'][:10]+'.json')
 if not out.exists():store(out,v)
 assert read(out)==v
 print(out.name,sha(out),v['probedPoints'],max(rows,key=lambda z:z['tipGap']))

if __name__=='__main__':run()
