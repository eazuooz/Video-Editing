"""Build the island and relief views for 024. The section camera and all heights come from the verified first test."""
from pilot024 import config_text,editor,base
from decisions import *
from island024 import coast,climate,forest_pair,connected
import numpy as np
from PIL import Image
name='CatalogWorld024.cs'
surface=P/'trials/024-surface.json'
draft=P/'drafts/024-framing.json'
views=P/'WorldViews024.cs.txt'
def source_code():
 src=P/'CatalogSection024.cs.txt'
 assert sha(src)=='b18ac692d6b325b11c9c8e2dd89f7b4f60e82f348126ab61160626025d824c9d'
 code=src.read_text('utf8')
 def change(before,after):
  nonlocal code
  assert code.count(before)==1,before
  code=code.replace(before,after)
 change('class CatalogSection024','class CatalogWorld024')
 change('return new V(r[0],4.3f+relief*(r[4]-4.3f),r[1]);',
        'float y=small==1?r[4]:Lerp(Lerp(r[2],r[3],mid),r[4],small);\n  return new V(r[0],4.3f+relief*(y-4.3f),r[1]);')
 change('static void Render(float[] row)',views.read_text('utf8')+' static void Render(float[] row)')
 change('root+"section024-"','root+"world024-"')
 change('rock=new Prop(cfg[2]);','rock=new Prop(cfg[2]);boat=new Prop(cfg[3]);cactus=new Prop(cfg[4]);cells=Grid(prefix+".map");')
 change('Render(row);GL.PopMatrix();','World(row);GL.PopMatrix();')
 change('+" "+rock.triangles','+" "+rock.triangles+" "+boat.triangles+" "+cactus.triangles')
 return code.encode()
def settings(s):
 extra=[(R/s['inputs']['assets'][k]['file']).relative_to(R/unity).as_posix() for k in ['D1','D2']]
 return config_text(s)+('\n'.join(extra)+'\n').encode()
def grid():
 layers,land=coast();forest_pair(land)
 cells=[];tiles={(2,2),(2,3),(3,2),(3,3)}
 def emit(stage,n,points,mark=None):
  w=15.36/n
  for x,z in sorted(points):
   hot,wet=climate(x,z)
   cells.append([stage,(x+.5-n/2)*w,(z+.5-n/2)*w,w/2,1,mark.get((x,z),0)if mark else 0,hot,wet,0])
 emit(0,6,tiles)
 for i,row in enumerate(layers):
  tiles={(x*2+j,z*2+k) for x,z in tiles for j in (0,1) for k in (0,1)}
  add=set(map(tuple,row['add']));drop=set(map(tuple,row['drop']))
  assert not (tiles&add) and drop<=tiles
  if not i:
   assert add=={(8,5)} and drop=={(4,6)}
   emit(1,12,tiles);emit(2,12,tiles,{(4,6):-1})
   emit(3,12,(tiles-drop)|add,{(8,5):1})
  tiles=(tiles-drop)|add
  assert len(tiles)==row['land'] and connected(tiles)
  if i:emit(i+3,row['size'],tiles)
 assert land==tiles
 # A connected illustrative stream from inland down to the cove.
 path=[(49,54)]
 for z in range(53,33,-1):
  x=path[-1][0]
  if z in (50,48,46,40,38):
   x+=-1 if z>=46 else 1
   path.append((x,z+1))
  path.append((x,z))
 assert set(path)<=land and connected(path) and (path[-1][0],path[-1][1]-1)not in land
 for row in cells:
  if row[0]!=6:continue
  x,z=(round(a/.16+47.5) for a in row[1:3])
  if (x,z)in path:row[-1]=.4+.6*(path.index((x,z))+1)/len(path)
  elif any(pt not in land for pt in [(x,z-1),(x,z+1),(x-1,z),(x+1,z)]):row[-1]=.25
 return cells
def csv_bytes(data):return ''.join(','.join(f'{v:.7f}' for v in row)+'\n' for row in data).encode()
def coast_view(phase,t=1,clock=0,angle=63):return [1 if phase<7 else 2,angle,0,5.6,0,phase,t,clock,0,0]
def relief(layer1,layer2,pitch=14,extent=5.6,y=4.6,x=0):return [3,pitch,y,extent,x,0,0,0,layer1,layer2]
def shots():
 samples=[coast_view(i) for i in range(12)]
 samples.extend([relief(0,0),relief(1,0),relief(1,1),relief(1,1,9,2,7.1),relief(0,0,9,2,7.1)])
 for mode,rel,angle,cavity,water,color,probe in [(4,.18,28,0,0,0,-1),(4,1,28,0,0,0,-1),(4,1,0,1,0,0,160),(5,1,0,1,1,0,268)]:
  samples.append([mode,angle,4.55 if angle else 4.5,5.6,0,cavity,water,0,rel,color,probe])
 samples.append([6,0,3.05,2.18,-.55,0,0,0,0,0])
 samples.extend([[2,30,.37,3.45,0,10,1,0,0,0,-1.65], [2,42,.28,4.45,0,11,1,0,0,0,-.44]])
 return samples
