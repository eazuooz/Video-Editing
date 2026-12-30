"""Prepare revised reed geometry on CPU. No writes without --capture KEY.

prepare() -> (key, config, Unity source bytes, settings bytes).
layout() -> requested pose pairs, reusable pilot records, and a per-shot
local tick index. For display, keep the original tick and use its own guide.
This adaptation uses the already-installed V2 editor and does not stage code.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

import check_field116_v2 as checks
import decisions
import field116_v2 as model
import prep116
import revision_pilots as native
from revision_pilots import digest, require, windows
from series import D, P, Q, O, R, W, read, sha, guard, reserve, disk

DRAFT = P/'drafts/116-lesson-v3.json'
PIN = '1b93a989d5e88f7842b8a49639872e8d8a29d8d43516efe5337d9b28b90c0adf'
PLAN = P/'plans/116.json'
PROOF = Q/'116'
PILOT = 'field116-v2-bc2a77a64f90abda'
ENTRY = ('field116-v2', 'REED116_V2_KEY', 'Yamyam116V2.ReedLab116V2.Run')


def encoded(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(',', ':')).encode()


def lesson():
    require(__debug__ and sha(DRAFT) == PIN, 'Recheck lesson or optimized interpreter')
    old = json.loads(prep116.read(P/'drafts/116-lesson-v2.json', prep116.LESSON))
    current = read(DRAFT)
    old['lines'][11].update(ko='이번엔 다 같이 움직여요.', en='Now they all move together.')
    require(current['lessonSourceSha'] == prep116.LESSON and current['lines'] == old['lines']
            and current['experiments'] == old['experiments'] and current['gameCandidates'] == old['gameCandidates']
            and not current['scriptLocked'] and current['localReviewOnly']
            and len(prep116.anchors(current)) == 51, 'Check cue 12 and unchanged motion')
    return current


def compatible(spec, plan):
    """Only narration and the actual experiment assignments affect these poses."""
    fields = ('n', 'game', 'lines', 'assetSelection')
    def assignments(d):
        return [[e[k] for k in ('shot', 'cues', 'engine', 'project', 'assets')] for e in d['experiments']]
    require(plan.get('status') == 'locked' and all(plan[k] == spec[k] for k in fields)
            and plan.get('code', spec['code']) == spec['code'] and set(plan['refmap']) == set(spec['refmap'])
            and assignments(spec) == assignments(plan), 'Review changed production plan')
    if 'gameShots' in plan:
        require(set(plan['gameShots']) == set(spec['gameCandidates']) and all(
            z['clip'] == spec['clip'] for z in plan['gameShots'].values()), 'Different game source')


def scope(spec):
    require(sha(P/'queue.json') == windows.QUEUE and 116 in read(O/'status.json')['remaining']
            and 116 not in native.excluded() and not (P/'delivery/116.json').exists()
            and not (O/'116').exists(), 'Recheck registration and episode scope')
    if PLAN.exists():
        compatible(spec, read(PLAN))
    require(sha(windows.REVIEW) == spec['inputsSha256']['projects/shorts-dev-catalog/trials/'+windows.REVIEW.name]
            and sha(D/'game'/spec['clip']/'evidence.json') == spec['gameSource']['evidenceSha']
            and sha(P/'trials/116-revision-source-study-v1.json') == spec['gameReview'],
            'Changed lesson evidence')


def native_key(row):
    # Pair speed and direction affect the shift and the later overlay, never
    # the geometry at equal shift. All three use V2 gold rings. V1 used mint.
    if row['shot'] == 'D5':
        require(row['view'] == 9, 'Unexpected fast camera')
        row = dict(row, shot='D4', view=8)
    # Identical full-patch states at joins have matching pilot PNG hashes.
    if row['field']:
        require(row['view'] in (11, 12, 13), 'Unexpected plot camera')
        row = dict(row, shot='D9', view=12)
    return prep116.pose_key(row)


def layout():
    """Ordered map over all 1515 local ticks. No media access or final timing."""
    report = prep116.plan()
    groups = {}
    bindings = {}
    for s, keys in report['bindings'].items():
        route = bindings[s] = []
        for tick, key in enumerate(keys):
            row = model.packet(s, tick)
            require(prep116.pose_key(row) == key, 'Changed pose')
            k = native_key(row)
            group = groups.setdefault(k, dict(input=[s, tick], samples={}))
            if key not in group['samples']:
                item = report['poses'][key]
                group['samples'][key] = [
                    z for z in item['selected']+item['extra']
                    if z['source'] == 'v2' or row['field']]
            route.append(k)

    requested, reuse, index = [], [], {}
    for k, group in groups.items():
        samples = [r for records in group['samples'].values() for r in records]
        if samples:
            require(len({z['pngSha'] for z in samples}) == 1, 'Pilot mismatch at a field join')
            # Prefer V2 over matching V1 pixels. Native primary and map share one file.
            best = next((x for x in samples if x['source'] == 'v2'), samples[0])
            index[k] = dict(source='pilot', frame=len(reuse))
            reuse.append(best)
        else:
            index[k] = dict(source='new', frame=len(requested))
            requested.append(group['input'])
    require(len(groups) == 1183 and len(reuse) == 42 and len(requested) == 1141,
            'Recheck distinct native positions')
    return dict(requested=requested, reuse=reuse,
                bindings={s:[index[k] for k in keys] for s, keys in bindings.items()})


def pilot_files(items, *, verify):
    """Stat only during preparation. Rehash bytes before accepting any pilot PNG."""
    for item in items:
        trial = W/(PILOT if item['source'] == 'v2' else 'reed116-c4dfdcf7e79f73af')
        image = trial/f"{item['frame']:05d}.png"
        require(item['trial'] == trial.name and image.is_file() and image.stat().st_size > 0
                and image.resolve() == D.resolve()/'work'/trial.name/image.name, 'Pilot path changed')
        if verify:
            require(sha(image) == item['pngSha'], 'Revisit changed pilot PNG')


def prepare():
    spec = lesson()
    scope(spec)
    env = decisions.inventory()
    demos = decisions.check(116, spec, env)
    prop, meta = spec['assetSelection']['inputs']
    require(spec['assetSelection']['active'] == [prop] and meta == prop+'.meta'
            and len(demos) == 13 and all(r['inputsFound'] and r['engine'] == 'Unity'
            and prop in r['assets'] for r in demos) and env['Unity']['version'] == '6000.6.0f1',
            'Recheck Unity and project library')
    require((sha(R/prop), sha(R/meta)) == native.PROPS[116] and sha(native.EDITOR/'DevSpatial.shader') == native.SHADER
            and native.ENTRY[116] == ENTRY and native.PROJECT == R/'unity/VideoEditing', 'Changed asset or entry')
    code, settings, libs, _ = native.inputs(116, spec, Path(prop).relative_to(decisions.unity).as_posix())
    installed = {}
    for name, raw in code.items():
        file = native.EDITOR/name
        require(file.resolve(strict=True) == native.EDITOR.resolve()/name
                and sha(file) == digest(raw), 'V2 editor sources must already match')
        installed[name] = digest(raw)
    require(digest(settings['.f32']) == checks.WIND, 'Changed wind')
    batch = layout()
    pilot_files(batch['reuse'], verify=False)
    rows = batch['requested']
    requests = []
    vertices = 0
    for s, t in rows:
        row = model.packet(s, t)
        requests.append(encoded(row)+b'\n')
        vertices += sum(checks.base.header(0, row, j)['vertices'] for j in (0, 1))
    settings['.jsonl'] = b''.join(requests)
    support = libs+['revision_pilots.py','revision_windows.py','prep116.py','guide116_v2.py',
                    'check_field116_v2.py','checks116.py','series.py','decisions.py',
                    'production_scope.py','capture116.py']
    cfg = dict(n=116, lesson=PIN, parent=prep116.LESSON, queue=windows.QUEUE,
               reference=sha(windows.REVIEW), entry=list(ENTRY), engine=env['Unity'],
               asset=prop, assetSha=list(native.PROPS[116]), shader=native.SHADER, code=installed,
               sources={k:sha(P/k) for k in support}, settings={k:digest(v) for k,v in settings.items()},
               count=len(rows), vertices=vertices, shots=list(dict.fromkeys(s for s,t in rows)),
               reuse=batch['reuse'], routing=digest(encoded(batch)), localReviewOnly=True,
               humanApproved=False, finalCapture=False, uploaded=False, voiceTimed=False)
    return digest(encoded(cfg))[:16], cfg, code, settings


def fresh():
    """Do not requeue a partial run, even after a source or key change."""
    require(W.resolve() == D.resolve()/'work' and PROOF.resolve(strict=True) == D.resolve()/'review/116',
            'Unexpected work or receipt path')
    for base in (W, PROOF):
        require(all(path.name.startswith(PILOT) for path in base.glob('field116-v2-*')),
                'Inspect previous 116 launch before any new attempt')


def ready(g, worker):
    native.ready(g, worker)
    require(not any((p.info.get('name') or '').lower().startswith('unrealeditor')
                    for p in g.psutil.process_iter(['name'])), 'Another editor is active')


def receipt(folder, cfg):
    count = cfg['count']
    require((folder/'done.txt').read_text('utf-8-sig').strip() == f"6000.6.0f1 {count}"
            and sha(folder/'prop.json') == checks.PROP
            and len((folder/'trace.jsonl').read_bytes().splitlines()) == count*2
            and (folder/'corners.f32').stat().st_size == 16*cfg['vertices']
            and sorted(x.name for x in folder.glob('*.png')) == [f'{i:05}.png' for i in range(count)],
            'Inspect native inventory and trace')


def capture(expected):
    key, cfg, _, settings = prepare()
    require(expected == key, 'Changed or unreviewed capture key')
    disk()
    fresh()
    folder = native.job_dir(116, key)
    attempt = PROOF/(folder.name+'-attempt.json')
    child = PROOF/(folder.name+'-child.json')
    g = guard()
    require(not g.LEASE.exists() and not (W/'worker.json').exists() and not g.busy_reason(),
            'No free resource window')
    with reserve('capture-'+folder.name):
        worker = read(W/'worker.json')
        ready(g, worker)
        require(prepare()[1] == cfg, 'Changed capture inputs')
        pilot_files(cfg['reuse'], verify=True)
        cache = json.loads(subprocess.check_output(
            ['node','scripts/production-storage.cjs','--job',P.name,'v1'], cwd=R))['unityGiCache']
        require(Path(cache).resolve().is_relative_to(D.resolve()), 'Unexpected cache location')
        ready(g, worker)
        fresh()
        windows.save_new(attempt, cfg)
        for suffix, data in settings.items():
            target = folder.with_suffix(suffix)
            with target.open('xb') as out:
                out.write(data)
            require(sha(target) == cfg['settings'][suffix], 'Changed request')
        ready(g, worker)
        _, variable, method = ENTRY
        cmd = [cfg['engine']['editor'],'-batchmode','-quit','-projectPath',str(native.PROJECT),
               '-executeMethod',method,'-giCustomCacheLocation',cache,'-logFile',str(folder.with_suffix('.log'))]
        proc = subprocess.Popen(cmd, cwd=R, env=dict(os.environ, **{variable:key}),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            windows.save_new(child, dict(pid=proc.pid, created=g.identity(proc.pid)['createTime'],
                                         launch=sha(attempt)))
        finally:
            rc = proc.wait()
        require(rc == 0, 'Check Unity exit and log')
        receipt(folder, cfg)
        windows.save_new(PROOF/(folder.name+'-exit.json'), dict(exitCode=rc, child=sha(child),
                         trace=sha(folder/'trace.jsonl'), corners=sha(folder/'corners.f32'),
                         count=cfg['count'], nativeAuditPending=True))
        return folder


if __name__ == '__main__':
    if len(sys.argv) == 1:
        key, cfg, _, _ = prepare()
        print(key, cfg['count'], 'new poses,', len(cfg['reuse']), 'pilots pending file verification')
    elif len(sys.argv) == 3 and sys.argv[1] == '--capture':
        print(capture(sys.argv[2]).name, 'native inventory only')
    else:
        raise SystemExit('Read-only by default or --capture with the inspected key')
