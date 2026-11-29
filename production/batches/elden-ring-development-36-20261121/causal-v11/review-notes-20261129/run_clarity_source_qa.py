"""Finite, serialized ASR work; only pre-model resource refusals may wait again."""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys, time
HERE=Path(__file__).resolve().parent
LOCKROOT=HERE/'source-clarity-v2'
V11=HERE.parent
sys.path.insert(0,str(V11.parent))
from make_approved_voice_v2 import read,save,sha,resource_guard,headroom
WORK=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='*',default=[]);p.add_argument('--contexts',nargs='*',type=Path,default=[]);p.add_argument('--execute',action='store_true');a=p.parse_args()
    jobs=[]
    for n in a.episodes:
        assert n in ['19','22','23','25','29','32','34','35','36']
        lp=LOCKROOT/f'lock-{n}.json';root=WORK/'voice'/n/sha(lp)[:12]
        jobs.append((n,lp,None,[root/'voice-qa-source'/f'{n}-{i}.json' for i in range(4)]))
    for path in a.contexts:
        q=read(path);n=q['episode'];lp=LOCKROOT/f'lock-{n}.json';assert sha(lp)==q['lockSha256']
        root=WORK/'voice'/n/sha(lp)[:12]
        jobs.append((n,lp,path,[root/'independent-context'/sha(path)[:12]/'review.json']))
    pins={str(x):sha(x) for x in [Path(__file__),V11/'voice_qa.py',V11/'resources.py']+[j[1] for j in jobs]+a.contexts}
    fp=hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest();out=WORK/'remaining-source-qa'/fp[:12]
    print(json.dumps(dict(output=str(out),jobs=len(jobs))),flush=True)
    if not a.execute:return
    out.mkdir(parents=True,exist_ok=True);g=resource_guard();g.OWNER='elden-ring-causal-v11';worker=g.SingleWorker(path=WORK/'finite-voice-queue-worker.json');worker.acquire();rows=[]
    try:
        for index,(n,lp,context,targets) in enumerate(jobs):
            label=f'{index:02}-{n}'+('-context' if context else '-source')
            if all(x.exists() for x in targets):
                rows.append(dict(job=label,state='existing-result-preserved'));continue
            assert not any(out.glob(label+'-attempt-*.log')),'Inspect prior launch before reusing this coordinator identity.'
            deadline=time.monotonic()+600;stable=0;attempt=0
            while True:
                for path,h in pins.items():assert sha(Path(path))==h,path
                reason=g.busy_reason();free,use=headroom()
                if reason is None and (free<9216 or use>25):reason=f'Waiting for guarded launch: {free}MiB / {use}% (original 9GiB/25% guards remain unchanged)'
                stable=stable+1 if reason is None else 0
                save(out/'wait.json',dict(job=label,reason=reason,stableSamples=stable,modelStarted=False))
                if stable>=3:
                    cmd=[sys.executable,'-u','-X','utf8',str(V11/'voice_qa.py'),'--episode',n,'--lock',str(lp)]
                    if context:cmd+=['--context',str(context)]
                    cmd+=['--execute'];attempt+=1;log=out/f'{label}-attempt-{attempt}.log'
                    with log.open('x',encoding='utf8') as f:
                        print(label+': guarded ASR entry',flush=True);child=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=V11.parents[3]);worker.update(child=g.identity(child.pid));code=child.wait();worker.update(child=None)
                    text=log.read_text(encoding='utf8')
                    if code==0 and all(x.exists() for x in targets):
                        rows.append(dict(job=label,state='complete',proofs=[dict(path=str(x),sha256=sha(x)) for x in targets]));print(label+': complete',flush=True);break
                    premodel=('Device set to use' not in text and not any(x.exists() for x in targets) and ('GPU headroom insufficient' in text or 'ASR requires 9216 MiB' in text or ('guard' in text and 'None' not in text)))
                    if not premodel or attempt>=3:
                        rows.append(dict(job=label,state='incomplete-no-model-retry',exitCode=code,log=str(log)));save(out/'progress.json',dict(rows=rows,finished=False));return
                    stable=0
                if time.monotonic()>=deadline:
                    rows.append(dict(job=label,state='pre-model-resource-wait-ended',reason=reason));save(out/'progress.json',dict(rows=rows,finished=False));return
                time.sleep(2)
            save(out/'progress.json',dict(rows=rows,finished=False))
        save(out/'progress.json',dict(rows=rows,finished=True,finalVideosComplete=False))
    finally:worker.close()

if __name__=='__main__':main()
