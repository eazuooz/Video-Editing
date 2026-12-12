"""Test the 020 RFloat depth protocol using a measured cell centre, prior to the Unity draw."""
from decisions import *
from harbor020 import segment_entry
from math import tan,radians,floor
def trial(size,fov):
 lamp=(0.,4.5,0.)
 barrier=((-1.1,0.,4.3),(1.1,2.5,4.55))
 # The observer looks down +Z. Unity's worldToCameraMatrix flips z to negative in view space.
 # Pixel-centre samples use increasing v upward. Pilot must check actual GPU readback.
 half=tan(radians(fov*.5))
 records=[]
 for x,y,z in [(0.,0.,8.),(2.5,0.,8.)]:
  ix,iy=(floor((1+(p-q)/z/half)*.5*size) for p,q in [(x,0),(y,4.5)])
  assert all(2<=i<size-2 for i in (ix,iy))
  dx,dy=[(2*(i+.5)/size-1)*half for i in (ix,iy)]
  assert dy<0
  receiver=-lamp[1]/dy
  endpoint=(receiver*dx,0.,receiver)
  f=segment_entry(lamp,endpoint,barrier)
  linearZ=f*receiver if f is not None else receiver
  projectedX=dx*4.3;projectedY=4.5+dy*4.3
  records.append(dict(target=[x,y,z],sample=[ix,iy],flippedRow=size-1-iy,cellFloor=list(endpoint),atFence=[projectedX,projectedY],firstLinearZ=linearZ,floorLinearZ=receiver,behind=linearZ+.002<receiver))
 assert [r['behind']for r in records]==[True,False]
 assert abs(records[0]['firstLinearZ']-4.3)<1e-5
 assert records[1]['atFence'][0]>1.1 and records[0]['atFence'][1]<2.5
 return dict(resolution=size,fov=fov,samples=records)
if __name__=='__main__':
 t=read(P/'trials/020-harbor.json');assert sha(Path(t['path']))==t['cpuReference']
 ref=read(P/'trials/020-framing.json');assert sha(P/ref['candidate'])==ref['draftSha'] and sha(Path(ref['file']))==ref['sha256']
 checks=[trial(i,72)for i in (32,64,128)]
 out=dict(n=20,source=sha(Path(__file__)),shader=sha(P/'HarborDepth020.shader.txt'),framing=sha(P/'trials/020-framing.json'),cpuOnly=True,reference=t['cpuReference'],observer=[0,4.5,0],forward=[0,0,1],measure='positive view-space depth metres, RFloat',biasM=.002,checks=checks,engineVerified=False,
  nextStep='월드 좌표를 광원 뷰로 변환한 뒤 음의 Z를 그대로 RFloat에 적는다. GL.GetGPUProjectionMatrix로 깊이 정렬을 유지한다. 표본 행과 상하 반전 행을 확인하고 기존 울타리의 실제 정점이 만든 실루엣에서 차폐와 노출을 다시 잰다.')
 store(P/'trials/020-depth.json',out)
 print([(r['resolution'],[s['sample']for s in r['samples']])for r in checks])
