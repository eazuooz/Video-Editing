"""Run explicitly selected, finite native capture queues with one owned GPU lease.

Never pause a foreign job, overwrite successful captures, or start narration.
The caller schedules this only after the current voice process has exited.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time
import uuid
import psutil
from config import ROOT,HERE,load,save,sha
from unity_jobs import PROJECT,CAPTURES,source_hash

EDITOR=Path('C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Unity.exe')
LEASE=ROOT/'shared/output/GPU_HANDOFF.json'
STATE=HERE/'local/native-window-progress.json'

def inspect(queue_path):
    queue_path=Path(queue_path).resolve()
    assert queue_path.is_relative_to(CAPTURES.resolve()) and queue_path.name=='queue.json'
    q=load(queue_path);assert q['jobs']
    assert q['sourceHash']==source_hash([PROJECT/p for p in q['sourceFiles']])
    for j in q['jobs']:
        assert j['command']=='render'
        assert j['slug'] in {f'DS{i:02}'for i in range(1,19)}
        assert Path(j['output']).resolve().is_relative_to(queue_path.parent)
        assert 120<=j['frames']<=36000
    return queue_path,q

def receipts(queue_path,q):
    done=load(str(queue_path)+'.complete.json')
    assert done['status']=='complete' and done['jobs']==len(q['jobs'])
    results=[]
    for j in q['jobs']:
        p=Path(j['output']);r=load(p/'render-success.json')
        assert r['status']=='complete' and r['sourceHash']==q['sourceHash']
        assert r['width']==1920 and r['height']==1080 and r['fps']==60
        assert r['completed']==r['totalFrames']==j['frames']
        assert (p/'unity.mp4').is_file()
        results.append(dict(episode=j['slug'],cut=j['cutId'],frames=r['completed'],
                            receiptSha256=sha(p/'render-success.json')))
    return results

def main(paths):
    selected=[inspect(p)for p in paths]
    assert len({str(p)for p,_ in selected})==len(selected)
    assert EDITOR.is_file()
    assert not any(p.info['name'] and p.info['name'].lower()=='unity.exe'
                   for p in psutil.process_iter(['name'])), 'Preserve the existing Unity session.'
    assert not LEASE.exists(), 'Existing GPU owner must finish first; no lease was removed.'
    raw=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,utilization.gpu',
                                  '--format=csv,noheader,nounits'],text=True,creationflags=subprocess.CREATE_NO_WINDOW)
    free,util=map(int,raw.splitlines()[0].replace(' ','').split(','))
    assert free>=8192 and util<15,(free,util,'GPU is not idle for native capture.')
    me=psutil.Process();token=str(uuid.uuid4())
    lease=dict(schemaVersion=1,token=token,project='design-specifics-18-teaching-v2',
               state='native_capture_running',queueDir=None,idleGpu=True,
               coordinator=dict(pid=me.pid,createTime=me.create_time()),
               selectedQueues=[str(p)for p,_ in selected],
               gpuBeforeCapture=dict(freeMiB=free,utilization=util),
               foreignProcessesChanged=False)
    LEASE.parent.mkdir(parents=True,exist_ok=True)
    with LEASE.open('x',encoding='utf8')as f:json.dump(lease,f,ensure_ascii=False,indent=2)
    state=dict(status='running',selectedQueues=lease['selectedQueues'],completed=[],
               humanReviewed=False,narrationStarted=False)
    save(STATE,state)
    try:
        for path,q in selected:
            inspect(path)
            state.update(currentQueue=str(path),updatedUtc=datetime.now(timezone.utc).isoformat())
            save(STATE,state)
            if Path(str(path)+'.complete.json').exists():
                result=receipts(path,q)
                state['completed'].append(dict(queue=str(path),reused=True,jobs=result));save(STATE,state)
                continue
            assert not any((Path(j['output'])/'unity.mp4').exists()for j in q['jobs']), 'Partial capture preserved; prepare an explicit retry selection.'
            log=path.parent/'window-editor.log'
            assert not log.exists(), 'Preserve the prior capture log; inspect before retry.'
            storage=json.loads(subprocess.check_output(['node',str(ROOT/'scripts/production-storage.cjs'),
                '--job','design-specifics-18-teaching-v2',path.parent.name],text=True,
                creationflags=subprocess.CREATE_NO_WINDOW))
            for directory in storage['directories']:Path(directory).mkdir(parents=True,exist_ok=True)
            subprocess.run(['node',str(ROOT/'scripts/production-storage.cjs'),*storage['directories']],
                check=True,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
            env=os.environ.copy();env.update(storage['environment'])
            startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW
            startup.wShowWindow=subprocess.SW_HIDE
            command=[str(EDITOR),'-batchmode','-force-d3d11','-projectPath',str(PROJECT),
                     '-giCustomCacheLocation',storage['unityGiCache'],
                     '-executeMethod','Yamyam.DesignSpecificsV2.Editor.DsCapture.Run',
                     '-dsJob',str(path),'-logFile',str(log)]
            print('Capturing',len(q['jobs']),'native cuts:',path,flush=True)
            child=subprocess.run(command,cwd=ROOT,env=env,startupinfo=startup,creationflags=subprocess.CREATE_NO_WINDOW)
            assert child.returncode==0,(child.returncode,str(log))
            save(path.parent/'storage-receipt.json',dict(policy=storage['policyId'],
                environment=storage['environment'],unityGiCache=storage['unityGiCache'],
                command=command,editorLog=str(log),existingCachesMoved=False,
                globalEnvironmentChanged=False))
            result=receipts(path,q)
            state['completed'].append(dict(queue=str(path),reused=False,jobs=result));save(STATE,state)
            print('Captured',len(result),'cuts; motion/editorial review remains.',flush=True)
        state.update(status='native-capture-complete-review-pending',currentQueue=None);save(STATE,state)
    except BaseException as error:
        state.update(status='stopped-with-preserved-output',error=str(error));save(STATE,state)
        raise
    finally:
        if LEASE.exists() and load(LEASE).get('token')==token:
            lease.update(state='native_capture_process_exiting',finishedAt=time.time())
            save(ROOT/'shared/output/gpu-handoff'/f'{token}.json',lease)
            LEASE.unlink()

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('queues',nargs='+');args=ap.parse_args();main(args.queues)
