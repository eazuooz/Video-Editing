"""One finite pass over selected ambiguous paragraphs, preserving whole-mix ASR."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import time

N = Path(__file__).resolve().parent
V = N.parent
sys.path.insert(0, str(V.parent))
from make_approved_voice_v2 import read, save, sha, resource_guard, headroom

W = Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('selection', type=Path)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    requests = [Path(x) for x in read(a.selection)['requests']]
    assert len(requests) == len(set(requests))
    script = V / 'mixed_context_qa.py'
    pins = {str(x): sha(x) for x in [a.selection, script, Path(__file__)] + requests}
    dest = W / 'encoded-context-selection' / sha(a.selection)[:12]
    print(json.dumps(dict(output=str(dest), count=len(requests))), flush=True)
    if not a.execute:
        return
    g = resource_guard()
    g.OWNER = 'elden-ring-causal-v11'
    worker = g.SingleWorker(path=W / 'finite-render-queue-worker.json')
    worker.acquire()
    dest.mkdir(parents=True, exist_ok=True)
    rows = []
    try:
        for request in requests:
            r = read(request)
            target = Path(r['source']).parent / 'independent-mixed-context' / sha(request)[:12] / 'review.json'
            log = dest / (request.stem + '.log')
            if not target.exists():
                assert not log.exists(), 'Inspect an already-started context before retrying.'
                deadline = time.monotonic() + 600
                stable = 0
                while True:
                    for path, h in pins.items():
                        assert sha(Path(path)) == h, path
                    reason = g.busy_reason()
                    free, use = headroom()
                    if reason is None and (free < 9216 or use > 25):
                        reason = f'ASR requires 9GiB/<=25%; {free}MiB/{use}%'
                    stable = stable + 1 if reason is None else 0
                    save(dest / 'wait.json', dict(request=str(request), reason=reason, stableSamples=stable))
                    if stable >= 3:
                        break
                    if time.monotonic() > deadline:
                        save(dest / 'progress.json', dict(rows=rows, finished=False, state='pre-start-resource-wait'))
                        return
                    time.sleep(3)
                cmd = [sys.executable, '-u', '-X', 'utf8', str(script), str(request), '--execute']
                with log.open('x', encoding='utf8') as f:
                    print(request.stem, flush=True)
                    child = subprocess.Popen(cmd, cwd=V.parents[3], stdout=f, stderr=subprocess.STDOUT)
                    worker.update(child=g.identity(child.pid))
                    code = child.wait()
                    worker.update(child=None)
                if code or not target.exists():
                    save(dest / 'progress.json', dict(rows=rows, finished=False, state='inspect-stage-result', log=str(log), exitCode=code))
                    return
            result = read(target)
            assert result['requestSha256'] == sha(request)
            rows.append(dict(request=str(request), review=str(target), reviewSha256=sha(target), differences=result['differences']))
            save(dest / 'progress.json', dict(rows=rows, finished=False))
        save(dest / 'progress.json', dict(rows=rows, finished=True, humanApproval=False))
    finally:
        worker.close()


if __name__ == '__main__':
    main()
