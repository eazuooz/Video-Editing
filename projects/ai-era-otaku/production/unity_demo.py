"""Capture this video's Unity demos. Waits for the shared Unity project lock like the Shorts kit; never stops another editor."""
import sys, json, shutil, subprocess, time, os
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'projects/shorts-dev-claude/kit'))
import unity_run as ur
OUT = Path('E:/YamyamProduction/ai-era-otaku/v1/unity')
def capture(runs):
    """runs: [(class, mode, shots, out name, samples)] captured one after another in a single editor start."""
    jobs = []
    for cls, mode, shots, name, samples in runs:
        out = OUT / cls / (name or mode); out.mkdir(parents=True, exist_ok=True); (out / 'done.txt').unlink(missing_ok=True)
        lines = [f'mode\t{mode}', f'out\t{out.as_posix()}', f'ffmpeg\t{shutil.which("ffmpeg")}', f'samples\t{samples}', f'scene\tAssets/AiEraOtaku/Scenes/{cls}.unity']
        for s in shots: lines.append('\t'.join(['shot', s['name'], str(int(s['frames']))] + [f'{k}={float(v):.6g}' for k, v in s.get('p', {}).items()]))
        (out / 'job.txt').write_text('\n'.join(lines) + '\n', encoding='utf8'); jobs.append(out)
    proj = R / 'unity/VideoEditing'; lock = ur.WORK / 'unity.lock'; t0 = time.time(); log = OUT / 'unity.log'
    while True:
        if not (proj / 'Temp/UnityLockfile').exists():
            try: fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, f'otaku {os.getpid()}'.encode()); os.close(fd); break
            except FileExistsError: pass
        assert time.time() - t0 < 1500, 'the Unity project stayed busy'; time.sleep(3)
    try:
        t = time.time(); env = dict(os.environ, CLAUDE_CLASS=','.join(r[0] for r in runs), CLAUDE_JOB=','.join((o / 'job.txt').as_posix() for o in jobs))
        rc = subprocess.call([ur.EDITOR, '-batchmode', '-quit', '-projectPath', str(proj), '-executeMethod', 'ClaudeShorts.WideStage.Run', '-giCustomCacheLocation', os.environ['YAMYAM_UNITY_GI'], '-logFile', str(log)], env=env)
        (proj / 'Temp/UnityLockfile').unlink(missing_ok=True)
    finally: lock.unlink(missing_ok=True)
    bad = [l for l in log.read_text(encoding='utf8', errors='replace').splitlines() if 'error CS' in l or 'CLAUDE-STAGE-FAILED' in l][:12]
    print('unity exit', rc, round(time.time() - t, 1), 's; waited', round(t - t0, 1), 's', *bad, *[f'{o.parent.name}/{o.name}: ' + ((o / 'done.txt').read_text().strip() if (o / 'done.txt').exists() else 'no output') for o in jobs], sep='\n'); return rc
def full(plan):
    """Capture every shot of the edit plan at its measured length; a class whose shots and script are unchanged is kept."""
    import hashlib; runs = []
    for r in json.loads(Path(plan).read_text(encoding='utf8')):
        src = R / f"unity/VideoEditing/Assets/Editor/ClaudeShorts/AiEraOtaku"; sig = hashlib.sha256(json.dumps(r['shots'], sort_keys=True).encode() + (src / (r['class'] + '.cs')).read_bytes() + (src / 'WideStage.cs').read_bytes()).hexdigest(); mark = OUT / r['class'] / 'full.sig'
        if mark.exists() and mark.read_text() == sig and all((OUT / r['class'] / 'full' / (s['name'] + '.mp4')).exists() for s in r['shots']): print(r['class'], 'unchanged'); continue
        runs.append((r['class'], 'full', r['shots'], 'full', 6, mark, sig))
    if not runs: return 0
    rc = capture([x[:5] for x in runs])
    for cls, _, shots, _, _, mark, sig in runs:
        ok = rc == 0 and (OUT / cls / 'full/done.txt').exists() and all((OUT / cls / 'full' / (s['name'] + '.mp4')).exists() for s in shots)
        if ok: mark.write_text(sig)
        else: rc = rc or 1; print(cls, 'INCOMPLETE')
    return rc
if __name__ == '__main__':  # usage: unity_demo.py runs.json  (pilots) | unity_demo.py full edit/unity-runs.json
    if sys.argv[1] == 'full': sys.exit(full(sys.argv[2]))
    sys.exit(capture([(r['class'], r['mode'], r['shots'], r.get('out'), r.get('samples', 6)) for r in json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))]))
