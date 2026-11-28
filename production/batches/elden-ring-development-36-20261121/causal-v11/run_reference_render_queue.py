"""Finite, sequential reference renders and one independent mixed-ASR pass each."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from make_approved_voice_v2 import read,save,sha,resource_guard
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',required=True);p.add_argument('--capture',type=Path,required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    assert len(a.episodes)==len(set(a.episodes)) and set(a.episodes)<={f'{n:02}' for n in range(1,37)}
    edits=[HERE/f'edit-{n}-reference.json' for n in a.episodes]
    launchers={n:HERE/('render_reference_audio.py' if n in ('27','28') else 'render_reference_detail.py' if n=='30' else 'render_reference_ray.py' if n=='33' else 'render_reference.py') for n in a.episodes}
    sources=edits+[a.capture,HERE/'render_reference.py',HERE/'render.py',HERE/'voice_qa.py',HERE/'resources.py',Path(__file__)]+list(set(launchers.values()))
    pins={str(f):sha(f) for f in sources};fp=hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest();dest=WORK/'render-queue'/fp[:12]
    print(json.dumps(dict(episodes=a.episodes,fingerprint=fp,output=str(dest))),flush=True)
    if not a.execute:return
    dest.mkdir(parents=True,exist_ok=True);worker=resource_guard().SingleWorker(path=WORK/'finite-render-queue-worker.json');worker.acquire();rows=[]
    try:
        for n,edit in zip(a.episodes,edits):
            for f,h in pins.items():assert sha(Path(f))==h
            base=[sys.executable,'-u','-X','utf8',str(launchers[n]),'--edit',str(edit),'--capture',str(a.capture)]
            ready=subprocess.run(base,cwd=HERE.parents[3],capture_output=True,text=True,encoding='utf8',check=True)
            info=json.loads(ready.stdout.splitlines()[0]);output=Path(info['output'])
            commands=[('render',base+['--execute']),('mix-asr',[sys.executable,'-u','-X','utf8',str(HERE/'voice_qa.py'),'--episode',n,'--lock',read(edit)['lock'],'--mix',str(output/'captioned.mp4'),'--execute'])]
            for stage,command in commands:
                print(f'{n}: {stage}',flush=True)
                with (dest/f'{n}-{stage}.log').open('a',encoding='utf8') as log:
                    child=subprocess.Popen(command,cwd=HERE.parents[3],stdout=log,stderr=subprocess.STDOUT)
                    worker.update(child=resource_guard().identity(child.pid));code=child.wait();worker.update(child=None)
                proof=output/('render-proof.json' if stage=='render' else f'voice-qa-mix/{n}.json')
                if code or not proof.exists():
                    rows.append(dict(episode=n,stage=stage,state='guard-wait-or-job-failed',exitCode=code))
                    save(dest/'progress.json',dict(inputs=pins,rows=rows,finished=False,finalEpisodeComplete=False));return
            rows.append(dict(episode=n,output=str(output),renderProofSha256=sha(output/'render-proof.json'),mixAsrSha256=sha(output/f'voice-qa-mix/{n}.json'),state='render-and-mixed-ASR-recorded; visual-content-level-review-pending'))
            save(dest/'progress.json',dict(inputs=pins,rows=rows,finished=False,finalEpisodeComplete=False,updatedUtc=datetime.now(timezone.utc).isoformat()))
        save(dest/'progress.json',dict(inputs=pins,rows=rows,finished=True,finalEpisodeComplete=False,updatedUtc=datetime.now(timezone.utc).isoformat()))
    finally:worker.close()
if __name__=='__main__':main()
