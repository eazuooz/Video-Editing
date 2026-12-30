"""Seekable CPU inputs for the Ghost of Tsushima lesson, never a film clock.

packet("D4", 60) gives one top-view experiment and its diagnostic view.
Each shot starts at tick zero, includes its final tick and runs at 60 Hz.
The original Shot116 geometry keys remain available. The new driver must
honour requiredFeatures, particularly rootOffsetXZ and the flag mesh.
No files, Unity project, media, GPU or production state are modified here.
"""
from math import cos, sin, pi, hypot, isfinite

import reeds116
import score116 as score


HZ = score.FPS
# Inclusive cue IDs in drafts/116-revision-20261230.json. These do not
# refer to the old study's cue IDs or imply a duration for the new voice.
CUES = {
    'D1': (2, 5), 'D2': (6, 11), 'D3': (12, 16), 'D4': (17, 20),
    'D5': (21, 24), 'D6': (26, 29), 'D7': (30, 33), 'D8': (34, 36),
    'D9': (37, 39), 'D10': (40, 43), 'D11': (44, 45),
    'D12': (46, 47), 'D13': (48, 50),
}
LAST_TICK = {
    'D1': 120, 'D2': 120, 'D3': 362, 'D4': 60, 'D5': 60,
    'D6': 120, 'D7': 120, 'D8': 60, 'D9': 60, 'D10': 60,
    'D11': 120, 'D12': 120, 'D13': 120,
}
# Historical sample numbers are diagnostic pointers only. New native
# captures must be checked against the new cue IDs and current model.
PILOT_POSES = {
    'D1': [2, 7, 10], 'D2': [73, 84], 'D3': [91, 95, 97, 101],
    'D4': [108, 114], 'D5': [118, 122], 'D6': [138], 'D7': [147],
    'D8': [160, 169], 'D9': [177, 178], 'D10': [187, 188, 190, 191],
    'D11': [], 'D12': [], 'D13': [202, 209, 213, 219],
}
CHANGES = {
    'D1': 'Ground band under the same world-space roots',
    'D3': 'Simultaneous, independent and travelling waves at the same angle',
    'D5': 'Keep advancing after the second peak through tick 60',
    'D9': 'Select subdivisions by nearest point of each swept box',
    'D11': 'Bounded fine ripple on the broad travelling band',
    'D12': 'A shared wind direction for bending grass and a pinned pennant',
}
LOD_METRES = 8.0


def plot_state(camera, *, enabled=True, single=False):
    """Conservative main-view requests for fixed plots, not visible pixels.

    The nearest point of the full displaced plot must be at least 8 m
    away to simplify. A pan alone never changes this world-space distance.
    A box is rejected only if all eight corners fail the same clip plane.
    """
    eye = camera['eye']
    if len(eye) != 3 or not all(isfinite(v) for v in eye):
        raise ValueError('Expected a finite camera position')
    boxes = [score.bounds(j) for j in range(4)]
    distances = [hypot(*(max(lo - p, 0., p - hi)
                         for p, lo, hi in zip(eye, box[:3], box[3:], strict=True)))
                 for box in boxes]
    visible = [score.visibility(camera, box) for box in boxes]
    active = [1, *([int(not single)] * 3)]
    submit = [int(on and v['visible']) for on, v in zip(active, visible)]
    # Quantize only the LOD comparison to micrometres. Subtracting two
    # coordinates at the threshold can otherwise produce 7.999999999999999.
    segments = [1 if enabled and round(d, 6) >= LOD_METRES else 4 for d in distances]
    counts = reeds116.budget([reeds116.Plot(n, bool(on)) for n, on in zip(segments, submit)])
    return dict(**counts, active=active, segments=segments, submit=submit,
                requests=counts['groups'], nearestMetres=distances,
                lodEnabled=enabled, lodMetres=LOD_METRES,
                perGroup=[128 * n * on for n, on in zip(segments, submit)],
                areaBoxes=[x for box in boxes for x in box],
                partial=[int(v['partial']) for v in visible],
                behind=[int(v['behind']) for v in visible])


