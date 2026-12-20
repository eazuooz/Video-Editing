"""113 V2. Keep the wave tank and original measurements, fix render-target Y.

check reads inputs only. pilot stages only the new partial class and shader.
The original readback, two controls and phone checks remain in force.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image

import pilot113 as base
import pond113 as ref
from decisions import unity
from pilot113 import (IDENTITY, calibration, compare_controls, digest, editor,
                      match, once, pixels375, root, save_sheet, write_once)
from series import D, P, R, W, guard, read, reserve, sha


PREVIOUS = 'df24547df8b136ef'
PREVIOUS_CHECK = 'a72e22990866e98bb57c707a587108f7df2a7045f59f818234fc6079a005ad04'
PREFIX = 'basin113-v2-'
staged = ('Basin113_v2.shader', 'Basin113_v2.cs')


def prepare():
    prior, original, settings, score = base.prepare()
    name = 'basin113-'+PREVIOUS
    proof = root/(name+'-check.json')
    if prior != PREVIOUS or sha(proof) != PREVIOUS_CHECK:
        raise ValueError('Recheck the first basin pilot and its evidence')
    before = read(proof)
    if (before['inputs'] != original or original['count'] != 179
            or sha(W/name/'trace.jsonl') != before['trace']):
        raise ValueError('Basin pilot inputs or trace changed')
    for file, expected in original['unity'].items():
        if sha(editor/file) != expected:
            raise ValueError('Check the read-only staged source '+file)
    sources = dict(original['unity'])
    sources.update({name: sha(P/(name+'.txt')) for name in staged})
    cfg = dict(original, previous=prior, previousCheck=PREVIOUS_CHECK,
               baseDriver=original['driver'], driver=sha(Path(__file__)),
               unity=sources, entry='Yamyam113.Basin113.RunV2')
    key = digest(json.dumps(cfg, sort_keys=True).encode())[:16]
    assert key != PREVIOUS
    return key, cfg, settings, score


def capture():
    key, cfg, settings, score = prepare()
    folder = W/(PREFIX+key)
    log = folder.with_suffix('.log')
    attempt = root/(folder.name+'-attempt.json')
    if (folder/'done.txt').exists():
        return  # verify() below still checks every input and frame
    g = guard()
    ticket = g.SingleWorker(W/'basin113-worker.json')
    ticket.acquire()
    try:
        with reserve('basin113-pilot-v2'):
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
                   '-executeMethod', cfg['entry'], '-giCustomCacheLocation', cache,
                   '-logFile', str(log)]
            print('Basin V2 pilot', cfg['count'], folder, flush=True)
            proc = subprocess.Popen(cmd, env=dict(os.environ, BASIN113_V2_KEY=key), cwd=R,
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


def orientation(text):
    """Red-minus-blue above the cut and its inverse below it, for both passes."""
    values = [int(x) for x in text.strip().split(',')]
    if len(values) != 8 or any(x < 240 or x > 255 for x in values):
        raise ValueError('Check both passes and the 479/480 cut')
    return dict(rows=[32, 479, 480, 1047], scene=values[:4], guide=values[4:])


def shoes(shot, column, panel, rgb):
    """Confirm that each measured shoe carries its own guide in the final PNG."""
    if shot['id'] == 54 and shot['frame'] >= 60:
        return []  # Waveguide113 clears the markers for the closing shot.
    walk = shot['panels'][column]['run'] == 'walk'
    samples = []
    for actor in panel['actors']:
        x, y = map(int, actor['xy'])
        amber = actor['slot'] == 1 or (walk and actor['support'] == 1)
        desired = (255, 125, 34) if amber else (20, 184, 255)
        if not (0 <= x < 1080 and 0 <= y < ref.FRONT_BOTTOM):
            raise ValueError(('Shoe outside front', x, y))
        actual = rgb.getpixel((x, y))
        if any(abs(a-b) > 3 for a, b in zip(actual, desired, strict=True)):
            raise ValueError(('Shoe marker at projected foot', x, y, desired, actual))
        samples.append(list(actual))
    return samples


def verify():
    key, cfg, _, _ = prepare()
    folder = W/(PREFIX+key)
    assert read(root/(folder.name+'-attempt.json')) == cfg
    assert all(sha(editor/k) == v for k,v in cfg['unity'].items())
    assert sha(folder.with_suffix('.jsonl')) == cfg['score'] and sha(folder.with_suffix('.txt')) == cfg['settings']
    assert (folder/'done.txt').read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"
    axis = orientation((folder/'axis.csv').read_text('utf-8-sig'))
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
            rgb = pic.convert('RGB')
            small = rgb.resize((375,375),Image.Resampling.LANCZOS)
            try:
                item['contrastPixels375'] = compare_controls(shot,pic)
            except ValueError as exc:
                flags.append([i,'controls',str(exc)])
        for j in range(len(shot['panels'])):
            try:
                report = match(shot,i,j,trace[offset],mesh)
                report['phone'] = pixels375(shot,j,small)
                report['shoeColours'] = shoes(shot, j, report, rgb)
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
                  axis=axis, axisHash=sha(folder/'axis.csv'),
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
