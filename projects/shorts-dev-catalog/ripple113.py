"""113: a small linear ripple model, independent of gameplay, footage and engines.

Input (tick,x,z) coordinates are integer grid points. A contact is applied to
both time levels *before* the displayed sample. Array axes are [z,x]. Grid
distances are metres, height and vertical overlay values are millimetres.
Each scene uses its own 60 Hz model clock. A negative tick is pre-contact.
No simulation or file writes occur on import.
"""
from functools import lru_cache
from math import exp
import numpy as np


N, FPS, LAST = 121, 60, 64
CELL, SPEED, DAMP = .05, 1.2, .995
COURANT = SPEED / (CELL*FPS)
DEPTH, SIGMA, RADIUS = 24., 2., 8
LEFT, CENTRE, RIGHT = (45, 60), (60, 60), (75, 60)
LATE, SAMPLE, RECHECK, SPRAY_OFF = 9, 45, 54, 27
A, B, B9 = (0, *LEFT), (0, *RIGHT), (LATE, *RIGHT)
RUNS = {
    'flat': (), 'leftOnly': (A,), 'rightOnly': (B,), 'lateRightOnly': (B9,),
    'together': (A, B), 'latePair': (A, B9),
    'walk': (A, (24, 57, 64), (48, 69, 60)),
}
CUES = ((4, 8), (9, 13), (14, 15), (16, 23), (24, 26),
        (29, 32), (33, 36), (37, 42), (43, 45), (46, 48), (51, 54))
VIEWS = {i: v for v, (first, last) in enumerate(CUES, 1) for i in range(first, last+1)}


def footprint():
    """One circular contact. A raised rim balances the depressed area."""
    patch = np.zeros((2*RADIUS+1,)*2)
    for z in range(-RADIUS, RADIUS+1):
        for x in range(-RADIUS, RADIUS+1):
            if x*x+z*z <= RADIUS**2:
                u = (x*x+z*z)/(2*SIGMA**2)
                patch[z+RADIUS, x+RADIUS] = DEPTH*(u-1)*exp(-u)
    rim = patch > 0
    patch[rim] *= -patch[~rim].sum()/patch[rim].sum()
    return patch


def simulate(events, last_tick=LAST):
    """Simultaneous four-neighbour update with a fixed zero rim.

    Reject a truncated footprint rather than losing part of its positive lobe.
    Same-tick contacts add, including coincident contacts. No wrapping.
    """
    if type(last_tick) is not int or not 0 <= last_tick <= LAST:
        raise ValueError('Expected 0..64 model ticks')
    scheduled = {}
    for tick, x, z in events:
        if (type(tick) is not int or not 0 <= tick <= last_tick or
                any(type(k) is not int or not RADIUS < k < N-1-RADIUS for k in (x, z))):
            raise ValueError('Contact outside the clock or touching the fixed boundary')
        scheduled.setdefault(tick, []).append((x, z))
    out = np.zeros((last_tick+1, N, N), dtype=np.float64)
    patch = footprint()
    for t, current in enumerate(out):
        # Work on the difference before injecting anything: displacing both
        # time levels equally introduces no extra velocity, even at t=9.
        delta = current-out[t-1] if t else np.zeros_like(current)
        for x, z in scheduled.get(t, ()):
            current[z-RADIUS:z+RADIUS+1, x-RADIUS:x+RADIUS+1] += patch
        if t < last_tick:
            h = current[1:-1, 1:-1]
            lap = (current[1:-1, :-2]+current[1:-1, 2:]
                   +current[:-2, 1:-1]+current[2:, 1:-1]-4*h)
            out[t+1, 1:-1, 1:-1] = h+DAMP*delta[1:-1, 1:-1]+COURANT**2*lap
    out.flags.writeable = False
    return out


@lru_cache(maxsize=len(RUNS))
def _run(name):
    if name not in RUNS:
        raise ValueError('Unknown 113 experiment')
    if name == 'flat':
        return np.broadcast_to(np.zeros((N, N)), (LAST+1, N, N))
    return simulate(RUNS[name])


def surface(name, frame):
    """Return a read-only 121 x 121 height array, never a list of render frames."""
    if type(frame) is not int or not -36 <= frame <= LAST or name not in RUNS:
        raise ValueError('Invalid experiment or frame')
    return _run(name)[frame] if frame >= 0 else _run('flat')[0]


def gauge(name, frame):
    x, z = CENTRE
    return float(surface(name, frame)[z, x])