def _study(shot, tick):
    """Map only the controlled pose. Preserve original model ticks at joins."""
    if shot == 'D1':
        return (4, tick) if tick <= 60 else (5, tick - 60)
    if shot == 'D2':
        return (21, tick) if tick <= 60 else (23, tick - 60)
    if shot == 'D3':
        return 29, 0  # camera and static layout only
    if shot == 'D4':
        return 35, tick
    if shot == 'D5':
        return (37, tick) if tick <= 30 else (39, tick - 30)
    if shot in ('D6', 'D7'):
        first = 41 if shot == 'D6' else 44
        return (first, tick) if tick <= 60 else (first + 1, tick - 60)
    if shot == 'D8':
        return (49 if tick < 30 else 51), tick
    if shot in ('D9', 'D10'):
        return (55 if shot == 'D9' else 57), tick
    if shot in ('D11', 'D12'):
        return 4, 0  # static 72-root layout only
    if shot == 'D13':
        return (62, tick) if tick <= 60 else (64, tick - 60)
    raise ValueError('Unknown shot')


def _phase(row, tick, mode):
    row.update(modelFrame=tick, modelSeconds=tick/HZ, shift=2*tick/HZ,
               modes=[mode, mode], focus=-1)


def _flag(angle):
    """Two vertices at each of 13 stations. The pole edge never moves."""
    xyz, faces = [], []
    for j in range(13):
        u = j / 12
        along, side = .94 * u, .075 * sin(2*pi*u) * u
        x = 1.45 + along*cos(angle) - side*sin(angle)
        z = 1.00 + along*sin(angle) + side*cos(angle)
        for y in (1.28, 1.78):
            xyz.extend((x, y - .10*u*u, z))
        if j:
            faces.extend(2*(j-1) + k for k in (0, 2, 1, 1, 2, 3))
    return dict(poleXYZ=[1.45, 0., 1., 1.45, 1.78, 1.],
                flagXYZ=xyz, flagIndices=faces)


def _extra(row, shot, tick):
    """Displacements for a future per-root shader. Never fake a legacy capture."""
    angle = 0.
    weight = 0.
    if shot == 'D11':
        _phase(row, tick, 'wind')
        weight = .8 * score.smooth((tick - 30) / 30)
        row['requiredFeatures'] = ['rootOffsetXZ']
    else:
        # Isolate direction. Freeze the broad wave and turn both objects.
        _phase(row, 0, 'wind')
        angle = .5 * pi * score.smooth((tick - 30) / 60)
        row.update(_flag(angle), top=score.ortho((2., .85, 1.), 6.6, -10., 23.))
        row['requiredFeatures'] = ['rootOffsetXZ', 'flagMesh']
    dx, dz = cos(angle), sin(angle)
    row.update(windXZ=[dx, dz], rippleWeight=weight, rootOffsetXZ=[], rootLight=[])
    roots = row['roots']
    for k in range(0, len(roots), 3):
        x, _, layer = roots[k:k+3]
        b = score.strength(row, x, index=layer)
        # Fine wave has a 1 m period, four cycles per second. Multiplying
        # by b(1-b) preserves the main peak, trough and [0,1] interval.
        fine = reeds116.texture(8*x, layer, tick/HZ, 32.) if weight else .5
        q = b + weight * b * (1-b) * (2*fine-1)
        row['rootLight'].append(q)
        row['rootOffsetXZ'].extend((.40*q*dx, .40*q*dz))
    # Older drivers must fail closed instead of silently showing the broad
    # band without the ripple or the turn.
    row['modes'] = ['rootOverride', 'rootOverride']


