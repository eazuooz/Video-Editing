"""Finite selected renders, one mixed-ASR pass and CPU screens, under existing guards."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
N=Path(__file__).resolve().parent;V=N.parent
sys.path.insert(0,str(V.parent))
from make_approved_voice_v2 import read,save,sha,resource_guard,headroom
W=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11')
def main():
    p=argparse.ArgumentParser();p.add_argument('selection',type=Path);p.add_argument('--execute',action='store_true');p.add_argument('--render-only',action='store_true');a=p.parse_args()
    jobs=read(a.selection)['jobs'];assert len(jobs)==len({j['episode'] for j in jobs})
    assert {j['episode'] for j in jobs}<={'19','22','23','25','29','32','34','35','36'}
    paths=[a.selection,Path(__file__),N/'render.py',V/'render_reference.py',V/'render.py',V/'voice_qa.py',V/'resources.py']
    paths += [Path(j[k]) for j in jobs for k in ['edit','capture']]
    paths += [Path(j['renderer']) for j in jobs if 'renderer' in j]
    pins={str(x):sha(x) for x in paths};fp=hashlib.sha256(json.dumps(dict(pins=pins,renderOnly=a.render_only),sort_keys=True).encode()).hexdigest();dest=W/'selected-finish'/fp[:12]
    print(json.dumps(dict(output=str(dest),episodes=[j['episode'] for j in jobs])),flush=True)
    if not a.execute:return
    dest.mkdir(parents=True,exist_ok=True);g=resource_guard();g.OWNER='elden-ring-causal-v11';worker=g.SingleWorker(path=W/'finite-render-queue-worker.json');worker.acquire();rows=[]
    try:
        for job in jobs:
            n=job['episode'];edit=Path(job['edit']);capture=Path(job['capture']);base=[sys.executable,'-u','-X','utf8',str(Path(job.get('renderer',N/'render.py'))),'--edit',str(edit),'--capture',str(capture)]
            ready=subprocess.run(base,cwd=V.parents[3],capture_output=True,text=True,encoding='utf8',check=True);out=Path(json.loads(ready.stdout.splitlines()[0])['output'])
            steps=[('render',8192,base+['--execute'],out/'render-proof.json'),('mix-asr',9216,[sys.executable,'-u','-X','utf8',str(V/'voice_qa.py'),'--episode',n,'--lock',read(edit)['lock'],'--mix',str(out/'captioned.mp4'),'--execute'],out/f'voice-qa-mix/{n}.json')]
            if a.render_only:steps=steps[:1]
            for stage,minimum,cmd,target in steps:
                if target.exists():continue
                log=dest/f'{n}-{stage}.log';assert not log.exists(),'Inspect any prior started stage before a new pass.'
                deadline=time.monotonic()+600;stable=0
                while True:
                    for path,h in pins.items():assert sha(Path(path))==h,path
                    reason=g.busy_reason();free,use=headroom()
                    if reason is None and (free<minimum or use>25):reason=f'Guarded launch: {free}MiB free / {use}%; original guards retained'
                    stable=stable+1 if reason is None else 0
                    save(dest/'wait.json',dict(episode=n,stage=stage,reason=reason,stableSamples=stable,jobStarted=False))
                    if stable>=3:break
                    if time.monotonic()>deadline:
                        save(dest/'progress.json',dict(rows=rows,finished=False,nextEpisode=n,nextStage=stage,state='pre-start-resource-wait'));return
                    time.sleep(3)
                with log.open('x',encoding='utf8') as f:
                    print(n+': '+stage,flush=True);child=subprocess.Popen(cmd,cwd=V.parents[3],stdout=f,stderr=subprocess.STDOUT);worker.update(child=g.identity(child.pid));code=child.wait();worker.update(child=None)
                if code or not target.exists():
                    save(dest/'progress.json',dict(rows=rows,finished=False,nextEpisode=n,nextStage=stage,state='inspect-stage-result',exitCode=code,log=str(log)));return
            for script,options,target in [('local_audio_review.py',['--edit',str(edit),'--render',str(out)],out/'local-audio-review-v2.json'),('inspect_picture_beats.py',['--edit',str(edit),'--movie',str(out/'captioned.mp4')],out/'story-review-375.jpg')]:
                if not target.exists():subprocess.run([sys.executable,'-u','-X','utf8',str(V/script)]+options,cwd=V.parents[3],check=True)
            mixed=out/f'voice-qa-mix/{n}.json'
            rows.append(dict(episode=n,output=str(out),edit=str(edit),renderProofSha256=sha(out/'render-proof.json'),mixAsrSha256=sha(mixed) if mixed.exists() else None,visualReviewPending=True,humanApproval=False))
            save(dest/'progress.json',dict(rows=rows,finished=False));print(n+': selected encoding/QA stage recorded',flush=True)
        save(dest/'progress.json',dict(rows=rows,finished=True,renderOnly=a.render_only,finalReviewCollected=False))
    finally:worker.close()
if __name__=='__main__':main()
