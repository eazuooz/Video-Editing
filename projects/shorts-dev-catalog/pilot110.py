"""Episode 110. Prepare the attic pilot, then compare the native light buffer with shaft110."""
import csv
from functools import lru_cache
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageStat

import shaft110 as ref
from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, reserve, sha, store


root = Q/'110'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/110-pilot.json'
staged = ('Attic110.shader', 'AtticLab110.cs', 'AtticGuide110.cs')
PLAN = 'f1f67afcaf6b94b46ff52fd6fd67d4f2730b0eb1868fd351e89dd0128a26a72b'
MODEL = '1942d4d8393af87ce25be1d44f0c7917bb071f0e5e186e2ef4ec6925d4efa5b4'
CUES = ((3, 5), (6, 9), (10, 14), (15, 18), (19, 24), (25, 29),
        (33, 36), (37, 42), (43, 47), (48, 51), (52, 55), (56, 59))
VIEWS = {i: view for view, (lo, hi) in enumerate(CUES, 1) for i in range(lo, hi+1)}
MOVING = {6, 7, 8, 9, 13, 14, 15, 20, 21, 22, 25, 35, 37, 46, 47, 52, 56}
PROBES = ('center', 'above', 'below', 'track', 'barrel')
BARREL_RAY = (.855, -.65, 3.22)


def pose(i, tick):
    if type(i) is not int or i not in VIEWS or type(tick) is not int or not 0 <= tick <= 60:
        raise ValueError('Expected a 110 demo cue and tick 0..60')
    t = tick/60
    yaw = 22*t if i == 37 else 22. if 38 <= i <= 42 else 0.
    board = t if i == 25 else 1-t if i == 56 else float(26 <= i <= 55)
    rows = 0
    if i >= 46:
        rows = 8 if 49 <= i <= 51 or (i == 52 and tick < 30) else 64
    return dict(id=i, view=VIEWS[i], tick=tick, phase=t, yaw=yaw,
                dust=0. if i < 6 else t if i == 6 else 1., board=board, rows=rows, mask=i == 34)


