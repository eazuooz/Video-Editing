"""Sample proposed square game windows, preserving real PTS and full-source identity."""
from series import *
import av
from PIL import Image, ImageDraw
from fractions import Fraction
specs={
 17:('RWT4nQu6x5c',[
 ('G1a',15000,17100,504,0,888,'32865b5a75e4'),
 ('G1b',18500,22900,504,0,888,'32865b5a75e4'),
 ('G2',193100,196150,0,0,1080,'8d391b0be39d'),
 ('G3',201500,204710,468,0,888,'8d391b0be39d')]),
 18:('Co0KPUs1ASo',[
 ('G1',295000,302900,386,0,1024,'a716428a21e4'),
 ('G2',318700,323350,386,0,1024,'a716428a21e4'),
 ('G3a',330250,332720,386,0,1024,'a716428a21e4'),
 ('G3b',1065250,1068650,386,0,1024,'757219453bde')])}
def inspect_cut(f,v,limits,panel,r):
 tag,t0,t1,x,y,width,hashkey=limits
 assert 0<=x<=1920-width and 0<=y<=1080-width and t0<t1
 first,last=Fraction(t0,1000),Fraction(t1,1000)
 f.seek(int(first/v.time_base),stream=v,backward=True)
 frames=[];thumb=0;dupes=0;last_hash=None
 targets=[first+(last-first-Fraction(1,30))*i/5 for i in range(6)]
 for frm in f.decode(v):
  sec=frm.pts*v.time_base
  if sec<first:continue
  if sec>=last:break
  assert frm.time_base==v.time_base
  if frames:assert 0<(frm.pts-frames[-1])*v.time_base<=Fraction(1,50)
  frames.append(frm.pts)
  rgb=frm.to_image().crop((x,y,x+width,y+width))
  fingerprint=hashlib.sha256(rgb.tobytes()).digest()
  dupes+=int(last_hash==fingerprint);last_hash=fingerprint
  if thumb<len(targets) and sec>=targets[thumb]:
   a,b=thumb*214,r*238
   panel.paste(rgb.resize((212,212),Image.Resampling.LANCZOS),(a,b))
   ImageDraw.Draw(panel).text((a+5,b+214),f'{tag}   {float(sec):.4f}s')
   thumb+=1
 assert thumb==6 and frames[0]*v.time_base-first<Fraction(1,50)
 assert 0<last-frames[-1]*v.time_base<=Fraction(1,50)
 return dict(shot=tag,rangeMs=[t0,t1],square=[x,y,width],pts=frames,adjacentEqual=dupes,survey=hashkey)
def run(n):
 name,queries=specs[n]; folder=D/'game'/name
 meta=folder/'evidence.json';e=read(meta);file=folder/e['name']
 plan=P/f'plans/{n:03}.json'
 assert n in scope and e['id']==name and e['sha256']==sha(file)
 assert file.resolve().is_relative_to(folder.resolve())
 evidence={}
 for *_,key in queries:
  data=Q/f'{n:03}/survey-{name}-{key}.json'
  a=read(data);assert a['file']==e['sha256'] and sha(data.with_suffix('.jpg'))==a['sheet']
  evidence[key]=dict(sha256=sha(data),frames=len(a['times']),sheet=a['sheet'])
 header=dict(tool=sha(Path(__file__)),plan=sha(plan),video=e['sha256'],url=e['url'],metadata=sha(meta),surveys=evidence)
 identity=hashlib.sha256(json.dumps(header,sort_keys=True).encode()).hexdigest()[:14]
 dst=Q/f'{n:03}/windows-{identity}.json';photo=dst.with_suffix('.jpg')
 if dst.exists():
  assert read(dst)['header']==header and sha(photo)==read(dst)['photo']
  print(dst,sha(dst));return
 with reserve('test-square-'+str(n)):
  assert not dst.exists() and not photo.exists()
  panel=Image.new('RGB',(1284,len(queries)*238),'#101725')
  with av.open(str(file)) as f:
   v=f.streams.video[0];v.thread_count=2
   assert (v.width,v.height)==(1920,1080) and not f.streams.audio
   items=[inspect_cut(f,v,qry,panel,i) for i,qry in enumerate(queries)]
   times=[t for item in items for t in item['pts']]
   assert times==sorted(set(times))
   scale=str(v.time_base)
  panel.save(photo,quality=94)
  store(dst,dict(header=header,scale=scale,items=items,photo=sha(photo),fullPlayback=False,locked=False,publicApproval=False))
  print(dst,sha(dst),[(s['shot'],len(s['pts']),s['adjacentEqual'])for s in items])
if __name__=='__main__':run(int(sys.argv[1]))
