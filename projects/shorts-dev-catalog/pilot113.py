"""Guarded pilot for the independent wave tank. 'check' reads inputs only."""
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageChops, ImageStat

import pond113 as ref
import ripple113 as model
from decisions import check, inventory, unity
from production_scope import excluded
from series import D, O, P, Q, R, W, guard, read, reserve, sha, store


root = Q/'113'
editor = R/unity/'Assets/Editor'
plan = P/'drafts/113-pilot.json'
staged = ('Basin113.shader', 'Basin113.cs', 'Height113.cs', 'Divers113.cs', 'Waveguide113.cs')
PLAN = 'f5e87b6f580fee9ff9c019c60df370c83867086234bee8fe921255282cdce135'
MODEL = '7e16650d4a5dacb48af64b6dda9337bb297d3b5ad9ac15a516e5b5551012316b'
ATLAS = ('141fe1c73737333126847649ce76a3e56cb6e1ba83d105495df2577b104d8e8b',
         'd641f2d654d4785b74f3eb513015d7518f61c119b7ea9f33a0942204bb9a83aa')
IDENTITY = ('id', 'view', 'tick', 'frame')
ACTORS = ('CH_1_1_A_MC.fbx', 'CH_1_1_B_MC.fbx')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inputs(spec, pinned):
    names = spec['assetSelection']['inputs']
    props = list(map(Path, spec['assetSelection']['active']))
    assert tuple(x.name for x in props) == ACTORS+('Walk_A_MC.fbx', 'Jump_B_Full_MC.fbx')
    assert set(names) == {x.as_posix()+ext for x in props for ext in ('', '.meta')}
    assets = {name: pinned[(R/name).as_posix()] for name in names}
    atlas = props[0].parents[3]/'Textures/Mafia Atlas.png'
    for ext, checksum in zip(('', '.meta'), ATLAS):
        name = atlas.as_posix()+ext
        if sha(R/name) != checksum:
            raise ValueError('Review character texture '+name)
        assets[name] = checksum
    files = [x.relative_to(unity) for x in (*props, atlas)]
    assert all(p.parts[:3] == ('Assets', 'ThirdParty', 'YamyamAssetLibrary') for p in files)
    return assets, ''.join(p.as_posix()+'\n' for p in files).encode()


