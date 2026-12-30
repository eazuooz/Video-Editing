"""TABS #119. Inspect the local narration lock with 119. Only 119 --once KEY can record."""
from pathlib import Path
import sys

import bind119 as b
import capture_studies as studies
import revised_voice as shared
from revised_voice import VOX, WORKER, base, check_active, digest, for_asr, require, save
from series import D, P, Q, R, disk, guard, read, sha


DRIVER = Path(__file__).resolve()
LOCKS = {119: ('bind119', 67, 18)}
PINS = {119: (
    '55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43',
    '5d86328bcd255818efc28699279648bc4a84f940c6ba61eb89eeafbb81051342',
    '389176902ce6b637cce2784956590d9474503bd8a97ac62b7a285bab70da5760',
)}
SOURCES = {
    'bind119.py':'622fe42e71002abdf6cb06cdb124866b4cffbaadcb9764a159c1f7cbf7af35d5',
    'voice130.py':'8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
    'revised_voice.py':'e75cce4acd50e54a0412b4a0f80b85f2666b41f5e0a4b6bc2eccdb65bb2b3a21',
    'capture_studies.py':'a803e23577aebc5beefb93398369445af64b6165cdae5c3ba75c602bc281b13d',
    'series.py':'dc78672dd94a99989a6b02c8e49155dc77303b7da49ff942e239cb93d0b2e5bf',
    'queue.json':'f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e',
    'external-completions.json':'06fd568b1bb7c76c1e705d5278dfbcb8896f841cf9708c51552f681be4cf12ef',
}


def binding(n):
    require(__debug__ and type(n) is int and n==119 and b.HOME==D/'audio/119'
            and b.PLAN==P/'plans/119.json' and b.TRIAL==P/'trials/119.json'
            and b.PILOT==Q/'119/pilot.json' and Path(b.__file__).resolve()==P/'bind119.py'
            and sha(P/'bind119.py')==SOURCES['bind119.py'], 'Expected the TABS binding')
    b.local(b.HOME,D)
    return b


def scope(n):
    binding(n)
    shared.scope(n)
    studies.scope(n)
    require(not any((D.parents[1]/'shorts-dev-claude/v1/work').glob('*worker.json'))
            and read(R/'shared/publishing/video-production-control.json')
                ['shortsReferenceGameSwapPolicy']['upgrade']['id']=='shorts-reference-upgrade-v1'
            and read(P/'project.json')['slug']==P.name, 'Check catalog policy or sibling activity')


def validate(record,plan):
    n = record['n']
    binding(n)
    require(plan['n']==n and plan['code']=='B73' and plan['version']=='119-lesson-v2'
            and plan['revision']=='119-revision-20261230' and record['story']==plan['story']==b.DRAFT
            and record['planSha']==b.signature(plan)
            and (record['planSha'],record['pilotSha'],record['trial'])==PINS[n]
            and plan['status']=='locked' and all(plan[k] is True for k in
                ('scriptLocked','approvedForNarration','localReviewOnly','pilotAccepted','trialComplete'))
            and all(plan[k] is False for k in
                ('humanApproved','publicUseConfirmed','sourceAudio','voiceTimed','finalCapture','uploaded')),
            'Expected the reviewed local narration lock')
    _,count,total = LOCKS[n]
    scenes = record['scenes']
    require(scenes==b.paragraphs(plan) and len(scenes)==len({s['shot'] for s in scenes})==total
            and [s['id'] for s in scenes]==[f's{i+1:02}' for i in range(total)]
            and [c['id'] for s in scenes for c in s['cues']]==list(range(1,count+1)),
            'Changed take order, ending, or captions')


def inspect(n=119):
    disk()
    scope(n)
    require(DRIVER==P/'voice119.py' and all(Path(m.__file__).resolve()==P/(m.__name__+'.py')
            for m in (base,shared,studies)) and all((P/k).resolve()==P/k and sha(P/k)==pin
            for k,pin in SOURCES.items()), 'Recheck narration sources')
    record = b.inspect_locked()
    validate(record,read(b.PLAN))
    profile = base.channel()
    require(record['channel']==dict(id='voxcpm2-yamyam-v1',sampleRate=48000,
            profile=profile['profile'],driver=profile['driver']), 'Check channel profile')
    return dict(record, channel=profile, bindingSha=SOURCES['bind119.py'],
                shared=SOURCES['revised_voice.py'], adapter=sha(DRIVER))


def verify(n,doc):
    require(inspect(n)==doc and b.verify_locked()==b.inspect_locked() and inspect(n)==doc,
            'Check reference, game and native trial evidence')


def destination(doc):
    return b.local(binding(doc['n']).HOME/('vox-'+digest(doc)[:16]),D)


def jobs(doc,native):
    require(native==destination(doc)/'native' and len(doc['scenes'])==LOCKS[119][2],
            'Wrong TABS directory or take count')
    out = []
    for i,s in enumerate(doc['scenes'],1):
        k = s['id']
        require(k==f's{i:02}' and s['text'].strip(), 'Expected one ordered take per shot')
        out.append((k,s['text'],b.local(native/(k+'.wav'),D)))
    return out


def stage(doc,dest,vox,held):
    require(dest==destination(doc) and inspect(doc['n'])==doc and read(b.local(dest/'request.json',D))==doc
            and read(VOX/'voice.json')==vox.CONFIG and sha(VOX/'voice.json')==base.PROFILE
            and Path(vox.__file__).resolve()==VOX/'channel_voice.py' and sha(VOX/'channel_voice.py')==base.DRIVER,
            'Check current request or channel profile')
    for path in (dest/'asr',dest/'result.json'):
        require(not b.local(path,D).exists() and not path.is_symlink(), 'Inspect prior staging')
    b.local(dest/'native/takes.json',D)
    require(all(p.is_file() for _,_,p in jobs(doc,dest/'native')), 'Missing native take')
    shared.stage(doc,dest,vox,held)


def vacant():
    require(not b.HOME.exists() and not b.HOME.is_symlink()
            and not any((P/'voice-settings').glob('119-vox-*.json')), 'Inspect prior recording or readback')


def once(key,doc):
    n = doc['n']
    binding(n)
    require(key==digest(doc), 'Check request fingerprint')
    vacant()
    verify(n,doc)
    g = guard()
    base.field.idle(g)
    worker = g.SingleWorker(path=WORKER)
    worker.acquire()
    try:
        sys.path.insert(0,str(VOX))
        import channel_voice as vox
        require(Path(vox.__file__).resolve()==VOX/'channel_voice.py' and vox.CONFIG==read(VOX/'voice.json')
                and inspect(n)==doc and not g.busy_reason(), 'Changed profile or busy')
        vacant()
        # The channel driver alone owns this lease until process exit.
        vox.reserve(P.name,wait=0)
        token = read(g.LEASE)['token']
        dest = destination(doc)
        def before():
            check_active(g,worker,token)
            scope(n)
            b.local(dest,D)
            require(tuple(sha(p) for p in (b.PLAN,b.PILOT,b.TRIAL))==PINS[n]
                    and sha(DRIVER)==doc['adapter'], 'Input changed')
        before()
        vacant()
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
    require(sys.argv[1:]==['119'] or len(sys.argv)==4 and sys.argv[1:3]==['119','--once'],
            'Use 119 then 119 --once KEY')
    request = inspect()
    if len(sys.argv)==2:
        print(119,request['planSha'],len(request['scenes']),'shots, existing',b.HOME.exists(),'key',digest(request))
    else:
        sys.exit(once(sys.argv[3],request))
