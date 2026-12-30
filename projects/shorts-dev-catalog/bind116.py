"""Ghost of Tsushima 116. Only --lock may commit the five new catalog files."""
from contextlib import contextmanager
from copy import deepcopy
import hashlib
from itertools import groupby
from pathlib import Path
import re
import sys

import capture116 as capture
import prep116 as prep
import sibling_manifest as catalog
from bind115 import data, signature, local
from prep115 import voice_profile, signature as compact
from sibling_manifest import document, require
from series import D, P, R, W, sha

PLAN, Q, HOME = capture.PLAN, capture.PROOF, D/'audio/116'
PILOT, TRIAL = Q/'pilot.json', P/'trials/116.json'
PIN = capture.PIN
SOURCE = P/'trials/116-revision-source-study-v1.json'
GUIDE = P/'trials/116-field-guides-review-v2.json'
RAW = {'v1': Q/'reed116-c4dfdcf7e79f73af-check.json', 'v2': Q/(capture.PILOT+'-check.json')}
LINK = {'v1': Q/'reed116-lesson-v3.json', 'v2': Q/'field116-lesson-v3.json'}
WINDOWS = {'G1': [200412, 200649], 'G2': [206249, 206412], 'G3': [199254, 199459]}
SOURCES = [
    ('https://blog.playstation.com/2021/01/12/how-stunning-visual-effects-bring-ghost-of-tsushima-to-life/', [44]),
    ('https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-7-rendering-countless-blades-waving-grass', [30, 31, 32, 33]),
    ('https://docs.unity3d.com/6000.0/Documentation/Manual/LevelOfDetail.html', [37, 38, 39]),
    ('https://docs.unity3d.com/6000.0/Documentation/ScriptReference/GeometryUtility.TestPlanesAABB.html', [40, 41, 42, 43])]


def free():
    for path in (*LINK.values(), PILOT, TRIAL, PLAN, HOME, D/'output/116', P/'delivery/116.json'):
        local(path, D if path.is_relative_to(D) else P)
        require(path.parent.is_dir() and not path.exists() and not path.is_symlink(), f'Inspect {path}')
    require(not any(Q.glob('voice-*.json')), 'Existing voice evidence')


def scope(draft):
    capture.scope(draft)
    require(D == Path('D:/YamyamProduction/shorts-dev-catalog/v1') and
            D.resolve(strict=True) == Path('E:/YamyamProduction/shorts-dev-catalog/v1') and
            W.resolve() == D.resolve()/'work' and Q.resolve() == D.resolve()/'review/116',
            'Check catalog junction or revision directory')
    entries, old, claims, records, pending = catalog.scope()
    require(len(old) == 7 and 116 in pending and entries[116]['refs'] == ['B67'] and
            116 in records and claims[116]['state'] == 'local-final-review', 'Review catalog and sibling')
    ctl = document(R/'shared/publishing/video-production-control.json')[0]
    policy = ctl['scriptDemoEngineChoice']
    require(__debug__ and document(P/'project.json')[0]['slug'] == P.name == 'shorts-dev-catalog' and
            ctl['shortsReferenceGameSwapPolicy']['upgrade']['id'] == 'shorts-reference-upgrade-v1' and
            draft['policy'] == policy['id'] == 'script-demo-engine-choice-v1' and
            policy['candidates'] == ['Unity', 'Unreal'] and policy['actualGameplaySeparate'] and
            policy['pilotBeforeFullCapture'] and not policy['automaticApproval'], 'Review production policy')
    require(sha(P/'prep116.py') == 'a481167932fbcd72b558323e9adcb72aed9a05535b67976d9d233d1eb8ce2e45' and
            sha(P/'capture116.py') == '421ee33e26f1b248daa9a37ad8033eacb0b39f88ee9df83cf0398ca8e0bef3f1',
            'Review motion or capture interface')
    for path, pin in draft['inputsSha256'].items():
        if Path(path).suffix in ('.json', '.py', '.txt', '.jsonl'):
            require(sha(R/path) == pin, f'Changed 116 input: {path}')
    record, pin = document(catalog.SIBLING/'records/116.json')
    edit = document(catalog.ROOT/'work/116/edit.json')[0]
    require(pin == 'a472e698fc6fbf966a16c702910be7f3565b75fe22eda1e3070ed9c2d9d20ffe' and
            record['planSha'] == edit['planSha'] == sha(catalog.SIBLING/'plans/116.json') and
            record['shots'] == edit['shots'], 'Sibling 116 changed')
    local(HOME, D)


