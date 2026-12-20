"""Register only the locally checked 103 pair. The existing queue refreshes the PC board."""
import sys
import wave
import hashlib
from PIL import Image

import contrast103
import dashboard
import lesson103
import package103 as packet
from release100 import listened, CHECKS
from series import R, P, Q, O, sha, read, guard, reserve, store


ROOT=Q/'103'
GAME=ROOT/'rush103-540dfdf1944ea5c0.json'
PLAN=P/'plans/103.json'
VIEWER=P/'trials/103-viewer-check.json'
RECEIPT=P/'delivery/103.json'
STUDY=packet.pair.STUDY
FRAMES=packet.FRAMES
PINS={
    'package103.py':'e9865df870544499a1a9090b9006b12928748412f5f478d0b5b2fd08b1d68c37',
    'trials/103-voice-gate.json':'db9beccc4079aad11a6dcefbd60e7a31b34fac074e3e683cb006a026cb10c76d',
    'release100.py':'9a9095895900b626a87b1056fe90aaf9c967225dbb8b2fffac7631abbccbfdce',
    'dashboard.py':'7911bdbdd90507d46fc3ee28207ad85288bf9ea510ceb6d542daf94bfe2e7ab0'}
NAMES={'stage-for-playback.json','player-playback.json','compare.jpg','clean-decoded.jpg',
       'captioned-decoded.jpg','proof.jpg','listen-24k.wav','clean-audit.json',
       'captioned-audit.json','preview-check.json','label-diff.json','inputs.json',
       'levels.json','english.json','subtitles.json',packet.colour.START}
NAMES.update(file for _,file in packet.pair.STEPS)


def sources():
    if not __debug__ or not all(sha(P/k)==h for k,h in PINS.items()):
        raise ValueError('Check release sources')
    packet.check_sources()
    study=read(STUDY)
    assert sha(GAME)=='fa653362c5a218465c2cfa3980e98f979b4639f98de96037842e152b6f62f5af'
    assert study['timing']==sha(lesson103.TIMING)
    assert study['sourceReference']==lesson103.checked()
    assert read(lesson103.TIMING)['plan']==sha(PLAN)
    assert len(study['sourceReference'])==14
    return study


def picture(audit):
    assert audit['frames']==FRAMES and audit['fps']==60
    assert (audit['width'],audit['height'])==(1080,1920)
    assert audit['nativeImages']==1971 and audit['motionFrames']==5697 and audit['gameFrames']==630
    assert not audit['rawFlags'] and not audit['lowContrastCompared'] and not audit['captionMismatch']
    assert audit['worstPatch'][0]<13 and audit['directLuma'][0]<10
    assert len(audit['projectedPixels'])==51 and len(audit['checks'])==165
    assert all(r[1]<13 and r[4]>.94 for r in audit['projectedPixels'].values())
    return [int(r[0]) for r in audit['checks'][1::3]]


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


