"""CPU preflight for the head-local coordinate frame. The actual shot must independently check Unity's import."""
from decisions import *
import struct,zlib,numpy as np
def measure():
 plan=read(planpath(16));assets=check(16,plan,inventory())
 assert len(assets)==3 and all(a['engine']=='Unity' and a['assets']==assets[0]['assets'] for a in assets)
 path,=assets[0]['assets'];f=R/path
 assert sha(f)=='418a365989ea29044ac625f205cd469ab686f968b8d38ac9b6c5e8e9ccab0a62'
 raw=f.read_bytes()
 assert raw.startswith(b'Kaydara FBX Binary') and b'EAThe80_Prop_Cap_01a_LOD0' in raw
 sets=[]
 for m in re.finditer(b'\x08Verticesd',raw):
  n,flag,size=struct.unpack_from('<III',raw,m.end())
  assert 0<n<=453 and flag==1 and size<4096
  data=zlib.decompress(raw[m.end()+12:m.end()+12+size])
  assert len(data)==8*n
  a=np.frombuffer(data,dtype='<f8').reshape(-1,3)
  sets.append(a)
 assert sorted(len(a) for a in sets)==[102,126,151]
 v=max(sets,key=len)
 # The short crown is offset toward negative z. The lower band extends toward positive z.
 upper=v[v[:,1]>.05]
 front=v[v[:,2]>.08]
 assert len(upper)>20 and len(front)>10 and upper[:,2].max()<0 and front[:,1].max()<.02
 crownZ=float((upper[:,2].min()+upper[:,2].max())*.5)
 xScale=1.88/float(np.ptp(v[:,0]));yScale=.72/float(v[:,1].max())
 seat=.34
 local=(v-[0,0,crownZ])*[xScale,yScale,-xScale]+[0,seat,0]
 assert local[:,2].min()<-1.5 and local[:,1].max()<1.08
 # Top of the test curl and top of the uniformly compressed variant. No mesh collision conclusion.
 curlY=.95;radius=.30;shrink=.52
 checks=dict(ordinaryTop=curlY+radius,compressedTop=seat+shrink*(curlY+radius-seat),capTop=float(local[:,1].max()))
 assert checks['ordinaryTop']>checks['capTop']>checks['compressedTop']
 return dict(asset=path,sha256=sha(f),controlPointCounts=sorted(len(a) for a in sets),crownZ=crownZ,xzScale=xScale,yScale=yScale,seat=seat,
  turnDegrees=[0,64,108],headLocalBounds=[local.min(0).tolist(),local.max(0).tolist()],curlTest=checks,
  captureVerified=False,projectionVerified=False,notes=['원본 FBX 세 정점 배열에서 가장 상세한 것을 측정했다. Unity에서는 이름의 LOD0을 지정하고 회전축과 챙 방향을 화면으로 확인한다.',
  '윗머리 축소와 숨김은 챙 높이를 기준으로 비교한다. 경계 상자 통과가 관통 해소를 보장하지 않으므로 측면·뒤통수와 장착 해제 한 프레임 전후를 따로 본다.'])
if __name__=='__main__':
 result=measure();f=P/'fixtures/016-fit.json'
 assert not f.exists() or read(f)==result
 store(f,result);print(result['curlTest'],sha(f))
