from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';S=R/'projects/ai-clones-real-risk';M=R/'motion-canvas/src/projects/indie-publishing-trap';M.mkdir(parents=True,exist_ok=True)
for name in ['render-voice.py','readback.py','transcribe-bounded.py','prepare-edit.py','render-measured.cjs','render-visuals.cjs','finish-video.py','verify-final.py','compare-readback.py']:
 p=P/'production'/name
 if p.exists():continue
 s=(S/'production'/name).read_text('utf-8').replace('ai-clones-real-risk','indie-publishing-trap').replace('aiClonesRealRisk20261201','indiePublishingTrap20261203').replace('ai-clones-','indie-publishing-').replace('9327','9331').replace('2026-12-01','2026-12-03')
 if name=='render-voice.py':
  s=s.replace("before = gpu()", "before = gpu()\nencoder=int(subprocess.check_output(['nvidia-smi','--query-gpu=utilization.encoder','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])\nassert encoder==0, ('Video transmission active; wait',encoder)")
 if name=='prepare-edit.py':
  a=s.index('  # Whisper transcribed');b=s.index('  starts,ends,coverage',a);s=s[:a]+"  raw_words=words\n"+s[b:]
 if name=='transcribe-bounded.py':
  s=s.replace('assert max(b-a for a,b in zip(boundaries,boundaries[1:]))<28',"# Split only unusually long paragraphs to keep Whisper's input bounded.\nimport math\noriginal=boundaries;boundaries=[0]\nfor a,b in zip(original,original[1:]):\n n=max(1,math.ceil((b-a)/27));boundaries.extend(a+(b-a)*i/n for i in range(1,n+1))\nassert max(b-a for a,b in zip(boundaries,boundaries[1:]))<28")
  s=s.replace('{i}/31:', '{i}/{len(boundaries)-1}:')
 if name.endswith('.cjs'):
  s=s.replace("headless:true,args:","headless:true,userDataDir:path.join(L,'browser-'+(process.argv.includes('--posters')?'posters':'render')),args:")
 if name=='render-visuals.cjs':s=s.replace("x.id==='10'","x.id==='09'")
 p.write_text(s,'utf-8')
config=(R/'motion-canvas/vite.ai-clones-real-risk.config.ts').read_text('utf-8').replace('ai-clones-real-risk','indie-publishing-trap')
(R/'motion-canvas/vite.indie-publishing-trap.config.ts').write_text(config,'utf-8')
print('Copied selected project pipeline only')
