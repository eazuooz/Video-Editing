"""Finite independent ambiguity checks; completed identities are never re-run."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from prepare_reference_edit import HERE,WORK,read,save,sha
from run_locked_voice_queue import wait_before_stage

def main():
    p=argparse.ArgumentParser();p.add_argument('requests',nargs='+');p.add_argument('--execute',action='store_true');a=p.parse_args()
    requests=[HERE/name for name in a.requests];assert len(set(requests))==len(requests)
    scripts=[HERE/'voice_qa.py',HERE/'mixed_context_qa.py',HERE/'resources.py',Path(__file__)]
    identity={str(f):sha(f) for f in requests+scripts};fp=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    dest=WORK/'context-queue'/fp[:12];print(dict(fingerprint=fp,requests=len(requests),output=str(dest)),flush=True)
    if not a.execute:return
    dest.mkdir(parents=True,exist_ok=True)
    rows=[]
    for path in requests:
        for f,h in identity.items():assert sha(Path(f))==h
        r=read(path)
        if 'source' in r:
            target=Path(r['source']).parent/'independent-mixed-context'/sha(path)[:12]/'review.json'
            command=[sys.executable,'-u','-X','utf8',str(HERE/'mixed_context_qa.py'),str(path),'--execute']
            n=read(Path(r['edit']))['episode']
        else:
            n=r['episode'];matches=[f for f in (HERE/'locked').glob(f'{n}*.json') if sha(f)==r['lockSha256']];assert len(matches)==1
            target=WORK/'voice'/n/r['lockSha256'][:12]/'independent-context'/sha(path)[:12]/'review.json'
            command=[sys.executable,'-u','-X','utf8',str(HERE/'voice_qa.py'),'--episode',n,'--lock',str(matches[0]),'--context',str(path),'--execute']
        if not target.exists():
            if not wait_before_stage('asr',n,dest):
                rows.append(dict(request=path.name,state='resource-wait',jobStarted=False));break
            print('Checking '+path.name,flush=True)
            with (dest/(path.stem+'.log')).open('a',encoding='utf8') as log:
                code=subprocess.call(command,cwd=HERE.parents[3],stdout=log,stderr=subprocess.STDOUT)
            if code or not target.exists():
                rows.append(dict(request=path.name,state='stopped',exitCode=code));break
        q=read(target);assert q['requestSha256']==sha(path)
        rows.append(dict(request=path.name,state='recognized; interpretation separate',review=str(target),sha256=sha(target),similarity=q['similarity']))
        save(dest/'progress.json',dict(identity=identity,rows=rows,finished=False))
        print(path.name+' '+str(q['similarity']),flush=True)
    save(dest/'progress.json',dict(identity=identity,rows=rows,finished=len(rows)==len(requests) and all(x['state'].startswith('recognized;') for x in rows)))
if __name__=='__main__':main()