def sources(draft):
    lead, key = document(P/'trials/116-lead.json')
    base = document(P/'queue.json')[0]['sources']['B67']
    checkpoint = document(P/'reference-checkpoint.json')[0]['items']['B67']
    survey, pin = document(Q/'reference-survey.json')
    ref, measured = draft['reference'], survey['B67']
    transcript, asr = document(Q.parent/'reference/asr/B67.json')
    require(key == 'f29984b5c4ad7da3ee3585a5ad91b88ea449b53998dab5c84f93e4baa60c696d' and
            lead['fullAudioReviewedByAssistant'] and lead['referenceStudy']['survey'] == pin and
            measured == lead['referenceStudy']['sources'] and base['url'] == ref['url'] and
            measured['source'] == base['combinedSha'] == ref['videoRecordSha'] and
            transcript['audio_sha256'] == checkpoint['audio'] == measured['audio'] and
            asr == measured['transcript'] == checkpoint['asr'] and len(measured['times']) == ref['samples'] == 64 and
            len(transcript['words']) == ref['words'] == checkpoint['words'] == 73 and
            len(draft['refmap']['B67']) == len(ref['coverage']) == 10, 'Check B67 study')
    require([(s['url'], s['cues']) for s in draft['sources']] == SOURCES and
            draft['docs'] == [k for k, _ in SOURCES] and draft['sources'][1]['section'] == '7.4.3' and
            'Matt Vainio' in draft['sources'][0]['author'] and draft['lines'][43]['shot'] == 'D11',
            'Recheck developer attribution versus teaching examples')
    return measured


def paragraphs(draft):
    require(draft['n'] == 116 and draft['code'] == 'B67' and draft['version'] == 3 and
            draft['game'] in draft['title'].split('#')[0] and 'Ghost of Tsushima' in draft['titleEn'].split('#')[0]
            and draft['title'].count('#') == draft['titleEn'].count('#') == 5, 'Check titles')
    if draft.get('status') == 'locked':
        original = capture.lesson()
        capture.compatible(original, draft)
        anchors = prep.anchors(original)
        require(draft['anchors'] == anchors, 'Changed narration targets')
    else:
        anchors = prep.anchors(draft)
    require(len(anchors) == 51 and draft['lines'][11]['ko'] == '이번엔 다 같이 움직여요.', 'Use revision 3')
    scenes = []
    for i, (shot, group) in enumerate(groupby(draft['lines'], key=lambda x: x['shot']), 1):
        cues = list(group)
        for cue in cues:
            require(re.fullmatch('[가-힣 .,!?…·“”‘’]+', cue['ko']) and re.search('[A-Za-z]', cue['en']),
                    f"Check narration and translation {cue['id']}")
        text = ' '.join(row['ko'].strip() for row in cues)
        scenes.append(dict(id=f's{i:02}', shot=shot, text=text, cues=cues, textSha=hashlib.sha256(text.encode()).hexdigest()))
    require(len(scenes) == len({s['shot'] for s in scenes}) == 16, 'Check scene order')
    return scenes


