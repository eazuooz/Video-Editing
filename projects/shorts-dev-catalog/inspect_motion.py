"""Read complete catalog 117/119 supplements inside the caller's guarded job.

verify(n, key, exit_sha, *, pulse) returns JSON-ready measurements, never writes.
The caller retains its reservation, supplies a guard callback and saves the report.
ok covers automatic tests of native images and telemetry only.
"""
import json
from pathlib import Path

import numpy as np
from PIL import ImageStat

import capture_studies as capture
import checks117
import checks119 as physics
import checks119_v3 as outfit
import inspect_pairs as shared
import motion_scores as motion
import pilot117_v3 as sensor
from motion_scores import bodies
from scene_windows import require
from series import P, Q, read, sha


def lines(path, pin):
    raw = path.read_bytes()
    require(capture.native.digest(raw) == pin, f'Changed {path.name}')
    return [shared._json(line) for line in raw.decode('utf-8-sig').splitlines()]


def check_clock(logs, fields):
    require(all(type(log[k]) is int for log in logs for k in ('frame','id','view','tick',*fields)),
            'Malformed native clock')


def shutter(frame, row, logs, rgb):
    check_clock(logs, ('lane','count'))
    data, flags = checks117.assess(row, frame, logs)
    data['displayMaxDelta'], issues = sensor.image_checks(rgb, row, logs, frame)
    flags.extend(issues)
    if not row['road']:
        # The lower magnification follows the tip. It cannot by itself verify
        # that the upper image actually rotates to the recorded position.
        data['markerRGB'] = []
        for lane, log in enumerate(logs):
            x, y = map(int, log['tipXY'])
            r, g, b = rgb.getpixel((540*lane+x, y))
            data['markerRGB'].append([r, g, b])
            if r < 100 or g < 82 or r-b < 25:
                flags.append([frame, lane, 'Inspect upper rotor marker', x, y, r, g, b])
    if row['view'] == 15 and (rgb.crop((0,540,540,1080)).tobytes() !=
                              rgb.crop((540,540,1080,1080)).tobytes()):
        flags.append([frame, 'Unequal 1/120 s detail crops'])
    data['contrast'] = []
    for j in (0, 1):
        part = rgb.crop((0, j*540, 1080, (j+1)*540))
        value = round(ImageStat.Stat(part.convert('L')).stddev[0], 3)
        data['contrast'].append(value)
        if value < 6:
            flags.append([frame, j, 'Low contrast', value])
    return data, flags


