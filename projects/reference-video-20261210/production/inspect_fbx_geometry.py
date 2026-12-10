"""Read geometry names/bounds from the installed FBX without altering or importing it."""
from pathlib import Path
import struct,zlib,json
import numpy as np

ROOT=Path('D:/Github/VideoEditing/unity/VideoEditing/Assets/ThirdParty/YamyamAssetLibrary/020-old-town-environment-town-and-courtyards-godot-unity-blend/EmaceArt/19th Century Town and Courtyards/Meshes')
def inspect(path):
 data=path.read_bytes();version=struct.unpack_from('<I',data,23)[0];wide=version>=7500
 def prop(pos):
  typ=chr(data[pos]);pos+=1
  if typ in 'YIFDL C'.replace(' ',''):
   fmt={'Y':'h','I':'i','F':'f','D':'d','L':'q','C':'?'}[typ];size=struct.calcsize(fmt);return struct.unpack_from('<'+fmt,data,pos)[0],pos+size
  if typ in 'SR':
   n=struct.unpack_from('<I',data,pos)[0];pos+=4;value=data[pos:pos+n];return value.decode('utf-8',errors='replace') if typ=='S' else value,pos+n
  if typ in 'fdilbc':
   n,encoding,length=struct.unpack_from('<III',data,pos);pos+=12;raw=data[pos:pos+length];raw=zlib.decompress(raw) if encoding else raw
   return np.frombuffer(raw,dtype={'f':'<f4','d':'<f8','i':'<i4','l':'<i8','b':'u1','c':'u1'}[typ]),pos+length
  raise ValueError(typ)
 def node(pos):
  if wide:end,count,length,name_len=struct.unpack_from('<QQQB',data,pos);pos+=25
  else:end,count,length,name_len=struct.unpack_from('<IIIB',data,pos);pos+=13
  if end==0:return None,pos
  name=data[pos:pos+name_len].decode();pos+=name_len;props=[]
  for _ in range(count):value,pos=prop(pos);props.append(value)
  children=[]
  while pos<end-(25 if wide else 13):
   child,newpos=node(pos)
   if not child:break
   children.append(child);pos=newpos
  return {'name':name,'props':props,'children':children},end
 pos=27;nodes=[]
 while pos<len(data)-25:
  value,pos=node(pos)
  if not value:break
  nodes.append(value)
 objects=next(n for n in nodes if n['name']=='Objects');out=[]
 for geo in objects['children']:
  if geo['name']!='Geometry':continue
  verts=next((c['props'][0] for c in geo['children'] if c['name']=='Vertices'),None)
  if verts is None:continue
  verts=verts.reshape(-1,3);out.append({'name':str(geo['props'][1]),'vertices':len(verts),'min':verts.min(axis=0).tolist(),'max':verts.max(axis=0).tolist()})
 return {'file':path.name,'geometries':out}

if __name__=='__main__':
 for name in ['EA_BLD_House_01a.fbx','EA_BLD_House_01b.fbx','EA_BLD_House_02a.fbx','EA_Fisherman_house_01a.fbx']:
  print(json.dumps(inspect(ROOT/name)))
