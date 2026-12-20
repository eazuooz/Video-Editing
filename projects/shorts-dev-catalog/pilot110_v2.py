"""Independent upright 110 pilot. Never stages over V1 or writes to its work path."""
import csv
from functools import lru_cache
from io import BytesIO
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image

import guide110_v2 as guide
import pilot110 as v1
import shaft110 as ref
from pilot110 import digest, once, pilot, pose, projections, PROBES, root, editor, write_once
from series import D, P, R, W, guard, read, reserve, sha
from decisions import unity


staged = ('Attic110V2.shader', 'AtticGuide110V2.cs', 'AtticLab110V2.cs')
previous = '3d38142f48fe6de8'
oldCheck = 'ce6707e1d98dc5a223fe7e0578a0cd3b52d7967a99e3aa117d9f7eb0ba7adcef'
observation = '3ac410c8f3eaedd861b29dc556e04545f23bfbbb826bbf6168cdffe3ed617098'


def prepare():
    old, inputs, settings, score = v1.prepare()
    history = root/('attic110-'+previous+'-check.json')
    study = P/'trials/110-observation-v1.json'
    assert old == previous and sha(history) == oldCheck
    assert read(history)['inputs'] == inputs and len(read(history)['flags']) == 108
    assert sha(study) == observation and read(study)['pilotReview']['accepted'] is False
    assert read(study)['pilotReview']['sha256'] == oldCheck
    assert not set(staged).intersection(inputs['unity'])
    cfg = dict(inputs, driver=sha(Path(__file__)), guide=sha(P/'guide110_v2.py'),
               unity={name: sha(P/(name+'.txt')) for name in staged},
               v1Driver=inputs['driver'], v1Key=old, history=oldCheck, observation=observation,
               font=sha(guide.FONT), phoneWidth=375, gameplayIncluded=False)
    key = digest(json.dumps(cfg, sort_keys=True).encode())[:16]
    return key, cfg, settings, score


def capture():
    key, cfg, settings, score = prepare()
    folder = W/('attic110-v2-'+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'attic110-v2-worker.json')
    ticket.acquire()
    try:
        with reserve('attic110-v2-pilot'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            assert not (W/'attic110-worker.json').exists()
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
                   '-executeMethod', 'Yamyam110V2.AtticLab110.Run', '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Attic pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, ATTIC110_V2_KEY=key), cwd=R,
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
    # The right edge is opaque, including x=-.9 at 75% insertion.
    # Double precision can represent -1.8+1.2*.75 as -.9000000000000001.
    return sample.lit and not (board > 0 and x <= -1.8+1.2*board+ref.EPS
                               and 1.45-ref.EPS <= y <= 1.55+ref.EPS)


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


def match_trace(s, frame, probes):
    """Read the actual pre-tonemap RGBA buffer at centres of five source pixels."""
    if [row['probe'] for row in probes] != list(PROBES):
        raise ValueError('Expected five calibrated samples')
    flip = int(probes[0]['flipped'])
    for row in probes:
        if (flip not in (0, 1) or int(row['flipped']) != flip
                or int(row['rawY']) != (1079-int(row['y']) if flip else int(row['y']))):
            raise ValueError((frame, 'Check raw readback orientation'))
    if not 5.75 <= float(probes[-1]['otherDepth']) <= 6.00001:
        raise ValueError((frame, 'Unexpected upper mirror of barrel'))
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
    return dict(flipped=bool(flip), barrelDepth=float(probes[-1]['depth']),
                mirrorDepth=float(probes[-1]['otherDepth']), bits=bits, error=max(errors), visibleMask=ref.mask_pixels(s['yaw']) if compare else None,
                scatter=[float(r['scatter']) for r in probes], screenPeak=float(probes[0]['screenPeak']))


def verify():
    key, cfg, _, _ = prepare()
    folder = W/('attic110-v2-'+key)
    assert read(root/(folder.name+'-attempt.json')) == cfg
    assert all(sha(editor/k) == v for k, v in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl')) == cfg['score'] and sha(folder.with_suffix('.txt')) == cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"
    assert len(list(folder.glob('*.png'))) == cfg['count']
    signatures = {k:sha(folder/k) for k in ('trace.csv','geometry.txt')}
    with (folder/'trace.csv').open(encoding='utf-8-sig', newline='') as f:
        trace = list(csv.DictReader(f))
    assert len(trace) == len(PROBES)*cfg['count']
    assert len({p['flipped'] for p in trace}) == 1
    assert signatures['geometry.txt'] == read(root/('attic110-'+previous+'-check.json'))['geometry']
    checks, hashes, flags, sheets = [], {}, [], {}
    panels, selected = [], []

    def save(label, items):
        path = root/(folder.name+'-'+label+'.png')
        buffer = BytesIO()
        guide.sheet(items).save(buffer, format='PNG')
        write_once(path, buffer.getvalue())
        sheets[path.name] = sha(path)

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
            raw = picture.convert('RGB')
        phone = raw.resize((375, 375), Image.Resampling.LANCZOS)
        try:
            item.update(guide.inspect(shot, raw, phone))
        except ValueError as exc:
            flags.append([i, str(exc)])
        panels.append((i, shot, phone))
        if i in guide.KEYS:
            selected.append(panels[-1])
        if len(panels) == 12 or i+1 == cfg['count']:
            save(f'sheet-{i//12:02}', panels)
            panels = []
        checks.append(item)
    assert len(selected) == len(guide.KEYS)
    for k in range(0, len(selected), 12):
        save(f'guide-{k//12:02}', selected[k:k+12])
    assert prepare()[1] == cfg and all(sha(folder/k) == v for k, v in signatures.items())
    report = dict(inputs=cfg, capture=folder.as_posix(), frames=hashes, trace=signatures['trace.csv'],
                  geometry=signatures['geometry.txt'], checks=checks, flags=flags, sheets=sheets,
                  guideFrames=list(guide.KEYS), phoneWidth=375, sampledOnly=True, visualReview=False,
                  humanApproved=False, finalCapture=False, gameplayReviewed=False)
    dest = root/(folder.name+'-check.json')
    once(dest, report)
    print(dest, sha(dest), 'flags', len(flags), flags[:4])
    if flags:
        raise ValueError('Inspect the independent V2 probes and phone sheets')
    return dest, report


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        key, cfg, _, _ = prepare()
        print('CPU only', key, cfg['count'], cfg['engine']['version'], W/('attic110-v2-'+key))
    elif sys.argv[1:] in (['pilot'], ['verify']):
        if sys.argv[1:] == ['pilot']:
            capture()
        with reserve('attic110-v2-verify'):
            verify()
    else:
        raise SystemExit('Choose check, pilot or verify')
