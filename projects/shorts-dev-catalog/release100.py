"""Episode 100. Add the checked pair to the local table only after an explicit review record."""
from pathlib import Path
import sys
import wave
import hashlib
from PIL import Image
import package100 as packet
import edit100_v2 as edit
import dashboard
from series import R, P, Q, read, reserve, sha

ROOT = Q/'100'
VIEWER = P/'trials/100-viewer-check.json'
ASSEMBLY = P/'trials/100-assembly-source-v2.json'
CHECKS = ('viewer-question-and-answer', 'demonstration-counterexample', 'final-output-and-regression')


def listened(path, frames, entries):
    """Verify that the slices relayed during listening cover all decoded samples."""
    with wave.open(str(path), 'rb') as audio:
        assert audio.getparams()[:4] == (1, 2, 24000, 400 * frames)
        for row in entries:
            assert row['start'] * 24000 == audio.tell()
            size = row['samples']
            assert type(size) is int and 0 < size <= 12 * 24000
            data = audio.readframes(size)
            assert len(data) == size * 2 and hashlib.sha256(data).hexdigest() == row['pcm']
        assert audio.tell() == frames * 400


def validate_review(viewer, checked):
    qa = edit.qa
    evidence = viewer['evidence']
    control = read(R/'shared/publishing/video-production-control.json')
    policy = control['endToEndReviewPolicy']
    assert viewer['n'] == 100 and viewer['plan'] == edit.h
    assert not viewer['holds'] and viewer['humanApproved'] is False
    assert viewer['viewerQuestion'] and viewer['answer'] and list(viewer['checks']) == policy['checks']
    assert len(viewer['tests']) >= 6 and all(row['expect'] and row['seen'] for row in viewer['tests'])
    assert evidence['cueReview'] == sha(ASSEMBLY)
    assert all(evidence[key] for key in ('listening', 'inspection'))
    scores = viewer['score']
    thresholds = control['visualReviewPolicy']
    assert scores.keys() == thresholds['weights'].keys()
    assert all(0 <= v <= thresholds['weights'][k] for k, v in scores.items())
    assert sum(scores.values()) >= thresholds['candidateAt']
    pins = evidence['inputs']
    names = {'en-recheck.json', 'validation.json', 'mix-readback/audit.json', 'compare.json',
             'levels.json', 'subtitles.json', 'compare.jpg', 'continuity.json', 'listening-source.json',
             'player-playback.json', 'preview-check.json', 'proof.jpg', 'captioned-audit.json',
             'clean-audit.json', 'captioned-decoded.jpg', 'clean-decoded.jpg'}
    assert names == pins.keys() and all(sha(qa/name) == pins[name] for name in names)
    assert checked['files']['captioned.mp4'] == evidence['captioned']
    for name in ('captioned', 'clean'):
        cut = read(qa/(name+'-audit.json'))
        assert not cut['rawFlags'] and not cut['lowContrastCompared']
        assert 0 < cut['worstPatch'][0] < 13 and cut['directLuma'][0] < 10
        assert all(row[1] < 13 and row[4] > .94 for row in cut['projectedPixels'].values())
    sound = read(qa/'listening-source.json')
    assert sound['source'] == sha(P/'listen100.py') and sound['file'] == evidence['captioned']
    assert sound['pcm'] == sha(qa/'listen-24k.wav') and sound['aac'] == read(qa/'levels.json')['aac']
    frames = edit.timeline['frames']
    listened(qa/'listen-24k.wav', frames, evidence['slices'])
    version = qa.name.removeprefix('edition-')
    audit = read(qa/'mix-readback/audit.json')
    assert audit['manifest'] == sha(P/'voice-settings'/('100-final-'+version+'.json'))
    changed = [i for i, row in enumerate(audit['records'], 1) if not row['same']]
    assert changed == evidence['readbackDifferences']
    assert set(map(str, changed)) <= evidence['readbackChecks'].keys()
    assert all(evidence['readbackChecks'].values())
    continuity = read(qa/'continuity.json')
    assert continuity['review'] == evidence['recheckedPauses']
    assert not any(row['flag'] for row in continuity['joins'])
    mids = [n for n, *others in read(qa/'captioned-audit.json')['checks'][1::3]]
    shots = evidence['shots375']
    assert sorted(map(int, shots)) == mids and len(mids) == len(shots) == 70
    for n in mids:
        path = qa/f'encoded-{n}.png'
        assert sha(path) == shots[str(n)]
        with Image.open(path) as image:
            image.load()
            assert image.size == (375, 667)
    assert evidence['inspectedAt375'] and set(evidence['inspectedAt375']) <= set(mids)
    player = packet.playback('player')
    assert sha(qa/'player-playback.json') == pins['player-playback.json']
    assert player['decoded'] == frames and player['dropped'] == 0 and player['callbacks'] >= frames - 1
    assert [key for key, _ in player['events']] == ['playing', 'pause', 'ended']
    return policy['id'], player


