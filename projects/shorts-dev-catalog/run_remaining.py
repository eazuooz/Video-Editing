"""One local run. Use prepared stages only. Final review is never inferred from a render."""
import sys
import subprocess
import time
from pathlib import Path
from series import A, D, O, P, Q, R, W, disk, guard, read, sha, store, approved
from production_scope import excluded, production_order

subjects=(100,103,106,*range(110,205))
external=(101,102,104,105,107,108,109)
session=W/'remaining98-session.json'
state=W/'remaining98-progress.json'
stop=W/'remaining98.stop'
sibling=D.parents[1]/'shorts-dev-claude/v1/output'
inspections=[
    (103, 'select103.py', '--extract', Q/'103/contact-a7bb3ab1d6a5303f/frames.json'),
    (106, 'survey106.py', '--survey', Q/'106/leaper-89fc05c3df31874c/contacts.json')]
actions=('narrate.py','speech_review.py','catalog_monitor.py','board.py','select103.py','survey106.py')


def scope_check(status):
    if sha(P/'queue.json')!='f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e':
        raise ValueError('Queue changed')
    if sha(P/'external-completions.json')!='06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef':
        raise ValueError('Exclusion evidence changed')
    if list(excluded())!=list(external) or status['excludedClaude']!=list(external):
        raise ValueError('Check excluded episodes')
    pending=production_order(status['newReady'])
    if pending!=status['remaining'] or not set(pending)<=set(subjects):
        raise ValueError('Work list drift')
    return pending


def sibling_exists(n):
    return (sibling/f'{n:03}').exists() or (P.parent/f'shorts-dev-claude/records/{n:03}.json').exists()


def ready(n):
    k=f'{n:03}'
    folder=Q/k
    plan=P/f'plans/{k}.json'
    trial=P/f'trials/{k}.json'
    pilot=folder/'pilot.json'
    if not all(f.is_file() for f in (plan,pilot,trial)):
        return
    h=sha(plan)
    if read(plan)['status']!='locked' or read(pilot)['planSha']!=h:
        return
    result=read(trial)
    if result.get('lockedPlan')!=h or result.get('pilotSha')!=sha(pilot):
        return
    voice=folder/('voice-'+h+'.json')
    if not voice.is_file():
        # A partial set may require a decision about a failed take. Do not repeat it.
        if not (A/k).exists() or not any((A/k).iterdir()):
            yield n,'narrate.py',k,h
        return
    sig=sha(voice)
    if not (folder/('blind-'+sig[:20])/'audit.json').exists():
        yield n,'speech_review.py',k,sig
    if not (folder/('monitor-'+sig[:20])/'inputs.json').exists():
        yield n,'catalog_monitor.py',k,sig


def candidates(pending):
    for n in pending:
        if sibling_exists(n):
            continue
        receipt=P/f'delivery/{n:03}.json'
        if receipt.is_file():
            yield n,'board.py','',sha(receipt)
    for n,program,arg,path in inspections:
        if n in pending and not path.exists() and not sibling_exists(n) and not (P/f'delivery/{n:03}.json').exists():
            yield n,program,arg,sha(P/program)
    for n in pending:
        if sibling_exists(n) or (P/f'delivery/{n:03}.json').exists() or (O/f'{n:03}/captioned.mp4').exists():
            continue
        yield from ready(n)
    # A newly locked script can be inspected on work.html before its review video is ready.
    current=read(O/'status.json')['rows']
    for n in pending:
        k=f'{n:03}'
        plan=P/f'plans/{k}.json'
        trial=P/f'trials/{k}.json'
        if sibling_exists(n) or not trial.is_file() or not plan.is_file():
            continue
        h=sha(plan)
        if current[k]['planSha']!=h and read(trial).get('lockedPlan')==h and not (P/f'delivery/{k}.json').exists():
            yield n,'board.py','',h


def run_stage(job,ticket,pins):
    n,program,arg,key=job
    if n not in subjects or program not in actions or sibling_exists(n):
        raise ValueError('Invalid scope')
    if any(sha(P/name)!=digest for name,digest in pins.items()):
        raise ValueError('Reviewed worker changed')
    if job not in candidates(scope_check(read(O/'status.json'))):
        raise ValueError('Stage changed during preflight')
    cmd=[sys.executable,'-B','-u','-X','utf8',str(P/program)]
    if arg:cmd.append(arg)
    child=subprocess.Popen(cmd,cwd=R,creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
    try:
        ticket.update(child=guard().identity(child.pid),episode=n,stage=program)
    finally:
        rc=child.wait()
    ticket.update(child=None)
    if rc:
        raise RuntimeError('Stage exited '+str(rc))
    if program=='board.py':
        status=read(O/'status.json')
        scope_check(status)
        if not (P/f'delivery/{n:03}.json').exists():
            if status['rows'][f'{n:03}']['planSha']!=key:
                raise ValueError('Work list does not show current plan')
            return
        local=(O/f'{n:03}/captioned.mp4').as_uri()
        if n not in status['newReady'] or status['rows'][f'{n:03}']['local']!=local or local not in (O/'review.html').read_text('utf8'):
            raise ValueError('Board link missing')


def run():
    if not __debug__:raise RuntimeError('Checks must be enabled')
    pins=read(P/'trials/remaining98-programs.json')
    g=guard()
    ticket=g.SingleWorker(path=session)
    ticket.acquire()
    try:
        attempted=read(state)['attempts'] if state.is_file() else []
        def update(mode,job=None):
            store(state,dict(mode=mode,job=job,remaining=pending,excluded=list(external),attempts=attempted,
                  localOnly=True,review=(O/'review.html').as_uri()))
        while True:
            pending=scope_check(read(O/'status.json'))
            if stop.exists() or not pending:
                update('stopped' if stop.exists() else 'board-ready')
                return
            if list(W.glob('*worker.json')) or any(f!=session for f in W.glob('*-session.json')):
                update('waiting-for-current-worker')
                time.sleep(12)
                continue
            seen={tuple(row['job']) for row in attempted}
            jobs=[j for j in candidates(pending) if j not in seen]
            if not jobs:
                update('waiting-for-verified-inputs')
                time.sleep(45)
                continue
            disk()
            if g.LEASE.exists() or g.busy_reason() or (R/'unity/VideoEditing/Temp/UnityLockfile').exists():
                update('waiting-for-resources')
                time.sleep(15)
                continue
            job=next((j for j in jobs if j[1]!='speech_review.py' or approved.headroom()[0]>=9216),None)
            if job is None:
                update('waiting-for-asr-memory')
                time.sleep(15)
                continue
            row=dict(job=list(job),started=time.time(),status='started')
            attempted.append(row)
            update('running',job)
            print(time.ctime(),job[:2],flush=True)
            try:
                run_stage(job,ticket,pins)
            except (ValueError,RuntimeError,OSError,AssertionError) as e:
                row.update(status='inspect',reason=type(e).__name__,ended=time.time())
                print('Check stage before reuse',job[:2],type(e).__name__,flush=True)
            else:
                row.update(status='ended',ended=time.time())
            update('checking-next')
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--run']:
        run()
    elif not sys.argv[1:]:
        order=scope_check(read(O/'status.json'))
        print('Remaining',len(order),'excluded',external,'available inputs',[(n,p) for n,p,a,h in candidates(order)])
    else:
        raise SystemExit('Use --run or omit for a read-only check')
