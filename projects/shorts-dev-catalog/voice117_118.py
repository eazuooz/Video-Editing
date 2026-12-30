"""117/118 only. A bare episode number inspects the lock. --once KEY records it."""
from importlib import import_module
from pathlib import Path
import sys

import capture_studies as studies
import revised_voice as shared
from revised_voice import VOX, WORKER, base, check_active, digest, for_asr, require, save
from series import D, P, Q, R, disk, guard, read, sha


DRIVER = Path(__file__).resolve()
LOCKS = {117:('bind117',71,19),118:('bind118',67,18)}
# The plan includes both languages and the exact order of the narration markers.
# The pilot and trial link the plan back to the older Unity capture.
PINS = {
    117: ('4c240991fab1c7d6fa0b985243f82559d0feb2adcdae8150f0ff681a7a707c0e',
          'c3045bc957e44bb8ccaedba6ca87b43da3fed3af2d8a5874b6e94cc287653fab',
          'b13573c1b1db6a6889f8c4876c20ae4a7f9a162467c097a228872d7b3ea5b480'),
    118: ('493fb1f7217a0b6979fc526aed7bc15ed3598964bf0ee61f93f744896aa52785',
          '623c6fc2c980998f70e4d710de019f9063257c890d6fb4007a249c7c713f7086',
          '3de7c0e4f1b52a6f3d025043c95252e6a7b3a51c5f5a154c180786ed2cc49f12'),
}
SOURCES = {
    'bind117.py':'26670f46cd3afc7f9851e988c2bfe209f848da09b47e37fe281c697939d436f1',
    'bind118.py':'6f13c6e73048f7fcb9568e9d10cd055733fc50906b1974c67bfd7557f0cf57ee',
    'voice130.py':'8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
    'revised_voice.py':'e75cce4acd50e54a0412b4a0f80b85f2666b41f5e0a4b6bc2eccdb65bb2b3a21',
    'capture_studies.py':'a803e23577aebc5beefb93398369445af64b6165cdae5c3ba75c602bc281b13d',
    'series.py':'dc78672dd94a99989a6b02c8e49155dc77303b7da49ff942e239cb93d0b2e5bf',
    'queue.json':'f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e',
    'external-completions.json':'06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef',
}


def binding(n):
    require(__debug__ and type(n) is int and n in LOCKS,'Only catalog 117 or 118')
    module = LOCKS[n][0]
    source = P/(module+'.py')
    require(source.resolve()==source and sha(source)==SOURCES[source.name],'Recheck binding code')
    b = import_module(module)
    require(Path(b.__file__).resolve()==source and b.HOME==D/'audio'/str(n)
            and b.PLAN==P/f'plans/{n}.json' and b.TRIAL==P/f'trials/{n}.json'
            and b.PILOT==Q/str(n)/'pilot.json','Check catalog paths')
    b.local(b.HOME,D)
    return b


def scope(n):
    binding(n)
    shared.scope(n)
    studies.scope(n)
    require(not any((D.parents[1]/'shorts-dev-claude/v1/work').glob('*worker.json'))
            and read(R/'shared/publishing/video-production-control.json')
                ['shortsReferenceGameSwapPolicy']['upgrade']['id']=='shorts-reference-upgrade-v1'
            and read(P/'project.json')['slug']==P.name,'Check catalog policy or sibling activity')


def validate(record,plan):
    n = record['n']
    b = binding(n)
    code,story = ('B70',b.DRAFT) if n==117 else ('B71',b.desk.LESSON)
    require(plan['n']==n and plan['code']==code and plan['revision']==f'{n}-lesson-v2'
            and record['story']==plan['story']==story and b.signature(plan)==record['planSha']
            and (record['planSha'],record['pilotSha'],record['trial'])==PINS[n]
            and plan['status']=='locked' and all(plan[k] is True for k in
                ('scriptLocked','approvedForNarration','localReviewOnly','pilotAccepted','trialComplete'))
            and all(plan[k] is False for k in
                ('humanApproved','publicUseConfirmed','sourceAudio','voiceTimed','finalCapture','uploaded')),
            'Expected the reviewed local narration lock')
    scenes = record['scenes']
    _,count,total = LOCKS[n]
    require(scenes==b.paragraphs(plan) and len(scenes)==len({s['shot'] for s in scenes})==total
            and [s['id'] for s in scenes]==[f's{i+1:02}' for i in range(total)]
            and [c['id'] for s in scenes for c in s['cues']]==list(range(1,count+1)),
            'Shot order, spoken markers or translations changed')