def centreline(row, root):
    """CPU reference for a blade. The static root triple stores x, z, layer."""
    if type(root) is not int or not 0 <= root < len(row['roots']) // 3:
        raise ValueError('Root index outside this shot')
    x, z, layer = row['roots'][3*root:3*root+3]
    n = row['segments'][root//64] if row['field'] else 4
    if 'rootOffsetXZ' not in row:
        return score.stem(row, x, z, layer, n)
    dx, dz = row['rootOffsetXZ'][2*root:2*root+2]
    return [[x+dx*(k/n)**2, k/n, z+dz*(k/n)**2] for k in range(n+1)]


def _probes(row):
    # Probe blades always use logical row zero. Array order is the existing
    # 8x9 lane, 8x5 pair or the single close-up. Map into the primary mesh.
    roots = row['roots']
    ids = [next(j for j in range(len(roots)//3)
                if roots[3*j:3*j+3] == [x, 0., 0]) for x in row['probeX']]
    curves = [centreline(row, j) for j in ids]
    row['probeRoot'] = ids
    row['probeBrightness'] = ([row['rootLight'][j] for j in ids]
                              if 'rootLight' in row else
                              [score.strength(row, x) for x in row['probeX']])
    row['probeXYZ'] = [v for curve in curves for point in curve for v in point] * 2
    row['probeOffsets'] = [round(p[0]-x, 10) for x, curve in zip(row['probeX'], curves)
                           for p in curve]
    row['probeTipMetres'] = [hypot(tip[-1][0]-x, tip[-1][2])
                             for x, tip in zip(row['probeX'], curves)]


def packet(shot, tick):
    """One JSON-safe teaching sample. Bounds and counts exclude guide geometry.

    id/view are legacy geometry selectors. Route the revision by shot and
    cueIds. CPU uploads count changed vertex positions, not calls or bytes.
    D11 and D12 require an explicit new renderer path for the root deltas.
    """
    if (type(shot) is not str or shot not in CUES or type(tick) is not int
            or not 0 <= tick <= LAST_TICK[shot]):
        raise ValueError('Invalid 116 field shot or local tick')
    i, study_tick = _study(shot, tick)
    row = score.scene(score.pose(i, study_tick))
    first, last = CUES[shot]
    row.update(shot=shot, cueIds=list(range(first, last+1)), studyTick=study_tick,
               tick=tick, lastTick=LAST_TICK[shot], seconds=tick/HZ,
               u=tick/LAST_TICK[shot], requiredFeatures=[])
    if shot == 'D1':
        # Use surface mode 3 on the primary ground plane, not a split map.
        row.update(primarySurface=3, grid=True, showTexture=True, rings=list(row['probeX']),
                   requiredFeatures=['primarySurface'])
    elif shot == 'D3':
        phase, local = divmod(tick, 121)
        mode = ('uniform', 'independent', 'wind')[phase]
        _phase(row, local, mode)
        row.update(phaseIndex=phase, phaseTick=local,
                   requiredFeatures=['threePhaseGuide'])
    elif shot in ('D11', 'D12'):
        _extra(row, shot, tick)
    if shot in ('D4', 'D5', 'D13'):
        row['peakTicks'] = [t + (60 if shot == 'D13' and tick > 60 else 0)
                            for t in row['arrivalTicks']]
    if row['field']:
        row.update(plot_state(row['top'], single=shot == 'D8' and tick < 30,
                              enabled=shot == 'D10' or shot == 'D9' and tick >= 30))
        row['vertices'] = sum(128*(n+1)*on for n, on in zip(row['segments'], row['submit']))
    else:
        _probes(row)
        blades = len(row['roots']) // 3
        row.update(blades=blades, vertices=10*blades, triangles=8*blades, groups=1)
    row['uploads'] = len(row.get('updatedXYZ', ())) // 3
    return row


def pilot_packets():
    """Sparse diagnostic inputs. The 60 Hz curves are sampled separately."""
    extra = {'D2': (90,), 'D3': (121, 151, 181, 241, 242, 272, 302),
             'D5': (29, 31), 'D8': (29,), 'D9': (29,),
             'D10': score.crossing_ticks(), 'D11': (45, 68, 75, 83),
             'D12': (90,), 'D13': (59, 61, 90)}
    for shot, last in LAST_TICK.items():
        for tick in sorted({0, 30, 60, last, *extra.get(shot, ())}):
            yield packet(shot, tick)


def summary():
    """Compact model report from actual samples, independent of native evidence."""
    arrivals = {}
    for shot, start in (('D4', 0), ('D5', 0), ('D13', 60)):
        samples = [packet(shot, t)['probeTipMetres'] for t in range(start, start+61)]
        peaks = [max(range(61), key=column.__getitem__) for column in zip(*samples)]
        arrivals[shot] = dict(startTick=start, peakTicksFromStart=peaks,
                              delaySeconds=abs(peaks[1]-peaks[0])/HZ)
    marks = []
    for row in pilot_packets():
        marks.append({k: row[k] for k in (
            'shot', 'tick', 'requiredFeatures', 'groups', 'vertices', 'triangles',
            'uploads', 'probeTipMetres', 'segments', 'submit', 'behind', 'partial',
            'phaseIndex', 'rippleWeight', 'windXZ') if k in row})
    return dict(n=116, draft='drafts/116-revision-20261230.json', hz=HZ,
                changes=CHANGES, priorPoseReferences=PILOT_POSES,
                arrivals=arrivals, samples=marks,
                counts='Primary blades only. Uploads count individual vertex positions.',
                cpuOnly=True, nativeVerified=False, finalCapture=False, humanApproved=False,
                publicUseConfirmed=False, localReviewOnly=True)
