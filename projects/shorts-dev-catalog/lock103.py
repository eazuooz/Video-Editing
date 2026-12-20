"""Bind the three silent ascent windows and the revised two-panel sky pilot.

--check is read-only, including when the 375 px overview has not yet arrived.
--lock requires the saved overview and never captures, edits media or generates speech.
"""
from hashlib import sha256
import json
import sys

import dashboard
import flight103
import guide103
import narrate
import pilot103
import select103
from decisions import check, inventory, planpath
from production_scope import excluded
from series import D, O, P, Q, W, read, sha, store

ROOT = Q/'103'
DRAFT = P/'drafts/103-pilot.json'
ARCHIVE = P/'drafts/103-preflight.json'
STUDY = P/'trials/103-contact-study.json'
STUDY_SHA = '992ea141fb4193259c44ed4be8739e72e50f8e433f14dd968385a479dbbccb64'
LOG = ROOT/'contact-a7bb3ab1d6a5303f/frames.json'
PRIOR = ROOT/'sky103-0d689ef94aba4caf-check.json'
STEM = 'sky103-6b2fb089bd1e3823'
GUIDE = ROOT/'guide-7056a66638461cfbee2c'


def source_cuts(plan, study):
    # Recheck the actual packet clock and five neighbours on each side. Never
    # interpolate, repair, reorder, or call select103.run(extract=True) here.
    assert sha(LOG) == study['fullFrameLog']
    windows = read(LOG)
    assert sha(P/'select103.py') == study['method'] == windows['method']
    assert sha(P/'flight103.py') == study['flightDriver']
    assert sha(select103.CONTACTS) == study['survey'] == windows['survey']
    assert sha(select103.lead) == study['lead']
    assert sha(DRAFT) == study['plan'] == windows['plan']
    assert study['clip'] == plan['clip'] == select103.key
    evfile = D/'game'/plan['clip']/'evidence.json'
    assert sha(evfile) == study['evidence']
    ev = read(evfile)
    assert ev['id'] == plan['clip'] and ev['sha256'] == windows['source'] == study['source']
    assert ev['localReviewOnly'] and ev['silentVideoOnly'] and not ev['publicUseConfirmed']
    clock = study['clock']
    assert [windows[a] for a in ('scale', 'step', 'rate', 'guardFrames')] == [90000, 3000, 30, 5]
    assert all(clock[k] == windows[k] for k in ('scale', 'step', 'rate', 'guardFrames'))
    assert windows['localReviewOnly'] and not windows['continuousPlayback']
    assert not windows['selected'] and not windows['publicUseConfirmed']
    expected = select103.prepare()
    select103.verify_output(LOG.parent, {}, expected)
    assert set(expected) == set(study['shots']) == set(plan['gameCandidates']) == {'G1','G2','G3'}
    raw, crops, cuts = set(), set(), {}
    for name, item in study['shots'].items():
        shot = windows['shots'][name]
        pts = shot['pts']
        assert all(shot[k] == item[k] for k in ('start','end','firstFrame','endExclusive',
                                                 'requested','viewport','probes'))
        assert item['cues'] == [r['id'] for r in plan['lines'] if r['shot'] == name]
        assert shot['requested'] == plan['gameCandidates'][name]['rangeSeconds']
        assert pts == list(range(item['firstPts'], item['lastPts']+3000, 3000))
        assert len(pts) == item['sourceFrames'] and not shot['adjacentEqualCrops']
        assert item['anchors'] == len(shot['anchors'])
        assert item['sheets'] == {shot[k]:shot[h] for k,h in
                                  [('review','sheet'),('wide','wideSha'),('detail','detailSha')]}
        pairs = shot['probeMedian9x9']
        assert all(len(p) == 2 and p[0][2] < p[1][2] for p in pairs)
        for values, recorded in zip(zip(*pairs), item['probeRgb'], strict=True):
            assert recorded == dict(first=values[0], last=values[-1],
                                    low=list(map(min,zip(*values))), high=list(map(max,zip(*values))))
        assert name != 'G3' or all(a == [0,0,0] for a,b in pairs)
        out = flight103.indices(name, shot)
        assert out == [j//2 for j in range(2*len(pts))]
        assert len(out) == item['outputFrames60']
        raw.update(shot['fullFrameHashes'])
        crops.update(shot['pixels'])
        part = dict(window=name, pts=pts, viewport=shot['viewport'], probes=shot['probes'])
        cuts[name] = dict(clip=ev['id'], sha256=ev['sha256'], start=shot['start'], end=shot['end'],
                          frames=len(out), cuts=[part], observation=item['observation'],
                          localScopeChecked=True, publicApproval=False, sourceAudio=False, confirmed=True)
    assert len(raw) == len(crops) == sum(len(v['pts']) for v in expected.values()) == 315
    assert sum(len(v['anchors']) for v in expected.values()) == 21
    return cuts


def experiment(study):
    g = study['guide']
    report = ROOT/(STEM+'-check.json')
    attempt = ROOT/(STEM+'-attempt.json')
    folder = W/STEM
    assert STEM == g['stem'] == guide103.STEM and sha(attempt) == g['attempt']
    assert sha(report) == g['check'] == guide103.CHECK_SHA and sha(PRIOR) == g['prior']
    assert sha(P/'guide103.py') == g['driver']
    key, cfg, _, _ = pilot103.prepare()
    assert 'sky103-'+key == STEM and cfg['source'] == study['source']
    assert read(attempt) == dict(config=cfg, survey=study['survey'])
    review, old = read(report), read(PRIOR)
    assert review['config'] == cfg and review['flags'] == g['flags'] == []
    assert review['sampledOnly'] and not review['humanApproved'] and not review['finalCapture']
    assert len(old['flags']) == g['priorFlags'] == 368
    prior = old['config']
    assert {k for k in cfg if prior[k] != cfg[k]} == {'unity','scripts'}
    for field, changed in [('unity','CatalogSky103.shader'),('scripts','pilot103.py')]:
        assert {k for k in cfg[field] if prior[field][k] != cfg[field][k]} == {changed}
    assert all(sha(pilot103.editor/name) == h for name,h in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl')) == cfg['score']
    assert sha(folder.with_suffix('.txt')) == cfg['settings']
    assert sha(folder/'lens.txt') == review['lens']
    assert (folder/'done.txt').read_text('utf8').strip() == cfg['engine']['version']+' 193'
    rows = guide103.checked_pilot()
    assert len(rows) == len(list(folder.glob('*.png'))) == g['trialFrames'] == 193
    assert {r['pose']['view'] for r in rows} == set(range(1,9))
    frames = {}
    for index, row in enumerate(rows):
        name = f'{index:05}.png'
        assert row['frame'] == index and sha(folder/name) == row['sha256']
        frames[name] = row['sha256']
    probes = [p for row in rows for p in row['checks']]
    assert len(probes) == g['pixelChecks'] == 425
    assert all(actual == expected and err == g['maxError'] == 0
               for x,y,actual,expected,err in probes)
    # Each of the twelve samples used for the dashboard must be the sample
    # inspected in memory. Only the separate overview job persists the sheet.
    assert list(guide103.KEYFRAMES) == g['indices']
    receipt = GUIDE/'overview.json'
    if not receipt.exists():
        return None
    assert read(receipt) == dict(indices=g['indices'], check=g['check'], driver=g['driver'],
                                 sheet=g['sheet'], sampledOnly=True, humanApproved=False)
    assert sha(GUIDE/'overview.png') == g['sheet']
    proof = dict(inputs=cfg, frames=frames, capture=folder.as_posix(), report=g['check'],
                 lens=review['lens'], attempt=g['attempt'], prior=g['prior'], labels=sha(receipt),
                 guide=GUIDE.name+'/overview.json', contact=study['fullFrameLog'],
                 contactStudy=STUDY_SHA, sampledOnly=True, humanApproved=False, finalCapture=False)
    samples = {}
    for i in g['indices']:
        pose = rows[i]['pose']
        samples[f'{i:05}.png'] = f"D{pose['view']} · {guide103.labels(pose)[0]} · 원본 {i}"
    return proof, samples


def prepare():
    if not __debug__:
        raise RuntimeError('Run without -O to verify source and pilot inputs')
    assert 103 in read(O/'status.json')['remaining'] and 103 not in excluded()
    assert not (P/'delivery/103.json').exists() and not (O/'103').exists()
    assert sha(STUDY) == STUDY_SHA
    study, plan = read(STUDY), read(DRAFT)
    assert study['n'] == 103 and study['code'] == 'B49'
    assert study['localReviewOnly'] and not study['humanApproved'] and not study['publicUseConfirmed']
    assert plan['status'] == 'draft'
    shots = source_cuts(plan, study)
    del plan['gameCandidates']
    plan.update(gameShots=shots, status='locked', trialComplete=True, priorPlanSha=study['plan'],
                contactStudy=STUDY_SHA)
    plan['notes'][-1] = '무음 원본의 세 구간을 PC 검수용으로 골랐다. 원속도에서 최종 길이와 표시 시간을 확인한다. 공개 사용은 미확인이다.'
    plan['notes'].append('화면에 표시되는 검정과 모형의 공기층 경계는 다르다. 고도 약 67 km에서 흰 원이 검게 보여도 공기 속 거리는 11.1 km다.')
    for idx, change in study['revisions'].items():
        row = plan['lines'][int(idx)-1]
        assert str(row['id']) == idx
        row.update(ko=change['ko'], en=change['en'])
    recordings = experiment(study)
    for i, test in enumerate(plan['experiments'], 1):
        assert test['shot'] == f'D{i}' and test['engine'] == 'Unity'
        note = study['guide']['observations'][test['shot']]
        test.update(pilot=note, result=note, engineVersion=inventory()['Unity']['version'],
                    recording='Yamyam103.SkyLab103.Run · 1080×1080',
                    settings='위·아래 각 1080×540. 가상 행성의 반지름은 600 km, 공기층 상단은 70 km다. 노출은 고정한다.')
    assert all(v['inputsFound'] for v in check(103, plan, inventory()))
    if recordings is None:
        return None
    proof, samples = recordings
    assert proof['inputs']['engine'] == inventory()['Unity']
    return plan, proof, samples, study


def digest(value):
    # Match series.store before writing anything, so conflicts remain untouched.
    return sha256((json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode()).hexdigest()


def documents(plan, proof, samples, study):
    details = dict(path=STEM+'.json', sha256=digest(proof))
    experiments = {v['shot']:dict(engine=v['engine'], observation=v['pilot'], matchesExplanation=True,
                                  capture=details, diagnostics=details) for v in plan['experiments']}
    bridge = dict(planSha=digest(plan), originalPilotPlan=study['plan'], experiments=experiments)
    extra = [dict(path=GUIDE.name+'/overview.png', sha256=study['guide']['sheet'],
                  title='모형 행성의 두 화면 · 375픽셀 폭 12장')]
    for key, shot in study['shots'].items():
        for kind, title in [('detail','중앙 확대'), ('wide','전체 화면'), ('review','모든 프레임')]:
            name = f'{key}-{kind}.jpg'
            extra.append(dict(path=LOG.parent.name+'/'+name, sha256=shot['sheets'][name],
                              title=key+' · '+title))
    trial = dict(n=103, plan=study['plan'], lockedPlan=bridge['planSha'], proof=details['path'],
                 sha256=details['sha256'], pilotSha=digest(bridge), samples=samples, extra=extra,
                 observation='수정 시험 촬영 193장의 색 검사 425곳이 일치했다. 폭 375픽셀 구성은 24장을 살폈다. 무음 게임 315프레임은 축소 표본과 색 기록으로 확인했다.',
                 remaining='원속도 재생, 음성 검수, 본촬영, 편집과 최종 검수 전이다.',
                 localOnly=True, humanApproved=False, fullFilm=False)
    return {ROOT/details['path']:proof, planpath(103):plan, ROOT/'pilot.json':bridge,
            P/'trials/103.json':trial}


def checked_documents():
    inputs = prepare()
    if inputs is None:
        return None
    docs = documents(*inputs)
    if ARCHIVE.exists() and sha(ARCHIVE) != sha(DRAFT):
        raise ValueError('Preserve the existing preflight draft')
    for path, value in docs.items():
        if path.exists() and sha(path) != digest(value):
            raise ValueError('Review the existing artifact '+str(path))
    return docs


def lock():
    docs = checked_documents()
    if docs is None:
        raise ValueError('Await the saved 375 px overview from the separate review job')
    # dashboard.samples reconciles the trial with the original bytes via this archive.
    if not ARCHIVE.exists():
        with ARCHIVE.open('xb') as f:
            f.write(DRAFT.read_bytes())
    assert sha(ARCHIVE) == sha(DRAFT) == docs[planpath(103)]['priorPlanSha']
    for path, value in docs.items():
        if not path.exists():
            store(path, value)
        assert sha(path) == digest(value)
    plan, locked = narrate.locked(103)
    assert locked == docs[ROOT/'pilot.json']['planSha']
    assert dashboard.samples(dict(draft=plan, sha256=locked))
    print('Narration plan', locked)


if __name__ == '__main__':
    if sys.argv[1:] == ['--lock']:
        lock()
    elif sys.argv[1:] in ([], ['--check']):
        pending = checked_documents() is None
        print('Checked 315 source frames, 193 pilot frames and 425 pixel probes.')
        print('Awaiting saved overview.' if pending else 'Overview verified. Ready to lock.')
    else:
        raise SystemExit('Choose --check or --lock')
