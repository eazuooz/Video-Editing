# usage (through Invoke-ProductionJob):
#   retake_until.py <take folder under batch> <identity> <scene> <min seconds> <max dB between thirds> [--ahead CODE]
# Re-records one scene until its length shows that no sentence was dropped and the speech level
# of its three thirds stays within the given spread (at most 6 tries).
# The reject note is a length/level machine judgement, not a person's listening.
import hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path('D:/Github/VideoEditing'); B = ROOT/'production/batches/sakurai-258'
take, identity, scene, least, spread = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
extra = sys.argv[6:]
wav = B/take/'voice/chunks'/(scene+'-scene.wav')
lease = ROOT/'shared/output/GPU_HANDOFF.json'
def measure():
    w, sr = sf.read(str(wav), dtype='float32')
    t = len(w)//3
    db = lambda x: 20*np.log10(max(float(np.sqrt(np.mean(x*x))) if len(x) else 0, 1e-6))
    thirds = [db(p[np.abs(p) > 10**(-40/20)]) for p in (w[:t], w[t:2*t], w[2*t:])]   # same rule as hear.py
    return len(w)/sr, max(thirds)-min(thirds)
for attempt in range(1, 7):
    now, gap = measure()
    why = []
    if now < least: why.append('길이가 %.2f초로, 문장이 다 들어간 녹음(%.0f초 이상)보다 짧아 문장 하나가 빠졌다' % (now, least))
    if gap > spread: why.append('장면을 셋으로 나눈 말소리 크기가 %.1f데시벨 차이 난다' % gap)
    if not why:
        print('ok %.2fs spread %.1f dB' % (now, gap), flush=True); break
    note = [dict(scene=scene, sha256=hashlib.sha256(wav.read_bytes()).hexdigest(),
                 reason='; '.join(why)+'. 다시 녹음한다. 길이와 크기로 본 판정이며 사람이 들은 판정이 아니다.')]
    (B/take/'listening-rejects.json').write_text(json.dumps(note, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for _ in range(40):                       # another session's voice job: wait up to ten minutes for the card
        if not lease.exists(): break
        time.sleep(15)
    cmd = [sys.executable, '-B', '-X', 'utf8', '-u', str(B/'prepare_voice.py'), *extra, '--after-design', identity, '--retake']
    r = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace')
    for line in r.stdout.splitlines():
        if any(k in line for k in ('Inference device', 'Rendered', 'refused', 'Queue', 'Read-back', 'Error')): print(line, flush=True)
    print('retake', attempt, 'exit', r.returncode, flush=True)
    if r.returncode: sys.exit(r.returncode)
else:
    print('not met after six tries: %.2fs spread %.1f dB' % measure(), flush=True); sys.exit(3)
