"""Review the existing BeamNG pair. Never enter a pilot, render or model job.

The original pilot refuses to create output after staging, as it should.
To audit an already staged pair, verify the exact files at both locations
and replay the pilot input calculation with its original source identity.
"""
from contextlib import contextmanager
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace

import assembly100 as assembly
import colour100
import lock100
import package100 as packet
import pilot100
import release100
from decisions import check, inventory
from pilot100 import root, editor, file, frames, stage_source, digest
from production_scope import excluded
from series import D, O, P, W, R, guard, read, reserve, sha

QA = root/'edition-4438cd7c5b62a7345b84'
ORIGINAL = 'bd8eccb6a434af1cfd550fcaa54dae5be22c1fde42407e01ad7ca8deaf0d59b5'
FIRST = QA/('player-playback-first-'+ORIGINAL[:12]+'.json')
PLAYER = QA/'player-playback.json'
COLOUR = 'bd28e814a4160dd8b9c19ddb27eb53bd4bd3a63d3a0a73de54cfee4957d91d45'
PINS = {
    'pilot100.py':'efa8d7c73b5977f0afb40b5704fe8c6b9a025bc55652bb79168303ee1430a9da',
    'lock100.py':'bc87433afa7429dab2945995b2e6e6a496c2c813102f2ca2a7204bce47548c47',
    'package100.py':'0e5c55df04ef8e63a45458226a8745e041267152eb91288763f715748fb8f42d',
    'colour100.py':'d3b11d82ddf5b3e3b8bb5f8e266fae4c74e542110bc53c58111112ded1e69948',
    'probe_catalog.cjs':'d88b4a4f4cfe9ea97cd73b620b921b02303f455d604de3b9e1d5d5b12cf3874b',
    'release100.py':'9a9095895900b626a87b1056fe90aaf9c967225dbb8b2fffac7631abbccbfdce',
}


def staged():
    if not __debug__ or any(sha(P/k)!=h for k,h in PINS.items()):
        raise ValueError('Changed source or checks disabled')
    packet.safe()
    status = read(O/'status.json')
    assert 100 not in excluded()
    assert sha(QA/'validation.json')=='eb608c98f5de8766c301fa56ed7b06d819a50ccbdfb784051f82db994a35812a'
    master = read(QA/'validation.json')['files']
    for name in ('captioned.mp4','clean.mp4'):
        path = O/'100'/name
        assert path.resolve().parent==(O/'100').resolve() and sha(path)==master[name]
    receipt = P/'delivery/100.json'
    if receipt.exists():
        assert 100 in status['newReady'] and 100 not in status['remaining']
        assert read(receipt)['versionKey']==QA.name[8:]
        assert all(sha(O/'100'/name)==h for name,h in read(receipt)['files'].items())
    else:
        assert status['remaining'][0]==100 and 100 not in status['newReady']


