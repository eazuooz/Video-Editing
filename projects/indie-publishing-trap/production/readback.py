"""One whole-audio readback with a cooperative GPU lease and immutable cache."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time,uuid
import psutil
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';Q=L/'qa';Q.mkdir(exist_ok=True)
mode=sys.argv[1];assert mode in ['source','final']
audio=L/('narration/indie-publishing-trap.wav' if mode=='source' else 'edit/final-mix.m4a')
dest=Q/(mode+'-asr.txt');cache=dest.with_suffix('.timestamps.json');sha=hashlib.sha256(audio.read_bytes()).hexdigest()
if cache.exists():
 assert json.loads(cache.read_text(encoding='utf-8'))['audio_sha256']==sha,'Preserve older ASR; create a revision-specific cache'
 print('Reuse exact current whole readback');raise SystemExit
lease=R/'shared/output/GPU_HANDOFF.json';assert not lease.exists(),'Another GPU job owns the handoff'
query=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,utilization.encoder','--format=csv,noheader,nounits'],text=True)
free,encoder=[int(x.strip()) for x in query.splitlines()[0].split(',')];assert free>5000 and encoder==0,(free,encoder)
me=psutil.Process();family={x.pid for x in [me,*me.parents()]}
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True)
assert not [r for r in apps.splitlines() if 'python' in r.lower() and int(r.split(',')[0]) not in family],apps
state={'schemaVersion':1,'token':str(uuid.uuid4()),'project':P.name,'state':'gpu_granted_to_asr','kind':mode,'coordinator':{'pid':me.pid,'createTime':me.create_time()},'requestedAt':time.time(),'foreignProcessesPaused':[]}
with lease.open('x',encoding='utf-8') as f:json.dump(state,f)
try:
 subprocess.run([sys.executable,'-X','utf8',str(P/'production/transcribe-bounded.py'),mode],cwd=R,check=True)
 state.update(state='finished',finishedAt=time.time(),sha256=sha)
finally:
 (Q/(mode+'-asr-gpu.json')).write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
 if lease.exists() and json.loads(lease.read_text(encoding='utf-8')).get('token')==state['token']:lease.unlink()
