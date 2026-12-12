"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue014 import *
import pilot014,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogFilm014.cs'
def build():
 cfg=pilot014.inputs()
 assert cfg==read(P/'trials/014.json')['config']
 assert all(sha(editor/k)==h for k,h in cfg['files'].items())
 code=(editor/'CatalogPixel014.cs').read_text('utf8').replace('class CatalogPixel014','class CatalogFilm014').replace('pilot014','film014')
 a=code.index('   log.WriteLine("frame,stage');b=code.index('    RenderTexture.active=room;',a)
 code=code[:a]+"""   log.WriteLine("frame,cue,local,time,stage,amount,approach");
   var culture=System.Globalization.CultureInfo.InvariantCulture;
   foreach(string line in File.ReadLines(area+"film014-"+key+".csv")){
    string[] row=line.Split(',');
    int frame=int.Parse(row[0]),stage=int.Parse(row[4]);
    float sec=float.Parse(row[3],culture),strength=float.Parse(row[5],culture),approach=float.Parse(row[6],culture);
"""+code[b:]
 code=code.replace("    for(int stage=0;stage<6;stage++){\n     float strength=1;","    {")
 code=code.replace('$"{stage}-{frame:D4}.png",read.EncodeToPNG()','$"{frame:D6}.jpg",read.EncodeToJPG(96)')
 code=code.replace('log.WriteLine(FormattableString.Invariant($"{frame},{stage},{sec:F5},{strength:F5},{approach:F5}"));','log.WriteLine(line);')
 assert 'float strength=1' not in code and 'log.WriteLine(line);' in code and 'frame:D6' in code
 return code.encode()
def validate_output(folder,inputs,job):
 assert (folder/'done.txt').read_text('utf8').strip()==inputs['pilot']['environment']['version']+' '+str(job['engineFrames'])+' frames'
 samples=pilot014.verify(folder)
 assert samples==read(P/'trials/014.json')['grid']
 seq=(W/job['score']).read_text('utf8').splitlines()
 with (folder/'trace.csv').open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
 assert len(seq)==len(r)==job['engineFrames']==len(list(folder.glob('*.jpg')))
 hashes={};last=None;same=0
 for text,row in zip(seq,r,strict=True):
  assert ','.join(row.values())==text
  num=int(row['frame']);name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  same+=int(hashes[name]==last);last=hashes[name]
 store(Q/'014'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=same,pixelTests=samples,visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same)
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'014'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 code=build()
 config=dict(pilot=pilot014.inputs(),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film014-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film014-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-014'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert pilot014.inputs()==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   if not destination.exists():
    with destination.open('xb') as f:f.write(code)
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film014.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogFilm014.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