def corrected_views(frame, cameras, archive):
    """Apply the pilot projection tests to the five corrected clock rows.

    check_views internally insists on score119's old contact offsets. The
    caller already validated all four true times against prep119.scheduled.
    Never relabel cameras or inject fictitious trial starts to fit that API.
    """
    for j, cam in enumerate(cameras):
        trial = archive[cam['trial']]
        state = trial[cam['time']]
        parts = state['pieces']
        right, up = (physics.vec(cam[k]) for k in ('right', 'up'))
        require(cam['width'] > 0 and all(cam[k] == cameras[j//2*2][k]
                for k in ('centre','right','up','width')) and right[0] > 0 and up[1] > 0
                and np.allclose([right@right, up@up, right@up], [1,1,0], atol=.0001),
                (frame, j, 'Comparison lens or axes changed'))
        centres = [v for p in parts for v in physics.project(cam, physics.vec(p['p']))]
        contacts = [v for h in state['hits'] for v in physics.project(cam, physics.vec(h['point']))]
        expected = dict(centres=centres, contacts=contacts,
                        launch=physics.project(cam, physics.position(trial[0])))
        for label, k in ([('knee',8),('shoulder',3)] if len(parts)==13 else [('ankle',0)]):
            expected[label] = physics.project(cam, physics.anchor(parts[k]))
        for label, points in expected.items():
            require(len(cam[label]) == len(points) and np.allclose(cam[label], points, rtol=0, atol=.08),
                    (frame, j, 'Projection', label))
        require(j >= 2 or (min(centres) > 6 and max(centres) < 534), (frame, j, 'Clipped body'))


def impact(frame, row, cameras, rgb, starts, archive):
    check_clock(cameras, ('panel','column','time'))
    expected, tick = bodies.prep.scheduled(row['id'], row['tick'], starts)
    require(row == expected and bodies.physics_tick(row, starts) == tick, 'Wrong pickup clock')
    bodies.verify_camera(row, tick, frame, cameras)
    if row['id'] in bodies.prep.CORRECTED:
        corrected_views(frame, cameras, archive)
    else:
        require(physics.check_views(frame, row, cameras, starts, archive) == tick, 'Replay mismatch')
    image = np.asarray(rgb)
    fit, flags = outfit.assess(frame, cameras, archive, image)
    pixels = physics.coverage(image)
    if min(pixels) < 450:
        flags.append([frame, 'Inspect content in each quadrant', pixels])
    return dict(frame=frame, id=row['id'], view=row['view'], tick=row['tick'], time=tick,
                exposures=[r['time'] for r in cameras], pixels=pixels, fit=fit), flags


def replay(folder, pilot, pulse):
    base = bodies.BASE
    receipt = Q/'119'/(base.name+'-check.json')
    require(sha(receipt) == pilot['sourceReceipt'] and pilot['replay'] == base.as_posix()
            and pilot['inputs']['solverRerun'] is False, 'Wrong archived solution')
    original = read(receipt)
    outfit.asset(read(folder/'assets.json'), original['sourceGeometry'])
    pulse()
    meta, archive = physics.read_trials(base)
    pulse()
    observed = json.loads(json.dumps(physics.summary(meta, archive), allow_nan=False))
    require(observed == original['observed'] == pilot['observed'], 'Changed physical results')
    for name in bodies.score.TRIALS:
        require(sha(base/(name+'.jsonl')) == pilot['native'][name+'.jsonl'], 'Changed trajectory')
    starts = {k: trial['first'] for k, trial in meta.items()}
    return starts, archive


def pickups(checks, pilot):
    # These four exact instants had no usable pilot pose. Physical ticks
    # are 120 Hz and are independent of narration or export frame numbers.
    result = []
    for cue, tick, serial in [(9,6,86), (34,33,576), (41,48,631), (41,55,637)]:
        sample = checks[serial]
        require((sample['frame'], sample['id'], sample['time']) == (serial, cue, tick)
                and sample['exposures'] == [tick]*4, ('Missing event', cue, tick))
        result.append(dict(cue=cue, physicsTick=tick, source='new', frame=serial))
    adjacent = pilot['checks'][124]
    require((adjacent['id'], adjacent['view'], adjacent['exposures']) == (40, 9, [35]*4),
            'Missing adjacent right-foot sample')
    result.append(dict(cue=39, physicsTick=35, source='pilot', frame=124))
    return result


def verify(n, key, exit_sha, *, pulse):
    require(__debug__ and type(n) is int and n in (117,119) and callable(pulse), 'Motion audit scope')
    pulse()
    verifier = sha(Path(__file__))
    folder, spec, pilot, proof = shared.opened(n, key, exit_sha)
    sources = {f'pilot{n}_v3.py':pilot['inputs']['driver'], **pilot['inputs']['support'],
               'inspect_pairs.py':sha(Path(shared.__file__))}
    require(all(sha(P/k) == v for k,v in sources.items()), 'Changed audit method')
    shared.recheck_pilot(n, pilot, pulse)
    require(spec['settings']['.jsonl'] == motion.SCORES[n]
            and not pilot['flags'] and spec['missingOffset']==0, 'Changed pilot or study')
    rows = lines(folder.with_suffix('.jsonl'), motion.SCORES[n])
    logs = lines(folder/'trace.jsonl', proof['trace'])
    require((len(rows), len(logs)) == ((960,1818) if n==117 else (1169,4676))
            and len(rows) == spec['count'] == spec['entry'][2], 'Incomplete study')
    extra = {}
    if n == 117:
        axis = sensor.check_axis(lines(folder/'axis.jsonl', pilot['axisHash']))
        require(axis == pilot['axis'], 'Changed exposure calibration')
        extra.update(axisHash=pilot['axisHash'], geometry=pilot['geometry'])
    else:
        starts, archive = replay(folder, pilot, pulse)
        extra.update(sourceReceipt=pilot['sourceReceipt'], replay=pilot['replay'], solverRerun=False,
                     physicsFlags=pilot['observed']['flags'], physicsReviewPending=True)
    frames, checks, flags = {}, [], []
    offset = 0
    for i, row in enumerate(rows):
        if i % 24 == 0:
            pulse()
        count = len(row['lanes']) if n==117 else 4
        batch = logs[offset:offset+count]
        offset += count
        try:
            rgb, pin = shared.read_frame(folder, i)
            frames[f'{i:05}.png'] = pin
            if n == 117:
                data, issues = shutter(i, row, batch, rgb)
            else:
                data, issues = impact(i, row, batch, rgb, starts, archive)
        except (IndexError, KeyError, TypeError, ValueError, OSError) as error:
            raise ValueError(f'{folder.name}/{i:05}.png: {error}') from error
        flags.extend(issues)
        checks.append(data)
    pulse()
    shared._hashes(folder, frames, pulse)
    require(offset == len(logs) and shared.opened(n, key, exit_sha) == (folder, spec, pilot, proof)
            and verifier == sha(Path(__file__)) and all(sha(P/k) == v for k,v in sources.items()),
            'Motion changed during inspection')
    pulse()
    if n == 119:
        extra['landmarkSamples'] = pickups(checks, pilot)
    return dict(n=n, inputs=spec, verifier=verifier, verifierSources=sources,
                capture=folder.as_posix(), **proof, count=len(rows), newStates=spec['entry'][2],
                missingOffset=0, frames=frames, checks=checks, flags=flags, ok=not flags,
                done=sha(folder/'done.txt'), pilotHashesChecked=True, phoneWidth=375, phoneReviewPending=True,
                traceCompared=True, traceRows=offset, humanApproved=False, visualReview=False,
                gameplayReviewed=False, voiceTimed=False, finalCapture=False, localReviewOnly=True, **extra)
