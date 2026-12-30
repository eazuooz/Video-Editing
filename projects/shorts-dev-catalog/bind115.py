"""Noita revision. Preview in memory. Only --lock may create the five new catalog files."""
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

import prep115 as prep
from prep115 import D, P, Q, R, document, require, sha

PLAN, PILOT, TRIAL = P/'plans/115.json', Q/'pilot.json', P/'trials/115.json'
HOME = D/'audio/115'
SAND, DROP = Q/'sand115-lesson-v2.json', Q/'drop115-lesson-v2.json'
RAW = {'sand': Q/'sand115-fa3ffe0e0414cb7a-check.json', 'drop': Q/'drop115-45fe601d7739c437-check.json'}
SAND_REVIEW = P/'trials/115-pilot-review-v1.json'
GUIDE = P/'trials/115-guide-review-v2.json'
DROP_REVIEW = P/'trials/115-drop-guides-review-v1.json'
SOURCE = P/'trials/115-revision-source-study-v1.json'
PREP = '60582e59a4600f38a498edcc1de70aac65a3cba7fe006be84c162c331e889e50'


def data(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+'\n').encode()


def signature(obj):
    return hashlib.sha256(data(obj)).hexdigest()


def local(path, root):
    require(path.resolve() == root.resolve()/path.relative_to(root), f'Unexpected redirect: {path.name}')
    return path


def free():
    prep.vacant()
    for path in (SAND, DROP, PILOT, TRIAL, PLAN):
        local(path, D if path.is_relative_to(D) else P)
        require(path.parent.is_dir() and not path.exists() and not path.is_symlink(), f'Inspect {path.name}')


def game_shots(draft, slots):
    result = {}
    for name, item in slots.items():
        source = draft['gameCandidates'][name]
        first, end = item['sourceF60']
        raw = document(Path(source['shotLog']))[0]
        a, b = first-raw['firstFrame'], end-raw['firstFrame']
        require(0 <= a < b <= len(raw['pts']) and raw['pts'][a:b] == list(range(first*256, end*256, 256)),
                'Check raw game sequence')
        cut = dict(window=name, sourceF60=[first, end], viewport=item['viewport'],
                   first=a, stop=b, start=first/60, end=end/60, frames=end-first,
                   pts=list(range(first*256, end*256, 256)), timeBase=[1, 15360])
        result[name] = dict(clip=item['clip'], sha256=item['recordedSha256'], start=cut['start'],
                            end=cut['end'], frames=cut['frames'], cuts=[cut], anchors=item['anchors'],
                            cues=source['cues'], credit=source['credit'], observation=source['observation'],
                            confirmed=True, localScopeChecked=True, sourceAudio=False, publicApproval=False)
    return result


def descriptor(name, report, assets, plan_sha):
    # The original diagnostics remain immutable. Each capture keeps its own frame namespace.
    return dict(n=115, role='pilot-binding', inputs=dict(plan=plan_sha, assets=assets),
                originalPlan=report.get('plan') or report['inputs']['plan'],
                diagnostics=dict(path=RAW[name].name, sha256=sha(RAW[name])),
                capture=report['capture'], frames=report['frames'], trace=report['trace'],
                guide='guide_drop115.py' if name == 'drop' else 'guide115_v2.py',
                sampledOnly=True, finalCapture=False, humanApproved=False, localReviewOnly=True)


def documents():
    """Proposed bytes only. A preview cannot be used as the on-disk lock."""
    free()
    candidate = prep.build()
    return _documents(candidate['draft'], candidate['gameSlots'], candidate['pilots'])


