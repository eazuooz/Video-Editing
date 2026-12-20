"""106. Two views of the cargo jacks and a separate kinematic gait illustration.

No editor, rendering or file creation on import or without an argument. For a native
capture, run probe or pilot via Invoke-ProductionJob.ps1 on the D: volume.
All lengths are in centimetres, +Y up. Camera packets hold centre, direction
of sight and the full horizontal span of a 1080 x 540 orthographic view.
"""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess

import score106 as score
from decisions import check, inventory, unity
from production_scope import excluded
from series import P, Q, R, D, W, O, guard, read, reserve, sha, store

root = Q/'106'
editor = R/unity/'Assets/Editor'
file = 'RecoveryLab106.cs'
draft = P/'drafts/106-pilot.json'
receipt = P/'trials/106-recovery.json'
HEADER = 'frame,id,view,tick,panel,pX,pY,qX,qY,rX,rY'.split(',')
SHADER = '91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'


def require(ok, why):
    if not ok:
        raise ValueError(why)


def camera(row, panel):
    """Keep scales fixed across comparisons, even at the peak of the jump."""
    require(panel in (0, 1), 'Expected top or bottom panel')
    x, _, z = row['aim']
    pitch = row['eye'][1]-row['aim'][1]
    side = row['eye'][0]-x
    if not row['mode']:
        if panel:
            # Front section through the two slide pins. No perspective shift.
            return [x, 29., 0., 0., 0., 240., {1: 144., 2: 208., 3: 310.}[row['count']]]
        span = {1: 184., 2: 230., 3: 322.}[row['count']]
        if row['id'] == 6:
            span += row['ortho']-58.
        return [x, 35., 0., -55.-side, -24.-pitch, 240., span]
    if row['count'] == 1:
        if panel:
            return [x, 19., z, -26., -14., 240., 128.]
        return [x, 19., z, -side, -pitch, 240., 154.]
    if panel:
        return [x, 19., z, 0., -240., 64., 256.]
    return [x, 25., z, -45., -55., 240., 260.]


def project(cam, point, panel):
    """Match Unity LookRotation and the top-origin trace in RecoveryLab106."""
    x, y, z, dx, dy, dz, span = cam
    planar = math.hypot(dx, dz)
    length = math.hypot(planar, dy)
    require(span > 0 and planar > 0 and panel in (0, 1), 'Degenerate camera')
    u, v, w = point[0]-x, point[1]-y, point[2]-z
    a = (u*dz-w*dx)/planar
    b = (v*planar-(u*dx+w*dz)*dy/planar)/length
    return [540+1080*a/span, 270+540*panel-1080*b/span]


def xyz(row, field, leg):
    j = 3*leg
    return row[field][j:j+3]


def markers(row, panel):
    """Three physical landmarks in the same order as the emitted geometry."""
    count = row['count']
    if row['mode']:
        key = 'foot' if panel else 'knee'
        if count == 1:
            return [xyz(row, key, 0), [row['x'][0], row['bodyY'][0], row['bodyZ'][0]],
                    xyz(row, key, 1)]
        return [xyz(row, key, k) for k in (0, 2, 4)]
    def pin(j, side):
        y = row[{-1: 'left', 0: 'height', 1: 'right'}[side]][j]
        return [row['x'][j]+30*side, y, -20.]
    if count == 3:
        return [pin(j, 0) for j in range(3)]
    if count == 2:
        return [pin(0, -1), pin(row['focus'], 0), pin(1, -1)]
    return [pin(0, j) for j in (-1, 0, 1)]


def extent(row, panel):
    """Bounding points for rails, load, fixed shoes, chassis corners and joints."""
    for j, x in enumerate(row['x']):
        if row['mode']:
            for k in range(j*4, j*4+4):
                for key in ('hip', 'knee', 'foot'):
                    yield xyz(row, key, k)
            a = math.radians(row['roll'][j])
            for u in (-14., 14.):
                for v in (-8., 8.):
                    for w in (-16., 16.):
                        dx = u*math.cos(a)-v*math.sin(a)
                        y = row['bodyY'][j]+u*math.sin(a)+v*math.cos(a)
                        yield [x-w, y, dx] if row['yaw'][j] else [x+dx, y, row['bodyZ'][j]+w]
        else:
            a = math.radians(row['tilt'][j])
            for sign in (-1, 1):
                for z in (-21., 21.):
                    yield [x+sign*39, 0., z]
                    for u, v in [(38, 3), (28, 21 if panel == 0 else 3)]:
                        yield [x+sign*u*math.cos(a)-v*math.sin(a),
                               row['height'][j]+sign*u*math.sin(a)+v*math.cos(a), z]