def pilot():
    extra = {14: (15, 45), 22: (15, 20, 25, 35, 40, 45),
             25: (15, 45), 37: (15, 45, 55, 56, 57, 58, 59), 52: (29,), 56: (15, 45)}
    for i in VIEWS:
        for tick in sorted({0, 30, 60, *extra.get(i, ())} if i in MOVING else {30}):
            yield pose(i, tick)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare():
    """Read only. Bind the local source study, trial design, props and executable."""
    if not __debug__:
        raise RuntimeError('The catalog safety checks require Python assertions')
    assert sha(plan) == PLAN and sha(P/'shaft110.py') == MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    assert sha(lead) == spec['study'] and spec['status'] == 'draft'
    study = read(lead)
    assert study['code'] == 'B58' and study['id'] == spec['clip'] == 'n-K89JlUang'
    assert 110 in read(O/'status.json')['remaining'] and 110 not in excluded()
    assert not any(path.exists() for path in (
        P/'delivery/110.json', O/'110/captioned.mp4', P.parent/'shorts-dev-claude/records/110.json',
        D.parents[1]/'shorts-dev-claude/v1/output/110/captioned.mp4'))
    pinned = study['hashes']
    for path, expected in pinned.items():
        if sha(Path(path)) != expected:
            raise ValueError('Recheck the prior study before capture: '+path)
    game = D/'game'/spec['clip']
    evidence = read(game/'evidence.json')
    source, = study['gameCandidates']
    assert source['evidence'] == pinned[(game/'evidence.json').as_posix()]
    assert evidence['id'] == spec['clip'] and evidence['sha256'] == source['sha256'] == pinned[(game/'game.mp4').as_posix()]
    assert set(spec['gameCandidates']) == {'G1', 'G2'}
    for window in source['searchWindows']:
        lo, hi = window['seconds']
        assert [lo*60, hi*60] == window['frames']
        assert all(hi <= shot['start'] or lo >= shot['end'] for n in ('024', '085')
                   for shot in read(P/'plans'/(n+'.json'))['gameShots'].values() if shot['clip'] == spec['clip'])
    env = inventory()
    checks = check(110, spec, env)
    assert env['Unity']['version'] == '6000.6.0f1'
    assert len(checks) == 12 and all(c['inputsFound'] and c['engine'] == 'Unity' for c in checks)
    assert {r['id']: int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')} == VIEWS
    names = spec['assetSelection']['inputs']
    assets = {name: pinned[(R/name).as_posix()] for name in names}
    props = [Path(name).relative_to(unity) for name in names if not name.endswith('.meta')]
    assert [p.name for p in props] == ['Plank_1.fbx', 'Barrel.fbx', 'Wood_1 M.mat',
                                       'Collor Mat Medival Village.mat', 'Village pixel-64x64.png']
    assert all(p.parts[:3] == ('Assets', 'ThirdParty', 'YamyamAssetLibrary') for p in props)
    settings = ''.join(p.as_posix()+'\n' for p in props).encode()
    rows = list(pilot())
    score = ''.join(json.dumps(row, separators=(',', ':'), allow_nan=False)+'\n' for row in rows).encode()
    cfg = dict(plan=PLAN, study=sha(lead), model=MODEL, driver=sha(Path(__file__)), assets=assets,
               engine=env['Unity'], unity={name: sha(P/(name+'.txt')) for name in staged},
               source=source['sha256'], settings=digest(settings), score=digest(score), count=len(rows))
    key = digest(json.dumps(cfg, sort_keys=True).encode())[:16]
    return key, cfg, settings, score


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
    folder = W/('attic110-'+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'attic110-worker.json')
    ticket.acquire()
    try:
        with reserve('attic110-pilot'):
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
                   '-executeMethod', 'Yamyam110.AtticLab110.Run', '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Attic pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, ATTIC110_KEY=key), cwd=R,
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


def open_sample(sample, board):
    # shaft110 supports a fully open/closed plank. During insertion the
    # right end of the same plank moves from x=-1.8 to x=-.6.
    x, y, _ = sample.window
    return sample.lit and not (board > 0 and x <= -1.8+1.2*board and 1.45 <= y <= 1.55)


def along(direction, dust, board, depth):
    ray = ref.march(direction, dust=dust, depth=depth, plank=False)
    bits = sum(1 << i for i, s in enumerate(ray.samples) if open_sample(s, board))
    light = sum(s.added for s in ray.samples if open_sample(s, board))
    return bits, ref.Light(light, ray.result.transmission)


@lru_cache(3)
def grid(rows, board):
    return ref.Grid(rows, plank=bool(board))


def volume(uv, depth, rows, board):
    if board in (0, 1):
        return grid(rows, board).read(uv, depth)
    scattered = through = 0.
    for x, wx in ref._weights(uv[0]*ref.COLUMNS-.5, ref.COLUMNS):
        for y, wy in ref._weights(uv[1]*rows-.5, rows):
            ray = ref.view_ray(((x+.5)/ref.COLUMNS, (y+.5)/rows))
            for z, wz in ref._weights(depth/ref.STEP, ref.LAYERS+1):
                _, sample = along(ray, 1., board, z*ref.STEP)
                scattered += sample.scattered*wx*wy*wz
                through += sample.transmission*wx*wy*wz
    return ref.Light(scattered, through)


def projections(s):
    angle = s['yaw']
    track = ref.project(ref.TRACK, angle)
    barrel = ref.project(BARREL_RAY, angle)
    edge = ref.project((-.6, 0., 6.), angle)[0]
    return (*track, edge, *barrel)


def match_trace(s, frame, probes):
    """Read the actual pre-tonemap RGBA buffer at centres of five source pixels."""
    positions = projections(s)
    central = ref.view_ray(ref.pixel_uv(539, 539))
    bits, exact = along(central, s['dust'], s['board'], 6.)
    expected = [(539, 539), (539, 647), (539, 431),
                tuple(int(x*1080) for x in positions[:2]), tuple(int(x*1080) for x in positions[-2:])]
    errors = []
    compare = s['view'] in (7, 8)
    for name, row, (px, py) in zip(PROBES, probes, expected, strict=True):
        if [int(row[k]) for k in ('frame', 'id', 'view', 'tick', 'bits')] != [
                frame, s['id'], s['view'], s['tick'], bits] or row['probe'] != name:
            raise ValueError((frame, name, 'wrong trace or aperture'))
        if not all(math.isfinite(float(v)) for k, v in row.items() if k != 'probe'):
            raise ValueError((frame, name, 'nonfinite trace'))
        x, y = int(row['x']), int(row['y'])
        # Single precision at a pixel edge can select the adjacent pixel.
        tolerance = 1 if name in ('track', 'barrel') else 0
        if max(abs(px-x), abs(py-y)) > tolerance:
            raise ValueError((frame, name, 'wrong probe pixel'))
        actual = [float(row[k]) for k in ('trackU', 'trackV', 'edgeU', 'barrelU', 'barrelV')]
        if max(abs(a-b) for a, b in zip(actual, positions)) > 2e-6:
            raise ValueError((frame, name, 'incorrect perspective projection'))
        depth = float(row['depth'])
        # A stationary barrel can cross the central pixels during the pan.
        # The tracked *world* ray is clear of it at every yaw.
        on_barrel = 2.62 <= depth <= 3.82
        rear = 5.82 <= depth <= 6.00001 if s['yaw'] else 5.99 <= depth <= 6.00001
        if not (on_barrel if name == 'barrel' else rear or (name != 'track' and s['yaw'] and on_barrel)):
            raise ValueError((frame, name, 'unexpected first surface', depth))
        uv = ref.pixel_uv(x, y)
        depth = min(depth, 6.)
        if s['rows']:
            sample = volume(uv, depth, s['rows'], s['board'])
        else:
            _, sample = along(ref.view_ray(uv, s['yaw']), s['dust'], s['board'], depth)
        screen = ref.screen_filter(uv, s['yaw']) if compare else 0.
        peak = float(row['screenPeak'])
        if not 0 <= float(row['screen']) <= peak <= 1 or ((compare and ref.mask_pixels(s['yaw']) > 0) != (peak > 0)):
            raise ValueError((frame, name, 'screen response and aperture disagree'))
        delta = [abs(float(row[k])-v) for k, v in (
            ('scatter', sample.scattered), ('through', sample.transmission),
            ('screen', screen), ('total', exact.scattered))]
        # 3D texture interpolation weights may have eight fractional bits.
        if max(delta[:2]) > (.0015 if s['rows'] else 4e-5) or max(delta[2:]) > 4e-5:
            raise ValueError((frame, name, 'optical readback mismatch', delta))
        errors.append(max(delta))
    return dict(bits=bits, error=max(errors), visibleMask=ref.mask_pixels(s['yaw']) if compare else None,
                scatter=[float(r['scatter']) for r in probes], screenPeak=float(probes[0]['screenPeak']))


def verify():
    key, cfg, _, _ = prepare()
    folder = W/('attic110-'+key)
    assert read(root/(folder.name+'-attempt.json')) == cfg
    assert all(sha(editor/k) == v for k, v in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl')) == cfg['score'] and sha(folder.with_suffix('.txt')) == cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"
    assert len(list(folder.glob('*.png'))) == cfg['count']
    with (folder/'trace.csv').open(encoding='utf-8-sig', newline='') as f:
        trace = list(csv.DictReader(f))
    assert len(trace) == len(PROBES)*cfg['count']
    checks, hashes, flags, sheets = [], {}, [], {}
    for i, shot in enumerate(pilot()):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        item = dict(id=shot['id'], tick=shot['tick'], frame=i)
        try:
            item.update(match_trace(shot, i, trace[5*i:5*i+5]))
        except ValueError as exc:
            flags.append([i, str(exc)])
        with Image.open(path) as picture:
            assert picture.size == (1080, 1080) and picture.format == 'PNG'
            if ImageStat.Stat(picture.convert('L')).stddev[0] < 7:
                flags.append([i, 'insufficient contrast'])
            if i % 16 == 0:
                sheet = Image.new('RGB', (4*270, 4*270), '#0d1724')
            sheet.paste(picture.resize((270, 270), Image.Resampling.LANCZOS), (i % 4*270, i//4 % 4*270))
            if i % 16 == 15 or i+1 == cfg['count']:
                dest = root/(folder.name+f'-sheet-{i//16:02}.png')
                if not dest.exists():
                    sheet.save(dest)
                with Image.open(dest) as previous:
                    assert previous.tobytes() == sheet.tobytes()
                sheets[dest.name] = sha(dest)
            if shot['id'] in (28, 51, 54, 57):
                contrast = []
                for size in (1080, 375):
                    small = picture.resize((size, size), Image.Resampling.LANCZOS)
                    middle, upper, lower = [small.getpixel((int(size*.5), int(size*v)))[0]
                                            for v in (.5, .4, .6)]
                    contrast.append(min(upper, lower)-middle)
                item.update(redBandContrast=contrast)
                if shot['id'] in (28, 54) and min(contrast) < 22:
                    flags.append([i, 'shadow unclear', contrast])
                if shot['id'] in (51, 57) and max(contrast) > 16:
                    flags.append([i, 'unexpected shadow', contrast])
        checks.append(item)
    report = dict(inputs=cfg, capture=folder.as_posix(), frames=hashes, trace=sha(folder/'trace.csv'),
                  geometry=sha(folder/'geometry.txt'), checks=checks, flags=flags, sheets=sheets,
                  humanApproved=False, finalCapture=False, visualReview=False)
    dest = root/(folder.name+'-check.json')
    once(dest, report)
    print(dest, sha(dest), 'flags', len(flags), flags[:4])
    if flags:
        raise ValueError('Inspect the numerical probes and pilot sheets')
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