def publish_local(viewer_sha):
    packet.safe()
    assert sha(VIEWER) == viewer_sha and not (P/'delivery/100.json').exists()
    viewer = read(VIEWER)
    checked = packet.check_master()
    policy, player = validate_review(viewer, checked)
    qa = edit.qa
    evidence = viewer['evidence']
    assembly = read(ASSEMBLY)
    pins = evidence['inputs']
    compare = read(qa/'compare.json')
    files = packet.stage(checked)
    assert files['en.srt'] == read(qa/'en-recheck.json')['post']
    assert files['en.srt'] == sha(packet.FOLDER/'en.srt')
    sources = [
        [viewer_sha, sha(P/'trials/100-reference-listening.json'), sha(ROOT/'reference-survey.json'),
         sha(P/'trials/100-shot-study.json'), assembly['panels']['sha256'], pins['compare.json']],
        [sha(ASSEMBLY), assembly['capture']['sha256'], assembly['timing']['sha256'],
         assembly['grid']['sha256'], assembly['voiceGate'], assembly['blindSha'],
         pins['levels.json'], pins['mix-readback/audit.json'], pins['continuity.json']],
        [pins[name] for name in ('validation.json', 'captioned-audit.json', 'clean-audit.json',
         'subtitles.json', 'en-recheck.json', 'proof.jpg', 'player-playback.json', 'compare.jpg')]]
    details = [
        dict(comparison=[dict(row, sourceLabel=row['source']) for row in compare['referenceMap']],
             gameWindows=compare['sourceWindows'], sourceCut=compare['cut']),
        dict(listening=evidence['listening'], listenedStarts=[s['start'] for s in evidence['slices']],
             decodedAudio=checked['audio'], autoReadbackMismatches=evidence['readbackDifferences'],
             recheckedStarts=evidence['extraListens'], maxSeconds=12),
        dict(files=files, score=viewer['score'], scoreTotal=sum(viewer['score'].values()),
             reducedSamples=evidence['shots375'], automaticPlayback=player,
             limitations='화면은 자동 검사와 표본 대조, 소리는 전체 구간 분할 청취를 거쳤습니다. 브라우저 자동 재생은 음소거 상태입니다.')]
    reports, summary = [], []
    fields = ('pass', 'sources', 'observations', 'actions', 'recheck', 'captionedSha')
    for i, (check, text) in enumerate(zip(CHECKS, viewer['passes'], strict=True), 1):
        assert text.keys() == {'observations', 'actions', 'recheck'} and all(s.strip() for s in text.values())
        report = {'pass': i, 'checkId': check, 'status': 'pass', 'captionedSha': files['captioned.mp4'],
                  'sources': sources[i-1], 'realTimePlayback': False, 'userApproved': False, **text, **details[i-1]}
        reports.append(report)
        summary.append({name: report[name] for name in fields})
    frames = edit.timeline['frames']
    receipt = dict(n=100, planSha=edit.h, title=(packet.FOLDER/'title.ko.txt').read_text('utf8').strip(),
        version='v1 · BeamNG.drive · 바퀴와 차체', versionKey=qa.name.removeprefix('edition-'),
        frames=frames, duration=frames/60, unityFrames=edit.engine['shown'], unityImages=len(edit.engine['hashes']),
        gameFrames=len(edit.game['frames']), reviews=summary, holds=[], files=files,
        browserPlayback=dict(proof=pins['player-playback.json'], automatic=True, rate=1, frames=frames,
                             dropped=player['dropped'], browserOutputMuted=True),
        voiceRevision=assembly['voiceGate'], viewerPolicy=policy, sound=read(qa/'levels.json')['final'],
        englishCorrections=read(qa/'en-recheck.json')['corrections'], englishProof=pins['en-recheck.json'],
        audioReview=evidence['listening'], visualReview=evidence['inspection'], realtimePlayback=False,
        humanListening=False, humanApproved=False, publicUseConfirmed=False, releaseApproved=False, uploaded=False)
    dashboard.check_review_evidence(receipt, reports, viewer, viewer_sha)
    assert sha(VIEWER) == viewer_sha and sha(P/'plans/100.json') == edit.h
    assert all(sha(packet.FOLDER/name) == digest for name, digest in files.items())
    packet.safe()
    for i, row in enumerate(reports, 1):
        f = ROOT/f'pass-{i}.json'
        packet.proof(f, row)
        summary[i-1]['evidenceSha'] = sha(f)
    packet.proof(P/'delivery/100.json', receipt)
    assert dashboard.confirmed(100, dict(draft=edit.plan, sha256=edit.h)) == receipt
    print('Local review ready', sha(P/'delivery/100.json'))


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2 or len(sys.argv[1]) != 64:
        raise ValueError('Supply the reviewed viewer record SHA-256')
    with reserve('release-local-100'):
        publish_local(sys.argv[1])
