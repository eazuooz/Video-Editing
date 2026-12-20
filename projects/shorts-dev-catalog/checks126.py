"""Independent CPU checks of the two projected views, counts and batch timings."""
import csv
from functools import lru_cache
from math import cos, dist, isfinite, radians, sin
from statistics import median

import crowd126 as model
import score126 as score


MODES = ('both', 'hidden', 'paused')
FLEET = model.fleet()


def timing(text):
    """A wall interval includes both renders and one 1px synchronization.

    This is not a sum of overlapping GPU and CPU measurements. The 6 warm-up
    rounds, photograph readbacks, guide layout and file encodes are excluded.
    """
    samples = list(csv.DictReader(text.splitlines()))
    times = {k: [] for k in MODES}
    if len(samples) != 108:
        raise ValueError('Missing timing rounds')
    frequency = int(samples[0]['frequency'])
    for index, s in enumerate(samples):
        i, slot = divmod(index, 3)
        mode = MODES[(i+slot) % 3]
        moving = mode != 'paused'
        x, z = model.advance(FLEET[2080], int(moving))[:2]
        if (int(s['iteration']) != i or s['mode'] != mode or int(s['frequency']) != frequency
                or frequency <= 0 or int(s['ticks']) <= 0 or (int(s['x']), int(s['z'])) != (x, z)
                or int(s['updates']) != 4096*moving or int(s['drawn']) != 4096*(mode != 'hidden')):
            raise ValueError((i, slot, 'Timing workload or clock changed'))
        if i >= 6:
            times[mode].append(1000*int(s['ticks'])/frequency)
    return dict(warmupsPerMode=6, keptPerMode=30, includesOnePixelSync=True,
                includesPng=False, measuredGameFPS=False, samplesMs=times,
                medianMs={k: median(v) for k, v in times.items()},
                minMaxMs={k: [min(v), max(v)] for k, v in times.items()})


def solver(text, projection):
    lines = text.splitlines()
    ref = model.report()
    if len(lines) != 5:
        raise ValueError('Incomplete traversal log')
    for j, metric in enumerate(('candidates', 'neighbours')):
        if list(map(int, lines[j].split(','))) != sorted(ref['focus'][metric]):
            raise ValueError('Wrong courier identities for '+metric)
    for line, name in zip(lines[2:], ('scattered', 'packed', 'strided'), strict=True):
        s = ref['passes'][name]
        if line.split(',') != [s['stateSha256'], str(s['fills']), str(s['dirtyEvictions'])]:
            raise ValueError('Wrong output, loads or evictions for '+name)
    sign, vertices, fleet = map(int, projection.strip().split(','))
    if sign not in (-1, 1) or vertices != 5*36 or fleet != model.COUNT:
        raise ValueError('Missing batch geometry or Y calibration')
    return dict(clipY=sign, unitVertices=vertices, instances=fleet,
                state=ref['passes']['packed']['stateSha256'])


def kind(row, j):
    v = row['view']
    if j == 0:
        if v in (5, 6, 7):
            return 'floor'
        if v == 9:
            return 'pair'
        return 'labels' if v in (10, 11, 12, 13, 15, 16) else 'festival'
    return ('couriers', 'couriers', 'couriers', 'couriers', 'cells', 'cells', 'cells',
            'couriers', 'gauge', 'card', 'tray', 'spread', 'tray', 'totals', 'columns',
            'desk', 'tray', 'tray')[v-1]


def project(p, center, span, yaw, tilt):
    x, y, z = (a-b for a, b in zip(p, center))
    a, b = radians(yaw), radians(tilt)
    return (540+(x*cos(a)-z*sin(a))*1080/span,
            270-(y*cos(b)-(x*sin(a)+z*cos(a))*sin(b))*1080/span)