def games(draft):
    clip = draft['clip']
    spec = draft['gameSource']
    study = document(SOURCE)[0]
    src = study['sources'][clip]
    root = D/'game'/clip
    ev, evidence = document(root/'evidence.json')
    log, pin = document(local(Path(src['frameLog']), Q))
    stream, = ev['probe']['streams']
    file = local(root/'game.mp4', D)
    require(clip == spec['id'] == ev['id'] == log['clip'] == 't2t-ZSt5LYY' and
            file == Path(src['file']) == Path(spec['file']) == root/ev['name'] and file.stat().st_size == 2274706844 and
            pin == src['frameLogSha'] and evidence == spec['evidenceSha'] == log['evidence'] and
            log['source'] == ev['sha256'] == spec['videoRecordSha'] == src['sourceShaRecorded'] and
            log['sourceRehashed'] and log['decoded'] and src['shotsSha'] == log['shotsSha'] == compact(log['shots']) and
            (stream['width'], stream['height'], stream['avg_frame_rate']) == (1920, 1080, '60/1'), 'Game evidence')
    require(all(x['localReviewOnly'] and not x['publicUseConfirmed'] for x in (spec, src, study, ev, log)) and
            all(not x['sourceAudio'] for x in (spec, src, log)) and spec['silentVideoOnly'] and ev['silentVideoOnly'] and
            ev['license'] == spec['licenseRecord'] == 'Creative Commons Attribution license (reuse allowed)' and
            log['credit'] == src['credit'] == {k: ev[k] for k in ('author', 'title', 'license', 'url')} and
            all(ev[k] == spec[k] for k in ('author', 'url', 'title')), 'Recheck local footage scope')
    clock = log['clock']
    require(clock['timeBase'] == [1, 15360] and clock['intervals'] == [[256, clock['packetCount']-1]]
            and not clock['repeatedPts'] and set(draft['gameCandidates']) == set(WINDOWS), 'Source clock')
    result = {}
    for name, (start, stop) in WINDOWS.items():
        cue, phrase = prep.GAMES[name]
        g, note = draft['gameCandidates'][name], study['shots'][name]
        raw, proposal = log['shots'][name], note['proposal']
        a, b = g['span']
        pts = list(range(start*256, stop*256, 256))
        lo, hi = g['cueImpact'][0]['windowF60']
        require(raw == document(local(Path(note['shotLog']), Q))[0] and raw['viewport'] == note['viewport'] == g['viewport']
                and raw['cues'] == g['cues'] == [cue] and g['cueImpact'] == note['cueImpact'] and
                g['sourceFrames60'] == proposal['sourceF60'] == [start, stop] and g['span'] == proposal['logIndices'] and
                raw['pts'][a:b] == pts and g['pts'] == proposal['pts'] == [start*256, stop*256] and
                g['anchorSourceFrame'] == proposal['anchorSourceFrame'] == raw['firstFrame']+g['anchor'] and
                start <= lo <= g['anchorSourceFrame'] < hi <= stop and stop/60 <= float(ev['probe']['format']['duration']),
                f'{name} source timing')
        for key, field in [('fullFrameHashes', 'fullHashesListSha'), ('pixels', 'cropHashesListSha')]:
            require(compact(raw[key][a:b]) == g[field] == proposal[field], f'{name} {field}')
        cut = dict(window=name, first=a, stop=b, sourceF60=[start, stop], start=start/60, end=stop/60,
                   viewport=g['viewport'], pts=pts, timeBase=[1, 15360], frames=stop-start)
        anchor = dict(id=cue, spokenKo=phrase, sourceF60=[lo, hi], sourceFrame=g['anchorSourceFrame'])
        result[name] = dict(clip=clip, sha256=ev['sha256'], start=start/60, end=stop/60, frames=stop-start, cuts=[cut],
                            anchors=[anchor], cues=[cue], observation=g['observe'], limits=g['limits'], hold=g['hold'],
                            credit=log['credit'], confirmed=True, localScopeChecked=True, sourceAudio=False, publicApproval=False)
    return result


