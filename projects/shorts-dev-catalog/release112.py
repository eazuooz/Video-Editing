"""Register only the locally checked 112 pair. The existing queue refreshes the PC board."""
import sys
import wave
import hashlib
from PIL import Image

import dashboard
import lesson112 as lesson
import package112 as packet
from release100 import listened, CHECKS
from series import R, P, Q, O, sha, read, guard, reserve, store


ROOT=Q/'112'
PLAN=P/'plans/112.json'
VIEWER=P/'trials/112-viewer-check.json'
RECEIPT=P/'delivery/112.json'
STUDY=lesson.STUDY
FRAMES=packet.FRAMES
PINS={
    'package112.py':'aea4db68df2f68ec2b8d004f7a618d9572561a1c70efba94786463b7171328b2',
    'lesson112.py':'7ba7be49a13ad5a74d6e19aa29fc0a3dbcc2c75b10add4b99a50c32b5f1369a3',
    'trials/112-voice-gate.json':'ae19e9978bc0b6499742059eaff08a08c847ce3879c01ea7514b206d8eff708d',
    'release100.py':'9a9095895900b626a87b1056fe90aaf9c967225dbb8b2fffac7631abbccbfdce',
    'dashboard.py':'7911bdbdd90507d46fc3ee28207ad85288bf9ea510ceb6d542daf94bfe2e7ab0'}
NAMES={'stage-for-playback.json','player-playback.json','listen-24k.wav','listening-source.json',
       'preview-check.json','inputs.json','levels.json','english.json','subtitles.json','inspection.json',
       'encoded.json','decoded.json','mix-readback/audit.json',
       'begin-encode.json','end-encode.json','decode-checked.json'}


def sources():
    if not __debug__ or not all(sha(P/k)==h for k,h in PINS.items()):
        raise ValueError('Recheck release sources')
    packet.check_sources()
    return lesson.compare(read(packet.finish.QA/'subtitles.json'))


def replay(p,doc):
    assert p['method']==sha(packet.PROBE) and p['source']==sha(packet.FOLDER/'player.html')
    assert p['sha']==doc['files']['captioned.mp4'] and p['validation']==doc['validation']
    assert p['src']==(packet.FOLDER/'captioned.mp4').as_uri() and p['mode']=='player'
    assert p['dimensions']==[1080,1920] and p['ended'] and p['rate']==1
    assert p['decoded']==FRAMES and p['dropped']==0 and not p['drops'] and p['callbacks']>=FRAMES-1
    assert p['audioBytes']>0 and p['outputMuted'] and not p['humanPlayback']
    assert abs(p['elapsed']-FRAMES/60)<3
    events=list(p['events'])
    while events and events[0]==['waiting',0]:
        events.pop(0)
    assert [k for k,_ in events]==['playing','pause','ended']


def extra_coverage(cues,windows,targets):
    for i in targets:
        c=cues[i-1]
        assert c['id']==i
        start=400*(c['start']+c['lead'])
        end=start+c['samples']
        assert any(w['start']*24000<=start and end<=w['start']*24000+w['samples'] for w in windows),i


def sound(qa,ev):
    path=qa/'listen-24k.wav'
    listened(path,FRAMES,ev['slices'])
    mix=read(qa/'mix-readback/audit.json')
    gate=read(P/'trials/112-voice-gate.json')
    inputs=read(qa/'inputs.json')
    monitor=read(qa/'listening-source.json')
    assert mix['monitor']==monitor and monitor['pcm']==sha(path) and monitor['file']==ev['captioned']
    assert monitor['aac']==read(qa/'levels.json')['aac']==read(qa/'encoded.json')['aac']
    assert mix['voiceGate']==inputs['voiceGate']==PINS['trials/112-voice-gate.json']
    assert mix['timing']==gate['timing'] and mix['plan']==gate['plan']==sha(PLAN)
    assert len(mix['records'])==55 and len(mix['levels']['joins'])==54
    diffs={str(i):r['text'] for i,r in enumerate(mix['records'],1) if not r['same']}
    assert ev['readbackDifferences']==diffs
    ids=set(mix['listenAgain'])
    assert set(gate['mixRecheck'])<=ids and set(map(int,diffs))<=ids
    cues=read(ROOT/gate['timingPath'])['cues']
    extra_coverage(cues,ev['extraWindows'],ids)
    assert set(map(str,ids))<=ev['readbackChecks'].keys() and all(ev['readbackChecks'].values())
    with wave.open(str(path),'rb') as audio:
        for row in ev['extraWindows']:
            start=row['start']*24000
            assert start==int(start) and 0<row['samples']<=12*24000
            audio.setpos(int(start))
            raw=audio.readframes(row['samples'])
            assert len(raw)==2*row['samples'] and hashlib.sha256(raw).hexdigest()==row['pcm']