def marks(row, j):
    """Expected panel-local top-down pixels, reconstructed from the physical inputs."""
    lens = kind(row, j)
    v, n, t = row['view'], row['step'], row['clock']
    def robot(i, height):
        k = int(i < n) if v == 14 else t if row['move'] else 0
        x, z = model.advance(FLEET[i], k)[:2]
        return (x/1000, height, z/1000)
    if lens == 'festival':
        camera = ((32, .3, 29), 108, 0, 37)
        points = [robot(i, .28) for i in (0, 63, 4032, 4095)]
    elif lens == 'couriers':
        camera = ((32.2, .32, 32.8), 5.8, 10, 34)
        points = [robot(i, .57) for i in range(2078, 2082)]
    elif lens == 'labels':
        camera = ((2, .38, .43), 4.95, 4, 24)
        points = [robot(i, .57) for i in range(4)]
    elif lens in ('floor', 'cells'):
        camera = ((33, 0, 32.5), 22 if lens == 'floor' else 15.6, 0, 90)
        points = [(x, 0, z) for x, z in ((32.5, 32.5), (34, 32.5), (32.5, 34), (36.5, 32.5))]
    elif lens == 'pair':
        camera = ((0, 0, -.25), 8.1, 0, 90)
        points = [(.004*t, 0, 0), (1.502, 0, 0), (1.5+.004*t, 0, 0), (0, 0, 1.5)]
    elif lens == 'gauge':
        return [780, 270, 780+36*(model.delayed()[t]['distance']-1500), 270, 204, 270, 924, 270]
    elif lens == 'totals':
        return [295, 270, 785, 270, 295, 448, 785, 448]
    elif lens == 'desk':
        return [260, 95, 820, 445, 113, 95, 580, 295]
    else:
        out = []
        for k in range(4):
            r, c = (k, 0) if v == 12 else (0, k)
            x = 240+200*c
            if v in (12, 15):
                x += 22 if n > r else -22
                y = 117+102*r
            else:
                y = 270 if v == 10 else 318 if n else 192
            out.extend((x, y))
        return out
    return [a for p in points for a in project(p, *camera)]


@lru_cache(None)
def group(clock):
    current = tuple(model.advance(a, clock) for a in FLEET)
    bins = model.index_by_cell(current)
    tests = hits = count = 0
    for i in range(clock % 4, len(current), 4):
        candidates, found = model.neighbours(current, i, bins)
        count += 1
        tests += len(candidates)
        hits += len(found)
    return count, tests, hits


def visibility(row, lens, a):
    if len(a) != 24 or any(type(v) != int or v < 0 for v in a) or sum(a) != 1080*540:
        raise ValueError('Invalid surface histogram')
    issues = []
    def need(test, reason):
        if not test:
            issues.append(reason)
    if lens in ('festival', 'couriers', 'labels'):
        need(a[4] > 10, 'Missing fixed safety cones')
        if not row['draw']:
            need(sum(a[k] for k in (1, 2, 3, 7, 9, 10, 11)) == 0, 'Robots visible while hidden')
        else:
            need(a[1] > 450 and a[3] > 150 and a[2]+a[10]+a[11] > 500, 'Missing courier parts')
            if row['view'] == 8:
                need(a[11] > 400, 'No active group')
            if row['view'] == 14 and row['step'] == 4096:
                need(a[10] > 3000, 'Missing completion colour')
    if lens in ('floor', 'cells'):
        need(a[7] > 80, 'Cannot find gold robot')
        if row['view'] == 6 or row['id'] == 27:
            need(a[8] > 90, 'Missing radius')
        if row['id'] >= 23:
            need(a[9] > 300, 'Missing cell or candidate highlight')
        if row['id'] == 27:
            need(a[10] > 400, 'Missing nearby couriers')
    if lens == 'pair':
        need(min(a[7], a[8], a[10]) > 170, 'Pair or search radius missing')
        need((a[11] > 100) == (row['clock'] == 4), 'Wrong observation tick')
    if lens == 'gauge':
        need(min(a[12], a[13]) > 200, 'Cannot see boundary or distance')
    if lens in ('card', 'spread', 'tray', 'columns', 'desk', 'totals'):
        need(a[14] > 400, 'Missing workbench or trays')
    if lens == 'card':
        need(a[16] > 4000, 'Missing fields')
    if lens in ('spread', 'tray', 'columns'):
        need(a[15] > 2400, 'No address cards')
        need((a[17] > 30) == (row['step'] > 0), 'Wrong marked request')
    if lens == 'desk':
        q = score.expected(row)
        need((a[15] > 90) == bool(q['resident']), 'Wrong desk occupancy')
        need((a[18] > 40) == (row['step'] > 64 and not q['first']), 'Check eviction')
    if lens == 'totals':
        need((min(a[19], a[20]) > 150) == bool(row['step']), 'Missing comparison columns')
    return issues