def _documents():
    draft = capture.lesson()
    scope(draft)
    sources(draft)
    paragraphs(draft)
    _, reports = prep.evidence()
    old, fresh = reports['v1'], reports['v2']
    guide = document(GUIDE)[0]
    proof = document(D/guide['proof'])[0]
    require(guide['selectedForPilot'] and not guide['pixelFlags'] and fresh['ok'] and fresh['traceCompared']
            and fresh['verifiedChildExited'] and proof['trial'] == guide['check'] == sha(RAW['v2'])
            and proof['guide'] == guide['guide'] == sha(P/'guide116_v2.py')
            and [guide['frames'], guide['views'], guide['vertices']] == [37, 74, 38884], 'Changed pilot review')
    assets = old['inputs']['assets']
    require(set(assets) == set(draft['assetSelection']['inputs']) and all(sha(R/k) == v for k, v in assets.items())
            and old['inputs']['engine'] == capture.decisions.inventory()['Unity'], 'Asset or engine changed')
    plan = deepcopy(draft)
    del plan['gameCandidates']
    plan.update(status='locked', scriptLocked=True, approvedForNarration=True, selected=True, pilotAccepted=True,
                trialComplete=True, story=PIN, sourceAudio=False, gameShots=games(draft), anchors=prep.anchors(draft),
                sourceUse='제작진의 두 무늬 설명은 44번에만 적용한다. 시간차와 정점 수, 거리별 처리와 깃발은 자체 시연이다.',
                constraints=[draft['scope'], draft['gameWindowPolicy']['assembly'], *draft['checks']])
    # Preserve the draft's pilot details, but never label the earlier guide review as the new bridge.
    plan['guideReviewSha'] = plan.pop('pilotSha')
    for demo in plan['experiments']:
        demo.update(engineVersion=old['inputs']['engine']['version'], recording='ReedLab116V2.cs',
                    settings='Unity · 시연 눈금 60Hz · 촬영 근거와 실제 발화 시각을 따로 확인한다')
    capture.compatible(draft, plan)
    plan_sha = signature(plan)
    docs = {}
    for name, raw in reports.items():
        folder = local(Path(raw['capture']), W)
        require(folder.name+'-check.json' == RAW[name].name and not raw['finalCapture'], 'Wrong trial')
        docs[LINK[name]] = dict(n=116, role='pilot-binding', capture=raw['capture'], frames=raw['frames'],
            inputs=dict(plan=plan_sha, assets=assets), trace=raw['trace'], readback=raw['readback'],
            originalPlan=raw.get('plan') or raw['inputs']['plan'], guide='guide116_v2.py',
            diagnostics=dict(path=RAW[name].name, sha256=sha(RAW[name])),
            sampledOnly=True, finalCapture=False, humanApproved=False, localReviewOnly=True)
    tests = {}
    counts = {'v1': 0, 'v2': 0}
    for demo in plan['experiments']:
        shot, pilot = demo['shot'], demo['pilot']
        name = 'v2' if shot in prep.model.CHANGES else 'v1'
        require(pilot['note'].strip() and (name != 'v2' or pilot['note'] == guide['notes'][shot]), 'Pilot observation')
        for tick, i in pilot['keys']:
            link = prep.guide.resolve(shot, tick)
            require(link and (link['source'], link['trial'], link['frame']) == (name, pilot['trial'], i),
                    'Pilot key mismatch')
            prep.sample(prep.model.packet(shot, tick), link, reports[name])
            counts[name] += 1
        path = LINK[name]
        tests[shot] = dict(engine='Unity', observation=pilot['note'], matchesExplanation=True, guide='guide116_v2.py',
                           capture=dict(path=path.name, sha256=signature(docs[path])),
                           diagnostics=docs[path]['diagnostics'], cues=demo['cues'], keys=pilot['keys'])
    require(counts == {'v1': 15, 'v2': 37} and list(tests) == list(prep.CUES), 'Unmapped pilot evidence')
    bridge = dict(n=116, planSha=plan_sha, lessonSha=PIN, experiments=tests, measuredKeys=counts,
                  localReviewOnly=True, humanApproved=False, finalCapture=False)
    extra = []
    for name in guide['reviewedSheets']:
        path = local((D/guide['proof']).parent/name, Q)
        extra.append(dict(path=path.relative_to(Q).as_posix(), title='시연 표본 · '+name, sha256=proof['sheets'][name]))
    for name, shot in document(SOURCE)[0]['shots'].items():
        path = local(Path(shot['shotLog']), Q)
        detail = document(path)[0]
        extra.append(dict(path=(path.parent/detail['detail']).relative_to(Q).as_posix(),
                          title=name+' · 실제 화면', sha256=detail['detailSha']))
    trial = dict(n=116, plan=plan_sha, lockedPlan=plan_sha, pilotSha=signature(bridge),
                 proof=LINK['v1'].name, sha256=signature(docs[LINK['v1']]),
                 revisedProof=LINK['v2'].name, revisedSha=signature(docs[LINK['v2']]),
                 samples={'00073.png':'뿌리도 함께 이동', '00084.png':'뿌리 고정', '00187.png':'경계에 걸친 구역',
                          '00188.png':'시야를 벗어난 구역'}, extra=extra,
                 observation='고리를 고정한 뒤 가장 깊이 휘는 자리가 이동하는 과정을 비교한다.',
                 remaining='시연의 1초와 반 초, 경계 전환과 방향 전환 시점을 실제 발화에 맞춘다.',
                 localOnly=True, humanApproved=False, fullFilm=False)
    return {**docs, PILOT: bridge, TRIAL: trial, PLAN: plan}