def scene(row):
    score.scene(row)
    return dict(row, cameras=camera(row, 0)+camera(row, 1))


def frames(kind):
    require(kind in ('probe', 'pilot'), 'Unknown stage')
    # Include both mechanisms in D11 and the midair contacts of D12 and D13.
    return [r for r in score.pilot() if kind == 'pilot' or r['tick'] == 30]


def check_trace(stream, rows):
    reader = csv.DictReader(stream)
    require(reader.fieldnames == HEADER, 'Projection columns changed')
    margin = 540.
    for j, row in enumerate(rows):
        for panel in (0, 1):
            actual = next(reader, None)
            require(actual is not None and [int(actual[k]) for k in HEADER[:5]] ==
                    [j, row['id'], row['view'], row['tick'], panel], (j, 'out of order projection'))
            for key, pt in zip('pqr', markers(row, panel), strict=True):
                x, y = [float(actual[key+axis]) for axis in 'XY']
                expected = project(camera(row, panel), pt, panel)
                require(math.dist(expected, [x, y]) < .01, (j, panel, key, expected, x, y))
                y -= panel*540
                margin = min(margin, x, 1080-x, y, 540-y)
    require(margin >= 12 and next(reader, None) is None, 'Clipped or extra projection')
    return margin


def labels(row):
    """Replace numerical overlays at the actual model tick, not at cue boundaries."""
    i, view = row['id'], row['view']
    if row['mode']:
        if view == 11:
            action = row['motion'][0]
            return '연구 개념도  ·  '+{1:'몸 돌리기', 2:'다리 펴기', 3:'걷기'}[action], (
                '바닥에 닿은 발  '+str(sum(row['contact']))+'개')
        if view == 12:
            return '교대로 걷기            함께 뛰기', (
                '초록색은 접지    '+ '   /   '.join(f'{v:.0f} cm' for v in row['travel']))
        return ('본보기와 비교하는 동작 예시' if i < 55 else 'AMP의 원리  ·  동작 예시',
                '윗줄은 현재, 아랫줄은 한 틱 전' if i < 54 else '앞으로 간 거리  +  동작의 유사성')
    if view in (1, 14):
        return ('세 대의 출발점은 같아요' if i in (3, 59) else '세 대 모두 목표를 달성했나요?',
                '지지대의 높이를 비교하세요' if view == 1 else '수평만             높이만             둘 다')
    if view in (9, 10):
        if i in (39, 41):
            return ('명령 재생           다시 측정',
                    '주황색은 기억한 길이, 초록색은 측정한 길이')
        return ('명령 재생           다시 측정', '왼쪽을 10 cm 낮춰요' if i == 36 else
                '왼쪽 지지대    '+'  /  '.join(f'{v:.0f} cm' for v in row['left']))
    if i == 43:
        return '발은 고정돼 있어요', '지지점이 달라지면 어떻게 될까요?'
    top = {2:'양쪽 지지대의 길이', 3:'늘리기  ·  그대로  ·  줄이기',
           4:'수평이 되면  +12점', 5:'예상 점수를 바꾸는 예',
           6:'목표는 수평', 7:'목표는 가운데 40 cm', 8:'수평과 높이를 함께'}[view]
    bottom = f"왼쪽 {row['left'][0]:.0f} cm    오른쪽 {row['right'][0]:.0f} cm"
    if i in (12, 13, 14):
        bottom = '왼쪽 3가지  ×  오른쪽 3가지  =  9가지'
    elif i in (16, 17, 18, 19):
        bottom = f"두 쪽을 움직이는 비용   −{row['cost']:.1f}점"
    elif i == 20:
        bottom = f"12 − 1.2 = 10.8     표에 {row['qNew']:.2f}점"
    elif 21 <= i <= 23:
        bottom = f"다음 {row['qNext']:.2f}점    앞 동작 {row['qNew']:.2f}점"
    elif view == 7 and i != 29:
        bottom = f"중앙 {row['height'][0]:.0f} cm    기울기 {row['tilt'][0]:.1f}°"
    return top, bottom


