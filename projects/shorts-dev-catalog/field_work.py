"""One pass over the measured, local-only jobs after the earlier queue has drained."""
from pathlib import Path
import sys
import time
import subprocess

from series import P, Q, W, D, O, R, guard, sha, read, store
import next_studies as earlier
import scene_windows
import lock103

WAIT = W/'field-work-wait.json'
ACTIVE = W/'field-work-worker.json'
WINDOWS = {114:'8e5c02e50dd5fe47',116:'1d5d75c5607c934c',117:'c84f3e8ee97eccd9',119:'971dc5d023c1a271'}
PILOTS = {116:('reed116-c4dfdcf7e79f73af',220),
          117:('exposure117-37a8b0f381bdf40c',134),
          118:('desk118-f1d533c1ae8917fc',208)}
PINS = {
    'next_studies.py':'9fb33760144011b3e313348f7cf61987ca92f56db23176467b520fdee33d69d1',
    'lock103.py':'53acb8a57ec2c97b441d3c875f980591c9b64d7f0da09a9263c0075b16b15797',
    'scene_windows.py':'504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c',
    'trials/field-windows-v1.json':'1d1566945baec7b393140607dc876c729265a2da0a68408886001a15f9cddf34',
    'trials/120-lead.json':'901f163406ef01cc13587c79edf2872694695854a45d456ec1096071970a7dc2',
    'pilot116.py':'281c2896f93f2985e96898b843e1d2274442a80e638acd3c1c6d73ef35e59af4',
    'pilot117.py':'39bb477e13b4230ae0927fcaa7d552e82dbdeb1f726d516366a7cd3e937a23e4',
    'pilot118.py':'7631bd2a8c1d2ba36363769bc9600bfe5425aa91493e58ef771e739f5207ed53',
}
TASKS = [('lock',103)] + [('extract',n) for n in WINDOWS] + [('pilot',n) for n in PILOTS] + [('samples',120)]
MEDIA='Qhiagc1pmUg'


def details120():
    study=read(P/'trials/120-lead.json')
    assert study['preferred']==MEDIA and study['queue']==sha(P/'queue.json')
    assert read(P/'drafts/120-pilot.json')['study']==sha(P/'trials/120-lead.json')
    assert all(sha(D/'game'/k)==v for k,v in study['queries'].items())
    item=study['candidates'][0]
    src=Q/'leads/120'/(MEDIA+'.json')
    assert sha(src)==item['metadata'] and item['id']==MEDIA
    assert dict(read(src),metadata=sha(src))==item
    assert item['license']=='Creative Commons Attribution license (reuse allowed)'
    assert item['formats'] and not item['approved'] and item['duration']<=2400
    assert not any(read(f).get('clip')==MEDIA for f in (P/'plans').glob('*.json'))
    return item


def sample120():
    from survey import game
    from cc_sources import fetch
    from series import reserve
    earlier.inputs(120)
    src=details120()
    folder=D/'game'/MEDIA
    if not (folder/'evidence.json').exists():
        with reserve('120-media-study'):
            assert not earlier.queue.stop.exists() and not folder.exists()
            assert details120()==src
            fetch('120',MEDIA)
    # Reuse the silent-stream, metadata and hash checks, without a second fetch.
    assert (folder/'evidence.json').is_file()
    _,data=earlier.original(120,src)
    if earlier.queue.stop.exists():
        return
    assert float(data['probe']['format']['duration'])>642
    game(120,MEDIA,'2','642','10')
    result,=(Q/'120').glob('survey-'+MEDIA+'-*.json')
    report=read(result)
    assert report['file']==data['sha256'] and report['sheet']==sha(result.with_suffix('.jpg'))
    assert len(report['times'])==64 and not report['continuous']


def paths(kind,n):
    root=Q/str(n)
    if (kind,n) not in TASKS:
        raise ValueError('Not a field task')
    if kind=='pilot':
        return [P/f'pilot{n}.py','pilot'], root/(PILOTS[n][0]+'-check.json')
    if kind=='extract':
        return [P/'scene_windows.py',str(n),'--extract'],root/('field-'+WINDOWS[n])/'frames.json'
    if kind=='lock':
        return [P/'lock103.py','--lock'],P/'trials/103.json'
    return [Path(__file__),'--sample120'],D/'game'/MEDIA/'evidence.json'