def inputs(kind, rows, src):
    import score100
    assert kind=='pilot' and src==file+'.txt'
    proof=P/'trials/100-shot-study.json'
    assert sha(proof)=='78d83c24fc9cf235426f91c37b910310c51bb2ac24b871d4488faea4d7fae395'
    draft=P/'drafts/100-pilot.json'
    assert sha(draft)==read(proof)['plan']
    assert sha(root/'contact-11fe706e77afbdbf/frames.json')==read(proof)['fullFrameLog']
    plan=read(draft)
    source=read(P/plan['candidateFile'])
    assert source['source']['id']==plan['clip']=='FPX2qRQAnBo'
    assert sha(P/plan['candidateFile'])==plan['study']
    assert sha(P/'trials/100-reference-listening.json')==source['reference']
    game=D/'game'/plan['clip']
    assert sha(game/'evidence.json')==source['media']
    assert sha(game/'game.mp4')==source['source']['sha256']
    staged()
    assert not (D.parents[1]/'shorts-dev-claude/v1/output/100/captioned.mp4').exists()
    checks=check(100,plan,inventory())
    assert len(checks)==40 and all(c['inputsFound'] for c in checks)
    asset=read(P/plan['assetSelection']['choiceEvidence'])
    model=R/asset['path']
    assert sha(model)==asset['sha256'] and sha(Path(str(model)+'.meta'))==asset['meta']
    assert sha(P/'axle100.py')==asset['spring']==source['model']
    assert sha(editor/'DevSpatial.shader')=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
    assert rows==frames(kind)
    ids={l['id'] for l in plan['lines'] if l['shot'].startswith('D')}
    assert {r['id'] for r in rows}==ids and len({(r['id'],r['tick'])for r in rows})==len(rows)
    assert all('D'+str(r['view'])==plan['lines'][r['id']-1]['shot'] for r in rows)
    setup=(asset['path']+'\n').encode()
    code=stage_source()
    body=''.join(json.dumps(row,allow_nan=False,separators=(',',':'))+'\n' for row in rows).encode()
    cfg=dict(kind=kind,source=digest(code),driver=sha(P/'pilot100.py'),asset=asset['sha256'],meta=asset['meta'],
        plan=sha(draft),shader=sha(editor/'DevSpatial.shader'),model=sha(P/'axle100.py'),detail=sha(P/'springs100.py'),
        engine=inventory()['Unity'],game=sha(proof),motion=sha(P/'score100.py'),settings=digest(setup),score=digest(body),count=len(rows))
    return cfg,code,setup,body


@contextmanager
def review():
    staged()
    colour100.select(COLOUR)
    assert lock100.pilot100 is pilot100
    # Only lock100.experiment uses this read-only interface. No capture function.
    lock100.pilot100 = SimpleNamespace(editor=editor,file=file,frames=frames,
        digest=digest,stage_source=stage_source,inputs=inputs)
    try:
        yield
    finally:
        lock100.pilot100 = pilot100


def replay():
    assert sha(PLAYER)==ORIGINAL and not FIRST.exists()
    assert read(PLAYER)['drops']==[[.920017,2]] and read(PLAYER)['ended']
    assert not (P/'delivery/100.json').exists()
    with review():
        packet.check_master()
        assert packet.e.qa==QA and PLAYER.resolve().parent==QA.resolve()
        assert sha(PLAYER)==ORIGINAL and not FIRST.exists()
        PLAYER.rename(FIRST)
        assert sha(FIRST)==ORIGINAL
        result = packet.playback('player')
        print(result['decoded'],result['callbacks'],result['drops'],result['events'],flush=True)
        assert sha(FIRST)==ORIGINAL and result['decoded']==9640
        assert result['dropped']==0 and result['callbacks']>=9639


def queued(key,mode):
    g = guard()
    waiter=g.SingleWorker(path=W/'staged100-wait.json')
    waiter.acquire()
    try:
        while assembly.permitted(g) and sha(Path(__file__))==key:
            if assembly.studies.idle(g):
                path=W/'staged100-worker.json'
                task=g.SingleWorker(path=path)
                task.acquire()
                try:
                    if (not any(p!=path for p in W.glob('*worker.json')) and not g.busy_reason()
                            and not (W/'replay100-wait.json').exists() and assembly.permitted(g)):
                        with reserve('review-100'):
                            if mode=='player':
                                replay()
                            else:
                                with review():
                                    packet.playback(mode)
                        return
                finally:
                    task.close()
            time.sleep(11)
    finally:
        waiter.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    args=sys.argv[1:]
    if not args:
        with review():
            cfg=inputs('pilot',frames('pilot'),file+'.txt')[0]
            assert cfg==read(root/(lock100.stem+'-attempt.json'))
            print(key,cfg['count'],'staged')
    elif len(args)==2 and args[0] in ('player','board','continuous') and args[1]==key:
        queued(key,args[0])
    elif len(args)==2 and args[0]=='--local' and args[1]==sha(release100.VIEWER):
        with reserve('release-local-100'),review():
            assert sha(FIRST)==ORIGINAL and not (P/'delivery/100.json').exists()
            release100.publish_local(args[1])
    else:
        raise SystemExit('Expected playback mode and source hash, or --local with review hash')