def inspect(viewer,signature):
    study=sources()
    control=read(R/'shared/publishing/video-production-control.json')
    policy=control['endToEndReviewPolicy']
    quality=control['visualReviewPolicy']
    assert viewer['n']==112 and viewer['plan']==sha(PLAN) and not viewer['holds']
    assert not viewer['humanApproved'] and not viewer['uploaded'] and viewer['viewerQuestion'] and viewer['answer']
    assert len(viewer['tests'])>=6 and all(t['expect'] and t['seen'] for t in viewer['tests'])
    assert viewer['score'].keys()==quality['weights'].keys()
    assert all(0<=v<=quality['weights'][k] for k,v in viewer['score'].items())
    assert sum(viewer['score'].values())>=quality['candidateAt']
    ev=viewer['evidence']
    assert ev['cueReview']==sha(STUDY) and ev['inspection'] and ev['listening']
    qa,_=packet.locate(viewer['edition'])
    pins=ev['inputs']
    assert pins.keys()==NAMES and all(sha(qa/k)==v for k,v in pins.items())
    doc=packet.staged(viewer['edition'],pins['stage-for-playback.json'])
    assert ev['captioned']==doc['files']['captioned.mp4']
    files=doc['files']
    player=read(qa/'player-playback.json')
    replay(player,doc)
    report=read(qa/'decoded.json')
    shots={str(i):report['images'][f'decoded-phone-{i:02}.jpg'] for i in range(1,56)}
    assert shots==ev['shots375'] and ev['inspectedAt375']==list(range(1,56))
    for i in range(1,56):
        with Image.open(qa/f'decoded-phone-{i:02}.jpg') as im:
            im.load()
            assert im.size==(375,667)
    sound(qa,ev)
    groups=[[signature,sha(STUDY),sha(lesson.LOOK),sha(lesson.HEARD),study['referenceSurvey'],study['referenceSheet']],
            [pins[k] for k in ('levels.json','listen-24k.wav','mix-readback/audit.json','preview-check.json')],
            [pins[k] for k in ('encoded.json','decoded.json','player-playback.json','english.json','subtitles.json','inspection.json')]]
    details=[study,
             dict(listening=ev['listening'],extraWindows=ev['extraWindows'],readbackDifferences=ev['readbackDifferences']),
             dict(files=files,score=viewer['score'],reducedSamples=shots,automaticPlayback=player)]
    reports,summary=[],[]
    for i,(check,words) in enumerate(zip(CHECKS,viewer['passes'],strict=True),1):
        assert words.keys()=={'observations','actions','recheck'} and all(x.strip() for x in words.values())
        row={'pass':i,'sources':groups[i-1],'captionedSha':ev['captioned'],**words}
        reports.append(dict(row,checkId=check,status='pass',realTimePlayback=False,userApproved=False,**details[i-1]))
        summary.append(row)
    receipt=dict(n=112,planSha=viewer['plan'],versionKey=viewer['edition'],version='v1 · 빈티지 스토리 · 구리 한 칸을 캐면',
        frames=FRAMES,duration=FRAMES/60,unityFrames=5728,unityImages=1547,gameFrames=612,
        title=(packet.FOLDER/'title.ko.txt').read_text('utf8').strip(),reviews=summary,files=files,holds=[],
        viewerPolicy=policy['id'],voiceRevision=PINS['trials/112-voice-gate.json'],sound=read(qa/'levels.json')['final'],
        browserPlayback=dict(proof=pins['player-playback.json'],automatic=True,frames=FRAMES,rate=1,
                             dropped=0,browserOutputMuted=True),
        audioReview=ev['listening'],visualReview=ev['inspection'],realtimePlayback=False,
        humanListening=False,humanApproved=False,publicUseConfirmed=False,releaseApproved=False,uploaded=False)
    dashboard.check_review_evidence(receipt,reports,viewer,signature)
    return receipt,reports


def register(signature):
    assert sha(VIEWER)==signature and 112 in packet.scope_check(read(O/'status.json'))
    paths=[ROOT/f'pass-{i}.json' for i in (1,2,3)]
    assert not RECEIPT.exists()
    receipt,reports=inspect(read(VIEWER),signature)
    assert sha(VIEWER)==signature and not packet.sibling_exists(112)
    for p,report,row in zip(paths,reports,receipt['reviews'],strict=True):
        if not p.exists():
            store(p,report)
        assert read(p)==report
        row['evidenceSha']=sha(p)
    assert not RECEIPT.exists() and signature==sha(VIEWER)
    store(RECEIPT,receipt)
    assert dashboard.confirmed(112,dict(draft=read(PLAN),sha256=sha(PLAN)))==receipt
    print('Ready for PC board',sha(RECEIPT))


if __name__=='__main__':
    sources()
    if not sys.argv[1:]:
        print('Source check only',sha(P/'release112.py'))
    elif len(sys.argv)==3 and sys.argv[1]=='--register':
        g=guard()
        assert packet.finish.slot.clear(g)
        with reserve('local-review-112'):
            register(sys.argv[2])
    else:
        raise SystemExit('Supply --register and the reviewed viewer SHA-256')
