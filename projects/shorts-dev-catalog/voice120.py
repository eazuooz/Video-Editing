"""Whole-shot Tetris Effect narration. Only --once KEY may start the channel worker."""
from pathlib import Path
import sys

import bind120 as b
import revised_voice as shared
from revised_voice import VOX, WORKER, base, check_active, digest, for_asr, require, save
from series import D, P, disk, guard, read, sha

LOCKS = {120: ('bind120', 68, 19)}
SOURCES = {
    'bind120.py':'5a5d29f40e895e9f54ba046f7cda89b45519ac6898f8fd895a59342a0c06708e',
    'voice130.py':'8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
    'revised_voice.py':'e75cce4acd50e54a0412b4a0f80b85f2666b41f5e0a4b6bc2eccdb65bb2b3a21',
    'external-completions.json':'06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef',
}


def binding(n):
    require(n == 120 and b.HOME == D/'audio/120', 'Expected catalog 120')
    b.local(b.HOME,D)
    return b


def scope(n):
    binding(n)
    shared.scope(n)
    b.studies.scope(n)
    require(not any((D.parents[1]/'shorts-dev-claude/v1/work').glob('*worker.json')),
            'Another catalog worker is present')


def validate(record,plan):
    require(record['n']==plan['n']==120 and plan['code']=='B74' and plan['version']==3
            and record['story']==plan['story']==b.tokens.DRAFT and record['planSha']==b.signature(plan)
            and plan['status']=='locked' and all(plan[k] is True for k in
            ('scriptLocked','approvedForNarration','localReviewOnly','pilotAccepted','trialComplete'))
            and not any(plan[k] for k in ('humanApproved','publicUseConfirmed','sourceAudio','voiceTimed')),
            'Expected the local v3 narration lock')
    draft = b.tokens.load(P/'drafts/120-lesson-v3.json', b.tokens.DRAFT)
    require(plan['lines']==draft['lines'] and record['scenes']==b.paragraphs(draft),
            'Check whole shots, both languages and spoken markers')


def inspect(n=120):
    disk()
    scope(n)
    require(all(Path(m.__file__).resolve()==P/(m.__name__+'.py') for m in (b,shared,base))
            and all(sha(P/f)==pin for f,pin in SOURCES.items()), 'Recheck narration sources')
    record = b.inspect_locked()
    validate(record,read(b.PLAN))
    profile = base.channel()
    require(record['channel']==dict(id='voxcpm2-yamyam-v1',sampleRate=48000,
                                    profile=profile['profile'],driver=profile['driver']),
            'Channel profile changed')
    return dict(record, channel=profile, bindingSha=SOURCES['bind120.py'],
                shared=SOURCES['revised_voice.py'], adapter=sha(Path(__file__)))


def verify(n,doc):
    require(inspect(n)==doc and b.verify_locked()==b.inspect_locked() and inspect(n)==doc,
            'Check the locked pilot, reference and game inputs')


def jobs(doc,native):
    return [(s['id'],s['text'],native/(s['id']+'.wav')) for s in doc['scenes']]


def once(key,doc):
    n = doc['n']
    home = binding(n).HOME
    require(key==digest(doc) and not home.exists() and not home.is_symlink(),
            'Check fingerprint or prior recording')
    verify(n,doc)
    g = guard()
    base.field.idle(g)
    worker = g.SingleWorker(path=WORKER)
    worker.acquire()
    try:
        sys.path.insert(0,str(VOX))
        import channel_voice as vox
        require(Path(vox.__file__).resolve()==VOX/'channel_voice.py' and vox.CONFIG==read(VOX/'voice.json')
                and inspect(n)==doc and not home.exists() and not g.busy_reason(), 'Profile changed or busy')
        # The channel driver owns the GPU lease until process exit.
        vox.reserve(P.name,wait=0)
        token = read(g.LEASE)['token']
        dest = home/('vox-'+key[:16])
        def before():
            check_active(g,worker,token)
            scope(n)
            b.local(dest,D)
            require(sha(b.PLAN)==doc['planSha'] and sha(b.PILOT)==doc['pilotSha']
                    and sha(b.TRIAL)==doc['trial'] and sha(Path(__file__))==doc['adapter'], 'Input changed')
        before()
        home.mkdir()
        dest.mkdir()
        save(dest/'request.json',doc)
        native = dest/'native'
        held = vox.record(jobs(doc,native),native,before=before)
        before()
        require(inspect(n)==doc and read(dest/'request.json')==doc, 'Recording input changed')
        shared.stage(doc,dest,vox,held)
        print(dest/'result.json',sha(dest/'result.json'),'needs review',held,flush=True)
        return 3 if held else 0
    finally:
        worker.close()


if __name__=='__main__':
    require(len(sys.argv)==1 or len(sys.argv)==3 and sys.argv[1]=='--once', 'Inspect first, then --once KEY')
    request = inspect()
    if len(sys.argv)==1:
        print(120,request['planSha'],len(request['scenes']),'shots, existing',b.HOME.exists(),'key',digest(request))
    else:
        sys.exit(once(sys.argv[2],request))
