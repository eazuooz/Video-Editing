"""115 Noita. Inspect both missing-pose scores, or launch exactly one reviewed bank.

Use --capture sand115 KEY or --capture drop115 KEY under Invoke-ProductionJob.
Both installed Unity entry points are mandatory. No editor scripts are staged.
The key identifies the same proposed lesson before and after bind115 locks it.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

import bind115 as bind
import decisions
import poses115 as poses
import prep115 as prep
import revision_pilots as native
from production_scope import excluded, production_order
from revision_pilots import digest, windows
from series import D, P, O, R, W, disk, guard, read, reserve, sha

Q = prep.Q
require = prep.require
ENTRY = {'sand115': ('SAND115_KEY', 'Yamyam115.SandLab115.Run'),
         'drop115': ('DROP115_KEY', 'Yamyam115.Drop115.Run')}
EXPECTED = {'sand115': (1088, 'ab8d305d955c64c9b93936bbe0fd88448c5b67f2f2c8f0031de0a9a87d380aea'),
            'drop115': (67, '8dd8e06682fff3696a14efb53dc27b1165ae611c93969c449904eccdfa5bad8a')}


def encoded(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(',', ':')).encode()


def scope():
    status = read(O/'status.json')
    require(__debug__ and len(excluded()) == 7 and 115 in status['remaining'] == production_order(status['newReady'])
            and not (P/'delivery/115.json').exists() and not (O/'115').exists()
            and not (W/'remaining98.stop').exists(), 'Check queue, stop, output or optimized interpreter')


def layout():
    """The same bridge and plan must be reproduced. A partial lock fails closed."""
    scope()
    if bind.PLAN.exists():
        pin = bind.inspect_locked()['planSha']
        bridge = read(bind.PILOT)
        require(sha(bind.PLAN) == pin and sha(bind.PILOT) == bind.signature(bridge), 'Changed lock')
    else:
        preview = bind.documents()
        pin = bind.signature(preview[bind.PLAN])
        bridge = preview[bind.PILOT]
    lesson, lesson_sha = prep.document(prep.LESSON)
    require(bridge['planSha'] == pin and bridge['lessonSha'] == lesson_sha == prep.PIN, 'Different 115 plan')
    inputs = {(R/k).as_posix(): v for k, v in lesson['inputs'].items()
              if (R/k).is_relative_to(prep.catalog.SIBLING) or (R/k).is_relative_to(prep.catalog.ROOT)}
    batch = poses.plan(dict(n=115, lessonSha=lesson_sha, draft=lesson, metadataChecked=True,
                            protectedSibling=inputs, pilots=bridge['experiments']))
    return lesson, pin, batch['banks']


def prepare(name, *, data=None):
    require(name in ENTRY, 'Choose a 115 bank')
    lesson, pin, banks = layout() if data is None else data
    bank = banks[name]
    env = decisions.inventory()
    demos = decisions.check(115, lesson, env)
    prop, meta = lesson['assetSelection']['inputs']
    require(lesson['assetSelection']['active'] == [prop] and meta == prop+'.meta'
            and len(demos) == 12 and all(d['engine'] == 'Unity' and d['inputsFound'] and prop in d['assets']
                                        for d in demos)
            and env['Unity'] == read(bind.RAW['sand'])['inputs']['engine']
            and env['Unity']['version'] == '6000.6.0f1' and native.PROJECT == R/'unity/VideoEditing'
            and (sha(R/prop), sha(R/meta)) == native.PROPS[115]
            and sha(native.EDITOR/'DevSpatial.shader') == native.SHADER, 'Unity or hourglass changed')
    code = {'Hourglass115.cs': (P/'Hourglass115.cs.txt').read_bytes(),
            'SandLab115.cs': (P/'SandLab115.cs.txt').read_bytes(),
            'Drop115.cs': poses.drop115.unity_source().encode()}
    for file, contents in code.items():
        path = native.EDITOR/file
        require(path.resolve(strict=True) == native.EDITOR.resolve()/file and sha(path) == digest(contents),
                'Installed source must match '+file)
    settings = {'.txt': (Path(prop).relative_to(decisions.unity).as_posix()+'\n').encode(),
                '.jsonl': poses.score_bytes(bank['poses'])}
    require(digest(settings['.txt']) == bank['settingsSha'] and digest(settings['.jsonl']) == bank['scoreSha']
            and (len(bank['poses']), bank['scoreSha']) == EXPECTED[name], 'Review changed missing poses')
    support = ('capture115.py', 'poses115.py', 'prep115.py', 'bind115.py', 'score115.py', 'hourglass115.py',
               'drop115.py', 'checks115.py', 'guide115_v2.py', 'guide_drop115.py', 'revision_pilots.py',
               'revision_windows.py', 'series.py', 'decisions.py', 'production_scope.py')
    cfg = dict(n=115, bank=name, lesson=prep.PIN, plan=pin, entry=[name, *ENTRY[name]], engine=env['Unity'],
               asset=prop, assetSha=list(native.PROPS[115]), shader=native.SHADER, prop=bank['propSha'],
               sources={k: sha(P/k) for k in support}, code={k: digest(v) for k, v in code.items()},
               settings={k: digest(v) for k, v in settings.items()}, count=len(bank['poses']), stride=bank['stride'],
               pilot=bank['checkSha'], trace=bank['traceSha'], reuse=bank['frames'],
               routing=digest(encoded(bank['route'])), localReviewOnly=True, finalCapture=False,
               voiceTimed=False, humanApproved=False, uploaded=False)
    return digest(encoded(cfg))[:16], cfg, code, settings


def previous(name, entries):
    """Allow the known pilot and bind115 descriptors, never a second full bank."""
    require(name in ENTRY, 'Choose a 115 bank')
    pilot = poses.BANKS[name]
    allowed = {(bind.SAND if name == 'sand115' else bind.DROP).name, name+'-worker.guard'}
    return [s for s in entries if s.startswith(name+'-') and s not in allowed and not s.startswith(pilot)]


def fresh(name):
    for path, expected in ((W, D.resolve()/'work'), (Q, D.resolve()/'review/115')):
        require(path.resolve(strict=True) == expected and not previous(name, (p.name for p in path.glob(name+'-*'))),
                'Inspect previous launch or redirected '+name)


def ready(g, worker):
    native.ready(g, worker)
    require(not any((p.info['name'] or '').lower().startswith('unrealeditor')
                    for p in g.psutil.process_iter(['name'])), 'Another editor is active')


def pilot_files(cfg, active):
    folder = W/poses.BANKS[cfg['bank']]
    require(sha(folder/'trace.jsonl') == cfg['trace'] and sha(folder/'prop.json') == cfg['prop'],
            'Changed native measurements')
    for i, frame in enumerate(cfg['reuse']):
        if i % 64 == 0:
            active()
        path = bind.local(folder/f'{i:05}.png', D)
        require(sha(path) == frame['pngSha'], 'Changed native PNG '+path.name)


def receipt(folder, cfg):
    count = cfg['count']
    bind.local(folder, D)
    require((folder/'done.txt').read_text('utf-8-sig').strip() == f"6000.6.0f1 {count}"
            and sha(folder/'prop.json') == cfg['prop']
            and len((folder/'trace.jsonl').read_bytes().splitlines()) == cfg['stride']*count
            and sorted(p.name for p in folder.glob('*.png')) == [f'{i:05}.png' for i in range(count)]
            and all(sha(folder.with_suffix(ext)) == pin for ext, pin in cfg['settings'].items()),
            'Check native inventory and request')


def capture(name, expected):
    key, cfg, _, settings = prepare(name)
    require(key == expected, 'Changed or unreviewed 115 capture key')
    disk()
    fresh(name)
    folder = bind.local(W/(name+'-'+key), D)
    attempt = Q/(folder.name+'-attempt.json')
    child = Q/(folder.name+'-child.json')
    g = guard()
    require(not g.LEASE.exists() and not any(W.glob('*worker.json')) and not any(W.glob('*-wait.json'))
            and not (native.PROJECT/'Temp/UnityLockfile').exists() and not g.busy_reason(), 'Busy resource or editor')
    with reserve('capture-'+folder.name):
        worker = read(W/'worker.json')
        ready(g, worker)
        pilot_files(cfg, lambda: ready(g, worker))
        cache = json.loads(subprocess.check_output(
            ['node', 'scripts/production-storage.cjs', '--job', P.name, 'v1'], cwd=R))['unityGiCache']
        require(Path(cache).resolve().is_relative_to(D.resolve()), 'Unexpected Unity cache')
        require(prepare(name)[1] == cfg, 'Inputs changed while checking resources')
        ready(g, worker)
        fresh(name)
        windows.save_new(attempt, cfg)
        for suffix, raw in settings.items():
            path = folder.with_suffix(suffix)
            with path.open('xb') as output:
                output.write(raw)
            require(sha(path) == cfg['settings'][suffix], 'Changed request')
        ready(g, worker)
        _, variable, method = cfg['entry']
        cmd = [cfg['engine']['editor'], '-batchmode', '-quit', '-projectPath', str(native.PROJECT),
               '-executeMethod', method, '-giCustomCacheLocation', cache, '-logFile', str(folder.with_suffix('.log'))]
        proc = subprocess.Popen(cmd, cwd=R, env=dict(os.environ, **{variable: key}),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            windows.save_new(child, dict(pid=proc.pid, created=g.identity(proc.pid)['createTime'], launch=sha(attempt)))
        finally:
            rc = proc.wait()
        require(rc == 0, 'Check Unity exit and log')
        receipt(folder, cfg)
        windows.save_new(Q/(folder.name+'-exit.json'), dict(exitCode=rc, child=sha(child), trace=sha(folder/'trace.jsonl'),
                         count=cfg['count'], nativeAuditPending=True))
        return folder


if __name__ == '__main__':
    if len(sys.argv) == 1:
        data = layout()
        for name in ENTRY:
            key, cfg, _, _ = prepare(name, data=data)
            print(name, key, cfg['count'], 'new,', len(cfg['reuse']), 'originals pending file verification')
    elif len(sys.argv) == 4 and sys.argv[1] == '--capture':
        print(capture(*sys.argv[2:]).name, 'inventory only')
    else:
        raise SystemExit('Inspect or --capture sand115|drop115 KEY')
