"""Finite audio-only repairs; retain pictures, source speech, and successful evidence."""
import argparse,json,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
import repair_float_audio as repair
import render_reference as reference
from make_approved_voice_v2 import read,save,sha,resource_guard
HERE=Path(__file__).resolve().parent
WORK=repair.WORK
PRIOR={'01':'0b5e5ce527dd','03':'57e2ceb4ca10','07':'08f813d35be1','09':'410fe9bbe966','10':'58bf3fbdd000'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--episodes',nargs='+',required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    assert len(a.episodes)==len(set(a.episodes)) and set(a.episodes)<=set(PRIOR)
    pins={str(HERE/n):sha(HERE/n) for n in ['repair_float_audio.py','float_narration.py','voice_qa.py']}
    for n in a.episodes:reference.validate(read(HERE/f'edit-{n}-reference.json'))
    if not a.execute:return
    dest=WORK/'audio-repair-queue';dest.mkdir(exist_ok=True)
    worker=resource_guard().SingleWorker(path=WORK/'finite-audio-repair-worker.json');worker.acquire();rows=[]
    try:
        for n in a.episodes:
            for f,s in pins.items():assert sha(Path(f))==s
            plan_path=HERE/f'edit-{n}-reference.json';plan=read(plan_path)
            old=WORK/'render-reference'/n/PRIOR[n]
            # Resolve existing repaired output using precisely the repair script identity.
            inputs={str(p):sha(p) for p in [plan_path,old/'render-proof.json',Path(repair.__file__),Path(repair.float_narration.__file__),Path(repair.music.__file__),repair.music.PLAN_FILE]}
            fp=repair.hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest();out=WORK/'render-audio-r2'/n/fp[:12]
            commands=[]
            if not (out/'render-proof.json').exists():
                commands.append(('repair',[str(HERE/'repair_float_audio.py'),'--edit',str(plan_path),'--previous',str(old),'--execute']))
            commands.append(('mixed-asr',[str(HERE/'voice_qa.py'),'--episode',n,'--lock',plan['lock'],'--mix',str(out/'captioned.mp4'),'--execute']))
            for stage,args in commands:
                if stage=='mixed-asr' and (out/'voice-qa-mix'/f'{n}.json').exists():
                    assert read(out/'voice-qa-mix'/f'{n}.json')['sha256']==sha(out/'captioned.mp4');continue
                with (dest/f'{n}-{stage}.log').open('a',encoding='utf8') as log:
                    print(f'{n}: {stage}',flush=True)
                    child=subprocess.Popen([sys.executable,'-u','-X','utf8',*args],cwd=HERE.parents[3],stdout=log,stderr=subprocess.STDOUT)
                    worker.update(child=resource_guard().identity(child.pid));code=child.wait();worker.update(child=None)
                required=out/('render-proof.json' if stage=='repair' else f'voice-qa-mix/{n}.json')
                if code or not required.exists():raise RuntimeError(f'{n} {stage}: exit {code}; inspect log, no automatic retry')
            proof=read(out/'render-proof.json');qa=read(out/'voice-qa-mix'/f'{n}.json')
            assert proof['captioned']['sha256']==sha(out/'captioned.mp4')==qa['sha256']
            rows.append(dict(episode=n,output=str(out),renderProofSha256=sha(out/'render-proof.json'),mixAsrSha256=sha(out/'voice-qa-mix'/f'{n}.json'),similarity=qa['similarity'],finalEpisodeComplete=False))
            save(dest/'progress.json',dict(rows=rows,scriptPins=pins,finished=False,updatedUtc=datetime.now(timezone.utc).isoformat()))
        save(dest/'progress.json',dict(rows=rows,scriptPins=pins,finished=True,updatedUtc=datetime.now(timezone.utc).isoformat()))
    finally:worker.close()
if __name__=='__main__':main()
