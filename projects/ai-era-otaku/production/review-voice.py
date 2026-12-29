"""One whole-PCM ASR of the finished scene batch, then script-aligned KO/EN cues.
Takes the GPU lease only after the owned TTS batch has finished."""
from pathlib import Path
import json, subprocess, sys, time, uuid, psutil
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; L = P / 'production/local/edit'
LEASE = R / 'shared/output/GPU_HANDOFF.json'; out = L / 'voice-review-execution.json'
PY = R / 'qwen3-tts/.venv/Scripts/python.exe'
def read(p): return json.loads(p.read_text(encoding='utf8'))
def save(status, **more): out.write_text(json.dumps({'status': status, 'at': time.time(), **more}, indent=2) + '\n')
def free(): return int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], text=True).splitlines()[0])
import hashlib
V = R / read(P / 'project.json')['tts']['outputDir']
def cached(f): q = V / 'asr' / (f.name[:2] + '.json'); return q.exists() and read(q).get('audio_sha256') == hashlib.sha256(f.read_bytes()).hexdigest()
ready = all(cached(f) for f in (V / 'chunks').glob('??-scene.wav'))   # every scene already transcribed (transcribe-cpu.py): no graphics card needed
while not ready and (LEASE.exists() or free() < 5000): time.sleep(4)   # another job's turn: wait, never remove its lease
me = psutil.Process(); token = str(uuid.uuid4()); device = 'cpu' if ready else 'cuda'
if not ready:
    with LEASE.open('x', encoding='utf8') as f: json.dump({'token': token, 'project': P.name, 'state': 'asr_running', 'coordinator': {'pid': me.pid, 'createTime': me.create_time()}, 'foreignProcessesPaused': []}, f)
code = 1
try:
    save('whole-current-PCM-ASR-running', device=device)
    with (L / 'whole-voice-asr.log').open('w', encoding='utf8') as log:
        code = subprocess.call([str(PY), '-u', '-X', 'utf8', 'qwen3-tts/review_project_narration.py', '--project', P.name, '--device', device] + (['--scenes', sys.argv[1]] if len(sys.argv) > 1 else []), cwd=R, stdout=log, stderr=subprocess.STDOUT)
finally:
    if LEASE.exists() and read(LEASE).get('token') == token: LEASE.unlink()
if code == 0:
    L.mkdir(parents=True, exist_ok=True)
    # The aligner writes body-relative cues; keep them apart from the final captions (branding lead added by prepare-edit.py).
    manifest = read(P / 'project.json'); manifest['paths']['captionsKo'] = manifest['paths']['bodyCaptionsKo']; manifest['paths']['captionsEn'] = manifest['paths']['bodyCaptionsEn']
    ALT = P / 'production/align-manifest.json'; ALT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    with (L / 'align.log').open('w', encoding='utf8') as log:
        code = subprocess.call([str(PY), '-X', 'utf8', 'projects/ai-era-otaku/production/align-captions.py', '--project', P.name, '--manifest', ALT.relative_to(R).as_posix()], cwd=R, stdout=log, stderr=subprocess.STDOUT)
save('ASR-and-alignment-ready-for-direct-full-text-review' if code == 0 else 'ASR-or-alignment-failed', exitCode=code)
sys.exit(code)
