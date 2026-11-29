"""Finite sequential source-locked voice/ASR work; no schedule or hidden retries."""
import argparse,hashlib,json,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
BASE=Path(__file__).resolve().parent
REVISION=BASE/'source-clarity-v2'
HERE=BASE.parent
sys.path.insert(0,str(HERE.parent))
from make_approved_voice_v2 import read,save,sha,resource_guard,headroom
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
DEFAULT=['01','02','03','11','12','14','17','18','19','22','23','24','25','26','32']
LOCKS={'01':'01-r2','02':'02-r2','03':'03-r2','04':'04-r2','08':'08-r2','09':'09-r2','11':'11-r2','12':'12-r5','20':'20-r2','21':'21-r2','22':'22-r2','23':'23-r2','26':'26-r2','31':'31-r2','34':'34-r2'}
LOCKS.update({'27':'27-r2','28':'28-r2'})

def wait_before_stage(stage,episode,dest):
    """Wait before starting a job; never retry a job that has already started."""
    guard=resource_guard();guard.OWNER='elden-ring-causal-v11';guard.PROTOCOL='elden-ring-causal-v11-voice-queue'
    minimum=9216 if stage=='asr' else 8192
    deadline=time.monotonic()+600
    stable=0
    while True:
        reason=guard.busy_reason()
        if reason is None:
            free,use=headroom()
            if free<minimum or use>20:reason=f'{free} MiB free / {use}% utilization; requires {minimum} MiB and <=25%'
        stable=stable+1 if reason is None else 0
        if stable>=3:return True
        save(dest/'prestage-wait.json',dict(episode=episode,stage=stage,reason=reason,jobStarted=False,maximumWaitSeconds=600,updatedUtc=datetime.now(timezone.utc).isoformat()))
        if time.monotonic()>=deadline:return False
        time.sleep(5)
def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    assert len(set(a.episodes))==len(a.episodes) and set(a.episodes)<={f'{i:02}' for i in range(1,37)}
    assert set(a.episodes)<={'19','22','23','25','29','32','34','35','36'}
    paths=[REVISION/f'lock-{n}.json' for n in a.episodes]
    identity=dict(episodes=a.episodes,locks={str(f):sha(f) for f in paths},scripts={str(HERE/n):sha(HERE/n) for n in ['voice.py','voice_qa.py','resources.py']})
    identity['queueScript']={str(Path(__file__)):sha(Path(__file__))}
    fp=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest();dest=WORK/'voice-queue'/fp[:12]
    print(json.dumps(dict(fingerprint=fp,episodes=a.episodes,output=str(dest)),ensure_ascii=False),flush=True)
    if not a.execute:return
    dest.mkdir(parents=True,exist_ok=True);worker=resource_guard().SingleWorker(path=WORK/'finite-voice-queue-worker.json');worker.acquire()
    rows=[]
    try:
        for n,path in zip(a.episodes,paths):
            assert sha(path)==identity['locks'][str(path)]
            for f,d in identity['scripts'].items():assert sha(Path(f))==d
            lock=read(path);root=WORK/'voice'/n/sha(path)[:12];proof=root/'voice-generation-v2.json'
            if not proof.exists():
                if not wait_before_stage('voice',n,dest):
                    rows.append(dict(episode=n,state='prestage-resource-wait-expired',jobStarted=False));break
                command=[sys.executable,'-u','-X','utf8',str(HERE/'voice.py'),'--episode',n,'--lock',str(path),'--execute']
                with (dest/f'{n}-voice.log').open('a',encoding='utf8') as log:
                    print(f'{n}: generating approved voice',flush=True)
                    child=subprocess.Popen(command,cwd=HERE.parents[3],stdout=log,stderr=subprocess.STDOUT)
                    worker.update(child=resource_guard().identity(child.pid));code=child.wait();worker.update(child=None)
                if code or not proof.exists():
                    rows.append(dict(episode=n,state='guard-wait-or-source-job-failed',exitCode=code,log=str(dest/f'{n}-voice.log')));break
            generation=read(proof);assert generation['identity']['planSha256']==sha(path)
            for take in generation['takes'].values():assert sha(root/'approved-voice'/take['file'])==take['sha256']
            pending=[i for i in range(len(lock['narrationKo'])) if not (root/'voice-qa-source'/f'{n}-{i}.json').exists()]
            if pending:
                if not wait_before_stage('asr',n,dest):
                    rows.append(dict(episode=n,state='prestage-resource-wait-expired',pending=pending,jobStarted=False));break
                command=[sys.executable,'-u','-X','utf8',str(HERE/'voice_qa.py'),'--episode',n,'--lock',str(path),'--execute']
                with (dest/f'{n}-asr.log').open('a',encoding='utf8') as log:
                    print(f'{n}: checking {len(pending)} new takes',flush=True)
                    child=subprocess.Popen(command,cwd=HERE.parents[3],stdout=log,stderr=subprocess.STDOUT)
                    worker.update(child=resource_guard().identity(child.pid));code=child.wait();worker.update(child=None)
                pending=[i for i in range(len(lock['narrationKo'])) if not (root/'voice-qa-source'/f'{n}-{i}.json').exists()]
                if code or pending:
                    rows.append(dict(episode=n,state='guard-wait-or-asr-job-failed',exitCode=code,pending=pending));break
            reviews=[read(root/'voice-qa-source'/f'{n}-{i}.json') for i in range(len(lock['narrationKo']))]
            rows.append(dict(episode=n,state='source-generation-and-asr-finished; content-level-context-review-pending',
              proof=str(proof),sha256=sha(proof),similarities=[q['similarity'] for q in reviews],
              finalEpisodeComplete=False))
            save(dest/'progress.json',dict(identity=identity,rows=rows,finished=False,updatedUtc=datetime.now(timezone.utc).isoformat()))
            print(f'{n}: source audio and ASR recorded; final QA remains separate',flush=True)
        save(dest/'progress.json',dict(identity=identity,rows=rows,finished=len(rows)==len(paths) and all('finished;' in r['state'] for r in rows),
          finalEpisodeComplete=False,updatedUtc=datetime.now(timezone.utc).isoformat()))
    finally:worker.close()
if __name__=='__main__':main()