def documents():
    free()
    return _documents()


def inspect_locked():
    expected = _documents()
    for path, obj in expected.items():
        local(path, D if path.is_relative_to(D) else P)
        require(sha(path) == signature(obj), f'Changed lock component: {path.name}')
    return dict(n=116, planSha=signature(expected[PLAN]), pilotSha=signature(expected[PILOT]),
                trial=signature(expected[TRIAL]), rawPilots={k: sha(p) for k, p in RAW.items()},
                story=PIN, channel=voice_profile(), scenes=paragraphs(expected[PLAN]))


def _inventory():
    draft = capture.lesson()
    measured = sources(draft)
    files = {R/k: v for k, v in draft['inputsSha256'].items()}
    files[Path(draft['gameSource']['file'])] = draft['gameSource']['videoRecordSha']
    files[D.parents[1]/'shorts-game-dev-catalog/v1/work/B67.analysis.mp4'] = measured['source']
    files[Q.parent/'reference/chunks/B67-scene.wav'] = measured['audio']
    files[Q/'ref-B67-64.jpg'] = measured['sheet']
    for project in (P, catalog.SIBLING):
        for path in (project/'plans').glob('*.json'):
            if path.stem != '116':
                require(draft['clip'] not in path.read_text(encoding='utf-8-sig'), 'Repeated game source')
    _, reports = prep.evidence()
    cfg = reports['v1']['inputs']
    for name, raw in reports.items():
        folder = local(Path(raw['capture']), W)
        require(sorted(p.name for p in folder.glob('*.png')) == sorted(raw['frames']), 'Pilot inventory')
        for k, v in raw['frames'].items():
            files[local(folder/k, W)] = v
        files[folder/'trace.jsonl'] = raw['trace']
        files[folder/'corners.f32'] = raw['readback']
        files[folder/'prop.json'] = raw['prop']
        require((folder/'corners.f32').stat().st_size == 16*raw['vertices'], 'Vertex buffer size')
        attempt = Q/(folder.name+'-attempt.json')
        job, key = document(attempt)
        files[attempt] = key
        if name == 'v1':
            require(job == cfg and key == '979647b6567a70f1731c0a16fa463d89b60b0377c8765ceda4517c7cf1ffade9',
                    'Legacy trial changed')
            settings = {'.txt': cfg['settings'], '.jsonl': cfg['score'], '.f32': cfg['wind']}
            files[folder/'done.txt'] = '49f543c4257d7994ad21ed9af64a0b24734477b143535410d88585a70f8a95e7'
            files.update({Q/k: v for k, v in raw['sheets'].items()})
            files.update({P/k: v for k, v in cfg['support'].items()})
            files.update({P/(k+'.txt'): v for k, v in cfg['unity'].items()})
            files[P/'pilot116.py'] = cfg['driver']
            files[Path('C:/Windows/Fonts/malgunbd.ttf')] = cfg['font']
        else:
            child_path = Q/(folder.name+'-child.json')
            child, stamp = document(child_path)
            require(job['settings'] == raw['inputs'] and job['engine'] == cfg['engine'] and
                    job['plan'] == raw['plan'] == draft['draftSha'] and job['shots'] == list(prep.model.CHANGES)
                    and job['entry'] == list(capture.ENTRY) and job['shader'] == cfg['shader'] and
                    dict(zip([job['asset'], job['asset']+'.meta'], job['assetSha'], strict=True)) == cfg['assets'] and
                    key == child['launch'] == raw['attempt'] and stamp == raw['childRecord'] and
                    raw['verifiedChildExited'] and raw['traceCount'] == 74, 'Recheck revised child or trial')
            settings = job['settings']
            files[child_path], files[folder/'done.txt'] = stamp, raw['done']
            files[P/'check_field116_v2.py'] = raw['verifier']
            files.update({P/k: v for k, v in job['sources'].items()})
            files.update({P/(k+'.txt'): v for k, v in job['code'].items()})
        files.update({folder.with_suffix(ext): v for ext, v in settings.items()})
    proof = D/document(GUIDE)[0]['proof']
    files.update({proof.parent/k: v for k, v in document(proof)[0]['sheets'].items()})
    files[R/'unity/VideoEditing/Assets/Editor/DevSpatial.shader'] = cfg['shader']
    return files, child



