"""Camera and trial packet for the independent concertina rig. All distances in cm."""
from math import atan2, cos, degrees, dist, radians, sin

import grip111 as rig


# Top: chest, arms, and stage. Bottom: detail from another direction.
# (left, top, width, height) in PNG coordinates.
PANELS = ((0, 0, 1080, 648), (0, 648, 1080, 432))
WIDE = (10., 6., 12., 0., 9., 184.)
CONTACT = (26., -18., 33., 25., 32., 56.)
ARM = (32., -16., 14., -34., -14., 112.)
RAIL = (49., -18., 33., 16., 31., 74.)
JOINTS = ('shoulder', 'elbow', 'wrist')
POINTS = ('leftShoulder', 'leftElbow', 'leftWrist', 'target', 'leftPalm', 'leftHandle',
          'rightShoulder', 'rightElbow', 'rightWrist', 'rightPalm', 'rightHandle',
          'leftPlate', 'rightPlate')


def detail(view, cue, arm):
    if cue == 8:
        return (-17., -18., 33., -25., 32., 56.)
    if view == 4:
        # DOWN is the bend guide throughout D4. Look along the plane normal
        # so the angle in this view equals the 3-D angle at the elbow.
        x, _, z = rig.sub(arm['wrist'], arm['shoulder'])
        return (18+x/2, -14., z/2, degrees(atan2(z, -x)), 0., 100.)
    if view == 5:
        return ARM
    if view in (7, 8):
        return RAIL
    return CONTACT


def project(point, camera, panel):
    cx, cy, cz, yaw, pitch, span = camera
    x, y, z = rig.sub(point, (cx, cy, cz))
    a, b = radians(yaw), radians(pitch)
    across = x*cos(a)-z*sin(a)
    up = y*cos(b)-(x*sin(a)+z*cos(a))*sin(b)
    left, top, w, h = PANELS[panel]
    return left+w/2+across*w/span, top+h/2-up*w/span


def margin(pixel, panel):
    left, top, w, h = PANELS[panel]
    x, y = pixel
    return min(x-left, left+w-x, y-top, top+h-y)


def required(shot, panel):
    if panel == 0:
        return POINTS
    if shot['id'] == 8:
        return ('rightWrist', 'rightPalm', 'rightHandle')
    if shot['view'] in (4, 5):
        return ('leftShoulder', 'leftElbow', 'leftWrist', 'target')
    return ('leftWrist', 'target', 'leftPalm', 'leftHandle', 'leftPlate')


def geometry(shot, panel):
    camera = shot['wide'] if panel == 0 else shot['detail']
    return {name: project(shot[name], camera, panel) for name in POINTS}


def packet(view, group, index, cue, sample):
    arm = sample['leftArm']
    row = dict(view=view, group=group, index=index, id=cue, wide=WIDE, detail=detail(view, cue, arm))
    for side in ('left', 'right'):
        for name in JOINTS:
            row[side+name.capitalize()] = sample[side+'Arm'][name]
    for key in ('width', 'rail', 'leftPlate', 'rightPlate', 'leftHandle', 'rightHandle',
                'leftPalm', 'rightPalm', 'target', 'wristYaw', 'targetYaw', 'handleYaw',
                'leftGap', 'rightGap', 'wristGap', 'orientationError', 'distance', 'track'):
        row[key] = sample[key]
    row.update(angle=arm['elbowDegrees'], bend=arm['bend'], rightYaw=sample['handleYaw']-15.)
    # D3 only needs the previous target as a ghost. All grips use the same offset.
    row['previousTarget'] = rig.instrument(rig.BASE_RIGHT, rig.SMALL[0], 0.)[2].p
    if view == 5:
        row['trail'] = [x for point in ELBOW_ARC[max(0, index-28):index+1:2] for x in point]
    return row


ELBOW_ARC = tuple(sample['leftArm']['elbow'] for sample in rig.swivel())


def cue_for(view, group, i):
    """Pose indices are independent of speech duration. No audio lock is implied."""
    if view == 1:
        return 5 if i == 0 else 6 if i == 1 else 7
    if view == 6:
        return 29 if i < 2 else 30 if i <= 20 else 31 if i <= 35 else 32
    if view == 4:
        return next(c for c, end in enumerate((4, 9, 15, 48, 60, 120), 16) if i <= end)
    if view == 5:
        return next(c for c, end in enumerate((4, 48, 54, 60, 75, 105, 120), 22) if i <= end)
    if view == 7:
        return 38 if group == 'play' or i >= 51 else 37 if i > 1 else 35+i
    if view == 8:
        return 41 if group == 'play' else 39 if i == 0 else 40
    raise ValueError((view, group, i))


def sequence():
    """Use the full numerical trials, including matching before/after swap clocks."""
    trials = rig.trials()
    for view, groups in enumerate(trials.values(), 1):
        for name, rows in groups.items():
            if view == 1:
                yield packet(view, name, 0, 4, rows[0])
            if view == 2:
                for cue in range(8, 13):
                    yield packet(view, name, 0, cue, rows[0])
                continue
            if view == 3:
                for cue, i in ((13, 0), (13, 1), (14, 1), (15, 1)):
                    yield packet(view, name, i, cue, rows[i])
                continue
            order = range(len(rows))
            if view in (7, 8) and name == 'play':
                # Start at maximum width so the end of the slide and start
                # of playback coincide. Retain the original trial indices.
                order = (*range(60, 121), *range(1, 61))
            for i in order:
                yield packet(view, name, i, cue_for(view, name, i), rows[i])


def pilot():
    """Key poses, reach transition neighbours and one or more poses per line."""
    seen = set()
    included = set()
    for shot in sequence():
        i, view = shot['index'], shot['view']
        key = (shot['id'], shot['group'])
        swap = view in (1, 6)
        selected = i in (0, 1, 2, 15, 30, 45, 59, 60, 61, 75, 90, 105, 119, 120, 121)
        if swap:
            selected = i in (0, 1, 2, 16, 21, 31, 36, 46, 60, 61, 62, 76, 91, 106, 120, 121)
        if view in (7, 8) and abs(shot['distance']-rig.UPPER-rig.FORE) < .85:
            selected = True
        if (key not in seen or selected) and (key, i) not in included:
            yield shot
            included.add((key, i))
        seen.add(key)


def visible_gap(shot, panel=1, width=375):
    p = geometry(shot, panel)
    return dist(p['leftWrist'], p['target'])*width/1080
