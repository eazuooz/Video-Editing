"""Compile the four original node bodies against typed inputs. UE editor checks are separate."""
from doll017 import *
from pathlib import Path
import subprocess
entries={
 'shade':('ps','WorldNormal ToCamera ToSun FaceFront LightTint ColdShadow WarmShadow HairAxis','','FaceMode IsSkin Bands Evening RoofHit IsHair Gloss RimWeight'),
 'pond':('ps','DeepWater ShallowWater Foam','UV','Seconds SecondLayer'),
 'shell':('vs','WorldNormal CameraFront','','SceneDistance TanHalfAngle PixelWidth FrameHeight'),
 'border':('ps','CenterNormal NormalR NormalD SceneColor InkColor','','CenterDepth DepthR DepthD Opacity')
}
def validate():
 source=read(P/'trials/017-doll.json')
 assert sha(Path(source['geometry']))==source['sha256'] and source['source']==sha(P/'doll017.py')
 dxc=Path('C:/Program Files (x86)/Windows Kits/10/bin/10.0.26100.0/x64/dxc.exe')
 env=sha(dxc);hashes={}
 for key,(stage,rgb,pairs,scalars) in entries.items():
  f=P/('doll017-'+key+'.hlsl.txt')
  args=[(kind,k)for kind,group in [('float3',rgb),('float2',pairs),('float',scalars)]for k in group.split()]
  types=', '.join(a+' '+k for a,k in args)
  compiled='cbuffer Data : register(b0) {\n'+'\n'.join(f' {a} {k};' for a,k in args)+'\n};\nfloat3 Demo(){\n'+f.read_text('utf8')+'\n}\n'
  compiled+='float4 main(' + ('float3 pos:POSITION):SV_Position {return float4(pos+Demo(),1);}' if stage=='vs' else '):SV_Target {return float4(Demo(),1);}')
  target=stage+'_6_0'
  shaKey=hashlib.sha256((compiled+env+target).encode()).hexdigest()
  path=W/('017-'+key+'-'+shaKey[:18]+'.hlsl');binary=path.with_suffix('.dxil')
  if not path.exists():path.write_bytes(compiled.encode())
  assert sha(path)==hashlib.sha256(compiled.encode()).hexdigest()
  if not binary.exists():
   subprocess.run([dxc,'-WX','-Ges','-T',target,'-E','main',path,'-Fo',binary],check=True)
  assert binary.read_bytes()[:4]==b'DXBC'
  hashes[key]=dict(stage=target,inputs=dict((k,a)for a,k in args),node=f.name,source=sha(f),probe=sha(path),probePath=path.as_posix(),bytecode=sha(binary))
  print(key,sha(binary)[:14])
 store(P/'trials/017-materials.json',dict(n=17,preflight=sha(Path(__file__)),geometry=source['sha256'],plan=source['plan'],compiler=env,checks=hashes,engineCompile=False,captured=False,approved=False))
if __name__=='__main__':validate()
