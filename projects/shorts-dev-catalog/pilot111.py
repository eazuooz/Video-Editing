"""Guarded pilot for the independent two-hand study. 'check' reads inputs only."""
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageStat

import concertina111 as ref
from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, reserve, sha, store


root = Q/'111'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/111-pilot.json'
staged = ('Concertina111.shader', 'Concertina111.cs', 'ConcertinaRig111.cs', 'ConcertinaStage111.cs')
PLAN = 'd0b2abb58caa4fd1bcbdc45f096b4a197e64882d1ea23e9695b121b235c4c49f'
MODEL = 'f2b75d0eb043954d53cd09a5e3635d6d65038e7a69bad5842909490eca09a89a'
ATLASES = ('141fe1c73737333126847649ce76a3e56cb6e1ba83d105495df2577b104d8e8b',
           'd641f2d654d4785b74f3eb513015d7518f61c119b7ea9f33a0942204bb9a83aa',
           '8c1db094bf1aac95c626aca849207c9d53b5cc704d71714a8cfe91ad5c7cd86f',
           '26501235186063f7716ffddfcccf64987653303007de083c54aa8a56686f0f31')
IDENTITY = ('id', 'view', 'group', 'index')
CATEGORIES = ('stage', 'performer', 'leftGlove', 'rightGlove', 'leftHandle', 'rightHandle',
              'instrument', 'barrel')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inputs(spec, pinned):
    names = spec['assetSelection']['inputs']
    assets = {name: pinned[(R/name).as_posix()] for name in names}
    actor, barrel = map(Path, spec['assetSelection']['active'])
    assert [actor.name, barrel.name] == ['CH_1_1_A_MC.fbx', 'SM_Barrel_1_A.fbx']
    assert set(names) == {x.as_posix()+ext for x in (actor, barrel) for ext in ('', '.meta')}
    textures = actor.parents[3]/'Textures/Mafia Atlas.png', barrel.parents[2]/'Textures/T_Atlas_TI.png'
    for i, texture in enumerate(textures):
        for j, ext in enumerate(('', '.meta')):
            name = texture.as_posix()+ext
            assets[name] = ATLASES[2*i+j]
    for name, expected in assets.items():
        if sha(R/name) != expected:
            raise ValueError('Check the source mesh or texture '+name)
    props = [path.relative_to(unity) for path in (actor, barrel, *textures)]
    assert all(p.parts[:3] == ('Assets', 'ThirdParty', 'YamyamAssetLibrary') for p in props)
    return assets, ''.join(p.as_posix()+'\n' for p in props).encode()


def prepare():
    """Bind the original study and assets without treating a game URL as observed footage."""
    if not __debug__:
        raise RuntimeError('The catalog safety checks require Python assertions')
    assert sha(plan) == PLAN and sha(P/'grip111.py') == MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    assert sha(lead) == spec['study'] and spec['status'] == 'draft'
    study = read(lead)
    assert study['code'] == 'B60' and study['id'] == spec['clip'] == 'gqO09IQ9v5I'
    assert 111 in read(O/'status.json')['remaining'] and 111 not in excluded()
    assert not any(path.exists() for path in (
        P/'delivery/111.json', O/'111/captioned.mp4', P.parent/'shorts-dev-claude/records/111.json',
        D.parents[1]/'shorts-dev-claude/v1/output/111/captioned.mp4'))
    for path, expected in study['hashes'].items():
        if sha(Path(path)) != expected:
            raise ValueError('Recheck the evidence for '+path)
    env = inventory()
    checks = check(111, spec, env)
    assert env['Unity']['version'] == '6000.6.0f1'
    assert len(checks) == 8 and all(c['inputsFound'] and c['engine'] == 'Unity' for c in checks)
    assets, settings = inputs(spec, study['hashes'])
    rows = list(ref.pilot())
    expected = {r['id']: int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}
    assert {r['id'] for r in rows} == set(expected)
    assert all(expected[r['id']] == r['view'] for r in rows)
    assert len({tuple(r[x] for x in IDENTITY) for r in rows}) == len(rows)
    score = ''.join(json.dumps(row, separators=(',', ':'), allow_nan=False)+'\n' for row in rows).encode()
    cfg = dict(plan=PLAN, study=sha(lead), model=MODEL, driver=sha(Path(__file__)), assets=assets,
               timeline=sha(P/'concertina111.py'), engine=env['Unity'], count=len(rows),
               unity={name: sha(P/(name+'.txt')) for name in staged}, settings=digest(settings),
               score=digest(score), gameFootageReviewed=False)
    return digest(json.dumps(cfg, sort_keys=True).encode())[:16], cfg, settings, score


def write_once(path, data):
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    if path.read_bytes() != data:
        raise ValueError('Preserve the previous file '+str(path))


def once(path, data):
    if not path.exists():
        store(path, data)
    if read(path) != data:
        raise ValueError('Preserve the previous record '+str(path))