def correspondence(table,study,shots):
    refs=table['referenceMap']
    expected=[(i,label) for a,b,_,label in lesson103.CAPTIONS for i in range(a,b+1)]
    assert len(expected)==20 and len(refs)==14
    for row,(i,label) in zip(table['chapterChecks'],expected,strict=True):
        assert row['cue']==i and row['chapter']==label
        assert 0<=row['difference']<=43 and .75<=row['overlap']<=1
    assert all(all(r[k]==v for k,v in orig.items()) for r,orig in zip(refs,study['sourceReference'],strict=True))
    windows=table['sourceWindows']
    if windows!=contrast103.map_cuts(read(lesson103.TIMING),read(GAME)):
        raise ValueError('Game frames or source times changed')
    for w in windows:
        dashboard.source_shot(shots,w)
    return [dict(r,sourceLabel=r['source']) for r in refs]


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
    levels=read(qa/'continuity.json')
    gate=read(P/'trials/103-voice-gate.json')
    inputs=read(qa/'inputs.json')
    monitor=read(qa/'listening-source.json')
    assert monitor['source']==sha(P/'listen103.py') and levels['monitor']==monitor
    assert monitor['pcm']==sha(path)==mix['copy'] and monitor['file']==ev['captioned']
    assert monitor['aac']==read(qa/'levels.json')['aac']==mix['audio']
    assert mix['validation']==levels['validation']==sha(qa/'validation.json')
    assert levels['mix']==sha(qa/'mix-readback/audit.json')
    assert mix['plan']==gate['plan']==sha(PLAN)
    assert mix['voiceGate']==levels['voiceGate']==inputs['voiceGate']==PINS['trials/103-voice-gate.json']
    assert mix['timing']==levels['timing']==inputs['timing']==sha(lesson103.TIMING)
    assert mix['voice']==levels['voice']==inputs['voice']==gate['voice']
    assert mix['mixRecheck']==levels['mixRecheck']==gate['mixRecheck']
    assert mix['method']==sha(P/'mix103.py') and levels['driver']==sha(P/'continuity103.py')
    edition=qa.name.removeprefix('edition-')
    assert mix['manifest']==sha(P/'voice-settings'/('103-final-'+edition+'.json'))
    assert all(sha(qa/'mix-readback'/k)==h for k,h in mix['files'].items())
    assert len(levels['joins'])==54 and len(mix['records'])==55
    assert not any(row['flag'] for row in levels['joins'])
    assert levels['review']==ev['recheckedPauses']
    changed=[i for i,r in enumerate(mix['records'],1) if not r['same']]
    assert changed==ev['readbackDifferences']
    repeats=set(changed)|{29,45,54}|{r[0] for r in levels['review']}
    extra_coverage(read(lesson103.TIMING)['cues'],ev['extraWindows'],repeats)
    ids=repeats|set(gate['mixRecheck'])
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
    assert viewer['n']==103 and viewer['plan']==sha(PLAN) and not viewer['holds']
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
    for name in ('captioned','clean'):
        audit=read(qa/(name+'-audit.json'))
        assert audit['sheet']==pins[name+'-decoded.jpg'] and audit['file']==files[name+'.mp4']
        mids=picture(audit)
        assert sorted(map(int,ev['shots375']))==mids==sorted(set(mids))
    assert set(mids)==set(ev['inspectedAt375'])
    for n in mids:
        image=qa/f'encoded-{n}.png'
        assert sha(image)==ev['shots375'][str(n)]
        with Image.open(image) as im:
            im.load()
            assert im.size==(375,667)
    sound(qa,ev)
    compare=read(qa/'compare.json')
    mapping=correspondence(compare,study,read(PLAN)['gameShots'])
    groups=[[signature,sha(STUDY),pins['compare.json'],pins['compare.jpg'],sha(ROOT/'reference-survey.json')],
            [pins[k] for k in ('levels.json','listen-24k.wav','mix-readback/audit.json','continuity.json')],
            [pins[k] for k in ('validation.json','player-playback.json','clean-audit.json',
                               'captioned-audit.json','english.json','subtitles.json','label-diff.json')]]
    details=[dict(comparison=mapping,gameWindows=compare['sourceWindows'],sourceCut=compare['cut']),
             dict(listening=ev['listening'],extraWindows=ev['extraWindows'],readbackDifferences=ev['readbackDifferences']),
             dict(files=files,score=viewer['score'],reducedSamples=ev['shots375'],automaticPlayback=player)]
    reports,summary=[],[]
    for i,(check,words) in enumerate(zip(CHECKS,viewer['passes'],strict=True),1):
        assert words.keys()=={'observations','actions','recheck'} and all(x.strip() for x in words.values())
        row={'pass':i,'sources':groups[i-1],'captionedSha':ev['captioned'],**words}
        reports.append(dict(row,checkId=check,status='pass',realTimePlayback=False,userApproved=False,**details[i-1]))
        summary.append(row)
    receipt=dict(n=103,planSha=viewer['plan'],versionKey=viewer['edition'],version='v1 · 커벌 스페이스 프로그램 · 하늘과 지평선',
        frames=FRAMES,duration=FRAMES/60,unityFrames=5697,unityImages=1971,gameFrames=630,
        title=(packet.FOLDER/'title.ko.txt').read_text('utf8').strip(),reviews=summary,files=files,holds=[],
        viewerPolicy=policy['id'],voiceRevision=PINS['trials/103-voice-gate.json'],sound=read(qa/'levels.json')['final'],
        browserPlayback=dict(proof=pins['player-playback.json'],automatic=True,frames=FRAMES,rate=1,
                             dropped=0,browserOutputMuted=True),
        audioReview=ev['listening'],visualReview=ev['inspection'],realtimePlayback=False,
        humanListening=False,humanApproved=False,publicUseConfirmed=False,releaseApproved=False,uploaded=False)
    dashboard.check_review_evidence(receipt,reports,viewer,signature)
    return receipt,reports


def register(signature):
    assert sha(VIEWER)==signature and 103 in packet.scope_check(read(O/'status.json'))
    paths=[ROOT/f'pass-{i}.json' for i in (1,2,3)]
    assert not RECEIPT.exists()
    receipt,reports=inspect(read(VIEWER),signature)
    assert sha(VIEWER)==signature and not packet.sibling_exists(103)
    for p,report,row in zip(paths,reports,receipt['reviews'],strict=True):
        if not p.exists():
            store(p,report)
        assert read(p)==report
        row['evidenceSha']=sha(p)
    assert not RECEIPT.exists() and signature==sha(VIEWER)
    store(RECEIPT,receipt)
    assert dashboard.confirmed(103,dict(draft=read(PLAN),sha256=sha(PLAN)))==receipt
    print('Ready for PC board',sha(RECEIPT))


if __name__=='__main__':
    sources()
    if not sys.argv[1:]:
        print('Source check only',sha(P/'release103.py'))
    elif len(sys.argv)==3 and sys.argv[1]=='--register':
        g=guard()
        assert packet.pair.allowed(g) and packet.pair.assembly.studies.idle(g)
        with reserve('local-review-103'):
            register(sys.argv[2])
    else:
        raise SystemExit('Supply --register and the reviewed viewer SHA-256')
