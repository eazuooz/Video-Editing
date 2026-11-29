"""Run one finite pass of one ready stage; preserve completed work and all guards."""
from pathlib import Path
import argparse, subprocess, sys, json, hashlib, time
HERE=Path(__file__).resolve().parent
LOCKROOT=HERE/'source-clarity-v2'
V11=HERE.parent
sys.path.insert(0,str(V11.parent))
from make_approved_voice_v2 import read,save,sha,resource_guard,headroom
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')

def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['voice','asr'],required=True);p.add_argument('--episodes',nargs='+',required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    assert len(set(a.episodes))==len(a.episodes) and set(a.episodes)<={'19','22','23','25','29','32','34','35','36'}
    script=V11/('voice.py' if a.stage=='voice' else 'voice_qa.py')
    identity=dict(stage=a.stage,episodes=a.episodes,scripts={str(x):sha(x) for x in [Path(__file__),script,V11/'resources.py']},locks={str(LOCKROOT/f'lock-{n}.json'):sha(LOCKROOT/f'lock-{n}.json') for n in a.episodes})
    fp=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest();out=WORK/'prepared-note-work'/fp[:12]
    print(json.dumps(dict(stage=a.stage,output=str(out)),ensure_ascii=False),flush=True)
    if not a.execute:return
    out.mkdir(parents=True,exist_ok=True)
    guard=resource_guard();guard.OWNER='elden-ring-causal-v11';guard.PROTOCOL='saved-review-finite-stage'
    worker=guard.SingleWorker(path=WORK/'finite-voice-queue-worker.json');worker.acquire();rows=[]
    try:
        for n in a.episodes:
            for path,digest in identity['scripts'].items():assert sha(Path(path))==digest
            lp=LOCKROOT/f'lock-{n}.json';assert sha(lp)==identity['locks'][str(lp)]
            root=WORK/'voice'/n/sha(lp)[:12];lock=read(lp)
            targets=[root/'voice-generation-v2.json'] if a.stage=='voice' else [root/'voice-qa-source'/f'{n}-{i}.json' for i in range(len(lock['narrationKo']))]
            if all(p.exists() for p in targets):
                rows.append(dict(episode=n,state='existing-completion-preserved'));continue
            if a.stage=='asr':assert (root/'voice-generation-v2.json').exists()
            minimum=8192 if a.stage=='voice' else 9216;deadline=time.monotonic()+600;stable=0
            while True:
                reason=guard.busy_reason();free,use=headroom()
                if reason is None and (free<minimum or use>25):reason=f'{free}MiB free / {use}% utilization; requires {minimum}MiB and <=25%'
                stable=stable+1 if reason is None else 0
                save(out/'wait.json',dict(episode=n,stage=a.stage,reason=reason,stableSamples=stable,jobStarted=False))
                if stable>=3:break
                if time.monotonic()>deadline:
                    save(out/'progress.json',dict(rows=rows,finished=False,nextEpisode=n,state='not-started-resource-wait'));return
                time.sleep(3)
            cmd=[sys.executable,'-u','-X','utf8',str(script),'--episode',n,'--lock',str(lp),'--execute']
            with (out/f'{n}-{a.stage}.log').open('x',encoding='utf8') as log:
                print(f'{n}: starting {a.stage}',flush=True)
                child=subprocess.Popen(cmd,cwd=V11.parents[3],stdout=log,stderr=subprocess.STDOUT)
                worker.update(child=guard.identity(child.pid));code=child.wait();worker.update(child=None)
            complete=code==0 and all(p.exists() for p in targets)
            rows.append(dict(episode=n,state='complete' if complete else 'stage-incomplete-no-retry',exitCode=code,proofs=[dict(path=str(p),sha256=sha(p)) for p in targets if p.exists()]))
            save(out/'progress.json',dict(identity=identity,rows=rows,finished=False,finalVideosComplete=False))
            if not complete:break
            print(f'{n}: {a.stage} completed',flush=True)
        save(out/'progress.json',dict(identity=identity,rows=rows,finished=len(rows)==len(a.episodes) and all(r['state'] in ['complete','existing-completion-preserved'] for r in rows),finalVideosComplete=False))
    finally:worker.close()

if __name__=='__main__':main()