def capture():
    key, cfg, settings, score = prepare()
    folder = W/('concertina111-'+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'concertina111-worker.json')
    ticket.acquire()
    try:
        with reserve('concertina111-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect the previous attempt or log for '+folder.name)
            assert prepare()[1] == cfg
            cache = json.loads(subprocess.check_output(
                ['node', 'scripts/production-storage.cjs', '--job', P.name, 'v1'], cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in staged:
                path = editor/name
                if path.exists() and sha(path) != cfg['unity'][name]:
                    raise FileExistsError('Review the different staged file '+str(path))
            for name in staged:
                src = (P/(name+'.txt')).read_bytes()
                assert digest(src) == cfg['unity'][name]
                write_once(editor/name, src)
            write_once(folder.with_suffix('.txt'), settings)
            write_once(folder.with_suffix('.jsonl'), score)
            once(attempt, cfg)
            cmd = [cfg['engine']['editor'], '-batchmode', '-quit', '-projectPath', str(R/unity),
                   '-executeMethod', 'Yamyam111.Concertina111.Run', '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Concertina pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, CONCERTINA111_KEY=key), cwd=R,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                ticket.update(child=g.identity(proc.pid))
            finally:
                rc = proc.wait()
            if rc:
                raise RuntimeError((rc, log))
    finally:
        ticket.close()


def calibration(text):
    lines = list(csv.reader(text.splitlines()))
    if (len(lines) != 5 or lines[0] != ['side', 'restUpperCm', 'restForeCm', 'fixedUpperCm',
                                        'fixedForeCm', 'fistVertices']):
        raise ValueError('Missing mesh calibration')
    report = {}
    for side, row in zip(('L', 'R'), lines[1:3]):
        label, upper, lower, a, b, cut = row
        lengths = [float(upper), float(lower)]
        if (label != side or not all(5 < x < 100 for x in lengths)
                or (float(a), float(b)) != (ref.rig.UPPER, ref.rig.FORE) or int(cut) <= 0):
            raise ValueError('Check arm '+side)
        report[side] = dict(restCm=lengths, fixedCm=[float(a), float(b)], fistVertices=int(cut))
    name, vertices, faces, scale = lines[3]
    if name != 'performer' or not 0 < float(scale) < math.inf or min(int(vertices), int(faces)) < 100:
        raise ValueError('Missing calibrated performer')
    report[name] = dict(vertices=int(vertices), triangles=int(faces), cmPerUnit=float(scale))
    name, vertices, faces = lines[4]
    if name != 'barrel' or min(int(vertices), int(faces)) < 3:
        raise ValueError('Missing imported prop')
    report[name] = dict(vertices=int(vertices), triangles=int(faces))
    return report


def values(row, name, count):
    v = row[name]
    if len(v) != count or any(type(x) not in (int, float) or not math.isfinite(x) for x in v):
        raise ValueError('Invalid '+name)
    return v


def match_trace(shot, frame, panel, row):
    if row['frame'] != frame or row['panel'] != panel or any(row[k] != shot[k] for k in IDENTITY):
        raise ValueError('Trace and shot disagree')
    lengths = [ref.rig.UPPER, ref.rig.FORE]*2
    metrics = ['angle', 'distance', 'wristGap', 'leftGap', 'rightGap', 'orientationError', 'width', 'rail']
    expected = lengths+[shot[k] for k in metrics]
    observed = values(row, 'measurements', len(expected))
    for i, (value, actual) in enumerate(zip(expected, observed)):
        if abs(value-actual) > (.08 if i == 4 else .002):
            raise ValueError(('Pose mismatch', i, value, actual))
    p = ref.geometry(shot, panel)
    pixels = values(row, 'pixels', 2*len(ref.POINTS))
    screen = {k: pixels[2*i:2*i+2] for i, k in enumerate(ref.POINTS)}
    drift = max(math.dist(screen[k], p[k]) for k in ref.POINTS)
    margin = min(ref.margin(screen[k], panel) for k in ref.required(shot, panel))
    if drift > .02 or margin < 48:
        raise ValueError(('Projection disagreement or clipping', drift, margin))
    visible = values(row, 'visible', len(CATEGORIES))
    _, _, w, h = ref.PANELS[panel]
    if sum(visible) != w*h or any(type(n) is not int or n < 0 for n in visible):
        raise ValueError('Invalid area totals')
    # Minimum visible area at native resolution, measured before overlays.
    minimum = {1: 1800, 2: 350, 3: 350, 4: 30, 5: 30, 6: 1600, 7: 300}
    if panel:
        minimum = ({3: 900, 5: 80} if shot['id'] == 8 else {1: 900, 2: 400}
                   if shot['view'] in (4, 5) else {2: 900, 4: 80, 6: 900})
    for k, floor in minimum.items():
        if visible[k] < floor:
            raise ValueError(('Occlusion', CATEGORIES[k], visible[k], floor))
    return dict(lengths=observed[:4], **dict(zip(metrics, observed[4:])),
                visible=dict(zip(CATEGORIES, visible)), projectionErrorPx=drift,
                margin375=margin*375/1080, wristGap375=math.dist(screen['leftWrist'], screen['target'])*375/1080)


def marks(shot, tile):
    """Require real blue pixels in the ring and the white wrist at phone width."""
    if shot['id'] <= 5:
        return {}
    result = {}
    for panel in range(2):
        if shot['view'] == 1 and panel == 0:
            continue
        key = 'leftHandle' if shot['view'] == 1 else 'rightHandle' if shot['id'] == 8 else 'target'
        screen = ref.geometry(shot, panel)
        def local(k, lo, hi):
            x, y = (a*375/1080 for a in screen[k])
            return [tile.getpixel((i, j)) for i in range(int(x)-9, int(x)+10)
                    for j in range(int(y)-9, int(y)+10) if lo <= math.hypot(i+.5-x, j+.5-y) <= hi]
        blue = sum(b-r > 95 and g-r > 55 and b > 168 for r, g, b in local(key, 3, 9))
        white = None
        if shot['id'] >= 11:
            white = sum(min(rgb) > 190 for rgb in local('leftWrist', 0, 2.5))
        if blue < 9 or (white is not None and white < 3):
            raise ValueError(('Check 375px markers', panel, blue, white))
        result[str(panel)] = dict(blue=blue, white=white)
    return result


def sheet_file(sheet, dest):
    stream = io.BytesIO()
    sheet.save(stream, format='PNG')
    write_once(dest, stream.getvalue())
    return sha(dest)


def verify():
    key, cfg, _, _ = prepare()
    folder = W/('concertina111-'+key)
    assert read(root/(folder.name+'-attempt.json')) == cfg
    assert all(sha(editor/k) == v for k, v in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl')) == cfg['score'] and sha(folder.with_suffix('.txt')) == cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"
    mesh = calibration((folder/'geometry.txt').read_text('utf-8-sig'))
    assert len(list(folder.glob('*.png'))) == cfg['count']
    with (folder/'trace.jsonl').open(encoding='utf-8-sig') as f:
        trace = [json.loads(line) for line in f]
    assert len(trace) == 2*cfg['count']
    checks, hashes, flags, sheets = [], {}, [], {}
    pairs = (0, 1, 31, 61, 91, 121)
    paired = Image.new('RGB', (750, 375*len(pairs)), '#0d1724')
    pair_ids = [[None, None] for i in pairs]
    for i, shot in enumerate(ref.pilot()):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        item = dict(frame=i, **{k: shot[k] for k in IDENTITY})
        for panel, view in enumerate(('wide', 'detail')):
            try:
                item[view] = match_trace(shot, i, panel, trace[2*i+panel])
            except ValueError as exc:
                flags.append([i, view, str(exc)])
        with Image.open(path) as picture:
            assert picture.size == (1080, 1080) and picture.format == 'PNG'
            small = picture.convert('RGB').resize((375, 375), Image.Resampling.LANCZOS)
        for _, top, w, h in ref.PANELS:
            region = small.crop((0, top*375//w, 375, (top+h)*375//w))
            if ImageStat.Stat(region.convert('L')).stddev[0] < 8:
                flags.append([i, top, 'insufficient contrast'])
        try:
            item['marks375'] = marks(shot, small)
        except ValueError as exc:
            flags.append([i, str(exc)])
        if i % 9 == 0:
            sheet = Image.new('RGB', (1125, 1125), '#0d1724')
        sheet.paste(small, (i % 3*375, i//3 % 3*375))
        if i % 9 == 8 or i+1 == cfg['count']:
            dest = root/(folder.name+f'-sheet-{i//9:02}.png')
            sheets[dest.name] = sheet_file(sheet, dest)
        if shot['view'] in (1, 6) and shot['id'] != 4 and shot['index'] in pairs:
            y = pairs.index(shot['index'])
            x = int(shot['view'] == 6)
            pair_ids[y][x] = i
            paired.paste(small, (x*375, y*375))
        checks.append(item)
    assert all(None not in row for row in pair_ids)
    dest = root/(folder.name+'-D1-D6.png')
    sheets[dest.name] = sheet_file(paired, dest)
    report = dict(inputs=cfg, capture=folder.as_posix(), frames=hashes, trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'geometry.txt'), meshes=mesh, checks=checks, flags=flags,
                  sheets=sheets, pairedFrames=pair_ids, gameFootageReviewed=False,
                  humanApproved=False, finalCapture=False, visualReview=False)
    dest = root/(folder.name+'-check.json')
    once(dest, report)
    print(dest, sha(dest), 'flags', len(flags), flags[:4])
    if flags:
        raise ValueError('Inspect the arm traces, occlusion and 375px sheets')
    return dest, report


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        key, cfg, _, _ = prepare()
        print(key, cfg['count'], cfg['engine']['version'])
    elif sys.argv[1:] == ['pilot']:
        capture()
        verify()
    elif sys.argv[1:] == ['verify']:
        verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