def _documents(draft, slots, mapping):
    require(__debug__ and sha(P/'prep115.py') == PREP, 'Review the preparation module')
    sand, drop = (document(path)[0] for path in RAW.values())
    review, guide, water = (document(path)[0] for path in (SAND_REVIEW, GUIDE, DROP_REVIEW))
    seen = {row['shot']: row['finding'] for row in review['observations']}
    require(review['disposition'] == 'hold-for-guide-corrections' and
            guide['resolved'] == ['D9-registration', 'D11-pending'] and
            water['status'] == 'assistant-sample-review-complete-sync-pending', 'Check pilot findings')
    seen['D9'], seen['D11'] = guide['observations'][1:]
    seen['D12'] = ' '.join(row['finding'] for row in water['observations'] if row['samples'][0] >= 41)
    require(set(mapping) == set(seen) and all(seen.values()), 'Missing pilot finding')
    plan = deepcopy(draft)
    del plan['gameCandidates']
    plan.update(status='locked', story=prep.PIN, scriptLocked=True, selected=True, pilotAccepted=True,
                approvedForNarration=True, trialComplete=True, sourceAudio=False, visualStudy=sha(SOURCE),
                gameShots=game_shots(draft, slots), otherClips=[slots['G3']['clip']],
                notes=[draft['limits'][-1], draft['limits'][-2],
                       '시험 시연에서만 이동 순서와 검사 수를 비교합니다. 게임 내부 수치는 추정하지 않습니다.'],
                constraints=draft['limits']+draft['production']['checks'], voiceTimed=False)
    for demo in plan['experiments']:
        key = demo['shot']
        demo.update(engineVersion=sand['inputs']['engine']['version'], pilot=seen[key],
                    recording='Drop115.cs' if key == 'D12' else 'SandLab115.cs',
                    settings='Unity · 9×11 검사판 · 0~60 눈금은 대사별 진행도')
    plan_sha = signature(plan)
    assets = sand['inputs']['assets']
    docs = {SAND: descriptor('sand', sand, assets, plan_sha), DROP: descriptor('drop', drop, assets, plan_sha)}
    tests = {}
    for key, link in mapping.items():
        descriptor_path = DROP if key == 'D12' else SAND
        desc = docs[descriptor_path]
        require(link['checkSha'] == desc['diagnostics']['sha256'], 'Mixed pilot reports')
        tests[key] = dict(engine='Unity', observation=seen[key], matchesExplanation=True,
                          capture=dict(path=descriptor_path.name, sha256=signature(desc)),
                          diagnostics=desc['diagnostics'], guide=desc['guide'], **link)
    bridge = dict(n=115, planSha=plan_sha, lessonSha=prep.PIN, experiments=tests,
                  localReviewOnly=True, humanApproved=False, finalCapture=False)
    extra = []
    def sample(path, title, digest):
        extra.append(dict(path=local(path, Q).relative_to(Q).as_posix(), title=title, sha256=digest))
    for path in ('ko-036-044.png', 'ko-045-053.png'):
        evidence = water['evidence']
        sample(Path(evidence['proof']).parent/path, '모래와 물 · '+path[3:10], evidence['sheets'][path])
    for name, source in draft['gameCandidates'].items():
        raw = document(Path(source['shotLog']))[0]
        sample(Path(source['shotLog']).parent/raw['detail'], name+' · 실제 화면', raw['detailSha'])
    trial = dict(n=115, plan=plan_sha, lockedPlan=plan_sha, pilotSha=signature(bridge),
                 proof=SAND.name, sha256=signature(docs[SAND]), dropProof=DROP.name, dropSha=signature(docs[DROP]),
                 samples={'00012.png': '문이 열린 뒤', '00033.png': '옆으로 흐른 물', '00168.png': '검사 종료'},
                 extra=extra, observation='같은 구멍을 지난 모래 한 알은 위에 남고 물 네 방울은 바닥에 모인다.',
                 remaining='새 녹음에서 결과를 말하는 순간과 화면을 맞춘 뒤 전체 재생과 청취를 확인한다.',
                 localOnly=True, humanApproved=False, fullFilm=False)
    return {**docs, PILOT: bridge, TRIAL: trial, PLAN: plan}


def inspect_locked():
    """For the separate voice worker. No lock creation, lease or media scan."""
    draft, docs, pins = prep.inputs()
    prep.reference(draft, docs)
    expected = _documents(draft, prep.games(draft, docs, pins), prep.pilots(draft, docs, pins))
    for path, obj in expected.items():
        local(path, D if path.is_relative_to(D) else P)
        require(sha(path) == signature(obj), f'Different lock component: {path.name}')
    return dict(n=115, planSha=signature(expected[PLAN]), pilotSha=signature(expected[PILOT]),
                trial=signature(expected[TRIAL]), rawPilots={key: pins[path] for key, path in RAW.items()},
                story=prep.PIN, channel=prep.voice_profile(), scenes=prep.paragraphs(draft))


