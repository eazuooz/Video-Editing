"""Trial schedule and independent projection checks for the wave tank. Lengths in mm."""
from functools import lru_cache
from hashlib import sha256
from math import cos, radians, sin

import numpy as np
import ripple113 as ref


FRONT_BOTTOM = 480
WATERLINE = 389
TILT = 18
PITCH = 50
WIDTH = 1080
CHECK_WIDTH = 375
SAMPLE_TICKS = (-1, 0, 1, 8, 9, 10, 44, 45, 46, 53, 54, 55)


def layout(row, panel):
    """One experiment per column. Front and overhead use the exact same 3-D mesh."""
    count = len(row['panels'])
    if type(panel) is not int or not 0 <= panel < count:
        raise ValueError('Invalid 113 column')
    w = WIDTH//count
    v = row['view']
    graph = row['ruler'] or 2 <= v <= 4
    lower = 800 if row['ruler'] else 748 if graph else WIDTH
    # Close inset covers all four neighbours even around the outer rim probe.
    centre = 45 if 6 <= row['id'] <= 23 or v == 10 else 57 if v == 5 else 60
    zoom = (1320 if v in (2, 3, 4) else 5180 if v == 5 else
            3050 if v == 1 and count == 2 else 2920 if count == 2 else 5050)
    return dict(left=panel*w, width=w, middle=panel*w+w/2, focus=centre,
                frontSpan=6200/count, overheadSpan=zoom, floor=lower,
                graph=graph, zero=945 if row['ruler'] else 907,
                pxPerMm=20. if row['ruler'] else 5.4, axis=60 if row['ruler'] else 45)


def front(row, panel, x, height, z):
    v = layout(row, panel)
    k = v['width']/v['frontSpan']
    theta = radians(TILT)
    return (v['middle']+(x-v['focus'])*PITCH*k,
            WATERLINE+(z-60)*PITCH*sin(theta)*k-height*cos(theta)*k)


def overhead(row, panel, x, z):
    v = layout(row, panel)
    k = v['width']/v['overheadSpan']
    return (v['middle']+(x-v['focus'])*PITCH*k,
            (FRONT_BOTTOM+v['floor'])/2+(z-60)*PITCH*k)


def graph(row, panel, x, height):
    v = layout(row, panel)
    return (v['middle']+(x-v['axis'])*PITCH*v['pxPerMm']/row['sectionScale'],
            v['zero']-height*v['pxPerMm'])


def series_point(row, panel):
    """The signed point is an independent readout, separate from the water geometry."""
    v = layout(row, panel)
    x = v['axis']
    h = ref.surface(row['panels'][panel]['run'], row['frame'])
    if 'probe' in row:
        x = row['probe']['x']
    return graph(row, panel, x, float(h[60, x]))


@lru_cache(maxsize=512)
def field_hash(run, frame):
    q = np.rint(ref.surface(run, frame)*1e6).astype('<i4')
    return sha256(q.tobytes()).hexdigest()


def pilot():
    """Keep distinct model instants per cue. Include every D9 recovery tick."""
    seen = set()
    for row in ref.pilot():
        i, frame = row['id'], row['frame']
        if (i, frame) in seen:
            continue
        seen.add((i, frame))
        yield row
        if i in (44, 45) and row['tick'] == 0:
            a, b = ref.CLOCK[i]
            for f in range(a+1, b):
                seen.add((i, f))
                yield ref.pose(i, ((f-a)*ref.FPS+b-a-1)//(b-a))


def envelope(row, panel):
    """Bounds of the measured points, before considering occlusion in the real image."""
    v = layout(row, panel)
    points = []
    plate = row['panels'][panel]
    for e in plate['contacts']:
        points.append(front(row, panel, e['x'], e['jumpMm'], e['z']))
    for x, z in ([(row['probe']['x']+dx, 60+dz) for dx, dz in ((0,0), (1,0), (-1,0), (0,1), (0,-1))]
                 if row['view'] == 4 else [(p['x'], p['z']) for p in plate['contacts']]):
        points.append(overhead(row, panel, x, z))
    if v['graph']:
        points.append(series_point(row, panel))
    return points