def marker(kind,n):
    return Q/str(n)/('field-'+kind+'-start-v1.json')


def seen(kind,n):
    _,output=paths(kind,n)
    if marker(kind,n).exists() or output.exists() or (P/f'plans/{n}.json').exists():
        return True
    if kind=='extract':
        return output.parent.exists()
    if kind=='pilot':
        stem=PILOTS[n][0]
        return any(W.glob(stem+'*')) or any(output.parent.glob(stem+'*'))
    if kind=='samples':
        return output.parent.exists() or any((Q/'120').glob('survey-'+MEDIA+'-*'))
    return (Q/'103/pilot.json').exists() or lock103.ARCHIVE.exists()


def check(kind,n):
    args,output=paths(kind,n)
    earlier.inputs(n)
    assert all(sha(P/f)==pin for f,pin in PINS.items())
    if kind=='extract':
        identity,rows=scene_windows.prepare(n)
        assert scene_windows.digest(identity)[:16]==WINDOWS[n] and len(rows)=={114:2,116:4,117:3,119:4}[n]
    elif kind=='pilot':
        key,cfg,_,_=__import__(args[0].stem).prepare()
        assert PILOTS[n][0].endswith('-'+key) and cfg['count']==PILOTS[n][1]
    elif kind=='samples':
        details120()
    else:
        # Lock only the saved, identical copy of the previously inspected in-memory sheet.
        if not (lock103.GUIDE/'overview.json').is_file():
            raise FileNotFoundError('Await 103 guide')
        assert sha(lock103.GUIDE/'overview.png')=='78998559271bf019640cc8fa60adc573f4f64528601b2124c64bb69cc3d0a48d'
        assert lock103.checked_documents()
    return args,output


def once(kind,n,g):
    worker=g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        args,output=check(kind,n)
        if not earlier.assembly.permitted(g) or seen(kind,n):
            return
        assert read(earlier.queue.state)['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
        store(marker(kind,n),dict(n=n,mode=kind,at=time.time(),source=sha(args[0]),driver=sha(Path(__file__))))
        proc=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',*args],cwd=R,
                              creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(proc.pid),episode=n,step=kind)
        finally:
            status=proc.wait()
        worker.update(child=None)
        if status:
            raise RuntimeError(f'{n} {kind} returned {status}')
        proof=read(output)
        if kind=='pilot':
            assert not proof['flags'] and len(proof['frames'])==PILOTS[n][1] and not proof['humanApproved']
        elif kind=='lock':
            assert proof['lockedPlan']==sha(P/'plans/103.json')
        elif kind=='extract':
            assert proof['sourceRehashed'] and proof['decoded']
        print(time.ctime(),n,kind,sha(output),flush=True)
    finally:
        worker.close()


def follow():
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for kind,n in TASKS:
            while earlier.assembly.permitted(g):
                if seen(kind,n):
                    break
                if not earlier.WAIT.exists() and earlier.ready(g):
                    try:
                        once(kind,n,g)
                    except (AssertionError,ValueError,OSError,RuntimeError) as issue:
                        print('Inspect',kind,n,type(issue).__name__,flush=True)
                    break
                time.sleep(15)
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:
        follow()
    elif sys.argv[1:]==['--sample120']:
        if not guard().alive(read(ACTIVE)) or read(marker('samples',120))['driver']!=sha(Path(__file__)):
            raise RuntimeError('Not active')
        sample120()
    elif not sys.argv[1:]:
        for kind,n in TASKS:
            if seen(kind,n):
                print(kind,n,'already recorded')
            elif kind=='lock' and not (lock103.GUIDE/'overview.json').is_file():
                print('Await 103 guide')
            else:
                print(kind,n,check(kind,n)[1].name)
    else:
        raise SystemExit('Expected --once or no arguments')
