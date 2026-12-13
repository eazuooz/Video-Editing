"""Build the actual vertex samples and cut lines for the 024 Unity experiment."""
from island024 import *
from decisions import locate

def rows():
 # z=0 is the cut plane. Use the same front edge for the surface and the exposed interior.
 height=[]
 for j in range(-32,33):
  for i in range(-80,81):
   x,z=i*.06,j*.075
   h=[round(surface(x,z,l),6) for l in (1,2,3)]
   height.append([x,z,*h])
 face=[]
 for i in range(-160,161):
  x=i*.03
  transitions=column(x,0,True)
  assert transitions[0]==column(x,0,False)[0]
  if i%2==0:
   assert abs(height[32*161+i//2+80][-1]-transitions[0][2])<.000002
  # Store real crossing heights. No cavity is indicated by both floor and ceiling at -1.
  roof=base=level=-1
  if len(transitions)>1:
   assert transitions[1][0]=='rock' and transitions[-1][1]=='rock'
   roof=transitions[1][2];base=transitions[-1][2]
   assert transitions[0][2]>roof>base>0
   if any(t[1]=='water' for t in transitions):
    level=min(roof,2.83)
    assert x<1.4 and base<level
  face.append([x,transitions[0][2],roof,base,level])
 return height,face

def build():
 plan=P/'plans/024.json'
 original=W/'island024-27066fc88192ff11.json'
 assert sha(original)=='ad5eeff182ce54babee764bc63e58a21e2aeb2b57c0989e8bc872b3568d5c954'
 assert sha(P/'island024.py')=='27066fc88192ff11c115ed8cd3731af71194e1c08ab8d262ada6db10c57ccb15'
 metrics=read(original)
 assets={}
 for task in read(plan)['experiments']:
  source,=locate('Unity',task['assets'])
  assets[task['shot']]=dict(file=source,sha256=sha(R/source),meta=sha(R/(source+'.meta')))
 inputs=dict(plan=sha(plan),assets=assets,metrics=sha(original),builder=sha(Path(__file__)),field=sha(P/'island024.py'))
 key=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest()[:16]
 root=W/('surface024-'+key);root.mkdir(exist_ok=True)
 record=P/'trials/024-surface.json'
 if record.exists():
  old=read(record);assert old['inputs']==inputs and old['folder']==root.name
  assert all(sha(root/k)==v for k,v in old['files'].items())
  print('Verified stored geometry',sha(record));return
 height,face=rows()
 for x,kind in [(0,'hollow'),(3.24,'dryTunnel')]:
  edge=face[160+round(x/.03)]
  data=metrics[kind]
  assert edge[1:4]==[data[0][2],data[1][2],data[-1][2]]
  assert edge[4]==(metrics['waterLevel'] if x==0 else -1)
 files={}
 for name,seq in [('land.csv',height),('section.csv',face)]:
  payload=''.join(','.join(f'{v:.6f}' for v in line)+'\n'for line in seq).encode()
  path=root/name
  if not path.exists():
   with path.open('xb')as file:file.write(payload)
  assert path.read_bytes()==payload
  files[name]=sha(path)
 store(record,dict(n=24,inputs=inputs,folder=root.name,files=files,grid=[161,65],frontRow=32,
  sectionColumns=['x','surface','ceiling','floor','waterTop'],absent=-1,sectionCount=len(face),
  water=face[160],dry=face[268],solid=face[70],unityCapture=False,locked=False))
 print('Geometry',root.name,len(height),len(face),sha(record))
if __name__=='__main__':build()
