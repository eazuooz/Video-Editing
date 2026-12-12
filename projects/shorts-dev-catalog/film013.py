"""Bind the immutable 013 pilot scene to actual speech lengths and rerun it for the full narrative."""
from cue013 import *
import pilot013,csv
from PIL import Image
sourceFile=P/'CatalogDive013.cs.txt'
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogFilm013.cs'
def build():
 assert sha(sourceFile)==sha(editor/'CatalogDive013.cs')==read(P/'trials/013.json')['sourceSha']
 code=sourceFile.read_text('utf8').replace('class CatalogDive013','class CatalogFilm013')
 code=code.replace('pilot013.id','film013.id').replace('pilot013-','film013-')
 a=code.index('   log.WriteLine("shot,variant')
 b=code.index('    RenderTexture.active=rt;',a)
 code=code[:a]+"""   log.WriteLine("frame,cue,local,scene,variant,air,yaw,alarm,bubbles,refill,time,x,y");
   var culture=System.Globalization.CultureInfo.InvariantCulture;
   foreach(string line in File.ReadLines(area+"film013-"+key+".csv")){
    string[] cell=line.Split(',');
    int frame=int.Parse(cell[0]), cue=int.Parse(cell[1]), local=int.Parse(cell[2]);
    int sc=int.Parse(cell[3]), variant=int.Parse(cell[4]), air=int.Parse(cell[5]);
    float yaw=float.Parse(cell[6],culture); bool fixedAlert=cell[7]=="1";
    bool bubbles=cell[8]=="1", refill=cell[9]=="1";
    t=float.Parse(cell[10],culture);
    turn=Quaternion.Euler(0,yaw,0);
"""+code[b:]
 code=code.replace('Ocean(t,sc==5&&variant==1);','Ocean(t,bubbles);')
 code=code.replace('    if(fixedAlert){',"""    if(cue==9){
     // The button on the left lights during refill. The gauge stays in place.
     V anchor=new V(-.54f,-.355f,1.10f);
     float compression=refill?E((local-14)/7f):0;
     int lamp=refill?teal:gold;
     Rod(anchor-F*.032f,anchor-F*(.090f-.026f*compression),.061f,lamp);
     V dot=anchor-F*(.092f-.026f*compression);
     Stroke(dot-R*.038f,dot+R*.038f,.012f,ink);
     Stroke(dot-U*.038f,dot+U*.038f,.012f,ink);
    }
    if(fixedAlert){""")
 code=code.replace('$"D{sc}-{variant}-{frame:D3}.jpg"','$"{frame:D6}.jpg"')
 code=code.replace('$"D{sc},{variant},{frame},{yaw:F4},{air},{x:F2},{y:F2},{fixedAlert}"','$"{line},{x:F2},{y:F2}"')
 assert 'pilot013' not in code and 'foreach(string line' in code and 'log.WriteLine(FormattableString.Invariant($"{line}' in code
 return code.encode()
def validate_output(folder,inputs,job):
 assert (folder/'done.txt').read_text('utf8').strip()==inputs['pilot']['environment']['version']+' '+str(job['engineFrames'])+' frames'
 lines=(W/job['score']).read_text('utf8').splitlines()
 with (folder/'trace.csv').open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
 assert len(lines)==len(r)==job['engineFrames']==len(list(folder.glob('*.jpg')))
 hashes={};turns={};same=0;last=None
 for text,row in zip(lines,r,strict=True):
  assert ','.join(list(row.values())[:-2])==text
  num=int(row['frame']);name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  same+=int(hashes[name]==last);last=hashes[name]
  cue=int(row['cue']);j=int(row['local'])-(34 if cue==22 else 0)
  if cue in (21,22,23) and 0<=j<120:turns[cue,j]=row
 assert len(turns)==360
 for j in range(120):
  a,b,c=[turns[q,j] for q in (21,22,23)]
  assert all(a[k]==b[k]==c[k] for k in ('x','y','yaw','air','time'))
  assert [a['alarm'],b['alarm'],c['alarm']]==['0','1','1'] and [a['bubbles'],b['bubbles'],c['bubbles']]==['0','0','1']
 assert float(turns[21,119]['x'])<0
 store(Q/'013'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=same,matchedTurns=120,visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same)
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'013'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 code=build()
 config=dict(pilot=pilot013.inputs(),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film013-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film013-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-013'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert pilot013.inputs()==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   if not destination.exists():
    with destination.open('xb') as f:f.write(code)
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film013.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogFilm013.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
