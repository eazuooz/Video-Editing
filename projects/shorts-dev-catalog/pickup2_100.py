"""Apply five listening corrections after the native monitor and speech review are complete."""
import sys
import time
import catalog_revise, catalog_reuse, narrate, pickup100, select106
import run_remaining as queue
from series import P, W, Q, O, guard, read, sha, store, disk

LISTEN = P/'trials/100-listening-revision-1.json'
EDIT = P/'trials/100-voice-edit-2.json'
CHANGES = [8, 20, 26, 47, 67]
PINS = {**pickup100.PINS,
        'pickup100.py':'71e2e9a5bb509e4644e330cf28e5954c40daa301962cdaff29cd42d021b96ed3',
        'select106.py':'470b24e09964e3a192d54d40f1e1fbcc2a766c826d3cd4ee03eafbdb00b15d6d',
        'trials/100-listening-revision-1.json':'69e12a15bf95548efc2fa76f10561f698e95f3795ba8e8731dda5e49ed001d00'}

def pending():
    if not __debug__: raise RuntimeError('Enable checks')
    for k,h in {**PINS, **read(P/'trials/remaining98-programs.json')}.items():
        if sha(P/k)!=h: raise ValueError(k)
    spec = read(LISTEN)
    assert list(map(int, spec['lines']))==CHANGES and spec['revision']==2
    assert sha(P/'plans/100.json')==spec['priorPlan'] and not EDIT.exists()
    assert sha(narrate.proofpath(100,spec['priorPlan']))==spec['voice']
    assert 100 in queue.scope_check(read(O/'status.json'))
    assert not queue.sibling_exists(100) and not (P/'delivery/100.json').exists()
    assert not (P/'trials/100-voice-gate.json').exists()
    return spec

def execute():
    spec=pending()
    g=guard()
    waiting=g.SingleWorker(path=W/'pickup2-100-wait.json')
    waiting.acquire()
    try:
        key=spec['voice'][:20]
        audit=Q/'100'/('blind-'+key)/'audit.json'
        monitor=Q/'100'/('monitor-'+key)/'inputs.json'
        while not queue.stop.exists():
            if not queue.session.exists() or not g.alive(read(queue.session)):
                raise RuntimeError('Catalog runner stopped')
            state=read(queue.state)
            if any(entry['status']=='inspect' and entry['job'][3]==spec['voice'] for entry in state['attempts']):
                raise RuntimeError('Inspect previous readback')
            if (audit.exists() and monitor.exists() and not list(W.glob('*worker.json'))
                and state['mode']=='waiting-for-verified-inputs'
                and not g.LEASE.exists() and not g.busy_reason()):
                break
            time.sleep(15)
        else: return
        active=g.SingleWorker(path=W/'pickup2-100-worker.json')
        active.acquire()
        try:
            disk()
            assert spec==pending()
            assert read(queue.state)['mode'] in ('waiting-for-verified-inputs','waiting-for-current-worker')
            record=pickup100.evidence(spec)
            record.update(firstListening=sha(pickup100.LISTEN),secondListening=sha(LISTEN))
            assert not any((i['overlapsOrInvalid'] or i['clip']) and i['id'] not in CHANGES
                           for i in read(audit)['items'])
            if queue.stop.exists(): return
            store(EDIT,record)
            catalog_revise.revise(100,record)
            if queue.stop.exists(): return
            narrate.run(100)
            catalog_reuse.carry(100)
            plan=sha(P/'plans/100.json')
            v=sha(narrate.proofpath(100,plan))
            assert len(narrate.verify(100,plan)['items'])==70
            reuse=read(Q/'100'/('blind-'+v[:20])/'reuse.json')
            assert reuse['newIds']==CHANGES and len(reuse['unchanged'])==65
            store(Q/'100/pickup2-69e12a15-result.json',dict(plan=plan,voice=v,
                  source=sha(EDIT),unchanged=65,retakes=CHANGES,acceptedRaw=False,humanApproved=False))
            if not queue.stop.exists() and 106 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(106):
                select106.run(True)
        finally: active.close()
    finally: waiting.close()

if __name__=='__main__':
    if sys.argv[1:]==['--once']: execute()
    elif not sys.argv[1:]: print('Listen',pending()['voice'],CHANGES)
    else: raise ValueError('Expected --once')
