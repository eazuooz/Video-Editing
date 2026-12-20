"""Run the two already tested Unity pilots in free windows of this catalog session."""
from pathlib import Path
import json
import time
import sys
import subprocess
from series import P,Q,R,W,O,disk,guard,sha,read,store
import run_remaining as queue

TASKS={106:('recovery106-6bbd60c4cb4633f1','review',288),
       110:('attic110-3d38142f48fe6de8','check',108)}
PINS={106:'553e1fcb1b366bcc5ead2bc9ec3a1198fabe298c2f140fc7d4c61f2af70aa874',
      110:'4779ccac35f3157ce6e6babc57873d03343996764187f12bfdd86dbd53db308f'}
WAIT=W/'two-pilots-wait.json'
ACTIVE=W/'two-pilots-worker.json'

def verify(n):
    if not __debug__ or n not in TASKS: raise ValueError('Invalid target')
    if sha(P/'run_remaining.py')!='f51a85e2073475e995ad038460c51a27139f79992dc8ce0f23618e007ebdd752':
        raise ValueError('Catalog session has changed')
    disk()
    assert n in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(n)
    assert not (O/str(n)/'captioned.mp4').exists() and not (P/f'delivery/{n}.json').exists()
    program=P/f'pilot{n}.py'
    assert sha(program)==PINS[n]
    if n==106:
        import pilot106 as actor
        data=actor.inputs('pilot',actor.frames('pilot'))[0]
        key=actor.digest(json.dumps(data,sort_keys=True).encode())[:16]
    else:
        import pilot110 as actor
        key=actor.prepare()[0]
    name,tail,count=TASKS[n]
    assert key==name.split('-')[1]
    return program,Q/str(n)/(name+'-'+tail+'.json'),count

def existing(n):
    name=TASKS[n][0]
    return any(W.glob(name+'*')) or any((Q/str(n)).glob(name+'*'))

def idle(g):
    if list(W.glob('*worker.json')) or any(p!=queue.session for p in W.glob('*-session.json')):
        return False
    if (W/'pickup2-100-wait.json').exists() or (W/'pickup100-wait.json').exists():
        return False
    if read(queue.state)['mode']!='waiting-for-verified-inputs':return False
    return not (R/'unity/VideoEditing/Temp/UnityLockfile').exists() and not g.busy_reason()

def run():
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        for n in TASKS:
            name=TASKS[n][0]
            start=Q/str(n)/(name+'-launch.json')
            if existing(n):continue
            while not queue.stop.exists():
                if not queue.session.exists() or not g.alive(read(queue.session)):
                    return
                if existing(n) or idle(g):break
                time.sleep(18)
            if queue.stop.exists():return
            if existing(n):continue
            worker=g.SingleWorker(path=ACTIVE)
            worker.acquire()
            try:
                program,result,count=verify(n)
                if existing(n) or queue.stop.exists():continue
                assert read(queue.state)['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
                store(start,dict(n=n,program=sha(program),method=sha(Path(__file__)),clock=time.time(),scope='pilot'))
                proc=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',program,'pilot'],
                      cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
                try:worker.update(episode=n,child=g.identity(proc.pid))
                finally:rc=proc.wait()
                print('Pilot',n,'exit',rc,flush=True)
                if rc:continue
                report=read(result)
                assert len(report['images' if n==106 else 'frames'])==count
                assert not report['flags'] and not report['visualReview']
                print('Captured',n,count,sha(result),flush=True)
            finally:worker.close()
    finally:wait.close()

if __name__=='__main__':
    if sys.argv[1:]==['--once']:run()
    elif not sys.argv[1:]:
        for n in TASKS:
            print(n,verify(n)[1].name,'existing',existing(n))
    else:raise ValueError('Use --once or no arguments')
