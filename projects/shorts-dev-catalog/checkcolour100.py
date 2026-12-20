"""Finish checks on the remuxed pair without running the third encoder again."""
import runpy
from pathlib import Path
import sys
import subprocess
import time

import colour100 as colour
import paired100_v3 as old
from series import P,R,W,approved,guard,read,sha,store


WAIT=W/'checkcolour100-wait.json'
ACTIVE=W/'checkcolour100-worker.json'
STEPS=old.STEPS+(('package100.py','player-playback.json'),)


def run_child(index,key):
    old.sources()
    if not 0<=index<len(STEPS):
        raise ValueError('Unknown stage')
    if index==0:
        colour.remux(key)
        return
    colour.select(key)
    file=P/STEPS[index][0]
    sys.argv=[str(file)]+(['player'] if index==6 else [])
    runpy.run_path(str(file),run_name='__main__')


def one_stage(index,key,g,worker):
    qa,dest=colour.scope(key)
    name,proof=STEPS[index]
    marker=colour.BEFORE/f'colour-{key[:16]}-{index}.start.json'
    if marker.exists() or (qa/proof).exists():
        raise FileExistsError('Review stage '+name)
    if index==0 and (qa.exists() or dest.exists()):
        raise FileExistsError('Review remux')
    old.sources()
    if index>0:
        old.check_result(qa,dest,index-1)
    if (any(p!=ACTIVE for p in W.glob('*worker.json')) or not old.allowed(g)
            or any(p!=old.assembly.queue.session for p in W.glob('*-session.json'))
            or read(old.assembly.queue.state)['mode'] not in ('waiting-for-verified-inputs','waiting-for-current-worker')
            or (R/'unity/VideoEditing/Temp/UnityLockfile').exists() or g.LEASE.exists()
            or (index==3 and approved.headroom()[0]<9216) or g.busy_reason()):
        return False
    record=dict(index=index,source=key,edition=qa.name,runner=sha(Path(__file__)),at=time.time())
    store(marker,record)
    print(time.ctime(),'BT.709',qa.name,index,proof,flush=True)
    with marker.with_suffix('.log').open('xb') as stream:
        child=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',Path(__file__),'--child',key,str(index)],
                               cwd=R,stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(child.pid),step=index)
        finally:
            code=child.wait()
        worker.update(child=None)
    if code:
        raise RuntimeError(('Check stage log',index,code))
    if index<6:
        old.check_result(qa,dest,index)
    else:
        player=read(qa/proof)
        assert player['sha']==sha(dest/'captioned.mp4') and player['ended'] and player['rate']==1
    print(time.ctime(),'Reviewed',proof,sha(qa/proof),flush=True)
    return True


def once(key):
    g=guard()
    if not old.allowed(g) or old.WAIT.exists() or old.ACTIVE.exists():
        raise ValueError('Inspect previous queue')
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for index,(name,proof) in enumerate(STEPS):
            while old.allowed(g):
                if old.assembly.studies.idle(g):
                    worker=g.SingleWorker(path=ACTIVE)
                    worker.acquire()
                    try:
                        if one_stage(index,key,g,worker):
                            break
                    finally:
                        worker.close()
                time.sleep(12)
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    key=sha(colour.SOURCE)
    qa,dest=colour.scope(key)
    if sys.argv[1:]==['--once',key]:
        once(key)
    elif len(sys.argv)==4 and sys.argv[1:3]==['--child',key]:
        index=int(sys.argv[3])
        parent=read(ACTIVE)
        g=guard()
        assert g.alive(parent) and parent['pid'] in [p.pid for p in g.psutil.Process().parents()[:2]]
        run_child(index,key)
    elif sys.argv[1:] in [['board'],['continuous']] and (P/'delivery/100.json').exists():
        colour.select(key)
        runpy.run_path(str(P/'package100.py'),run_name='__main__')
    elif len(sys.argv)==3 and sys.argv[1]=='--local' and sys.argv[2]==sha(P/'trials/100-viewer-check.json'):
        colour.select(key)
        sys.argv=[str(P/'release100.py'),sys.argv[2]]
        runpy.run_path(sys.argv[0],run_name='__main__')
    elif len(sys.argv)==1:
        print('Colour pass only',qa.name,key,len(old.sources()))
    else:
        raise SystemExit('Expected a known source or viewer check')
