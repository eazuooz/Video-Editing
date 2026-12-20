"""Exercise the two PC review paths once the existing 100 release and board are ready."""
from pathlib import Path
import subprocess
import sys
import time

import deliver100
import staged100 as stage
from series import O, P, Q, R, W, guard, read, sha, store


PROGRAMS = {
    'deliver100.py': '8475a54f5ec908bb98234ec53ff63b6e7ad5374b51a87de25fe1a59a83cd4b30',
    'staged100.py': 'abc7698ec8011668bc1cec6dc7efc0fd2877bba8066dd0783f353e556940c414',
    'probe_catalog.cjs': 'd88b4a4f4cfe9ea97cd73b620b921b02303f455d604de3b9e1d5d5b12cf3874b'
}
BOARD = O/'review.html'
MEDIA = O/'100/captioned.mp4'
WAIT = W/'localview-wait.json'


def ready():
    if not __debug__ or any(sha(P/name)!=key for name,key in PROGRAMS.items()):
        raise ValueError('Check local player sources')
    if not deliver100.RECEIPT.exists():
        if not (W/'deliver100-wait.json').exists():
            raise ValueError('Inspect player and delivery evidence')
        return False
    if any((W/f'{name}100-wait.json').exists() for name in ('staged','deliver')):
        return False
    s=read(O/'status.json')
    if 100 not in s['newReady']:
        progress=read(stage.assembly.queue.state)
        if any(r['job'][:2]==[100,'board.py'] and r['status']=='inspect' for r in progress['attempts']):
            raise ValueError('Inspect board update')
        return False
    assert s['rows']['100']['local']==MEDIA.as_uri() and MEDIA.as_uri() in BOARD.read_text('utf8')
    receipt=read(deliver100.RECEIPT)
    assert not receipt['holds'] and not receipt['uploaded'] and not receipt['humanApproved']
    assert receipt['versionKey']=='4438cd7c5b62a7345b84' and sha(stage.FIRST)==stage.ORIGINAL
    assert deliver100.valid(read(stage.PLAYER))
    assert receipt['browserPlayback']['proof']==sha(stage.PLAYER)
    stage.staged()
    return True


def validate(mode,doc,page):
    assert doc['mode']==mode and doc['source']==page and doc['sha']==sha(MEDIA)
    assert doc['validation']==sha(stage.QA/'validation.json')
    assert doc['method']==PROGRAMS['probe_catalog.cjs'] and doc['src']==MEDIA.as_uri()
    assert doc['rate']==1 and doc['ended'] and doc['audioBytes']>0 and doc['videoBytes']>0
    assert doc['outputMuted'] and not doc['humanPlayback'] and doc['dimensions']==[1080,1920]
    if mode=='board':
        positions=[]
        for c in read(stage.QA/'subtitles.json'):
            for t in (c['start'],(c['start']+c['end'])//2,c['end']-1):
                if t<=9640-45 and t not in positions:
                    positions.append(t)
        positions.append(9639)
        assert [x[0] for x in doc['seen']]==positions
        assert all((t/60+.1 < s < t/60+1) if t!=9639 else abs(s-t/60)<.05 for t,s in doc['seen'])
    else:
        assert mode=='continuous' and deliver100.valid(doc)


def once(key):
    g=guard()
    waiter=g.SingleWorker(path=WAIT)
    waiter.acquire()
    try:
        while stage.assembly.permitted(g) and sha(Path(__file__))==key:
            if ready():
                break
            time.sleep(18)
        else:
            return
        page=sha(BOARD)
        proofs={}
        for mode in ('board','continuous'):
            assert sha(Path(__file__))==key and ready() and sha(BOARD)==page
            if not stage.assembly.permitted(g):
                return
            result=stage.QA/f'{mode}-{page[:16]}-playback.json'
            if not result.exists():
                # staged100 obtains its own singleton, resource check and reserve.
                child=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',P/'staged100.py',
                                        mode,PROGRAMS['staged100.py']],cwd=R,
                                       creationflags=subprocess.CREATE_NO_WINDOW)
                try:
                    waiter.update(child=g.identity(child.pid),episode=100,step=mode)
                finally:
                    code=child.wait()
                waiter.update(child=None)
                if code:
                    raise RuntimeError('Inspect '+mode+' probe')
            assert sha(BOARD)==page
            doc=read(result)
            validate(mode,doc,page)
            proofs[result.name]=sha(result)
            print(mode,len(doc['seen']),doc['callbacks'],doc['dropped'],flush=True)
        dest=stage.QA/('verified-board-'+page[:16]+'.json')
        proof=dict(driver=key,page=page,receipt=sha(deliver100.RECEIPT),media=sha(MEDIA),
                   proofs=proofs,automatic=True,outputMuted=True,humanApproved=False)
        if not dest.exists():
            store(dest,proof)
        assert read(dest)==proof
    finally:
        waiter.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    if not sys.argv[1:]:
        print(key,ready())
    elif __debug__ and sys.argv[1:]==['--once',key]:
        once(key)
    else:
        raise SystemExit('No arguments to check, or --once and the reviewed hash')