def assess(row, frame, readings):
    if len(readings) != 2:
        raise ValueError('Expected a pair')
    state = score.expected(row)
    work = group(row['clock']) if row['view'] == 8 else (0, 0, 0)
    flags = []
    for j, r in enumerate(readings):
        lens = kind(row, j)
        if (r['kind'] != lens or r['frame'] != frame or r['panel'] != j
                or any(r[k] != row[k] for k in ('id', 'tick', 'clock', 'view'))
                or r['state'] != state or any(type(v) != int for v in r['state'].values())
                or (r['queries'], r['tests'], r['hits']) != work):
            raise ValueError((frame, j, 'Changed solver state or camera'))
        xy = r['marks']
        if (len(xy) != 8 or any(type(a) not in (int, float) or not isfinite(a) for a in xy)
                or dist(xy, marks(row, j)) > .05
                or any(not 18 <= x <= 1062 or not 18 <= y <= 522 for x, y in zip(xy[::2], xy[1::2]))):
            raise ValueError((frame, j, 'Projection or safe area mismatch'))
        flags.extend([frame, j, msg] for msg in visibility(row, lens, r['visible']))
        spots = r['spots']
        if (len(spots) != 4 or any(type(n) != int or not 0 <= n <= 169 for n in spots)
                or r['occupied'] != (state['resident'] if lens == 'desk' else -1)):
            raise ValueError((frame, j, 'Invalid contact or occupancy data'))
        if lens in ('festival', 'couriers', 'labels', 'tray', 'card', 'spread', 'columns'):
            if row['draw'] and min(spots) < 3 or not row['draw'] and any(spots):
                flags.append([frame, j, 'Missing projected surface', spots])
        if lens == 'gauge' and min(spots[:2]) < 12:
            flags.append([frame, j, 'Ruler and marker positions disagree'])
    return dict(frame=frame, **row, state=state, queries=work[0], tests=work[1], hits=work[2],
                marks=[r['marks'] for r in readings], visible=[r['visible'] for r in readings],
                spots=[r['spots'] for r in readings], occupied=readings[1]['occupied']), flags


def comparisons(ids, checks, hashes):
    def get(i, t=30):
        return checks[ids[i, t]]['state']
    def shot(i, t):
        return hashes[f'{ids[i, t]:05}.png']
    if not (shot(5, 0) == shot(12, 30) and shot(5, 0) != shot(6, 60)
            and shot(7, 0) == shot(9, 60) and get(7, 0)['x'] != get(9, 60)['x']
            and get(12)['updates'] == 0 and get(9, 60)['updates'] == 4096*120
            and get(32, 40)['remembered'] == 0 and get(32, 60)['remembered'] == 1
            and get(55, 60)['first'] == 1 and get(56, 60)['first'] == 0
            and get(57, 60)['strided'] == 4096 and get(51)['packed'] == 1024
            and get(51)['scattered'] == 4096 and get(51)['same'] == 1):
        raise ValueError('Check paired experiments')
    return dict(movingHidden=True, stillDrawn=True, detectionDelayTicks=3, equalOutput=True,
                fetched=[4096, 1024, 4096], noHardwareCounterClaim=True)
