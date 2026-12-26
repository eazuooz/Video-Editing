# usage (through Invoke-ProductionJob):
#   retake_word.py <take folder under batch> <identity> <scene=words> [<scene=words> ...] [--ahead CODE]
# Re-records the named scenes until the machine read-back starts with the expected words (at most 4 tries).
# Words that begin with ~ may stand anywhere in the scene. Several scenes share one loading of the voice.
# The reject note is a machine read-back judgement, not a person's listening.
import hashlib, json, re, subprocess, sys, time
from pathlib import Path
ROOT = Path('D:/Github/VideoEditing'); B = ROOT/'production/batches/sakurai-258'
take, identity = sys.argv[1], sys.argv[2]
rest = sys.argv[3:]
extra = rest[rest.index('--ahead'):] if '--ahead' in rest else []
wanted = dict(a.split('=', 1) for a in rest[:len(rest)-len(extra)])
lease = ROOT/'shared/output/GPU_HANDOFF.json'
squash = lambda s: re.sub(r'[\s.,?!~]', '', s)
wav = lambda scene: B/take/'voice/chunks'/(scene+'-scene.wav')
def heard():
    report = next((B/take/'voice').glob('*.asr-review.json'))
    return {r['scene']: r['recognized'] for r in json.loads(report.read_text(encoding='utf-8'))['scenes']}
def right(text, words):
    if '&' in words: return all(right(text, w) for w in words.split('&'))     # all of them, e.g. 08=~미미크리&~울고
    return squash(words) in squash(text) if words.startswith('~') else squash(text).startswith(squash(words))
def calm():
    out = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,memory.free', '--format=csv,noheader,nounits'],
                         capture_output=True, text=True).stdout.split(',')
    return not lease.exists() and int(out[0]) < 12 and int(out[1]) >= 9000
for attempt in range(1, 6):
    now = heard()
    wrong = {s: w for s, w in wanted.items() if not right(now[s], w)}
    for s in wanted:
        print('still' if s in wrong else 'ok', s, now[s].strip()[:70], flush=True)
    if not wrong: break
    if attempt == 5: sys.exit(3)
    note = [dict(scene=s, sha256=hashlib.sha256(wav(s).read_bytes()).hexdigest(),
                 reason='인식 대조에서 대본의 ‘%s’ 부분이 다르게 적혔다. 다시 녹음한다. 기계 대조로 본 판정이며 사람이 들은 판정이 아니다.' % w.strip('~')) for s, w in wrong.items()]
    (B/take/'listening-rejects.json').write_text(json.dumps(note, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    quiet = 0
    for _ in range(360):                      # wait for the card (another session's voice job or the last read-back)
        quiet = quiet+1 if calm() else 0
        if quiet >= 3: break
        time.sleep(5)
    cmd = [sys.executable, '-B', '-X', 'utf8', '-u', str(B/'prepare_voice.py'), *extra, '--after-design', identity, '--retake']
    r = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace')
    for line in r.stdout.splitlines():
        if any(k in line for k in ('Inference device', 'Rendered', 'refused', 'insufficient', 'Read-back', 'Error')): print(line[:90], flush=True)
    print('retake', attempt, 'exit', r.returncode, flush=True)
    if r.returncode: sys.exit(r.returncode)