def digest(b):return hashlib.sha256(b).hexdigest()
def setup(rows):
 assert sha(surface)=='4c02d0624313efe11c95c38b4945d3ea26f54d5ed61cdd9f0ab0d1c3fdc498f3'
 assert sha(P/'trials/024-section.json')=='68acd20c2eb56ce85f472ac22ec41677e1c85df1c6e39e6e0261bf5db4b5618b'
 s=read(surface);doc=read(P/'trials/024-section.json')['after'];section=read(base/doc['proof'])
 assert sha(base/doc['proof'])==doc['sha256'] and all(sha(W/section['folder']/k)==v for k,v in section['frames'].items())
 assert all(sha(W/s['folder']/n)==h for n,h in s['files'].items())
 assert sha(P/'island024.py')==s['inputs']['field'] and sha(P/'mesh024.py')==s['inputs']['builder']
 assert sha(draft)==section['config']['draft']
 assert sha(editor/'DevSpatial.shader')==section['config']['shader']
 env=inventory();dec=check(24,read(draft),env)
 assert env['Unity']==section['config']['environment']
 assert len(dec)==5 and all(t['engine']=='Unity' and t['inputsFound'] for t in dec)
 assets={}
 for t in dec:
  a=s['inputs']['assets'][t['shot']]
  assert t['assets']==[a['file']]
  for path,h in [(a['file'],a['sha256']),(a['file']+'.meta',a['meta'])]:
   assert sha(R/path)==h;assets[path]=h
 blobs={'.txt':settings(s),'.csv':csv_bytes(rows),'.map':csv_bytes(grid())}
 code=source_code()
 pin=dict(assets=assets,plan=sha(draft),engine=env['Unity'],geometry=sha(surface),previous=doc['sha256'],source=digest(code),shader=section['config']['shader'],
   settings={n:digest(b) for n,b in blobs.items()},views=sha(views),resolution=[1080,1080])
 return pin,blobs,code
def capture(rows,phase):
 config,blobs,code=setup(rows)
 key=digest(json.dumps(config,sort_keys=True).encode())[:16]
 folder=W/('world024-'+key);log=folder.with_suffix('.log');attempt=base/(folder.name+'-attempt.json')
 if (folder/'done.txt').exists():
  assert read(attempt)==config and all(sha(folder.with_suffix(t))==h for t,h in config['settings'].items())
  return folder,config
 assert not folder.exists() and not log.exists() and not attempt.exists(),'Check existing launch'
 target=editor/name;g=guard();ticket=g.SingleWorker(W/'world024-worker.json');ticket.acquire()
 try:
  with reserve(phase):
   assert setup(rows)[0]==config and not (R/unity/'Temp/UnityLockfile').exists()
   assert not folder.exists() and not log.exists() and not attempt.exists()
   if target.exists() and sha(target)!=config['source']:
    prev=sha(target)
    assert any(read(p)['source']==prev for p in base.glob('world024-*-attempt.json'))
    old=W/(prev+'.txt')
    if not old.exists():old.write_bytes(target.read_bytes())
    assert sha(old)==prev==sha(target)
    target.write_bytes(code)
   if not target.exists():
    with target.open('xb')as f:f.write(code)
   assert sha(target)==config['source']
   store(attempt,config)
   for suffix,data in blobs.items():
    with folder.with_suffix(suffix).open('xb')as f:f.write(data)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   print(folder.name,flush=True)
   proc=subprocess.Popen([config['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogWorld024.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG024_JOB=key),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert sha(target)==config['source'] and (folder/'done.txt').exists()
  return folder,config
 finally:ticket.close()
def inspect(folder,pin):
 version,count,*tris=(folder/'done.txt').read_text('utf-8-sig').split()
 assert version==pin['engine']['version'] and int(count)==len(shots()) and len(tris)==4 and min(map(int,tris))>3
 out=base/(folder.name+'.json');sheet=out.with_suffix('.png')
 grid=Image.new('RGB',(4*304,6*304))
 frames={};images=[]
 for i in range(int(count)):
  p=folder/f'{i:04}.png';frames[p.name]=sha(p)
  with Image.open(p)as im:
   assert im.size==(1080,1080)
   img=np.array(im);assert img.std()>20
   images.append(img);grid.paste(im.resize((304,304),Image.Resampling.LANCZOS),(i%4*304,i//4*304))
 if sheet.exists():assert Image.open(sheet).tobytes()==grid.tobytes()
 else:grid.save(sheet)
 def delta(i,j):
  v,u=np.where(np.any(images[i]!=images[j],axis=2))
  return [int(u.min()),int(v.min()),int(u.max()),int(v.max()),len(u)]
 changes={str(i):delta(i-1,i)for i in (1,2,3,4,5,6,7,8,9,10,11,13,14)}
 assert changes['2'][2]<540<changes['3'][2]
 # A halo relocates in state 3, so test the two tile centres separately.
 for u,v,mask in [(355,475,[1,0,0]),(849,589,[0,0,1])]:
  assert [int(img[v,u,0]>225 and img[v,u,1]>165) for img in images[1:4]]==mask
 assert all(np.array_equal(im[:270,:200],images[0][:270,:200]) for im in images[:12])
 # Include the entire hull and verify that bright tiles are consistent.
 v,u=np.where((images[0][:,:,0]>200)&(images[0][:,:,1]<150)&(images[0][:,:,2]<125))
 assert len(v)>3000 and v.min()>=32 and u.min()>=32
 old=read(base/read(P/'trials/024-section.json')['after']['proof'])
 for i,k in enumerate((0,2,7,10),17):assert frames[f'{i:04}.png']==old['frames'][f'{k:04}.png']
 doc=dict(inputs=pin,boatBox=[int(u.min()),int(v.min()),int(u.max()),int(v.max())],capture=folder.as_posix(),frames=frames,triangles=list(map(int,tris)),sheetSha=sha(sheet),changes=changes,sectionIdentical=[0,2,7,10],fullFilm=False)
 if out.exists():assert read(out)==doc
 else:store(out,doc)
 print('Verified',out.name,sha(out),flush=True)
if __name__=='__main__':inspect(*capture(shots(),'world-024-pilot'))