def prepare():
    """Bind the original study and assets without treating a game URL as observed footage."""
    if not __debug__:
        raise RuntimeError('The catalog safety checks require Python assertions')
    assert sha(plan) == PLAN and sha(P/'ripple113.py') == MODEL
    spec = read(plan)
    lead = P/spec['candidateFile']
    assert sha(lead) == spec['study'] and spec['status'] == 'draft'
    study = read(lead)
    assert study['code'] == 'B63' and study['id'] == spec['clip'] == 'xHvOtzzTZtg'
    assert 113 in read(O/'status.json')['remaining'] and 113 not in excluded()
    assert not any(path.exists() for path in (
        P/'delivery/113.json', O/'113/captioned.mp4', P.parent/'shorts-dev-claude/records/113.json',
        D.parents[1]/'shorts-dev-claude/v1/output/113/captioned.mp4'))
    for path, expected in study['hashes'].items():
        if sha(Path(path)) != expected:
            raise ValueError('Recheck the evidence for '+path)
    env = inventory()
    checks = check(113, spec, env)
    assert env['Unity']['version'] == '6000.6.0f1'
    assert len(checks) == 11 and all(c['inputsFound'] and c['engine'] == 'Unity' for c in checks)
    assets, settings = inputs(spec, study['hashes'])
    study_values = study['numericStudy']
    for name, actual in model.report().items():
        if isinstance(actual, float):
            assert math.isclose(actual, study_values[name], abs_tol=1e-11)
        elif name == 'maxCentreResidualMm':
            assert max(actual.values()) < 1e-11
        else:
            assert actual == study_values[name]
    rows = list(ref.pilot())
    expected = {r['id']: int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')}
    assert {r['id'] for r in rows} == set(expected)
    assert all(expected[r['id']] == r['view'] for r in rows)
    assert len({tuple(r[x] for x in IDENTITY) for r in rows}) == len(rows)
    score = ''.join(json.dumps(row, separators=(',', ':'), allow_nan=False)+'\n' for row in rows).encode()
    cfg = dict(plan=PLAN, study=sha(lead), model=MODEL, driver=sha(Path(__file__)), assets=assets,
               timeline=sha(P/'pond113.py'), engine=env['Unity'], count=len(rows),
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
    folder = W/('basin113-'+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'basin113-worker.json')
    ticket.acquire()
    try:
        with reserve('basin113-pilot'):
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
                   '-executeMethod', 'Yamyam113.Basin113.Run', '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Basin pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, BASIN113_KEY=key), cwd=R,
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
    rows = list(csv.reader(text.splitlines()))
    if len(rows) != 3 or rows[0] != [
            'asset','vertices','triangles','walkSeconds','jumpSeconds','walkDeltaMm',
            'jumpDeltaMm','phase','stride','left','right']:
        raise ValueError('Missing imported asset measurements')
    records = []
    for name, raw in zip(ACTORS, rows[1:]):
        label, verts, tris, walk, jump, dx, dy, phase, stride, a, b = raw
        if (label != name or min(int(verts), int(tris)) < 100 or not 0 <= int(phase) < 48
                or not .96 < float(walk) < 1.09 or not 2.39 < float(jump) < 2.54
                or min(int(a), int(b)) < 3 or not 0 < float(stride) < 4000
                or not all(25 <= float(x) < 4000 for x in (dx, dy))):
            raise ValueError('Check imported geometry or clip '+name)
        records.append(dict(zip(rows[0], raw)))
    return records


def close(label, actual, expected, tolerance=.00005):
    if (len(actual) != len(expected) or any(type(x) not in (int, float) or
            not math.isfinite(x) or abs(x-y) > tolerance for x, y in zip(actual, expected))):
        raise ValueError((label, actual, expected))


def foot(s, j, slot, entry, phase):
    p = s['panels'][j]
    walk = p['run'] == 'walk'
    frame = s['frame']
    e = p['contacts'][min(frame//24, 2) if walk else slot]
    if (entry['slot'] != slot or entry['foot'] not in (0, 1) or entry['waterTick'] != e['waterTick']
            or (walk and entry['foot'] != e['foot'])):
        raise ValueError('Wrong performer or support foot')
    u = (frame+phase) % 48/48 if walk else (42+(frame-e['waterTick'])/2)/74
    close('Animation time', [entry['sample']], [u])
    x, y, z = entry['xyz']
    close('Shoe projection', entry['screen'], ref.front(s, j, 60+x/50, y, 60+z/50), .02)
    close('Shoe height', [y], [entry['sole']], .002)
    if not all(math.isfinite(k) for k in (x, y, z)) or not 0 < entry['screen'][1] < 465:
        raise ValueError('Check shoe bounds')
    if e['atContact']:
        ground = float(model.surface(p['run'], frame)[e['z'], e['x']])
        if p['run'] != 'flat':
            ground += model.DEPTH
        close('Contact at the pre-impulse plane', [x, y, z, entry['ground']],
              [(e['x']-60)*50, ground, (e['z']-60)*50, ground], .002)
        close('Lower mesh edge at landing', [entry['lowest']], [ground], 1.)
    else:
        close('Anchored sole or jump arc', [entry['lowest'], entry['ground']], [e['jumpMm'], 0.], .002)
    return dict(slot=slot, support=entry['foot'], event=e['waterTick'], atContact=e['atContact'],
                sole=y, lowest=entry['lowest'], xy=entry['screen'])


def match(s, serial, j, row, geometry):
    p = s['panels'][j]
    run, t = p['run'], s['frame']
    if (any(row[k] != s[k] for k in ('id','tick','frame')) or row['serial'] != serial
            or row['column'] != j or row['run'] != run or row['field'] != ref.field_hash(run, t)):
        raise ValueError('Frame identity or full-field digest mismatch')
    h = model.surface(run, t)
    right = 'lateRightOnly' if run == 'latePair' else 'rightOnly'
    close('Central readings', row['heights'], [h[60,60], model.gauge('leftOnly', t),
          model.gauge(right, t), h[60,45], h[60,75]])
    probe = []
    if 'probe' in s:
        a = s['probe']
        probe = [a[k] for k in ('previous','current','inertia','push','following')]+a['neighbours']
    close('Four neighbours', row['probe'], probe)
    v = ref.layout(s, j)
    x = s.get('probe', {}).get('x', v['axis'])
    close('Projected section and overhead pins', row['pins'],
          (*ref.overhead(s, j, x, 60), *ref.series_point(s, j)), .02)
    n = 1 if run == 'walk' else len(p['contacts'])
    if len(row['actors']) != n:
        raise ValueError('Missing actor')
    actors = [foot(s,j,k,entry,int(geometry[k]['phase'])) for k, entry in enumerate(row['actors'])]
    counts = row['visible']
    w = v['width']
    if (len(counts) != 10 or any(type(x) is not int or x < 0 for x in counts)
            or sum(counts[:5]) != w*480 or sum(counts[5:]) != w*600
            or counts[1] < w*90 or counts[6] < w*180 or min(counts[2:2+n]) < 1000
            or (n == 1 and counts[3]) or counts[7] or counts[8]):
        raise ValueError(('Occluded water or performer', counts))
    drops = len(p['sprayXYZ'])//3
    if (row['drops'] != drops or (not drops and (counts[4] or counts[9]))
            or (drops and counts[9] < 20) or (drops >= 6 and 10 <= t <= 23 and counts[4] < 12)):
        raise ValueError(('Check droplets', drops, counts))
    return dict(run=run, heights=row['heights'], probe=probe, pins=row['pins'], actors=actors,
                visible=counts, drops=drops, field=row['field'])


def pixels375(s, j, tile):
    v = ref.layout(s, j)
    k = 375/1080
    x0, x1 = round(v['left']*k)+4, round((v['left']+v['width'])*k)-4
    upper = tile.crop((x0, 25, x1, 163))
    top = tile.crop((x0, 171, x1, round(v['floor']*k)-4))
    if ImageStat.Stat(upper.convert('L')).stddev[0] < 8:
        raise ValueError('Empty front view')
    measurements = dict(overheadContrast=ImageStat.Stat(top.convert('L')).stddev[0])
    if measurements['overheadContrast'] < 2:
        raise ValueError('Empty overhead view')
    if v['graph'] and s['id'] >= 12:
        x, y = (round(a*k) for a in ref.series_point(s,j))
        rgb = list(tile.crop((x-2,y-2,x+2,y+2)).getdata())
        if s['ruler']:
            valid = sum(min(p) > 190 for p in rgb)
        else:
            valid = sum(abs(p[0]-p[2]) > 90 for p in rgb)
        if valid < 5:
            raise ValueError(('Unreadable profile point', x, y, valid))
        measurements.update(point=[x,y], centrePixels=valid)
    return measurements


def compare_controls(s, picture):
    """Compare like-for-like phone crops, excluding the centre divider.

    Sampling both columns separately avoids a half-pixel shift at 375 px.
    D1 changes only water. D10 changes only spray until the switch-off tick.
    """
    if len(s['panels']) != 2 or s['view'] not in (1, 10):
        return None
    bottom = ref.layout(s, 0)['floor']
    size = (187, round((bottom-480)*375/1080))
    def reduced(left):
        top = picture.crop((left, 480, left+540, bottom)).convert('RGB')
        return top.resize(size, Image.Resampling.LANCZOS).crop((7, 4, size[0]-7, size[1]-4))
    delta = ImageChops.difference(reduced(0), reduced(540)).convert('L')
    changed = sum(delta.histogram()[18:])
    if s['view'] == 1:
        require_change = s['frame'] >= 5
        identical = s['frame'] < 0
    else:
        require_change = len(s['panels'][1]['sprayXYZ']) >= 18 and s['frame'] >= 10
        identical = not s['panels'][1]['sprayXYZ']
    if (require_change and changed < 8) or (identical and changed > 10):
        raise ValueError(('Unexpected A/B difference at phone width', changed))
    return changed


def save_sheet(sheet, dest):
    stream = io.BytesIO()
    sheet.save(stream, format='PNG')
    write_once(dest, stream.getvalue())
    return sha(dest)


def verify():
    key, cfg, _, _ = prepare()
    folder = W/('basin113-'+key)
    assert read(root/(folder.name+'-attempt.json')) == cfg
    assert all(sha(editor/k) == v for k,v in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl')) == cfg['score'] and sha(folder.with_suffix('.txt')) == cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"
    mesh = calibration((folder/'geometry.csv').read_text('utf-8-sig'))
    assert len(list(folder.glob('*.png'))) == cfg['count']
    with (folder/'trace.jsonl').open(encoding='utf-8-sig') as f:
        trace = [json.loads(line) for line in f]
    rows = list(ref.pilot())
    assert len(trace) == sum(len(s['panels']) for s in rows)
    checks, hashes, flags, sheets = [], {}, [], {}
    clock = Image.new('RGB',(1125,1500),'#0d1724')
    selected = {}
    offset = 0
    for i, shot in enumerate(rows):
        path = folder/f'{i:05}.png'
        hashes[path.name] = sha(path)
        item = dict(serial=i, panels=[], **{k: shot[k] for k in IDENTITY})
        with Image.open(path) as pic:
            assert pic.format == 'PNG' and pic.size == (1080,1080)
            small = pic.convert('RGB').resize((375,375),Image.Resampling.LANCZOS)
            try:
                item['contrastPixels375'] = compare_controls(shot,pic)
            except ValueError as exc:
                flags.append([i,'controls',str(exc)])
        for j in range(len(shot['panels'])):
            try:
                report = match(shot,i,j,trace[offset],mesh)
                report['phone'] = pixels375(shot,j,small)
                item['panels'].append(report)
            except ValueError as exc:
                flags.append([i,j,str(exc)])
            offset += 1
        if i%9 == 0:
            sheet = Image.new('RGB',(1125,1125),'#0d1724')
        sheet.paste(small,(i%3*375,i//3%3*375))
        if i%9 == 8 or i+1 == len(rows):
            dest = root/(folder.name+f'-sheet-{i//9:02}.png')
            sheets[dest.name] = save_sheet(sheet,dest)
        if shot['view'] == 11 and shot['frame'] in ref.SAMPLE_TICKS:
            pos = ref.SAMPLE_TICKS.index(shot['frame'])
            clock.paste(small,(pos%3*375,pos//3*375))
            selected[str(shot['frame'])] = i
        checks.append(item)
    assert len(selected) == 12
    dest = root/(folder.name+'-landings.png')
    sheets[dest.name] = save_sheet(clock,dest)
    report = dict(inputs=cfg, capture=folder.as_posix(), frames=hashes, trace=sha(folder/'trace.jsonl'),
                  geometry=sha(folder/'geometry.csv'), meshes=mesh, checks=checks, flags=flags,
                  sheets=sheets, comparison=selected, gameFootageReviewed=False,
                  humanApproved=False, finalCapture=False, visualReview=False)
    dest = root/(folder.name+'-check.json')
    once(dest, report)
    print(dest, sha(dest), 'flags', len(flags), flags[:4])
    if flags:
        raise ValueError('Inspect the two cameras, foot contacts and measurement scale')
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
