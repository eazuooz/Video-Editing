"""Continue the current in-turn job at its successful voice boundary."""
from pathlib import Path
import json,subprocess,sys,time,psutil
P=Path(__file__).resolve().parent;R=P.parents[2];receipt=P/'local/edit/tts-gpu-coordination.json'
deadline=time.monotonic()+7200
while True:
 state=json.loads(receipt.read_text(encoding='utf-8'))
 if state['state']=='finished':
  # The receipt is written just before model teardown. Wait for this exact
  # process to release its GPU context before starting the ASR process.
  try:
   voice=psutil.Process(state['coordinator']['pid'])
   same=abs(voice.create_time()-state['coordinator']['createTime'])<.01
  except psutil.NoSuchProcess:same=False
  if not same:break
  assert time.monotonic()<deadline,'Voice teardown monitoring deadline'
  time.sleep(2);continue
 if state['state']=='failed':raise RuntimeError(state)
 pid=state['coordinator']['pid'];assert psutil.pid_exists(pid),'Voice job ended without completion'
 assert time.monotonic()<deadline,'Voice job monitoring deadline'
 time.sleep(5)
print('Current voice completed; applying two final wording edits',flush=True)
for script,args in [('finalize-critical-wording.py',[]),('render-voice.py',[]),('record-critical-takes.py',[]),('readback.py',['source']),('prepare-edit.py',[]),('build-visual-jobs.py',[])]:
 subprocess.run([sys.executable,str(P/script),*args],cwd=R,check=True)
print('Current voice, word-aligned captions and measured scene jobs prepared',flush=True)
