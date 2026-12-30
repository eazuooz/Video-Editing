"""Resume only the verified pre-synthesis stop in the four TABS pickups."""
from pathlib import Path
import sys

import pickup119 as p
from series import P, read, sha, guard, approved
from revised_voice import require

KEY = 'bd1f2cada45caed8330f4525cbad786468d7bf854584f5d7f22c9310e14cccbd'
REQUEST = '6ac829f3709363bc0e8b32fb19f33d10cacddfbf24b2ed40ff1c0ae39dbd05f5'
BOOK = 'a5e137bef591d8e738a1eb0adf478bba050bf28a54fc63d3f9d10fe8f142431c'
DRIVER = '0cc6185de185b1613980e83f425f6447cf5e4eacefe85fedc2c99008c4495edc'


def pending():
    key,base,doc,full = p.inspect()
    native = base/'native'
    require(key == KEY and sha(Path(p.__file__)) == doc['driver'] == DRIVER
            and base == p.HOME/('pickup-'+KEY[:16]) and base.resolve().parent == p.HOME.resolve()
            and list(p.HOME.glob('pickup-*')) == [base]
            and set(base.iterdir()) == {base/'request.json',native}
            and list(native.iterdir()) == [native/'takes.json'] and native.resolve().parent == base.resolve()
            and sha(base/'request.json') == REQUEST and read(base/'request.json') == doc
            and sha(native/'takes.json') == BOOK, 'Review any new take or changed directory before resuming')
    book = read(p.BOOK)
    require(read(native/'takes.json') == {k:book[k] for k in p.IDS}
            and [s['id'] for s in doc['scenes']] == ['s02','s04','s06','s11'], 'Unexpected initial seeds')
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
        jobs = [(s['id'],s['text'],native/(s['id']+'.wav')) for s in doc['scenes']]
        held = vox.record(jobs,native,before=check)
        check()
        book = read(p.BOOK)
        updated = read(native/'takes.json')
        require(list(updated)==p.IDS and all(updated[k]['seed']>book[k]['last']
                and sha(native/(k+'.wav'))!=sha(p.ORIGINAL/'native'/(k+'.wav')) for k in p.IDS)
                and voice.inspect(119)==full, 'New take scope or recording changed')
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
