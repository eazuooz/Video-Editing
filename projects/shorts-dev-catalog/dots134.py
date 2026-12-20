"""A toy watercolour printer. Coordinates in mm on XZ paper; the pin lifts on Y.

One dry run gives an exact *centre* template. Each print gets fresh ink jitter.
No game values, input devices, human performance or networking are simulated.
"""
from math import floor, hypot
from random import Random


HZ = 60
SHEETS, DOTS, GROUP = 5, 20, 4
FIRST, PERIOD, RETURN, TAIL = 5, 10, 6, 5
SMALL, LARGE, SPREAD = 1.2, 6.0, 2.0
PAPER, LIFT = 140.0, 4.0

# Each direction is a unit vector. The first test sheet repeats the dry run.
# The other four draw directions without replacement, preserving radial drift.
_DIRECTIONS = ((.6, .8), (0, 1), (-.6, .8), (-1, 0), (-.6, -.8), (0, -1), (.6, -.8))
DIRECTIONS = ((1, 0), *Random(134).sample(_DIRECTIONS, SHEETS - 1))

CASES = {
    'fixed0': {},
    'changed0': dict(changed=True),
    'fixed75': dict(percent=75),
    'changed75': dict(changed=True, percent=75),
    'fixed100': dict(percent=100),
    'changed100': dict(changed=True, percent=100),
    'recalibrated': dict(changed=True, percent=100, recalibrate=True),
    'dry': dict(spread=False),  # marks the mechanical centres for inspection
    'noSpread100': dict(spread=False, percent=100),
    'short': dict(rest=RETURN),
    'full': dict(rest=GROUP * RETURN),
}


def _ink(sheet, index):
    """Uniform disc by rejection. Indexing keeps draws paired even across rests."""
    rng = Random(134000 + sheet * DOTS + index)
    while True:
        x, z = rng.randrange(-200, 201), rng.randrange(-200, 201)
        if x*x + z*z <= 200**2:
            return x * SPREAD / 200, z * SPREAD / 200


def _position(case, sheet, step):
    # A skew guide advances 1.6 mm, moving alternately towards and away from
    # the far edge. Linear segments also describe the spring's return path.
    opts = CASES[case]
    x = 1.6 * step
    z = .8 * (4 - abs((step + 4) % 16 - 8))
    a, b = DIRECTIONS[sheet] if opts.get('changed') else (1, 0)
    drift = [a*x - b*z, b*x + a*z]
    template = drift if opts.get('recalibrate') else (x, z)
    factor = -opts.get('percent', 0) / 100
    correction = [factor * u for u in template]
    center = [d + c for d, c in zip(drift, correction)]
    return dict(step=step, drift=drift, correction=correction, center=center)


def inside(x, z, radius):
    """Count the mark's centre once, including a centre on the circle."""
    return hypot(x, z) <= radius


def trial(case, sheet=0):
    """Twenty independent stamp records. Sheet IDs start at 0, dot numbers at 1."""
    if case not in CASES or type(sheet) is not int or not 0 <= sheet < SHEETS:
        raise ValueError('Unknown condition or sheet')
    opts = CASES[case]
    tick, step = FIRST, 0
    marks = []
    for i in range(DOTS):
        if i:
            rest = opts.get('rest', 0) if i % GROUP == 0 else 0
            tick += PERIOD + rest
            step = max(0, step + 1 - rest // RETURN)
        pose = _position(case, sheet, step)
        dx, dz = _ink(sheet, i) if opts.get('spread', True) else (0., 0.)
        x, z = pose['center'][0] + dx, pose['center'][1] + dz
        marks.append(dict(case=case, sheet=sheet, number=i+1, tick=tick, **pose,
                          scatter=[dx, dz], x=x, z=z, small=inside(x, z, SMALL),
                          large=inside(x, z, LARGE)))
    return tuple(marks)


def duration(run):
    """Last valid tick, including the final lift."""
    return run[-1]['tick'] + TAIL


def _counts(dots):
    return dict(total=len(dots), large=sum(d['large'] for d in dots),
                small=sum(d['small'] for d in dots))


def frame(run, tick):
    """Sample an absolute 60 Hz tick. The fresh mark is visible on contact.

    The head advances during an ordinary interval. Extra idle ticks then
    unwind it at one step per RETURN ticks. No ink while the pin is raised.
    """
    if type(tick) is not int or not 0 <= tick <= duration(run):
        raise ValueError('Tick outside the print')
    marks = [d for d in run if d['tick'] <= tick]
    most = marks[-1] if marks else run[0]
    age = tick - most['tick']
    distance = abs(age)
    phase, step = 'approach', most['step']
    if age == 0:
        phase = 'stamp'
    elif len(marks) == len(run):
        phase = 'lift'
    elif marks:
        distance = min(age, run[len(marks)]['tick'] - tick)
        if age < PERIOD:
            phase, step = 'advance', step + age / PERIOD
        else:
            phase, step = 'return', max(0., step + 1 - (age-PERIOD) / RETURN)
    pose = _position(most['case'], most['sheet'], step)
    t = min(distance / FIRST, 1.)
    y = LIFT * t*t*(3-2*t)
    return dict(tick=tick, phase=phase, **pose, x=pose['center'][0], y=y,
                z=pose['center'][1], contact=most['number'] if age == 0 else None,
                dots=marks, **_counts(marks))


def trajectory(case, sheet=0):
    run = trial(case, sheet)
    return tuple(frame(run, t) for t in range(duration(run)+1))


def summary(case):
    opts = CASES[case]
    pages = [trial(case, s) for s in range(SHEETS)]
    sample = pages[0]
    return dict(changed=opts.get('changed', False), percent=opts.get('percent', 0),
                template='current sheet' if opts.get('recalibrate') else 'dry run',
                spread=opts.get('spread', True), extraRest=opts.get('rest', 0),
                starts=[dot['step'] for dot in sample[::GROUP]],
                lastStamp=sample[-1]['tick'], endTick=duration(sample),
                bySheet=[_counts(dots) for dots in pages],
                **_counts([d for dots in pages for d in dots]))


def report():
    dry = trial('dry')
    # Triangle inequality: even an offset straight back by SPREAD cannot reach.
    last_possible = max(d['number'] for d in dry if hypot(*d['center']) <= LARGE + SPREAD)
    first_out = dry[last_possible]
    return dict(hz=HZ, units='mm', sheets=SHEETS, dotsPerSheet=DOTS, group=GROUP,
                paperSide=PAPER, smallRadius=SMALL, largeRadius=LARGE, inkRadius=SPREAD,
                firstStamp=FIRST, period=PERIOD, returnTicksPerStep=RETURN,
                directions=[list(p) for p in DIRECTIONS],
                fixed0UnreachableFrom=first_out['number'],
                centerRadiusAtCutoff=hypot(*first_out['center']),
                cases={k:summary(k) for k in CASES},
                assumptions=[
                    'Count blue stamp centres, including overlaps and the circle boundary.',
                    'The first of five sheets repeats the calibration direction in both groups.',
                    'Changed sheets rotate the guide. Ink offsets stay paired by sheet and number.',
                    'Percent cancels a fraction of a known path, not a fraction of the scatter.',
                    'Recalibration knows the new path before printing. No learning is modelled.',
                    'Rest is extra time after the normal interval. Each page starts at step zero.'
                ], measuredTime=False, gameInternals=False)