def report():
    """Numbers for trials/113-lead.json, without reading the expected results."""
    values = {k: gauge(k, SAMPLE) for k in RUNS if k not in ('flat', 'walk')}
    errors = {}
    for key, pair, right in (('together', 'together', 'rightOnly'),
                             ('late', 'latePair', 'lateRightOnly')):
        errors[key] = max(abs(gauge(pair, t)-gauge('leftOnly', t)-gauge(right, t))
                          for t in range(LAST+1))
    return dict(**values, sampleFrame=SAMPLE, seconds=SAMPLE/FPS, lateFrames=LATE,
                lateSeconds=LATE/FPS, unit='mm', atFrame54=gauge('latePair', RECHECK),
                maxCentreResidualMm=errors)


def probe(frame, x, z):
    """Single-step D4 diagram. All four neighbours act, even on a 1D section."""
    if (type(frame) is not int or not 0 <= frame < LAST
            or any(type(v) is not int or not 0 < v < N-1 for v in (x, z))):
        raise ValueError('Need four neighbours and a next sample')
    h = surface('leftOnly', frame)
    current = float(h[z, x])
    previous = current if frame == 0 else float(surface('leftOnly', frame-1)[z, x])
    neighbours = [float(h[z+dz, x+dx]) for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1))]
    push = COURANT**2*(sum(neighbours)-4*current)
    return dict(x=x, z=z, previous=previous, current=current, neighbours=neighbours,
                inertia=DAMP*(current-previous), push=push,
                following=float(surface('leftOnly', frame+1)[z, x]))