@contextmanager
def _exclusive():
    from production_scope import excluded, production_order
    from series import disk, guard, reserve
    disk()
    status = document(catalog.STATUS)[0]
    require(__debug__ and len(excluded()) == 7 and 116 in status['remaining'] == production_order(status['newReady']),
            'Review queue order')
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not any(W.glob('*-wait.json'))
            and not (W/'remaining98.stop').exists() and not g.busy_reason(), 'Resource or job active')
    with reserve('116-local-source-verification'):
        owner = document(W/'worker.json')[0]
        capture.ready(g, owner)
        yield g, lambda: capture.ready(g, owner)


def _check_media(g, active):
    files, child = _inventory()
    require(not g.alive(dict(pid=child['pid'], createTime=child['created'])), 'Field child active')
    for i, (path, pin) in enumerate(files.items()):
        if i % 64 == 0 or path.suffix == '.mp4':
            active()
        require(sha(path) == pin, f'Check {path.name}')
    active()


def verify_locked():
    """Verify hashes before claiming the VoxCPM2 worker. Never nest leases."""
    before = inspect_locked()
    with _exclusive() as (g, active):
        _check_media(g, active)
        require(inspect_locked() == before, 'Changed lock during verification')
    return before


def save(driver, plan_sha, pilot_sha):
    expected = documents()
    require(sha(Path(__file__)) == driver and signature(expected[PLAN]) == plan_sha and
            signature(expected[PILOT]) == pilot_sha, 'Preview changed')
    with _exclusive() as (g, active):
        _check_media(g, active)
        env = capture.decisions.inventory()
        require(all(r['inputsFound'] for r in capture.decisions.check(116, expected[PLAN], env)), 'Check assets')
        require(driver == sha(Path(__file__)) and expected == documents(), 'Recheck proposal')
        free()
        active()
        for path, obj in expected.items():
            with path.open('xb') as f:
                f.write(data(obj))
            require(sha(path) == signature(obj), 'Incomplete lock component')
        return inspect_locked()


if __name__ == '__main__':
    if not sys.argv[1:]:
        docs = documents()
        print('Proposed only', sha(Path(__file__)), signature(docs[PLAN]), signature(docs[PILOT]))
    elif len(sys.argv) == 5 and sys.argv[1] == '--lock':
        print('Local script locked', save(*sys.argv[2:])['planSha'])
    else:
        raise SystemExit('Preview, then --lock <driver SHA> <plan SHA> <pilot SHA>')
