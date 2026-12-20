"""116. Seekable CPU model for a two-view reed demonstration, in metres at 60 Hz.

The hero strip and the project Reed_1 reference are separate objects. The latter,
guides and the overhead map never enter the illustrative grass triangle budget.
A logical texture row is an integer in [0,7], independent of world Z placement.
The texture has 256 columns, centred at (column+.5)/256, with horizontal repeat.
"""
from functools import lru_cache
from itertools import product
from math import cos, sin, radians, tan, floor, hypot, pi

import reeds116 as reeds


FPS = 60
CUES = ((3, 5), (6, 9), (10, 15), (16, 18), (19, 22), (23, 26), (29, 32),
        (33, 36), (37, 40), (41, 47), (48, 52), (53, 56), (57, 60), (61, 64))
VIEWS = {i: n for n, (a, b) in enumerate(CUES, 1) for i in range(a, b+1)}
GAME = (1, 2, 27, 28)
HALF = .04
SPACING = .25
# X, Z of the first root in each 8 x 8 plot. Far right is partially
# occluded. Far left leaves the view as the observer turns right.
ORIGINS = ((0., 0.), (2.25, 0.), (6., 4.5), (-8., 4.5))
EYE = (0., 1.8, -4.)
FOV = 104.
PROBES = (0., 2., 4.)
LAMP_RADIUS = 1.5
MODES = ('wind', 'lamp', 'straight', 'slide', 'bend', 'uniform', 'independent')


def smooth(u):
    u = min(1., max(0., u))
    return u*u*(3-2*u)


def _clock(i, tick, last):
    """Simulation frames. Negative values are pre-roll, not output timestamps."""
    local = 60*tick/last
    if 3 <= i <= 5:
        return max(0., (i-4)*60+local)
    if 16 <= i <= 18:
        return ((i-16)*60+local)*2/3
    if 29 <= i <= 32:
        return ((i-29) % 2)*60+local-120
    if i in (35, 62, 64):
        return min(60, tick)
    if i == 36:
        return 60
    if i == 37:
        return min(30, tick)
    if 38 <= i <= 40:
        return 30+max(0., (i-39)*60+local)
    if 41 <= i <= 47:
        # Replay the same two seconds as individual updates and as a shared strip.
        return min(120., (i-(41 if i < 44 else 44))*60+local)
    return 0.


def _basis(eye, yaw, pitch, width):
    # Positive yaw turns right. Positive pitch looks down. Width=0 is
    # perspective. The other views share the same 2:1 orthographic aperture.
    y, a = radians(yaw), radians(pitch)
    return dict(eye=list(eye), forward=[sin(y)*cos(a), -sin(a), cos(y)*cos(a)],
                right=[cos(y), 0., -sin(y)], up=[sin(y)*sin(a), cos(a), cos(y)*sin(a)],
                width=width, tanX=tan(radians(FOV/2)) if not width else 0.,
                near=.05, far=50.)


def ortho(target, width, yaw=0., pitch=0.):
    cam = _basis(target, yaw, pitch, width)
    cam['eye'] = [p-18*d for p, d in zip(target, cam['forward'])]
    return cam


def cameras(view, yaw, zoom):
    if view in (11, 12, 13):
        return [_basis(EYE, yaw, 11., 0.), ortho((.1, 0., 1.2), 25., pitch=90.)]
    if view in (5, 6):
        return [ortho((.18, .48, 0.), 3.1+1.3*(1-zoom), -16., 9.),
                ortho((.18, .48, 0.), 2.7)]
    first = ortho((2.18, .47, .72), 6.6, -10., 16.)
    if view == 7:
        return [first, ortho((2.18, .47, .72), 6.6, -10., 16.)]
    if view in (8, 9, 14):
        return [ortho((1.18, .47, .75), 5.3, -7., 15.), ortho((1.18, .45, 0.), 3.65)]
    if view == 3:
        return [first, ortho((2.0*(1-zoom), 0., .75*(1-zoom)), 6.-4.6*zoom, pitch=90.)]
    return [first, ortho((2.1, 0., .8), 6.2, pitch=90.)]