def panel(rgb, row):
    from PIL import Image, ImageDraw
    from guide100 import put
    require(rgb.size == (1080, 1080), 'Expected unscaled paired view')
    out = Image.new('RGB', (984, 984), '#101d32')
    pen = ImageDraw.Draw(out)
    for j in (0, 1):
        src = rgb.crop((0, 540*j, 1080, 540*(j+1)))
        out.paste(src.resize((864, 432), Image.Resampling.LANCZOS), (60, 60+492*j))
    a, b = labels(row)
    put(pen, (160, 29), '설명 모형', '#7de9cf', 33, 190)
    put(pen, (596, 29), a, '#ffe280', 35, 648)
    put(pen, (492, 522), b, '#f5f8ff', 35, 860)
    return out


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stage_source():
    return (P/(file+'.txt')).read_text('utf8').encode()


def inputs(kind, rows):
    require(__debug__ and rows == frames(kind), 'Expected the complete 106 pilot clock')
    require(sha(receipt) == '2cd2c4ddac8110cd745c7b80f99b84a8bb8e66071f965834ad67e4e24e57ca52'
            and sha(P/'score106.py') == 'f8b47847737fb5da1aea77abad4294a45bfca8d9f37ebb0b424528148882d096',
            'Check 106 numerical experiment')
    data = read(receipt)
    require(all(sha(P/name) == value for name, value in data['pins'].items()), 'Changed source study')
    plan = read(draft)
    env = inventory()
    decisions = check(106, plan, env)
    asset = data['asset']
    path = R/asset['path']
    require(len(decisions) == 14 and all(item['engine'] == 'Unity' and item['installed']
            and asset['path'] in item['assets'] for item in decisions), 'Incomplete project or assets')
    require(plan['assetSelection']['active'] == [asset['path']] and
            {l['id']: int(l['shot'][1:]) for l in plan['lines'] if l['shot'].startswith('D')}
            == score.VIEWS and plan['study'] == sha(P/plan['candidateFile']), 'Demo cues changed')
    require(sha(path) == asset['sha256'] and sha(Path(str(path)+'.meta')) == asset['meta']
            and sha(editor/'DevSpatial.shader') == SHADER, 'Changed container or lab shader')
    settings = (path.relative_to(R/unity).as_posix()+'\n').encode()
    code = stage_source()
    body = ''.join(json.dumps(scene(r), allow_nan=False, separators=(',', ':'))+'\n' for r in rows).encode()
    cfg = dict(kind=kind, count=len(rows), plan=sha(draft), engine=env['Unity'], source=digest(code),
               driver=sha(Path(__file__)), experiment=sha(receipt), motion=sha(P/'score106.py'),
               asset=asset['sha256'], meta=asset['meta'], shader=SHADER, settings=digest(settings),
               score=digest(body), guide=sha(P/'guide100.py'))
    return cfg, code, settings, body


def active():
    require(106 not in excluded() and 106 in read(O/'status.json')['remaining']
            and not (P/'delivery/106.json').exists() and not (O/'106/captioned.mp4').exists()
            and not (P.parent/'shorts-dev-claude/records/106.json').exists()
            and not (D.parents[1]/'shorts-dev-claude/v1/output/106').exists(), '106 no longer active')


