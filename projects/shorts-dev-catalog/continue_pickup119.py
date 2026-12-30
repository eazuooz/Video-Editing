"""Resume the remaining two channel retries after a full first-pass readback."""
from pathlib import Path
import sys, shutil

import pickup119 as p
from series import P, Q, read, sha, guard, approved
from revised_voice import require

KEY = 'bd1f2cada45caed8330f4525cbad786468d7bf854584f5d7f22c9310e14cccbd'
REQUEST = '6ac829f3709363bc0e8b32fb19f33d10cacddfbf24b2ed40ff1c0ae39dbd05f5'
BOOK = 'c98316eb4f9be49c79d9c299fc27cddf9158d2590d544c4ff4e6f1237d560054'
DRIVER = '0cc6185de185b1613980e83f425f6447cf5e4eacefe85fedc2c99008c4495edc'


FIRST = {
    's02':'5ec271d242d916743a81207c877cfae0dae49f4ac65c33ebe42d16bf4a7395ef',
    's04':'510a33890724d9a851d8376c74e8f0be053e18517533d7c450a6c931300e60f2',
    's06':'5a559f4567087b5390a51f6275d23895a7b0e6c6cf68f02becec09b9d64176cb',
    's11':'9ae4394a2636eb376e70bedd38d6c28bf18fe075a6f8968acba89fbc04bd1b82',
}
RETRY = ['s04','s06']
ARCHIVE = Q/'119'/('first-pickup-'+KEY[:16])


def first(folder):
    return {f.name for f in folder.iterdir()} == {'takes.json',*(k+'.wav' for k in FIRST)} and (
        sha(folder/'takes.json') == BOOK and all(sha(folder/(k+'.wav')) == pin for k,pin in FIRST.items()))


def pending():
    key,base,doc,full = p.inspect()
    native = base/'native'
    require(key == KEY and sha(Path(p.__file__)) == doc['driver'] == DRIVER
            and base == p.HOME/('pickup-'+KEY[:16]) and base.resolve().parent == p.HOME.resolve()
            and list(p.HOME.glob('pickup-*')) == [base]
            and set(base.iterdir()) == {base/'request.json',native}
            and native.resolve().parent == base.resolve() and first(native)
            and sha(base/'request.json') == REQUEST and read(base/'request.json') == doc
            and (not ARCHIVE.exists() or first(ARCHIVE)), 'Changed first readback')
    book = read(native/'takes.json')
    require(list(book) == list(FIRST) == p.IDS and [k for k,r in book.items() if r['off']>1] == RETRY
            and all(book[s['id']]['text']==s['text'] and book[s['id']]['seed']==book[s['id']]['last']==2
                    for s in doc['scenes']), 'Wrong retry selection')
    return base,doc,full


def record(key):
    require(key == KEY, 'Inspect the saved state')
    base,doc,full = pending()
    native = base/'native'
    voice = p.voice
    voice.verify(119,full)
    g = guard()
    voice.base.field.idle(g)
    worker = g.SingleWorker(path=voice.WORKER)
    worker.acquire()
    try:
        sys.path.insert(0,str(voice.VOX))
        import channel_voice as vox
        require(Path(vox.__file__).resolve() == voice.VOX/'channel_voice.py'
                and vox.CONFIG == read(voice.VOX/'voice.json') and not g.busy_reason()
                and approved.headroom()[0] >= 9216, 'Check voice profile or resources')
        vox.reserve(P.name,wait=0)
        token = read(g.LEASE)['token']
        def check():
            voice.check_active(g,worker,token)
            voice.scope(119)
            require(sha(p.PLAN) == full['planSha'] and sha(p.NOTES) == doc['study']
                    and sha(Path(p.__file__)) == DRIVER and sha(base/'request.json') == REQUEST
                    and not (base/'result.json').exists() and not (base/'asr').exists(), 'Source or stage changed')
        check()
        require(pending() == (base,doc,full) and voice.inspect(119) == full, 'Pickup changed')
        if not ARCHIVE.exists():
            shutil.copytree(native,ARCHIVE)
        require(first(ARCHIVE) and vox.TRIES==6,'Check archived pass')
        # Continue at seed 3, retaining seed 2 unless the channel hears a lower error count.
        jobs = [(s['id'],s['text'],native/(s['id']+'.wav')) for s in doc['scenes'] if s['id'] in RETRY]
        check()
        vox.TRIES -= 1
        try:
            held = vox.record(jobs,native,redo=RETRY,before=check)
        finally:
            vox.TRIES += 1
        check()
        old = read(ARCHIVE/'takes.json')
        book = read(native/'takes.json')
        require(first(ARCHIVE) and list(book)==p.IDS and voice.inspect(119)==full
                and held==[k for k in p.IDS if book[k]['off']>1], 'New or archived book mismatch')
        for k,r in book.items():
            same = sha(native/(k+'.wav'))==FIRST[k]
            if k not in RETRY:
                require(same and r==old[k], 'Unexpected change outside retry')
            else:
                require(3<=r['last']<=7 and 2<=r['seed']<=r['last'] and (r['seed']==2)==same
                        and (r['off']==old[k]['off'] if same else r['off']<old[k]['off']),
                        'Check the better take and its seeds')
        check()
        voice.shared.stage(doc,base,vox,held)
        p.input_check(KEY,base,doc)
        print(base,sha(base/'result.json'),held,flush=True)
    finally:
        worker.close()


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print(pending()[0], KEY)
    elif len(sys.argv) == 3 and sys.argv[1] == '--resume':
        record(sys.argv[2])
    else:
        raise SystemExit('Inspect first then use --resume KEY')