def _inventory():
    """Return each file once, using only the immutable lesson and trial evidence."""
    sand, drop = (document(path)[0] for path in RAW.values())
    lead = document(P/'trials/115-lead.json')[0]
    require(lead['fullAudioReviewedByAssistant'] and lead['code'] == 'B66', 'Check whole reference')
    files = {Path(k): v for k, v in lead['hashes'].items()}
    study = document(SOURCE)[0]
    for project in (P, prep.catalog.SIBLING):
        for other in (project/'plans').glob('*.json'):
            if other.stem != '115':
                text = other.read_text(encoding='utf-8-sig')
                require(not any(clip in text for clip in study['sources']), f'Check shared source: {other.stem}')
    files.update({R/k: v for k, v in study['inputsSha256'].items()})
    for clip, src in study['sources'].items():
        files[D/'game'/clip/'game.mp4'] = src['sourceShaRecorded']
    for name, report in (('sand', sand), ('drop', drop)):
        folder = local(Path(report['capture']), D)
        require(sorted(p.name for p in folder.glob('*.png')) == sorted(report['frames']), 'Pilot inventory')
        files.update({local(folder/k, D): v for k, v in report['frames'].items()})
        files[folder/'trace.jsonl'] = report['trace']
        files[folder/'prop.json'] = report['prop']
        files[folder.with_suffix('.jsonl')] = report['inputs']['score']
        files[folder.with_suffix('.txt')] = report['inputs']['settings']
        attempt = Q/(folder.name+'-attempt.json')
        if name == 'sand':
            prior = document(SAND_REVIEW)[0]['evidence']['inputsByBasename']
            require(document(attempt)[0] == report['inputs'], 'Sand launch changed')
            files[attempt] = prior[attempt.name]
            files[folder/'done.txt'] = prior['done.txt']
            files[P/'pilot115.py'] = report['inputs']['driver']
            files.update({P/k: v for k, v in report['inputs']['support'].items()})
            files.update({P/(k+'.txt'): v for k, v in report['inputs']['unity'].items()})
            files.update({Q/k: v for k, v in report['sheets'].items()})
        else:
            job, key = document(attempt)
            child_path = Q/(folder.name+'-child.json')
            child, stamp = document(child_path)
            require(child['launch'] == key == drop['attempt'] and stamp == drop['childRecord'] and
                    drop['verifiedChildExited'] and job['shots'] == ['D12'] and job['count'] == 54 and
                    job['engine'] == sand['inputs']['engine'] and job['shader'] == sand['inputs']['shader'] and
                    job['code']['Drop115.cs'] == drop['inputs']['source'] and
                    dict(zip([job['asset'], job['asset']+'.meta'], job['assetSha'], strict=True)) ==
                    sand['inputs']['assets'], 'Check D12 child, inputs or assets')
            files[attempt], files[child_path], files[folder/'done.txt'] = key, stamp, drop['done']
    files[R/'unity/VideoEditing/Assets/Editor/DevSpatial.shader'] = sand['inputs']['shader']
    files[Path('C:/Windows/Fonts/malgunbd.ttf')] = sand['inputs']['font']
    guide = document(GUIDE)[0]
    files[P/'recheck115.py'] = guide['driver']
    files.update({(Q.parent/guide['report']).parent/k: v for k, v in guide['sheetHashes'].items()})
    ref = document(DROP_REVIEW)[0]['evidence']
    files.update({Path(ref['proof']).parent/k: v for k, v in ref['sheets'].items()})
    files.update({P/k: v for k, v in document(Path(ref['proof']))[0]['pins'].items()})
    return files, child


@contextmanager
def _exclusive():
    from series import disk, guard, reserve
    from revision_windows import active
    from production_scope import excluded, production_order
    disk()
    status = document(prep.catalog.STATUS)[0]
    require(__debug__ and len(excluded()) == 7 and 115 in status['remaining'] == production_order(status['newReady']),
            'Review queue order')
    g = guard()
    work = D/'work'
    require(not g.LEASE.exists() and not any(work.glob('*worker.json')) and not any(work.glob('*-wait.json'))
            and not (work/'remaining98.stop').exists() and not g.busy_reason(), 'Resource or job active')
    with reserve('115-local-source-verification'):
        active(g)
        yield g, lambda: active(g)


def _check_media(g, active):
    from series import sha as stream_sha
    files, child = _inventory()
    require(not g.alive({'pid': child['pid'], 'createTime': child['created']}), 'D12 child still active')
    for index, (file, key) in enumerate(files.items()):
        if index % 64 == 0 or file.suffix == '.mp4':
            active()
        require(stream_sha(file) == key, f'Recheck {file.name}')
    import drop115
    package = drop115.prepare()
    require({k: hashlib.sha256(package[k].encode()).hexdigest() for k in ('settings', 'source', 'score')}
            == document(RAW['drop'])[0]['inputs'], 'D12 generated source changed')
    active()


def verify_locked():
    """Call explicitly before claiming the voice lease. Always use the production wrapper."""
    before = inspect_locked()
    with _exclusive() as (g, active):
        _check_media(g, active)
        require(inspect_locked() == before, 'Changed lock during verification')
    return before


def save(driver, plan_sha, pilot_sha):
    import decisions
    expected = documents()
    require(driver == sha(Path(__file__)) and plan_sha == signature(expected[PLAN]) and
            pilot_sha == signature(expected[PILOT]), 'Preview changed')
    with _exclusive() as (g, active):
        _check_media(g, active)
        require(all(r['inputsFound'] for r in decisions.check(115, expected[PLAN], decisions.inventory())),
                'Review engine choice')
        require(driver == sha(Path(__file__)) and expected == documents(), 'Recheck proposal')
        free()
        active()
        # Commit marker last. A partial set requires inspection, never overwrite it.
        for path, obj in expected.items():
            with path.open('xb') as file:
                file.write(data(obj))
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