def inspect(n):
    disk()
    scope(n)
    b = binding(n)
    require(DRIVER==P/'voice117_118.py' and all(Path(m.__file__).resolve()==P/(m.__name__+'.py')
            for m in (base,shared,studies)) and all((P/k).resolve()==P/k and sha(P/k)==pin
            for k,pin in SOURCES.items()),'Recheck narration source identities')
    require(all(p.is_file() for p in (b.PLAN,b.PILOT,b.TRIAL,b.LINK)),'No complete local binding')
    record = b.inspect_locked()
    require(record['n']==n,'Wrong binder')
    validate(record,read(b.PLAN))
    profile = base.channel()
    require(record['channel']==dict(id='voxcpm2-yamyam-v1',sampleRate=48000,
                                    profile=profile['profile'],driver=profile['driver']),
            'Changed channel profile')
    return dict(record,channel=profile,bindingSha=SOURCES[f'bind{n}.py'],
                shared=SOURCES['revised_voice.py'],adapter=sha(DRIVER))


def verify(n,doc):
    b = binding(n)
    require(inspect(n)==doc and b.verify_locked()==b.inspect_locked() and inspect(n)==doc,
            'Check the locked pilot, reference and game inputs')


def destination(doc):
    b = binding(doc['n'])
    return b.local(b.HOME/('vox-'+digest(doc)[:16]),D)


def jobs(doc,native):
    n = doc['n']
    b = binding(n)
    require(native==destination(doc)/'native' and len(doc['scenes'])==LOCKS[n][2],
            'Check the new native recording directory or scene count')
    result = []
    for i,scene in enumerate(doc['scenes'],1):
        k = scene['id']
        require(k==f's{i:02}' and scene['text'].strip(),'Expected one ordered take per shot')
        result.append((k,scene['text'],b.local(native/(k+'.wav'),D)))
    return result


def stage(doc,dest,vox,held):
    """Publish nothing. Only build fresh blind copies of the exact completed request."""
    b = binding(doc['n'])
    require(dest==destination(doc) and inspect(doc['n'])==doc and read(b.local(dest/'request.json',D))==doc
            and read(VOX/'voice.json')==vox.CONFIG and sha(VOX/'voice.json')==base.PROFILE
            and Path(vox.__file__).resolve()==VOX/'channel_voice.py' and sha(VOX/'channel_voice.py')==base.DRIVER,
            'Check current request or voice settings')
    for path in (dest/'asr',dest/'result.json'):
        require(not b.local(path,D).exists() and not path.is_symlink(),'Check previous staging')
    b.local(dest/'native/takes.json',D)
    require(all(p.is_file() for _,_,p in jobs(doc,dest/'native')),'Missing native recording')
    shared.stage(doc,dest,vox,held)


def once(key,doc):
    n = doc['n']
    b = binding(n)
    require(key==digest(doc) and not b.HOME.exists() and not b.HOME.is_symlink(),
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
                and inspect(n)==doc and not b.HOME.exists() and not g.busy_reason(),'Profile changed or busy')
        # Only the channel driver owns the GPU lease, through process exit.
        vox.reserve(P.name,wait=0)
        token = read(g.LEASE)['token']
        dest = destination(doc)
        def before():
            check_active(g,worker,token)
            scope(n)
            b.local(dest,D)
            require(tuple(sha(p) for p in (b.PLAN,b.PILOT,b.TRIAL))==PINS[n]
                    and sha(DRIVER)==doc['adapter'],'Input changed')
        before()
        b.HOME.mkdir()
        dest.mkdir()
        save(dest/'request.json',doc)
        native = dest/'native'
        held = vox.record(jobs(doc,native),native,before=before)
        before()
        stage(doc,dest,vox,held)
        print(dest/'result.json',sha(dest/'result.json'),'needs review',held,flush=True)
        return 3 if held else 0
    finally:
        worker.close()


if __name__=='__main__':
    require(len(sys.argv)==2 or len(sys.argv)==4 and sys.argv[2]=='--once','Use N then N --once KEY')
    n = int(sys.argv[1])
    request = inspect(n)
    if len(sys.argv)==2:
        print(n,request['planSha'],len(request['scenes']),'shots, existing',binding(n).HOME.exists(),'key',digest(request))
    else:
        sys.exit(once(sys.argv[3],request))
