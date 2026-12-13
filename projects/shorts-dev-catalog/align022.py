"""Reshoot three Unity lines only. Resolve the two delayed count changes against the approved audio."""
from film022 import *
from pose022 import belt
def retake():
 disk();timing,job=make();base=Q/'022'
 source=P/'trials/022-assembly-source.json'
 assert sha(source)=='d6bd044e7ccb096a806397f3b6ac7b8c08f3f46b1a4686150447b1d9a5794f65'
 pins=read(source);old=base/pins['capture']['path'];cfg=read(old)['inputs']
 assert sha(old)==pins['capture']['sha256'] and sha(timing)==cfg['timing']==pins['timing']['sha256']
 assert hashlib.sha256(build()).hexdigest()==cfg['source']
 assert cfg['score']==job['scoreSha']==sha(W/job['score'])
 audit=base/('blind-'+job['voice'][:20])
 assert pins['voiceGate']==sha(P/'trials/022-voice-gate.json')
 assert pins['blindSha']==sha(audit/'audit.json') and all(sha(audit/f)==v for f,v in read(audit/'audit.json')['files'].items())
 endTwo=read(audit/'asr/c014.json')['words'][1]
 pause=read(audit/'asr/c029.json')['words'][-1]
 assert endTwo['text'].strip()=='두' and endTwo['timestamp']==[.2,.38] and pause['timestamp'][0]==1.1
 first=job['cues'][12]['count'];second=first+round(endTwo['timestamp'][0]*60);stop=round(pause['timestamp'][0]*60)
 before=[json.loads(x)for x in (W/job['score']).read_text('utf8').splitlines()]
 target=[];starts={}
 for i in (13,14,29):
  c=job['cues'][i-1];starts[str(i)]=len(target)
  for j in range(c['count']):
   local=len(target);t=j/(c['count']-1)
   if i==29:
    # At the onset of the pause request, hold the characters on the riverbank.
    u=min(1,j/stop)
    row=json.loads(pilot022.row(local,29,j,(c['start']+j)/60,u))
    if u==1:
     idle=json.loads(pilot022.row(local,30,j,(c['start']+j)/60,0))
     assert row['state']==idle['state'];row['actors']=idle['actors']
    row['t']=t
   else:
    row=before[c['unityStart']+j]
    # At most two stones. Both travel the same distance at the same belt speed.
    clock=min(4,3*local/second);goods=belt(clock);moving=goods['items']
    row['frame']=local
    row['state']=[0,goods['delivered'],0,clock,moving[0]['at'] if moving else -1,int(clock<4)]
   target.append(row)
 assert [next(r['local'] for r in target if r['cue']==i and r['state'][1]==n) for i,n in [(14,2),(29,6)]]==[12,66]
 assert all(r['state'][1:3]==[2,0] for r in target if r['cue']==14 and r['local']>=12)
 assert all(r['state'][2::4]==[0,3] for r in target if r['cue']==29 and r['local']>=66)
 content=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode()for r in target)
 h=hashlib.sha256(content).hexdigest();score=W/('score-'+h[:20]+'.csv')
 if not score.exists():
  with score.open('xb')as f:f.write(content)
 assert sha(score)==h
 config=dict(cfg,score=h,cut=sha(source),driver=sha(Path(__file__)),starts=starts,anchors=[endTwo,pause])
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film022-'+key);log=folder.with_suffix('.log');receipt=base/(folder.name+'.json')
 if not (folder/'done.txt').exists():
  assert not folder.exists() and not log.exists(),'Check interrupted job'
  g=guard();ticket=g.SingleWorker(W/'film022-worker.json');ticket.acquire()
  try:
   with reserve('unity-quarry-pickups-022'):
    assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
    assert dict(pilot022.inputs(),plan=job['plan'])==config['pilot'] and sha(timing)==cfg['timing']
    assert sha(destination)==config['source'] and sha(score)==h
    scorepath=folder.with_suffix('.csv')
    if not scorepath.exists():scorepath.write_bytes(content)
    assert sha(scorepath)==h
    cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
    assert Path(cache).resolve().is_relative_to(D.resolve())
    store(folder.with_suffix('.inputs.json'),config)
    pointer=W/'film022.id';original=pointer.read_bytes()
    assert original.decode()==old.stem.split('-')[-1]
    pointer.write_bytes(key.encode())
    proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogQuarry022.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG022_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:ticket.update(child=g.identity(proc.pid))
    finally:rc=proc.wait()
    assert pointer.read_bytes()==key.encode()
    pointer.write_bytes(original)
    assert rc==0,(rc,log)
  finally:ticket.close()
 assert read(folder.with_suffix('.inputs.json'))==config and sha(folder.with_suffix('.csv'))==h
 assert (folder/'done.txt').read_text('utf8').strip()==cfg['pilot']['environment']['version']+' 589 frames'
 assert sha(folder/'mesh.txt')==sha(Path(read(old)['folder'])/'mesh.txt')
 with (folder/'trace.csv').open(encoding='utf-8-sig')as file:trace=list(csv.DictReader(file))
 hashes={};prev=None
 for row,r in zip(trace,target,strict=True):
  assert all(int(row[k])==r[k] for k in ['cue','frame','local','mode','queries'])
  assert abs(float(row['fraction'])-r['t'])<.0001 and float(row['contact'])<=.0001
  assert int(row['walking'])==sum(not a['idle']for a in r['actors'])
  name=f"{r['frame']:06}.jpg";f=folder/name
  with Image.open(f)as im:im.load();assert im.size==(1080,1080)
  hashes[name]=sha(f);assert hashes[name]!=prev;prev=hashes[name]
 assert len(hashes)==589 and len(list(folder.glob('*.jpg')))==589
 store(receipt,dict(inputs=config,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=0))
 print(receipt.name,sha(receipt))
if __name__=='__main__':retake()
