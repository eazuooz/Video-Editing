"""111 retake. Native panel coordinates and the two elbow study views.

'check' only validates and hashes inputs. The original staged partial class is
a read-only dependency. The pilot only stages the two additional V2 sources.
"""
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageStat

import concertina111 as ref
import pilot111 as base
from decisions import unity
from pilot111 import (IDENTITY, calibration, digest, editor, marks, once, root, sheet_file,
                      values, write_once)
from series import D, P, R, W, guard, read, reserve, sha


PREVIOUS = '874a03b0d29dc443'
PREVIOUS_CHECK = '6af2367ea2b2b9454ad2f881f1676d14b2f02a479709cd19adbcac989dccab05'
SHARED = tuple(k for k in base.staged if k.endswith('.cs'))
staged = ('Concertina111V2.shader', 'Concertina111V2.cs')
# See the left glove from its own side. The old -34 degree view put the
# entire concertina in front of it for the full duration of the swivel.
SWIVEL = (26., -18., 16., 64., -16., 118.)


def camera(shot):
    """Keep the original clock, rig and control. Update only D4/D5 detail."""
    if shot['view'] == 4:
        # Preserve the plane normal and equal centimetre scale in x/y.
        # Leave room for sleeve thickness around the elbow at both extremes.
        return dict(shot, detail=(*shot['detail'][:5], 114.))
    if shot['view'] == 5:
        return dict(shot, detail=SWIVEL)
    return shot


def pilot():
    return map(camera, ref.pilot())


def prepare():
    parent, original, settings, old_score = base.prepare()
    evidence = root/('concertina111-'+PREVIOUS+'-check.json')
    if parent != PREVIOUS or sha(evidence) != PREVIOUS_CHECK or read(evidence)['inputs'] != original:
        raise ValueError('Recheck the original pilot and its evidence')
    rows = list(pilot())
    before = [json.loads(line) for line in old_score.splitlines()]
    score = ''.join(json.dumps(r, separators=(',', ':'), allow_nan=False)+'\n' for r in rows).encode()
    assert len(rows) == len(before) == original['count']
    for a, line in zip(before, score.splitlines(), strict=True):
        b = json.loads(line)
        keys = {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
        assert keys == ({'detail'} if a['view'] in (4, 5) else set())
    sources = {n: original['unity'][n] for n in SHARED}
    sources.update({n: sha(P/(n+'.txt')) for n in staged})
    cfg = dict(original, previous=parent, previousCheck=PREVIOUS_CHECK,
               baseDriver=original['driver'], driver=sha(Path(__file__)),
               unity=sources, score=digest(score), entry='Yamyam111.Concertina111.RunV2')
    key = digest(json.dumps(cfg, sort_keys=True).encode())[:16]
    assert key != PREVIOUS
    return key, cfg, settings, score


def capture():
    key, cfg, settings, score = prepare()
    folder = W/('concertina111-v2-'+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'concertina111-worker.json')
    ticket.acquire()
    try:
        with reserve('concertina111-pilot-v2'):
            assert not (R/unity/'Temp/UnityLockfile').exists() and not (W/'observe100-session.json').exists()
            if list(W.glob(folder.name+'*')) or attempt.exists():
                raise FileExistsError('Inspect the previous attempt or log for '+folder.name)
            assert prepare()[1] == cfg
            cache = json.loads(subprocess.check_output(
                ['node', 'scripts/production-storage.cjs', '--job', P.name, 'v1'], cwd=R))['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            for name in SHARED:
                if sha(editor/name) != cfg['unity'][name]:
                    raise ValueError('Check the original staged partial class '+name)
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
                   '-executeMethod', cfg['entry'], '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Concertina V2 pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, CONCERTINA111_V2_KEY=key), cwd=R,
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


def match_trace(shot, frame, panel, row):
    # Retain the original depth-tag totals, arm lengths, 2D projection,
    # view-specific area floors and 375 px tests, then add local checks.
    result = base.match_trace(shot, frame, panel, row)
    axis = values(row, 'axis', 4)
    if any(type(n) is not int or not 240 <= n <= 255 for n in axis):
        raise ValueError(('Panel Y calibration', panel, axis))
    local = panel == 1 and shot['view'] in (4, 5)
    spots = values(row, 'spots', 2 if local else 0)
    if local:
        # Count actual nearest surfaces inside a 5 cm circle, before ink.
        radius = 5*1080/shot['detail'][5]
        for n, label in zip(spots, ('performer', 'leftGlove'), strict=True):
            if type(n) is not int or not 100 <= n <= min(result['visible'][label], math.pi*(radius+1)**2):
                raise ValueError(('Missing or invalid local surface', label, n))
        result['elbowPixels'], result['glovePixels'] = spots
    return dict(result, panelY=axis)


def verify():
    key, cfg, _, _ = prepare()
    folder = W/('concertina111-v2-'+key)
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
    for i, shot in enumerate(pilot()):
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