def _drops():
    # D1 and D10 both reuse this fixed input. No particle ever changes h.
    # Emission thresholds are choices for this illustration, not game rules.
    h = _run('leftOnly')
    for t in range(1, 18, 2):
        now = h[t]
        dx = (now[1:-1, 2:]-now[1:-1, :-2])/(2000*CELL)
        dz = (now[2:, 1:-1]-now[:-2, 1:-1])/(2000*CELL)
        speed = (now-h[t-1])[1:-1, 1:-1]*FPS/1000
        candidates = np.argwhere((dx*dx+dz*dz > .06**2) & (speed > .025) & (now[1:-1, 1:-1] >= 0))
        for j in range(min(6, len(candidates))):
            z, x = (int(k)+1 for k in candidates[j*len(candidates)//6])
            # mm above baseline, initial upward speed in m/s.
            yield t, x, z, float(now[z, x]), 1.15+.08*j


@lru_cache(maxsize=1)
def _spray():
    samples = [[] for _ in range(LAST+1)]
    for start, x, z, height, speed in _drops():
        for t in range(start, LAST+1):
            age = (t-start)/FPS
            y = height+1000*(speed*age-4.905*age*age)
            if t > start and y <= max(0., surface('leftOnly', t)[z, x]):
                break
            samples[t].append((x, y, z))
    return samples


def spray(frame):
    """Flat XYZ triples. X and Z are grid coordinates, Y is millimetres."""
    if type(frame) is not int or not -36 <= frame <= LAST:
        raise ValueError('Invalid spray frame')
    return [v for p in _spray()[frame] for v in p] if frame >= 0 else []

# One independent model interval per line, inclusive endpoints. Silent holds
# in the model still allow changes of view, labels and individual traces.
CLOCK = {
    4: (-27, -18), 5: (-18, -18),
    6: (-18, 0), 7: (0, 24), 8: (24, 60),
    **dict.fromkeys(range(9, 14), (-1, -1)),
    14: (-1, 0), 15: (0, 0),
    **dict.fromkeys(range(16, 20), (0, 0)),
    20: (0, 3), 21: (3, 3), 22: (3, 5), 23: (5, 18),
    24: (18, 48), 25: (0, 32), 26: (32, 64),
    29: (-27, -18), 30: (-18, -18), 31: (-18, 18), 32: (18, 45),
    33: (-27, 0), 34: (0, 45), 35: (45, 45), 36: (45, 45),
    37: (-27, 9), 38: (9, 45),
    **dict.fromkeys(range(39, 44), (45, 45)),
    44: (45, 49), 45: (49, 54),
    46: (-18, 6), 47: (6, 24), 48: (24, 60),
    51: (-27, 9), 52: (9, 45), 53: (45, 45), 54: (45, 64),
}


def runs(i):
    if i in (4, 5, 33, 34, 35, 36):
        return ('together',)
    if 6 <= i <= 8:
        return ('flat', 'leftOnly')
    if i in (25, 26):
        return ('walk',)
    if 37 <= i <= 45:
        return ('latePair',)
    if 46 <= i <= 48:
        return ('leftOnly', 'leftOnly')
    if 51 <= i <= 54:
        return ('together', 'latePair')
    return ('leftOnly',)


def contacts(name, frame):
    """Anchor a jump arc to the water plane. Walk inputs mark alternate feet."""
    # Flat control has the same performer and contact, but no height injection.
    events = RUNS['leftOnly' if name == 'flat' else name]
    points = []
    for j, (arrival, x, z) in enumerate(events):
        remaining = max(0., min(.6, (arrival-frame)/FPS))
        y = 4905*remaining*(.6-remaining) if name != 'walk' else 0.
        points.append(dict(x=x, z=z, waterTick=arrival, foot=j%2 if name == 'walk' else -1,
                           jumpMm=y, atContact=frame == arrival))
    return points


def pose(i, tick, last_tick=FPS):
    """Pilot defaults to a second per line. For N output frames use last_tick=N-1."""
    if type(i) is not int or i not in VIEWS:
        raise ValueError('Expected a 113 demonstration cue')
    if type(last_tick) is not int or last_tick <= 0 or type(tick) is not int or not 0 <= tick <= last_tick:
        raise ValueError('Invalid cue frame')
    a, b = CLOCK[i]
    frame = a+(b-a)*tick//last_tick
    view = VIEWS[i]
    split = 6 <= i <= 8
    panels = []
    for j, name in enumerate(runs(i)):
        drops = split or (view == 10 and j == 1 and frame < SPRAY_OFF)
        panels.append(dict(run=name, centreMm=gauge(name, frame), contacts=contacts(name, frame),
                           sprayOn=drops, sprayXYZ=spray(frame) if drops else []))
    # A common vertical display scale for ALL gauge comparisons. Never use it
    # to displace the full pool, affect contact or scale the numerical result.
    row = dict(id=i, view=view, stage=i-CUES[view-1][0], tick=tick, lastTick=last_tick,
               seconds=tick/FPS, frame=frame, modelSeconds=frame/FPS, panels=panels,
               top=10 <= i <= 14 or view == 5, grid=11 <= i <= 23,
               section=17 <= i <= 23, ruler=view in (6, 7, 8, 9, 10, 11),
               showLeft=35 <= i <= 36 or 40 <= i <= 42,
               showRight=i in (35, 36, 41, 42), showSum=i in (36, 39, 42, 43, 44, 45),
               sectionScale=20., referenceMm=gauge('leftOnly', SAMPLE))
    if 12 <= i <= 15:
        row['markers'] = [dict(x=x, z=z, heightMm=float(surface('leftOnly', frame)[z, x]))
                          for x, z in (LEFT, (LEFT[0]+4, LEFT[1]))]
    if view == 4:
        row['probe'] = probe(frame, LEFT[0]+(4 if i == 19 else 0), LEFT[1])
    if view in (7, 8, 9, 11):
        row.update(leftMm=gauge('leftOnly', frame), rightMm=gauge('rightOnly', frame),
                   lateRightMm=gauge('lateRightOnly', frame))
        for panel in panels:
            panel['partsMm'] = [row['leftMm'], row['lateRightMm'] if panel['run'] == 'latePair'
                               else row['rightMm']]
    return row


def scene(row):
    """Expand just the section through the two contacts for a JSON scene packet.

    Mesh builders can index surface(panel['run'], row['frame']) separately, so
    repeated holds do not require reserialising every vertex of the full pond.
    """
    if row != pose(row['id'], row['tick'], row['lastTick']):
        raise ValueError('Stale 113 pose')
    panels = [dict(p, profile=surface(p['run'], row['frame'])[CENTRE[1]].tolist())
              for p in row['panels']]
    return dict(row, panels=panels)


def pilot():
    """Cover line endpoints, motion midpoints, contact boundaries and readouts."""
    for i, (a, b) in CLOCK.items():
        keys = {0, FPS//2, FPS}
        events = {0, SAMPLE, RECHECK}
        for name in runs(i):
            events.update(t for t, _, _ in RUNS[name])
        if VIEWS[i] == 4:
            events.update((3, 4, 5, 7))
        if VIEWS[i] in (1, 10):
            events.update((6, 12, 18))
        if VIEWS[i] == 10:
            events.add(SPRAY_OFF)
        for event in events:
            for point in (event-1, event, event+1):
                if a < point < b:
                    keys.add(((point-a)*FPS+b-a-1)//(b-a))
        for tick in sorted(keys):
            yield pose(i, tick)


def pilot_rows():
    return list(pilot())


def model():
    """Read-only summary for script checks. The time intervals include both ends."""
    return {f'D{v}': dict(cues=list(range(a, b+1)), fps=FPS,
                          intervals=[list(CLOCK[i]) for i in range(a, b+1)])
            for v, (a, b) in enumerate(CUES, 1)}


if __name__ == '__main__':
    import json
    print(json.dumps(dict(measurements=report(), scenes=model(), samples=len(pilot_rows())),
                     allow_nan=False, indent=2))