def local_point(camera, pt):
    delta = [a-b for a, b in zip(pt, camera['eye'], strict=True)]
    return [sum(d*b for d, b in zip(delta, camera[key])) for key in ('right', 'up', 'forward')]


def project(cam, point, panel=0):
    """Top-origin full 1080 square coordinates. Never mirror a point behind the eye."""
    if panel not in (0, 1):
        raise ValueError('Expected the upper or lower camera')
    x, y, depth = local_point(cam, point)
    if not cam['near'] <= depth <= cam['far']:
        return None
    width = cam['width'] or 2*depth*cam['tanX']
    return [540+1080*x/width, 270+540*panel-1080*y/width]


def roots(group):
    """World X, world Z and logical texture row. One plot has exactly 64 roots."""
    if type(group) is not int or not 0 <= group < 4:
        raise ValueError('Plot index must be 0..3')
    x, z = ORIGINS[group]
    for j in range(8):
        for k in range(8):
            yield x+k*SPACING, z+j*SPACING, j


def bounds(group):
    # Conservative envelope for the whole animation, not just this exposure.
    # Wind direction changes the crest arrival order, never the sign of bending.
    x, z = ORIGINS[group]
    return [x-HALF, 0., z-HALF, x+7*SPACING+.40+HALF, 1., z+7*SPACING+HALF]


def _planes(cam, x, y, depth):
    half = cam['width']/2 if cam['width'] else depth*cam['tanX']
    return depth-cam['near'], cam['far']-depth, half+x, half-x, half/2+y, half/2-y


def visibility(cam, box):
    """Conservative box vs six planes. A straddling group is retained."""
    corners = [local_point(cam, pt) for pt in product(*zip(box[:3], box[3:], strict=True))]
    tests = [_planes(cam, *p) for p in corners]
    outside = any(max(d) < -1e-8 for d in zip(*tests))
    return dict(visible=not outside, behind=max(p[2] for p in corners) < 0.,
                partial=not outside and any(min(d) < 0. for d in tests))