def capture(kind, rows):
    active()
    cfg, code, settings, body = inputs(kind, rows)
    key = digest(json.dumps(cfg, sort_keys=True).encode())[:16]
    folder = W/('recovery106-'+key)
    attempt = root/(folder.name+'-attempt.json')
    log = folder.with_suffix('.log')
    setup = folder.with_suffix('.txt')
    motion = folder.with_suffix('.jsonl')
    target = editor/file
    done = folder/'done.txt'
    if not done.exists():
        worker = guard()
        ticket = worker.SingleWorker(W/'recovery106-worker.json')
        ticket.acquire()
        try:
            with reserve('recovery106-'+kind):
                active()
                require(inputs(kind, rows)[0] == cfg, 'Inputs changed during wait')
                require(not (R/unity/'Temp/UnityLockfile').exists(), 'Unity project in use')
                require(not any(f.exists() for f in (attempt, folder, setup, motion, log)),
                        ('Inspect prior attempt before continuing', folder))
                cache = json.loads(subprocess.check_output(
                    ['node', 'scripts/production-storage.cjs', '--job', P.name, 'v1'], cwd=R))['unityGiCache']
                require(Path(cache).resolve().is_relative_to(D.resolve()), 'Keep cache on D')
                if not target.exists():
                    with target.open('xb') as f:
                        f.write(code)
                require(sha(target) == cfg['source'], 'Existing Unity source differs, preserve it')
                store(attempt, cfg)
                for path, value in ((setup, settings), (motion, body)):
                    with path.open('xb') as f:
                        f.write(value)
                command = [cfg['engine']['editor'], '-batchmode', '-quit', '-projectPath', str(R/unity),
                           '-executeMethod', 'Yamyam106.RecoveryLab106.Run', '-giCustomCacheLocation', cache,
                           '-logFile', str(log)]
                print(folder, flush=True)
                proc = subprocess.Popen(command, cwd=R, env=dict(os.environ, RECOVERY106_KEY=key),
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                        creationflags=subprocess.CREATE_NO_WINDOW)
                try:
                    ticket.update(child=worker.identity(proc.pid))
                finally:
                    result = proc.wait()
                require(result == 0 and sha(target) == cfg['source'], (result, log))
        finally:
            ticket.close()
    require(read(attempt) == cfg and sha(setup) == cfg['settings'] and sha(motion) == cfg['score']
            and done.read_text('utf8').strip() == f"{cfg['engine']['version']} {len(rows)}",
            'Inspect incomplete 106 capture')
    return folder, cfg


def review(folder, cfg, rows):
    from io import BytesIO
    from PIL import Image, ImageStat
    require(len(list(folder.glob('*.png'))) == len(rows), 'Missing Unity images')
    with (folder/'trace.csv').open(encoding='utf-8-sig', newline='') as stream:
        margin = check_trace(stream, rows)
    with (folder/'mesh.csv').open(encoding='utf-8-sig', newline='') as stream:
        shape, = csv.DictReader(stream)
    require(int(shape['vertices']) >= 8 and int(shape['triangles']) >= 12
            and all(0 < float(shape[k]) < math.inf for k in ('width', 'height', 'depth')),
            'Check imported cargo dimensions')
    images, sheets, flags = {}, {}, []
    for j, row in enumerate(rows):
        if j % 16 == 0:
            page = Image.new('RGB', (4*312, 4*312), '#101b29')
        frame = folder/f'{j:05}.png'
        images[frame.name] = sha(frame)
        with Image.open(frame) as pic:
            require(pic.format == 'PNG' and pic.size == (1080, 1080), 'Native format')
            for k in (0, 1):
                sub = pic.crop((0, 540*k, 1080, 540*(k+1)))
                if ImageStat.Stat(sub.convert('L')).stddev[0] < 5:
                    flags.append([j, k, 'contrast'])
            page.paste(panel(pic.convert('RGB'), row).resize((312, 312), Image.Resampling.LANCZOS),
                       (312*(j%4), 312*((j%16)//4)))
        if j % 16 == 15 or j+1 == len(rows):
            out = folder/f'overview-{j//16:02}.jpg'
            file_bytes = BytesIO()
            page.save(file_bytes, format='JPEG', quality=94, subsampling=0)
            if not out.exists():
                with out.open('xb') as stream:
                    stream.write(file_bytes.getvalue())
            require(sha(out) == digest(file_bytes.getvalue()), 'Existing overview differs')
            sheets[out.name] = sha(out)
    result = dict(config=cfg, images=images, sheets=sheets, trace=sha(folder/'trace.csv'),
                  assetReport=sha(folder/'mesh.csv'), cargo=shape, minEdge=margin, flags=flags,
                  keyframes=[[r['id'], r['view'], r['tick']] for r in rows],
                  visualReview=False, userApproval=False, finalCapture=False)
    dest = root/(folder.name+'-review.json')
    if not dest.exists():
        store(dest, result)
    require(read(dest) == result and not flags, ('Check reviewed inputs', flags))
    print(dest, sha(dest), len(images), 'margin', margin, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', nargs='?', choices=('probe', 'pilot'))
    args = parser.parse_args()
    mode = args.stage or 'pilot'
    selected = frames(mode)
    if not args.stage:
        print(json.dumps(inputs(mode, selected)[0], indent=2))
    else:
        folder, cfg = capture(mode, selected)
        with reserve('recovery106-overview'):
            require(inputs(mode, selected)[0] == cfg, 'Changed artwork or pilot scores')
            review(folder, cfg, selected)
