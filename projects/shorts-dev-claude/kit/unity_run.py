"""Run one Unity batch capture for an episode. usage: unity_run.py <ep> <pilot|full> <jobfile> — the job file lists shots."""
import shutil, sys, time
from common import *
EDITOR = 'C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Unity.exe'
def write_job(path, mode, out, shots, samples=3):
    lines = [f'mode\t{mode}', f'out\t{out}', f'ffmpeg\t{shutil.which("ffmpeg")}', f'samples\t{samples}']
    for s in shots: lines.append('\t'.join(['shot', s['name'], str(int(s['frames']))] + [f'{k}={float(v):.6g}' for k, v in s.get('p', {}).items()]))
    Path(path).write_text('\n'.join(lines) + '\n', encoding='utf-8')
def run(ep, job, log):
    check_storage(); proj = R / 'unity/VideoEditing'; lock = WORK / 'unity.lock'; t0 = time.time()
    while True:  # one Unity batch at a time: wait for our own lock and for any other editor on this project
        if not (proj / 'Temp/UnityLockfile').exists():
            try: fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, f'{ep} {os.getpid()}'.encode()); os.close(fd); break
            except FileExistsError:
                if time.time() - lock.stat().st_mtime > 2400: lock.unlink()
        assert time.time() - t0 < 2700, 'Unity project stayed busy for 45 minutes'
        time.sleep(5)
    try:
        env = dict(os.environ, CLAUDE_EP=f'{int(ep):03}', CLAUDE_JOB=str(job)); t = time.time()
        rc = subprocess.call([EDITOR, '-batchmode', '-quit', '-projectPath', str(proj), '-executeMethod', 'ClaudeShorts.Stage.Run', '-giCustomCacheLocation', os.environ['YAMYAM_UNITY_GI'], '-logFile', str(log)], env=env)
        (proj / 'Temp/UnityLockfile').unlink(missing_ok=True)  # our editor has exited; after a compile error it leaves its lock behind and the next run would wait for it
    finally: lock.unlink(missing_ok=True)
    print('unity exit', rc, round(time.time() - t, 1), 's (waited', round(t - t0, 1), 's)'); return rc
if __name__ == '__main__':
    ep, mode = sys.argv[1], sys.argv[2]; out = CAP / f'{int(ep):03}' / (sys.argv[3] if len(sys.argv) > 3 else mode); out.mkdir(parents=True, exist_ok=True)
    if ep == '000': write_job(out / 'job.txt', mode, out, [dict(name='A', frames=120), dict(name='B', frames=90, p=dict(k=2))])
    sys.exit(run(ep, out / 'job.txt', out / 'unity.log'))