def field_of_view(cam, overhead, y=0.):
    """Clip the horizontal slice of the viewing volume to the overhead map.

    This is the overlay only. Culling uses the full height of the area box.
    """
    cx, _, cz = overhead['eye']
    half = overhead['width']/2
    polygon = [[cx+sx*half, y, cz+sz*half/2] for sx, sz in
               ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for plane in range(6):
        incoming, polygon = polygon, []
        for a, b in zip(incoming, incoming[1:]+incoming[:1]):
            u, v = [_planes(cam, *local_point(cam, point))[plane] for point in (a, b)]
            if u >= 0:
                polygon.append(a)
            if (u < 0) != (v < 0):
                polygon.append([x+(z-x)*u/(u-v) for x, z in zip(a, b)])
    return polygon


def strength(row, x, z=0., index=0, panel=0):
    """Read the underlying brightness or the temporary lamp rule at a fixed root."""
    mode = row['modes'][panel]
    if not 0 <= index < 8 or mode not in MODES:
        raise ValueError('Unknown sample')
    if mode == 'lamp':
        d = hypot(x-row['lampX'], z)
        return max(0., 1-(d/LAMP_RADIUS)**2)**2
    if mode in ('straight', 'slide', 'bend'):
        return row['amount']
    if mode == 'wind':
        return reeds.texture(x-row['phase'], index, row['modelSeconds'], row['speed'])
    tip = reeds.stem(x, index, row['modelSeconds'], mode=mode, speed=row['speed'])[-1]
    return (tip[0]-x)/.4


def uv(row, x, index):
    """Texel-centre coordinates for the shared wind texture, with repeat in U."""
    if not 0 <= index < 8:
        raise ValueError('Invalid texture row')
    return ((x-row['shift'])/8+.5/256) % 1., (index+.5)/8


def stem(row, x=0., z=0., index=0, segments=4, panel=0):
    """World centreline of a unit strip. Only the D5 counterexample slides."""
    if type(segments) is not int or segments not in (1, 2, 4) or not 0 <= index < 8:
        raise ValueError('Unsupported strip subdivisions or texture row')
    mode = row['modes'][panel]
    if mode in ('wind', 'uniform', 'independent'):
        seconds = row['modelSeconds']+row['phase']/row['speed']
        points = reeds.stem(x, index, seconds, segments, mode, row['speed'])
        return [[a, y, z] for a, y, _ in points]
    q = strength(row, x, z, index, panel)
    blend = row['fixed']
    return [[x+.40*q*(1-blend+blend*(k/segments)**2), k/segments, z]
            for k in range(segments+1)]


def ribbon(points):
    """Two vertices per level. Two triangles per interval. No duplicated seams."""
    verts = [[x+d, y, z] for x, y, z in points for d in (-HALF, HALF)]
    indices = [j+n for j in range(0, len(verts)-2, 2) for n in (0, 2, 1, 1, 2, 3)]
    return dict(vertices=verts, indices=indices)


def blocked(eye, target, points):
    """Does a ray to a distant sample hit this nearer strip at the same pixel?"""
    dz = target[2]-eye[2]
    if dz == 0:
        return False
    t = (points[0][2]-eye[2])/dz
    if not 0 < t < 1:
        return False
    x, y = [a+(b-a)*t for a, b in zip(eye[:2], target[:2])]
    if not 0 <= y <= 1:
        return False
    h = y*(len(points)-1)
    k = min(floor(h), len(points)-2)
    mid = points[k][0]*(k+1-h)+points[k+1][0]*(h-k)
    return abs(x-mid) <= HALF


def plot_stems(row, group):
    for x, z, index in roots(group):
        yield stem(row, x, z, index, row['segments'][group])


def describe_field(row):
    i, tick, last = row['id'], row['tick'], row['lastTick']
    simple = i > 55 or i == 55 and tick*2 >= last
    segments = [4, 4, 1, 1] if simple else [4]*4
    area = [bounds(j) for j in range(4)]
    masks = [visibility(row['top'], b) for b in area]
    active = [True, *([i >= 50]*3)]
    show = [int(on and state['visible']) for on, state in zip(active, masks)]
    budget = reeds.budget([reeds.Plot(n, bool(v)) for n, v in zip(segments, show)])
    row.update(segments=segments, areaBoxes=[x for b in area for x in b],
               active=[int(on) for on in active], submit=show,
               behind=[int(m['behind']) for m in masks], partial=[int(m['partial']) for m in masks],
               **budget, requests=budget['groups'],
               perGroup=[128*n*v for n, v in zip(segments, show)])
    # D12: the root, not the tip, of the far right probe is hidden behind
    # an actual segment of a near strip. This has no effect on submission.
    target = next(plot_stems(row, 2))
    near = list(plot_stems(row, 1)) if show[1] and show[2] else []
    row['blocked'] = [int(any(blocked(EYE, p, blade) for blade in near))
                      for p in (target[0], target[-1])]
    row['sight'] = target[0]+target[-1]


def pose(i, tick, last_tick=FPS):
    """The three timed comparisons run at real speed, then hold the result.

    Pass the final local frame number (N-1) as last_tick. A 30-frame interval
    requires 31 samples including the first crest. Other lines scale visually.
    """
    if type(i) is not int or i not in VIEWS:
        raise ValueError('Expected a 116 demonstration line')
    if type(tick) is not int or type(last_tick) is not int or not 0 <= tick <= last_tick or last_tick < 1:
        raise ValueError('Cue frame outside its clock')
    if (i in (35, 62, 64) and last_tick < 60) or (i == 37 and last_tick < 30):
        raise ValueError('Both timed crests must fit without retiming')
    u = tick/last_tick
    view = VIEWS[i]
    model = _clock(i, tick, last_tick)
    speed = 4. if view == 9 else -2. if i in (63, 64) else 2.
    phase = 2. if i in (63, 64) else 0.
    mode, amount, fixed = 'wind', 1., 1.
    lamp = 0.
    if view == 2:
        mode = 'lamp'
        lamp = -2+2*smooth(u) if i == 6 else 2*smooth((i-8+u)/2)
    if view == 5:
        mode = 'straight' if i <= 20 else 'slide'
        amount = smooth(i-21+u)
        fixed = 0.
    if view == 6:
        mode = 'bend'
        fixed = smooth(i-23+u)
        amount = 1. if i != 26 else .5+.5*cos(2*pi*u)
    yaw = 66*smooth(i-57+u) if view == 13 else 0.
    zoom = smooth(i-13+u) if view == 3 else smooth(i-19+u)
    top, bottom = cameras(view, yaw, zoom)
    if i in (48, 49):
        bottom = ortho((1., 0., .875), 5., pitch=90.)
    modes = ['uniform', 'independent'] if view == 7 else [mode, mode]
    pair = view in (8, 9, 14)
    close = view in (5, 6)
    field = view in (11, 12, 13)
    probes = () if field else PROBES[:1] if close else PROBES[:2] if pair else PROBES
    rings = [] if field else [0.] if view in (1, 3, 5, 6) else [0., 2.]
    row = dict(id=i, view=view, stage=i-CUES[view-1][0], tick=tick, lastTick=last_tick,
               u=u, seconds=tick/FPS, modelFrame=model, modelSeconds=model/FPS,
               speed=speed, phase=phase, shift=phase+speed*model/FPS,
               modes=modes, focus=(0 if i <= 30 else 1) if view == 7 else -1,
               amount=amount, fixed=fixed, lampX=lamp, lampRadius=LAMP_RADIUS,
               rings=rings, probeX=list(probes), yaw=yaw, top=top, bottom=bottom,
               field=field, close=close, showTexture=view in (3, 4, 8, 9, 10, 14),
               grid=12 <= i <= 18, heroReference=not field,
               modeStage='individual' if 41 <= i <= 43 else 'shared' if 44 <= i <= 47 else '',
               showNodes=close and i >= 20,
               highlight={22: 0, 23: 0, 24: 4, 25: 2}.get(i, -1))
    row['probeBrightness'] = [strength(row, x) for x in probes]
    row['probeOffsets'] = [round(p[0]-x, 10) for x in probes for p in stem(row, x)]
    if pair:
        row.update(distance=2., arrivalTicks=[60 if speed < 0 else 0,
                                             60 if speed == 2 else 30 if speed == 4 else 0],
                   lagTicks=round(FPS*2./abs(speed)), referenceTicks=60)
    if field:
        describe_field(row)
    return row


def labels(row):
    """Korean top and bottom labels. Counts refer to the main model only."""
    i, v = row['id'], row['view']
    if v == 1:
        return '왼쪽 고리를 보세요', '뿌리는 그대로, 물결은 오른쪽으로'
    if v == 2:
        return '손전등으로 비유하면', '빛이 닿은 곳만 숙여요'
    if v == 3:
        return ('밝기를 그린 그림 한 장', '뿌리 아래의 한 칸' if i < 15 else '밝을수록 더 많이 휘어요')
    if v == 4:
        return '오른쪽으로 흐르는 무늬', '끝 이동   '+'  /  '.join(
            f'{b*40:.0f}' for b in row['probeBrightness'])+' cm'
    if v == 5:
        return ('한 가닥을 확대하면' if i < 20 else '네 마디  ·  다섯 높이',
                '바닥 핀을 보세요' if i < 21 else f"뿌리도 {100*row['probeOffsets'][0]:.0f} cm 이동")
    if v == 6:
        a, _, b, _, c = row['probeOffsets']
        return ('높이에 따라 다르게', f'뿌리 {100*a:.0f}    중간 {100*b:.0f}    끝 {100*c:.0f} cm')
    if v == 7:
        return '전부 같은 박자', '서로 다른 박자'
    if v in (8, 9):
        progress = min(row['modelFrame'], row['lagTicks'])
        if i in (33, 34):
            return '두 노란 고리', '두 뿌리 사이  2 m'
        a = f"무늬 속도  {row['speed']:.0f} m/s"
        b = f'첫 고리부터  {progress/60:.2f}초'
        if progress == row['lagTicks']:
            b = '시차  1초  ·  60틱' if v == 8 else '시차  0.5초  ·  앞 실험은 1초'
        return a, b
    if v == 10:
        if i < 44:
            return '한 가닥씩 고쳐 보낸다면?', '점마다 새 위치를 전달하는 예'
        return '같은 띠를 여러 곳에', '그릴 때 점을 옮겨요' if i < 46 else '점의 위치를 계산하는 정점 셰이더'
    if v == 11:
        if i < 50:
            return '8줄에 8가닥씩', '한 묶음 64가닥  ·  요청 한 번'
        return '64가닥씩 네 묶음', '삼각형  256 × 4 × 2 = 2,048개'
    if v == 12:
        if row['segments'][2] == 4:
            return '멀리 있는 두 묶음', '밑동이 가려져도 끝은 보여요'
        return '먼 두 묶음만 한 마디', '삼각형  1,024 + 256 = 1,280개'
    if v == 13:
        if i >= 59:
            return '처음 본 물결을 떠올려 보세요', '과연 무엇이 이동했을까요?'
        msg = ('묶음 전체가 카메라 뒤에 있어요' if row['behind'][3] else
               '한 묶음이 화면 밖으로 나갔어요' if not row['submit'][3] else '카메라가 오른쪽으로 돌아요')
        return msg, f"{row['groups']}묶음  ·  삼각형 {row['triangles']:,}개"
    return ('무늬가 오른쪽으로' if i < 63 else '무늬를 왼쪽으로',
            '왼쪽부터 숙여요' if i < 63 else '오른쪽부터 숙여요')


def scene(row):
    """Unity packet. Root triples are (x,z,texture row). Batch once per active plot.

    For a submitted plot use its fixed roots even if another blade hides some.
    The diagram keeps all four outlines. The static reference FBX, the diagram
    and measurement marks are never submitted as part of those plot batches.
    """
    if row != pose(row['id'], row['tick'], row['lastTick']):
        raise ValueError('Stale 116 state')
    if row['field']:
        anchors = [p for group in range(4) for p in roots(group)]
    elif row['close']:
        anchors = [(0., 0., 0)]
    else:
        size = 5 if row['view'] in (8, 9, 14) else 9
        anchors = [(k*.5, j*SPACING, j) for j in range(8) for k in range(size)]
    packet = dict(row, roots=[v for xyz in anchors for v in xyz],
                  referenceXYZ=[] if row['field'] else [-.53, 0., .7],
                  halfWidth=HALF, textureSize=[256, 8])
    # Ground-plan texture and side strip both sample the same logical rows.
    if not row['field']:
        packet['probeXYZ'] = [a for k in (0, 1) for x in row['probeX']
                              for pt in stem(row, x, panel=k) for a in pt]
        if row['view'] == 10:
            # Only the first demonstration uploads per-blade positions. The
            # second uses one straight strip, static roots and the clock.
            shared = ribbon([[0., k/4, 0.] for k in range(5)])
            packet['indices'] = shared['indices']
            packet['templateXYZ'] = [v for pt in shared['vertices'] for v in pt]
            packet['updatedXYZ'] = []
            if row['modeStage'] == 'individual':
                packet['updatedXYZ'] = [v for x, z, j in anchors
                                        for pt in ribbon(stem(row, x, z, j))['vertices'] for v in pt]
    elif row['view'] == 13:
        for y, field in ((0., 'groundOutline'), (1., 'tipOutline')):
            packet[field] = [v for pt in field_of_view(row['top'], row['bottom'], y) for v in pt]
    return packet


@lru_cache(maxsize=1)
def crossing_ticks():
    """Bracket the actual frustum exit and the later behind-eye crossing."""
    changes = []
    previous = None
    for tick in range(61):
        p = pose(57, tick)
        current = p['partial'][3], p['submit'][3], p['behind'][3]
        if previous is not None and previous != current:
            changes.extend((tick-1, tick))
        previous = current
    return tuple(sorted(set(changes)))


EXTRA = {4: (15, 45), 6: (15, 45), 8: (15, 45), 9: (15, 45), 13: (15, 45),
         17: (29, 31), 21: (15, 45), 23: (15, 45), 26: (15, 45),
         35: (1, 15, 45, 59), 37: (1, 15, 29, 31), 55: (29, 31),
         62: (1, 59), 64: (1, 15, 45, 59)}


def pilot():
    for i in VIEWS:
        marks = {0, 30, 60, *EXTRA.get(i, ())}
        if i == 57:
            marks.update(crossing_ticks())
        for tick in sorted(marks):
            yield pose(i, tick)


def pilot_rows():
    return list(pilot())
