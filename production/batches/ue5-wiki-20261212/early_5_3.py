"""Pictures of lesson 5.3: a character stands on the floor, gets a motion, and goes forward. Format in early.py, takes in viewport/takes_5_3.py.

The films show the practice character of the engine. Its capsule, its bones and the places of its feet are drawn over them from what is
written beside every picture; bones and steps come from the two animation files themselves (viewport/gait.py).
Colours: orange = capsule, gold = bones and their motion, blue = where the whole body is.
"""
from early_5_2 import *
import gait as g

ROUND = g.length('walk')                     # seconds of the walking file: four steps
SHELL, ARROW = '#FF9A2E', '#A9C6FF'          # capsule, and the arrow that points to the front of a character
STAND_BAR, WALK_BAR = '#5C4A78', '#8C4F8C'   # sections of the Sequencer
WALK_FRAMES = round(ROUND * 30)


def endless(n, limit):
    """Picture of a take that repeats the walk, also after the end of the take."""
    n = max(0, n)
    while n >= limit:
        n -= ROUND * 60 * math.ceil((n - limit + 1) / (ROUND * 60))
    return max(0, min(limit - 1, round(n)))


def places(take, n, who='Body', pose=None):
    """The joints of a character at picture n, in the level."""
    v = states_of(take)[n]['values']
    tail = who.removeprefix('Body')
    mid, mesh = v['Character' + tail]['loc'], v['Mesh' + tail]
    clip, second = pose or v.get(who, {}).get('pose') or ('rest', 0.)
    return g.standing(g.pose(clip, second), tuple(a + b for a, b in zip(mid, mesh['loc'])), mesh['rot'][1])


def bones(im, at, p, color=GOLD, width=8, only=None, dot=8):
    limbs = [(a, b) for a, b in g.LIMBS if only is None or (a in only and b in only)]
    sketch(im, [([at(p[a])[:2], at(p[b])[:2]], color, width) for a, b in limbs])
    for n in sorted({n for pair in limbs for n in pair}):
        x, y = at(p[n])[:2]
        circle(im, round(x), round(y), dot, ivory, color, 3)


def shell(mid, r=34., half=88.):
    """The lines of a capsule in the level, as the editor draws them."""
    x, y, z = mid
    s = half - r
    turn = [(math.cos(a), math.sin(a)) for a in np.linspace(0, math.tau, 41)]
    out = [[(x + r * c, y + r * q, z + up) for c, q in turn] for up in (-s, s)]
    out += [[(x + r * c, y + r * q, z - s), (x + r * c, y + r * q, z + s)] for c, q in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    for sign in (1, -1):
        out.append([(x + r * c, y, z + sign * (s + r * q)) for c, q in turn[:21]])
        out.append([(x, y + r * c, z + sign * (s + r * q)) for c, q in turn[:21]])
    return out


def behind(eye, p, lo, hi):
    """Does the box lie between the eye and the point?"""
    a, b = 0., .999
    for e, q, l, h in zip(eye, p, lo, hi):
        if abs(q - e) < 1e-9:
            if not l <= e <= h:
                return False
            continue
        u, v = sorted(((l - e) / (q - e), (h - e) / (q - e)))
        a, b = max(a, u), min(b, v)
    return a < b


def capsule(im, at, mid, color=SHELL, width=4, eye=None, box_=None):
    """The capsule as lines; what a box of the level hides is left out."""
    for path in shell(mid):
        if box_ and len(path) == 2:
            path = [tuple(a + (b - a) * k / 24 for a, b in zip(*path)) for k in range(25)]
        runs = [[]]
        for q in path:
            if box_ and behind(eye, q, *box_):
                runs.append([])
            else:
                runs[-1].append(at(q)[:2])
        sketch(im, [(r, color, width) for r in runs if len(r) > 1])


def dot3(im, at, p, color, text=None, side=1, size=40, r=15):
    """A point of the level with a plate beside it."""
    x, y = at(p)[:2]
    circle(im, round(x), round(y), r, color, ivory, 4)
    if text:
        w = ImageDraw.Draw(im).textlength(text, font=font(size)) + 48
        plate(im, x + side * (r + 26 + w / 2), y, text, color, size)


def front(im, at, mid, far=92., color=ARROW, text=None):
    """The arrow of a character: its front."""
    x, y, z = mid
    a, b = at((x, y, z))[:2], at((x + far, y, z))[:2]
    base.shaft(im, a, b, color, 1, 9)
    if text:
        plate(im, b[0] + 50 + ImageDraw.Draw(im).textlength(text, font=font(40)) / 2, b[1], text, color, 40)


def floor_line(im, at, x=0., color=RED, width=9, wide=120.):
    sketch(im, [([at((x, -wide, 1.5))[:2], at((x, wide, 1.5))[:2]], color, width)])


def dim(im, q):
    if q > 0:
        im.paste(Image.blend(im, Image.new('RGB', im.size, '#05080A'), q))


def loc_of(take, n, who):
    return states_of(take)[n]['values'][who]['loc']


def number(who, axis, word='loc'):
    return lambda s: f"{s['values'][who][word][axis] + 0.:.0f}" + ('°' if word == 'rot' else '')


CAPSULE_IS = values(1310, 60, 'Character', [('위치  X', '0'), ('위치  Y', '0'), (('위치  Z', 'gold'), number('Character', 2))], 550)
CAPSULE_HIGH = values(1310, 60, 'Character', [('위치  X', '0'), ('위치  Y', '0'), (('위치  Z', 'gold'), '바닥 높이 + 90')], 550)          # the same place on a floor that is not at height 0
MESH_IS = values(1310, 60, 'Mesh', [(('위치  Z', 'gold'), number('Mesh', 2)), ('회전  Z', number('Mesh', 1, 'rot'))], 550)
MESH_TURNS = values(1310, 60, 'Mesh', [('위치  Z', number('Mesh', 2)), (('회전  Z', 'gold'), number('Mesh', 1, 'rot'))], 550)


def figure(im, x, floor, h, clip, second, color=GOLD, width=5, far='#8A6A20'):
    """A small side view of a pose, drawn from the file: h pixels tall, standing on `floor`, looking to the right."""
    p = g.pose(clip, second)
    s = h / 182.
    mid = p['pelvis'][1]

    def at(n):
        return x + (p[n][1] - mid) * s, floor - p[n][2] * s
    for side, col in (('_r', far), ('_l', color)):
        sketch(im, [([at(a), at(b)], col, width) for a, b in (('pelvis', 'thigh' + side), ('thigh' + side, 'calf' + side), ('calf' + side, 'foot' + side), ('foot' + side, 'ball' + side),
                                                              ('spine_03', 'upperarm' + side), ('upperarm' + side, 'lowerarm' + side), ('lowerarm' + side, 'hand' + side))])
    sketch(im, [([at('pelvis'), at('spine_02'), at('neck_01')], color, width + 2)])
    hx, hy = at('head')
    circle(im, round(hx), round(hy - 6 * s), max(6, round(10 * s)), color, color, 1)


# --- 1-7: bones and place ----------------------------------------------------------------------------------------------------------

HALF = ROUND * 60 / 4                        # pictures of one step


def hook(im, t, starts, j, dt):
    first = max(0., 10 * HALF - (starts[3] - .15) * 60)          # ten steps are done when the third line ends
    n = first + t * 60
    skip = max(0, int(((starts[3] - .15) * 60 - 10 * HALF) / HALF))          # a slower voice leaves room for more: the count then starts later
    at = film(im, '5.3-spot', endless(n, 600))
    if j == 0:
        plate(im, 420, 110, '걷는 동작', GOLD, 48)
    if j >= 2:
        floor_line(im, at)
        x, y = at((0., 120., 0.))[:2]
        plate(im, x + 170, y - 6, '출발선', RED, 42)
        plate(im, 420, 110, f'{min(10, max(0, int(n / HALF) - skip))}걸음', GOLD, 56)
    if j == 3:
        plate(im, 1440, 110, '무엇이 빠졌을까?', ivory, 48)


def today(im, t, starts, j, dt):
    sequencer_intro(im, t, starts, '5.3 캐릭터 세우고 걷게 하기', [(1, '바닥에 세우기', 'Character와 Mesh', ('5.3-put', 640), (430, 200, 1490, 870)), (2, '서 있다가 걷기', '시퀀서 (Sequencer)', ('5.3-wait', 220), (430, 200, 1490, 870)),
                          (2, '앞으로 보내기', '위치 X', ('5.3-walk', 260), (520, 240, 1500, 860))])


def only_place(im, t, starts, j, dt):
    n = min(299, round(max(0., t - .5) * 60))
    at = film(im, '5.3-slide', n)
    x = loc_of('5.3-slide', n, 'Character')[0]
    if j == 0:
        plate(im, 420, 110, '위치만 옮기기', BLUE, 48)
    if j == 1:
        a, b = at((-190., 60., 2.))[:2], at((x, 60., 2.))[:2]
        if b[0] - a[0] > 40:
            base.shaft(im, a, b, BLUE, 1, 9)
    if j == 2:
        plate(im, 960, 110, '다리도 팔도 그대로', RED, 48)


def inside(im, t, starts, j, dt):
    n = endless(t * 60, 480)
    at = film(im, '5.3-inside', n)
    p = places('5.3-inside', n)
    if j < 2:
        for k, (joint, text, side) in enumerate((('calf_l', '무릎', 1), ('foot_l', '발목', 1))):
            if j == k:
                x, y = at(p[joint])[:2]
                ring(im, x, y, 46, GOLD, 6)
                plate(im, x + 180, y, text, GOLD, 46)
        return
    q = ramp(dt, .1, .7)
    dim(im, .62 * q)
    fade(im, q, lambda im: bones(im, at, p))
    if dt > 1.1:
        plate(im, 1420, 120, '뼈대  (Skeleton)', GOLD, 50)


ARM = ('clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l')


def linked(im, t, starts, j, dt):
    n = min(479, 200 + round(dt * 60)) if j == 3 else min(200, round(t * 60))
    at = film(im, '5.3-elbow', n)
    p = g.standing(g.arm(n), (0., 0., 0.))
    if j == 0:
        x, y = at(p['lowerarm_l'])[:2]
        ring(im, x, y, 50, GOLD, 6)
        plate(im, x + 20, y + 110, '팔꿈치', GOLD, 46)
    elif j == 1:
        x, y = at(p['hand_l'])[:2]
        ring(im, x, y - 24, 62, BLUE, 6)
        plate(im, x + 170, y - 24, '손', BLUE, 46)
    else:
        q = ramp(dt, .1, .6) if j == 2 else 1
        dim(im, .5 * q)
        fade(im, q, lambda im: bones(im, at, p, only=ARM, width=12, dot=12))
        for k, (a, b, text) in enumerate((('upperarm_l', 'lowerarm_l', '위팔'), ('lowerarm_l', 'hand_l', '아래팔'))):
            (x0, y0), (x1, y1) = at(p[a])[:2], at(p[b])[:2]
            if j == 3 or dt > .5 + .4 * k:
                up = (0, 84) if k == 0 else (150, 0)
                plate(im, (x0 + x1) / 2 + up[0], (y0 + y1) / 2 + up[1], text, (GOLD, BLUE)[k], 42)
        if j == 3:
            x, y = at(p['upperarm_l'])[:2]
            ring(im, x, y, 44, RED, 6)


def knee(side):
    return lambda f: g.bend(g.pose('walk', f / 30), (f'thigh_{side}', f'calf_{side}', f'foot_{side}'))


def recorded(im, t, starts, j, dt):
    n = min(599, round(t * 60))
    f = min(WALK_FRAMES, n / 8)
    till = f if j == 0 else f + (WALK_FRAMES - f) * ramp(dt, .2, 1.2) if j == 1 else WALK_FRAMES
    at, plot, v = duet(im, '5.3-slow', n, [(knee('r'), BLUE, 6, till), (knee('l'), GOLD, 8, till)], f, low=0, high=100, first=0, last=WALK_FRAMES, across=(0, 10, 20, 30, 40, 50), name='무릎이 굽은 각도',
                       keys=(), ticks=[(0, '0°'), (30, '30°'), (60, '60°'), (90, '90°')])
    p = places('5.3-slow', n)
    for side, color in (('r', BLUE), ('l', GOLD)):
        x, y = at(p['calf_' + side])[:2]
        circle(im, round(x), round(y), 16, color, ivory, 4)
    if j == 2:
        plate(im, 1505, 862, '애니메이션 시퀀스  (Animation Sequence)', GOLD, 36)


def narrow_wide(im, left, right, names, on=(0, 1)):
    """One take in a narrow window and one as a whole beside it."""
    out = []
    for k, (rect, (take, n)) in enumerate(zip(((30, 170, 700, 722), (730, 170, 1890, 722)), (left, right))):
        out.append(window(im, rect, take, n, color=GOLD if k in on else LINE))
        tx(im, ((rect[0] + rect[2]) / 2, 118), names[k], 46, GOLD if k in on else SUB, 'mm')
    return out


def two_things(im, t, starts, j, dt):
    a, b = endless(t * 60, 480), min(299, round(max(0., (t - (starts[1] + 1.2 if len(starts) > 1 else 0)) * 60)))
    late = j == 1 and dt > 1.4
    left, right = narrow_wide(im, ('5.3-inside', a), ('5.3-slide', b), ('뼈의 움직임', '몸의 위치'), on=((0, 1) if j != 1 else (1,) if late else (0,)))
    if j >= 1:
        bones(im, left, places('5.3-inside', a), width=6, dot=6)
        if j == 2 or late:
            x = loc_of('5.3-slide', b, 'Character')[0]
            p, q = right((-190., 60., 2.))[:2], right((x, 60., 2.))[:2]
            if q[0] - p[0] > 30:
                base.shaft(im, p, q, BLUE, 1, 8)


# --- 8-21: the capsule and the body ------------------------------------------------------------------------------------------------

def the_capsule(im, t, starts, j, dt):
    n = 0 if j == 0 else min(359, 24 + round((t - starts[1]) * 60))
    at = film(im, '5.3-empty', n)
    mid = loc_of('5.3-empty', n, 'Character')
    capsule(im, at, mid, width=5, eye=states_of('5.3-empty')[n]['eye'], box_=((200.5, -170., 0.), (230., 170., 220.)))
    x, y = at(mid)[:2]
    if j == 0:
        plate(im, x + 270, y, '캡슐  (Capsule)', SHELL, 46)
    elif j == 1 and n < 110:
        x, y = at((mid[0], mid[1], mid[2] - 88.))[:2]
        if n > 66:
            plate(im, x + 200, y - 10, '바닥', GREEN, 44)
    elif j == 1:
        if n > 200:
            plate(im, x - 200, y - 60, '벽', RED, 44)
    else:
        plate(im, x - 330, y + 40, '몸은 아직 없다', RED, 44)


FILES = [('TutorialTPP', '스켈레탈 메시', 'Skeletal Mesh'), ('TutorialTPP_AnimBlueprint', '애니메이션 블루프린트', 'Animation Blueprint'), ('TutorialTPP_Mat', '머티리얼', 'Material'),
         ('TutorialTPP_PhysicsAsset', '피직스 에셋', 'Physics Asset'), ('TutorialTPP_Skeleton', '스켈레톤', 'Skeleton')]


def five_names(im, t, starts, j, dt):
    box(im, (150, 46, 1770, 868), PANEL, 14, LINE, 3)
    typed = 'TutorialTPP'[:max(0, round(11 * ramp(t, .5, 1.5)))]
    box(im, (190, 82, 1130, 160), '#0F0F0F', 10, GOLD if j == 0 else LINE, 5 if j == 0 else 3)
    tx(im, (230, 121), typed or '에셋 검색', 44, ivory if typed else FADED, 'lm')
    if j == 0:
        return
    tx(im, (230, 206), '이름', 32, SUB, 'lm')
    tx(im, (1010, 206), '종류', 32, GOLD if j == 2 else SUB, 'lm')
    ln(im, [(190, 236), (1730, 236)], LINE, 3)
    for k, (name, kind, english) in enumerate(FILES):
        y = 300 + 112 * k

        def row(im):
            box(im, (200, y - 32, 264, y + 32), '#C9A24A', 8)
            tx(im, (300, y), name, 44, ivory, 'lm')
            tx(im, (1010, y), kind, 40, GOLD if j == 2 else SUB, 'lm')
            tx(im, (1724, y), english, 25, FADED, 'rm')
            ln(im, [(190, y + 56), (1730, y + 56)], GRID, 2)
        fade(im, 1 if j == 2 else ramp(dt, .2 + .25 * k, .45 + .25 * k), row)
    if j == 2:
        sketch(im, [([(985, 178), (1748, 178), (1748, 804), (985, 804), (985, 178)], GOLD, 6)])


def by_kind(im, t, starts, j, dt):
    n = round(t * 40) % 300
    rects = [(60, 130, 942, 760), (978, 130, 1860, 760)]
    at = window(im, rects[0], '5.3-rest', n, .5, GOLD if j != 1 else LINE)
    p = places('5.3-rest', n)
    bones(im, at, p, color=GOLD, width=5, dot=5)
    box(im, rects[1], '#0C1013', 10, GOLD if j == 1 else LINE, 4)
    move = rects[1][0] - rects[0][0]
    bones(im, lambda q: (at(q)[0] + move, at(q)[1]), p, color=GOLD if j >= 1 else FADED, width=8, dot=8)
    for k, (name, kind, english) in enumerate((FILES[0], FILES[4])):
        x = (rects[k][0] + rects[k][2]) / 2
        tx(im, (x, 66), name, 44, ivory if (j == 1) == (k == 1) else SUB, 'mm')
        tx(im, (x, 818), f'{kind}  ({english})', 42, GOLD if (j == 1) == (k == 1) else SUB, 'mm')
    if j == 2:
        plate(im, 500, 196, '이것을 쓴다', GREEN, 44)


def from_above(im, rect, dt):
    """The character seen from above, X to the right as on the film and the viewer below: the face looks 90 degrees away from the arrow.

    On the film the camera stands low and to one side, and two arrows at a right angle look like opposite ones there.
    """
    x0, y0 = rect[:2]
    box(im, rect, PANEL, 16, LINE, 2)
    tx(im, (x0 + 34, y0 + 52), '위에서 보면', 42, ivory, 'lm')
    cx, cy = x0 + 220, y0 + 250
    ImageDraw.Draw(im).ellipse((cx - 104, cy - 104, cx + 104, cy + 104), outline=SHELL, width=5)          # the capsule
    box(im, (cx - 76, cy - 27, cx + 76, cy + 27), '#C9892B', 27)                                           # shoulders
    ImageDraw.Draw(im).polygon([(cx - 13, cy + 26), (cx + 13, cy + 26), (cx, cy + 50)], fill='#F4BE63')    # nose
    circle(im, cx, cy, 33, '#F4BE63', '#7A4E10', 3)                                                        # head
    base.shaft(im, (cx, cy), (cx + 210, cy), ARROW, ramp(dt, .1, .5), 9)
    base.shaft(im, (cx, cy + 50), (cx, cy + 210), GOLD, ramp(dt, .4, .8), 9)
    if dt > .5:
        plate(im, cx + 310, cy, '화살표', ARROW, 40)
    if dt > .8:
        plate(im, cx, cy + 256, '얼굴', GOLD, 40)
    q = ramp(dt, .9, 1.3)
    if q > 0:
        turn = [(cx + 150 * math.cos(a), cy + 150 * math.sin(a)) for a in np.linspace(0, math.pi / 2 * q, 25)]
        sketch(im, [(turn, RED, 6)])
    if q >= 1:
        plate(im, cx + 172, cy + 150, '90°', RED, 44)


def strange(im, t, starts, j, dt):
    at = film(im, '5.3-put', min(110, round(t * 30)))
    mid = (0., 0., 128.)
    capsule(im, at, mid)
    if j == 2:
        x, y = at((0., 0., 131.))[:2]
        ring(im, x, y, 60, RED, 7)
        plate(im, x - 210, y, '발', RED, 48)
    if j == 3:
        front(im, at, mid, 130., text='화살표')
        x, y = at((0., 0., 311.))[:2]
        ring(im, x, y, 46, GOLD, 6)
        plate(im, x - 142, y + 6, '얼굴', GOLD, 42)
        from_above(im, (50, 290, 720, 850), dt)


def pivots(im, t, starts, j, dt):
    at = film(im, '5.3-put', 60)
    away = -190. * (ramp(t, .3, 1.2) - (ramp(dt, .2, 1.1) if j == 3 else 0))
    mid, feet = (away, 0., 128.), (0., 0., 128.)
    capsule(im, at, mid, width=5)
    if j == 1 or j == 2:
        dot3(im, at, mid, BLUE, '한가운데', -1)
    if j == 2:
        dot3(im, at, feet, GOLD, '발밑', 1)
    if j == 3:
        circle(im, *(round(v) for v in at(feet)[:2]), 17, GOLD, ivory, 4)
        circle(im, *(round(v) for v in at(mid)[:2]), 11, BLUE, ivory, 3)
        if dt > 1.2:
            x, y = at(feet)[:2]
            ring(im, x, y, 42, RED, 6)
            plate(im, x + 250, y, '겹친 기준점', RED, 42)


def measured(im, at, a, b, color, text, side=1, q=1.):
    """A dimension line in the level from a to b with its number."""
    end = tuple(u + (v - u) * q for u, v in zip(a, b))
    (x0, y0), (x1, y1) = at(a)[:2], at(end)[:2]
    if math.hypot(x1 - x0, y1 - y0) > 30:
        base.shaft(im, (x0, y0), (x1, y1), color, 1, 9)
    if q >= 1:
        plate(im, (x0 + x1) / 2 + side * 80, (y0 + y1) / 2, text, color, 44)


def raised(im, t, starts, j, dt):
    n = 60 if j == 0 else min(240, 116 + round(dt * 60)) if j == 1 else 240
    at = film(im, '5.3-put', n)
    mid = loc_of('5.3-put', n, 'Character')
    capsule(im, at, mid, width=5)
    dot3(im, at, mid, BLUE)
    if j >= 2:
        x, y = at((-95., 0., 0.))[:2]
        sketch(im, [([at((-140., 0., .5))[:2], at((60., 0., .5))[:2]], GREEN, 6)])
        right = x - 150 + (ImageDraw.Draw(im).textlength('바닥  0', font=font(40)) + 48) / 2
        if j < 4:
            plate(im, x - 150, y - 4, '바닥  0', GREEN, 40)
        else:          # 90 is right on a floor at height 0; on another floor the capsule is stood on it by eye
            text = '바닥 높이가 0이 아니라면'
            plate(im, right - (ImageDraw.Draw(im).textlength(text, font=font(40)) + 48) / 2, y - 4, text, RED, 40)
        measured(im, at, (-70., 0., 0.), (-70., 0., 90.), BLUE, '90', -1, ramp(dt, .2, .8) if j == 2 else 1)
    if j == 5:
        x, y = at((0., 0., 2.))[:2]
        ring(im, x, y - 8, 50, GOLD, 6)
        if dt > .3:
            plate(im, x + 82, y - 8, '아래 끝이 바닥에 닿게', GOLD, 42, 'lm')
    draw_over(im, [CAPSULE_IS if j < 4 else CAPSULE_HIGH], t, None, states_of('5.3-put')[n])


def lowered(im, t, starts, j, dt):
    n = 240 if j == 0 else min(420, 296 + round(dt * 60)) if j == 1 else 420
    at = film(im, '5.3-put', n)
    capsule(im, at, (0., 0., 90.), width=5)
    dot3(im, at, (0., 0., 90.), BLUE)
    z = 90. + loc_of('5.3-put', n, 'Mesh')[2]
    dot3(im, at, (0., 0., z), GOLD)
    if j == 2:
        measured(im, at, (62., 0., 90.), (62., 0., 0.), GOLD, '-90', 1, ramp(dt, .2, .8))
    draw_over(im, [MESH_IS], t, None, states_of('5.3-put')[n])


def signs(im, t, starts, j, dt):
    if j < 2:
        at = film(im, '5.3-put', 420)
        capsule(im, at, (0., 0., 90.), width=4)
        measured(im, at, (-70., 0., 0.), (-70., 0., 90.), BLUE, '90', -1)
        measured(im, at, (62., 0., 90.), (62., 0., 0.), GOLD, '-90', 1, 1 if j else ramp(dt, 1.1, 1.7))
        if j == 1:
            dot3(im, at, (0., 0., 0.), GREEN, '발  0', 1)
        return
    n = min(299, 30 + round(dt * 60))
    at = film(im, '5.3-minus', n)
    for who, x, text, color in (('A', -150., '-90', GREEN), ('B', 150., '90', RED)):
        capsule(im, at, (x, 0., 90.), width=4)
        if n > 90:
            z = loc_of('5.3-minus', n, 'Mesh' + who)[2] + 90.
            dot3(im, at, (x, 0., z), color)
            px, py = at((x, 0., 0.))[:2]
            plate(im, px, py + 66, text, color, 50)


def faces(im, t, starts, j, dt):
    n = min(540, 470 + round(max(0., dt - .6) * 60)) if j == 0 else 600
    at = film(im, '5.3-put', n)
    mid = (0., 0., 90.)
    capsule(im, at, mid, width=3)
    front(im, at, mid, 130., text='앞' if j == 2 else None)
    draw_over(im, [MESH_TURNS], t, None, states_of('5.3-put')[n])


# --- 22-28: a motion ---------------------------------------------------------------------------------------------------------------

def same_bones(im, t, starts, j, dt):
    if j < 2:
        draw_dialog(im, dialog(100, 330, 760, '플레이할 애님', [('비어 있음', 'text')], mark=0 if j == 0 else None))
        if j == 1:
            draw_dialog(im, dialog(1060, 330, 760, 'Mesh', [('스켈레탈 메시 에셋     없음', 'text')], mark=0))
            base.shaft(im, (880, 420), (1040, 420), GOLD, ramp(dt, .1, .5), 10)
        return
    n = endless(t * 60, 600)
    boxes_ = [(60, 170, 600, 720), (690, 170, 1230, 720), (1320, 170, 1860, 720)]
    names = (('Tutorial_Walk_Fwd', '애니메이션 시퀀스'), ('TutorialTPP_Skeleton', '스켈레톤'), ('TutorialTPP', '스켈레탈 메시'))
    window(im, boxes_[0], '5.3-spot', n, .5, GOLD)
    box(im, boxes_[1], '#0C1013', 10, GREEN, 5)
    at = window(im, boxes_[2], '5.3-rest', 200, .5, GOLD if j == 3 else LINE)
    move = boxes_[1][0] - boxes_[2][0]
    bones(im, lambda q: (at(q)[0] + move, at(q)[1]), places('5.3-rest', 200), GREEN, 6, dot=6)
    for k, ((name, kind), r) in enumerate(zip(names, boxes_)):
        x = (r[0] + r[2]) / 2
        base.fit_text(im, x, 104, name, 40, 520, ivory, 'mm')
        tx(im, (x, 776), kind, 38, GREEN if k == 1 else SUB, 'mm')
    base.shaft(im, (612, 445), (678, 445), GREEN, 1, 10)
    if j == 3:
        base.shaft(im, (1308, 445), (1242, 445), GREEN, 1, 10)


def again(im, t, starts, j, dt):
    if j == 0:
        n = endless(t * 60, 600)
        window(im, (500, 84, 1420, 640), '5.3-spot', n, .5, GOLD)
        tx(im, (960, 44), '루핑 켬', 44, GOLD, 'mm')
        r = (500, 690, 1420, 770)
        box(im, r, WALK_BAR, 8, ivory, 3)
        tx(im, (960, 730), 'Tutorial_Walk_Fwd', 36, ivory, 'mm')
        back_arrow(im, 506, 1412, 782, GOLD)
        x = 500 + 920 * (n % (ROUND * 60)) / (ROUND * 60)
        ln(im, [(x, 676), (x, 784)], HEAD, 7)
        return
    n = round((t - starts[1]) * 60)
    done = min(4, int(n / HALF))
    for k, (m, name, color, text) in enumerate(((endless(n, 600), '루핑 켬', GOLD, f'{int(n / HALF)}걸음'),
                                                (min(n, round(ROUND * 60) - 1), '루핑 끔', RED, f'{done}걸음' + ('에서 멈춤' if n >= ROUND * 60 else '')))):
        window(im, (40 + 936 * k, 96, 944 + 936 * k, 880), '5.3-spot', m, .5, color)
        tx(im, (492 + 936 * k, 50), name, 44, color, 'mm')
        plate(im, 492 + 936 * k, 160, text, color, 44)


def spread(second):
    """How far apart the feet are, along the way."""
    p = g.pose('walk', second)
    return abs(p['ball_l'][1] - p['ball_r'][1])


@functools.cache
def spreads():
    """The four seconds of the file at which the feet are farthest apart."""
    out = []
    for k in range(4):
        a, b = k * ROUND / 4, (k + 1) * ROUND / 4
        ss = np.linspace(a, b, 60)
        out.append(max(ss, key=spread))
    return out


def through(im, t, starts, j, dt):
    """The file is moved through at a quarter of its speed and ends with the last line."""
    total = ROUND * 240
    n = max(0, min(round(total) - 1, round(total - (starts[3] + 1.5 - t) * 60)))
    second = n / 240
    at = window(im, (360, 14, 1560, 734), '5.3-slow', n)
    p = places('5.3-slow', n)
    if j == 1:
        x, y = at(p['hand_l'])[:2]
        ring(im, x, y, 62, BLUE, 6)
    if j >= 2 and spread(second) > 44:
        a, b = (at((p['ball' + s][0], 0., 2.))[:2] for s in g.SIDES)
        a, b = sorted((a, b))
        sketch(im, [([(a[0], a[1] + 34), (b[0], b[1] + 34)], GOLD, 8), ([(a[0], a[1] + 16), (a[0], a[1] + 52)], GOLD, 7), ([(b[0], b[1] + 16), (b[0], b[1] + 52)], GOLD, 7)])
    x0, x1, y = 260, 1660, 822
    box(im, (x0 - 60, y - 62, x1 + 60, y + 62), '#10161B', 14, LINE, 3)
    ln(im, [(x0, y), (x1, y)], SUB, 6)
    for k, s in enumerate(spreads()):
        x = x0 + (x1 - x0) * s / ROUND
        on = second >= s
        circle(im, round(x), y, 25, GOLD if on and j >= 2 else '#2C343A', ivory if on and j >= 2 else SUB, 3)
        tx(im, (x, y), str(k + 1), 30, INK if on and j >= 2 else SUB, 'mm')
    x = x0 + (x1 - x0) * min(1., second / ROUND)
    ln(im, [(x, y - 52), (x, y + 52)], HEAD, 7)


def no_way(im, t, starts, j, dt):
    n = endless(t * 60, 600)
    at = film(im, '5.3-spot', n)
    p = places('5.3-spot', n)
    if j == 0:
        plate(im, 380, 100, f'▶  플레이   {t:.1f}초', GREEN, 44)
    if j >= 1:
        floor_line(im, at)
    if j == 1:
        x, y = at((0., 120., 0.))[:2]
        plate(im, x + 170, y - 6, '출발선', RED, 42)
    if j == 2:
        q = places('5.3-spot', endless(n + 6, 600))
        for side in g.SIDES:
            a, b = p['ball' + side], q['ball' + side]
            u, w = at(a)[:2], at((a[0] + (b[0] - a[0]) * 5, a[1], a[2]))[:2]
            if abs(u[0] - w[0]) > 40:
                base.shaft(im, (u[0], u[1] + 30), (w[0], u[1] + 30), GOLD, 1, 9)
    if j == 3:
        x, y = at(p['pelvis'])[:2]
        fx, fy = at((0., 0., 1.))[:2]
        sketch(im, [(seg, BLUE, 6) for seg in dashes((x, y), (fx, fy), 9)])
        ring(im, x, y, 52, BLUE, 6)
        plate(im, x - 190, y, '허리', BLUE, 46)


def what_is_in_it(im, t, starts, j, dt):
    n = endless(t * 60, 600)
    at = window(im, (60, 80, 900, 860), '5.3-spot', n, .5)
    if j >= 1:
        bones(im, at, places('5.3-spot', n), width=6, dot=6)
    sheet(im, (960, 80, 1860, 860), 'Tutorial_Walk_Fwd', '애니메이션 시퀀스', edge=GOLD if j else LINE)
    for k, (name, text) in enumerate((('넓적다리', '언제, 얼마나'), ('무릎', '언제, 얼마나'), ('발목', '언제, 얼마나'), ('팔꿈치', '언제, 얼마나'))):
        y = 240 + 104 * k
        if j > 1 or (j == 1 and dt > .3 + .3 * k):
            tx(im, (1010, y), name, 42, ivory, 'lm')
            tx(im, (1810, y), text, 38, GOLD, 'rm')
            ln(im, [(1000, y + 50), (1820, y + 50)], GRID, 2)
    if j == 2:
        y = 740
        box(im, (990, y - 62, 1830, y + 62), '#2A1C1E', 10, RED, 4)
        tx(im, (1020, y), '몸이 앞으로 간 거리', 42, ivory, 'lm')
        tx(im, (1800, y), '없음', 46, RED, 'rm')


# --- 29-41: standing, then walking -------------------------------------------------------------------------------------------------

STAND, WALK = (0, 60, 'Tutorial_Idle', STAND_BAR), (60, 180, 'Tutorial_Walk_Fwd', WALK_BAR)
PERSON = (0, 'Character', ivory, ())
LINE_OF = dict(start=0, end=180, first=-9, last=201, across=(0, 60, 120, 180), split=.24)


def lane(im, rect, parts, f=None, lit=None, more=(), **rest):
    """The Sequencer with one row of sections; more: rows under it."""
    at, r = timeline(im, rect, [PERSON, (1, '애니메이션', SUB, ()), *more], f, **{**LINE_OF, **rest})
    # a section that is still growing gets its name once there is room for it
    cuts(im, at, r[1], [(a, b, name if at(b) - at(a) > 230 else '', color) for a, b, name, color in parts], lit)
    if f is not None:          # the playhead stays on top of the sections
        ln(im, [(at(f), r[1][1]), (at(f), r[1][3])], ivory, 4)
    return at, r


def stage(im, take, n, parts, f, x=.5, color=LINE, **rest):
    """The film above, the Sequencer below."""
    seen_at = window(im, (430, 34, 1490, 606), take, n, x, color)
    at, r = lane(im, (60, 640, 1860, 640 + 76 + 66 * (2 + len(rest.get('more', ()))) + 10), parts, f, **rest)
    return seen_at, at, r


def first_stand(im, t, starts, j, dt):
    if j == 0:
        film(im, '5.3-wait', min(110, round(t * 60)))
        return
    f = min(179., max(0., (t - starts[1]) * 30))
    at_, at, r = stage(im, '5.3-wait', round(f * 2), [STAND, WALK], f, lit=0 if f < 60 else 1)
    plate(im, 250, 300, '2초 서기', GOLD if f < 60 else SUB, 46)
    plate(im, 1670, 300, '그다음 걷기', GOLD if f >= 60 else SUB, 46)


def two_kinds(im, t, starts, j, dt):
    n = endless(t * 60, 600)
    on = (j < 2 or j == 2, j < 2 or j == 3)
    for k, (rect, kind, english) in enumerate((((60, 60, 942, 860), '애니메이션 시퀀스', 'Animation Sequence'), ((978, 60, 1860, 860), '레벨 시퀀스', 'Level Sequence'))):
        sheet(im, rect, kind, english, edge=GOLD if on[k] else LINE)
    window(im, (90, 170, 912, 720), '5.3-spot', n, .5)
    tx(im, (501, 790), '걷기' if j != 2 else '동작 하나:  걷기', 44, GOLD if j == 2 else SUB, 'mm')
    f = n / 2 % 180
    at, r = timeline(im, (1008, 250, 1830, 540), [PERSON, (0, '동작', SUB, ())], f if j == 3 else None, 0, 180, -9, 201, split=.3, across=(0, 60, 180))
    cuts(im, at, r[1], [(0, 60, '서기', STAND_BAR), (60, 180, '걷기', WALK_BAR)], None if j != 3 else 0 if f < 60 else 1)
    tx(im, (1419, 790), '시간표' if j != 3 else '누가, 언제, 무엇을', 44, GOLD if j == 3 else SUB, 'mm')


PEOPLE = [('Character', 'item'), ('DirectionalLight', 'item'), ('Landscape', 'item'), ('MyLevelSequence2', 'item'), ('PlayerStart', 'item')]


def this_one(im, t, starts, j, dt):
    draw_dialog(im, dialog(60, 60, 600, '아웃라이너    MyMap3', PEOPLE, mark=0 if j < 2 else 0 if j == 3 else None))
    here = (330, 60 + 78 + 37)
    q = 0 if j == 0 else ramp(dt, .2, 1.3) if j == 1 else 1
    rows_ = [PERSON, (1, '트랜스폼', SUB, ())] if q >= 1 else []
    timeline(im, (760, 60, 1860, 430), rows_, 0, lit=0 if q >= 1 else None, **{**LINE_OF, 'split': .32})
    if 0 < q < 1:
        x, y = here[0] + (980 - here[0]) * q, here[1] + (190 - here[1]) * q
        plate(im, x, y, 'Character', GOLD, 38)
        base.pointer(im, (x + 60, y + 24))
    if j == 2:
        draw_dialog(im, dialog(60, 640, 600, '콘텐츠 드로어', [('TutorialTPP', 'item')]))
        sketch(im, [([(60, 640), (660, 640), (660, 800), (60, 800), (60, 640)], RED, 6), ([(560, 734), (610, 784)], RED, 10), ([(560, 784), (610, 734)], RED, 10)])
    if j == 3:
        window(im, (880, 470, 1740, 880), '5.3-wait', min(110, round(dt * 60)), .5, GOLD)
        plate(im, 1060, 530, 'Character', GOLD, 40)


def bars_and_keys(im, t, starts, j, dt):
    more = [(1, '위치  X', BLUE if j == 1 else SUB, (60,))]
    at, r = lane(im, (60, 60, 1860, 60 + 76 + 66 * 3 + 10), [STAND, WALK] if j else [(0, 60 * ramp(dt, .5, 1.1), 'Tutorial_Idle', STAND_BAR), (60, 60 + 120 * ramp(dt, 1.1, 2.), 'Tutorial_Walk_Fwd', WALK_BAR)], None, more=more, lit=1 if j >= 2 else None)
    if j == 1:
        x, y = at(60), (r[2][1] + r[2][3]) / 2
        ring(im, x, y, 34, GOLD, 5)
        plate(im, x, y + 100, '한 순간의 값', BLUE, 44)
    if j >= 2:
        a, b = at(60), at(180)
        box(im, (150, 470, 1770, 850), '#2B1F2F', 14, WALK_BAR, 4)
        sketch(im, [([(a, r[1][3]), (150, 470)], WALK_BAR, 3), ([(b, r[1][3]), (1770, 470)], WALK_BAR, 3)])
        for k in range(9):
            s = k / 8
            if j == 3 or dt > .15 + .14 * k:
                figure(im, 250 + 1420 * s, 820, 300, 'walk', s * ROUND * .999)


def lay(im, t, starts, j, dt):
    a = 60 * (ramp(dt, .5, 1.6) if j == 0 else 1)
    b = 60 + 120 * (0 if j == 0 else ramp(dt, .5, 2.) if j == 1 else 1)
    parts = [(0, a, 'Tutorial_Idle', STAND_BAR)] + ([(60, b, 'Tutorial_Walk_Fwd', WALK_BAR)] if j else [])
    at, r = lane(im, (60, 60, 1860, 60 + 76 + 66 * 2 + 10), parts, None, lit=min(j, 1) if j < 2 else None)
    y = 380
    for lo, hi, text, color, step in ((0, 60, '60프레임  =  2초', STAND_BAR, 2), (60, 180, '120프레임  =  4초', WALK_BAR, 2)):
        if j < 2:
            continue
        x0, x1 = at(lo), at(hi)
        sketch(im, [([(x0 + 4, y), (x1 - 4, y)], GOLD, 7), ([(x0 + 4, y - 16), (x0 + 4, y + 16)], GOLD, 6), ([(x1 - 4, y - 16), (x1 - 4, y + 16)], GOLD, 6)])
        if j == 3:
            plate(im, (x0 + x1) / 2, y + 62, text.split('=')[1].strip(), GOLD, 46)
    if j == 2:
        plate(im, (at(0) + at(180)) / 2, y + 66, '30프레임  =  1초', GOLD, 46)
    for k in range(2):
        if a > 30 * k + 15:
            figure(im, at(15 + 30 * k), 860, 330, 'idle', k * .5, '#A48BD0', far='#57467A')
    for k in range(5):
        f = 72 + 24 * k
        if j and b > f:
            figure(im, at(f), 860, 330, 'walk', (f - 60) / 30 % ROUND)


def stretched(im, t, starts, j, dt):
    end = 60 + WALK_FRAMES + (120 - WALK_FRAMES) * (ramp(dt, .8, 1.9) if j == 0 else 1)
    f = None if j == 0 else 60 + min(119.9, (t - starts[1]) * 30)
    seen_at, at, r = stage(im, '5.3-wait', 120 if f is None else round(2 * f), [STAND, (60, end, 'Tutorial_Walk_Fwd', WALK_BAR)], f, x=.5)
    for k in (1, 2):
        x = at(60 + WALK_FRAMES * k)
        if end >= 60 + WALK_FRAMES * k - .5:
            sketch(im, [(seg, ivory, 4) for seg in dashes((x, r[1][1] + 2), (x, r[1][3] - 2), 4)])
    if j == 0:
        x = at(end)
        base.pointer(im, (x + 4, r[1][3] - 24))
        plate(im, 250, 300, '네 걸음', SUB, 44)
    if j == 1:
        plate(im, 250, 300, '빠르기 그대로', GREEN, 44)
    if j == 2:
        n = int((f - 60) / WALK_FRAMES)
        for k in range(2):
            a, b = at(60 + WALK_FRAMES * k), at(60 + WALK_FRAMES * (k + 1))
            plate(im, (a + b) / 2, r[1][3] + 46, '네 걸음', GOLD if k == n else SUB, 36)


def seams(im, t, starts, j, dt):
    rect = (60, 60, 1860, 60 + 76 + 66 * 3 + 10)
    if j == 0:
        parts, low = [STAND], [WALK]
    elif j == 1:
        q = ramp(dt, .2, .8)
        parts, low = [(0, 60 - 14 * q, 'Tutorial_Idle', STAND_BAR)], [(60 + 14 * q, 180, 'Tutorial_Walk_Fwd', WALK_BAR)]
    else:
        q = ramp(dt, .2, .8)
        parts, low = [(0, 60 + 20 * q, 'Tutorial_Idle', STAND_BAR)], [(60 - 10 * q, 180, 'Tutorial_Walk_Fwd', WALK_BAR)]
    at, r = timeline(im, rect, [PERSON, (1, '애니메이션', SUB, ()), (1, '애니메이션', SUB, ())], None, **LINE_OF)
    cuts(im, at, r[1], parts)
    cuts(im, at, r[2], low)
    x = at(60)
    if j == 0:
        sketch(im, [([(x, r[1][1] - 6), (x, r[2][3] + 6)], GREEN, 6)])
        plate(im, x, r[2][3] + 60, '맞닿게', GREEN, 44)
        figure(im, x - 230, 860, 330, 'idle', .4, '#A48BD0', far='#57467A')
        figure(im, x + 230, 860, 330, 'walk', .1)
        return
    a, b = (at(parts[0][1]), at(low[0][0])) if j == 1 else (at(low[0][0]), at(parts[0][1]))
    color = RED if j == 1 else GOLD
    if b - a > 6:
        sketch(im, [([(a, r[1][1] - 6), (a, r[2][3] + 6), (b, r[2][3] + 6), (b, r[1][1] - 6), (a, r[1][1] - 6)], color, 6)])
    if dt > .9:
        plate(im, (a + b) / 2, r[2][3] + 66, '할 동작이 없다' if j == 1 else '섞인다', color, 44)
        if j == 1:
            figure(im, a - 200, 860, 330, 'idle', .4, '#A48BD0', far='#57467A')
            figure(im, b + 200, 860, 330, 'walk', .1)
            tx(im, ((a + b) / 2, 700), '?', 150, RED, 'mm')
        else:
            figure(im, (a + b) / 2, 860, 330, 'idle', .4, '#A48BD0', far='#57467A')
            figure(im, (a + b) / 2 + 34, 860, 330, 'walk', .1)


def one_by_one(im, t, starts, j, dt):
    f = 0 if j == 0 else min(58, 55 + int(dt / .55)) if j == 1 else 59 if dt < 1.4 else 60 if dt < 2.6 else 61
    seen_at, at, r = stage(im, '5.3-wait', f * 2, [STAND, WALK], f, lit=None if j < 2 else 0 if f < 60 else 1)
    if j == 0:
        x = at(180)
        ring(im, x, 676, 44, GOLD, 5)
        plate(im, x - 60, 812 + 50, '끝  180', RED, 40)
    else:
        plate(im, 250, 300, f'{f}프레임', ivory, 48)
        plate(im, 1670, 300, '서기' if f < 60 else '걷기', '#A48BD0' if f < 60 else GOLD, 52)


def whole_round(im, t, starts, j, dt):
    f = min(118., 32 + t * 30) if j == 0 else (160 + (t - starts[1]) * 30) % 180
    stage(im, '5.3-wait', round(f * 2) % 360, [STAND, WALK], f, lit=0 if f < 60 else 1)
    plate(im, 250, 300, '서기' if f < 60 else '걷기', '#A48BD0' if f < 60 else GOLD, 52)
    if j == 2:
        plate(im, 1670, 300, '제자리', RED, 48)


def back_arrow(im, x0, x1, y, color):
    """From the end of a bar back to its start."""
    pts = [(x1, y), (x1, y + 62), (x0, y + 62), (x0, y + 14)]
    sketch(im, [(pts, color, 7), ([(x0 - 16, y + 34), (x0, y + 12), (x0 + 16, y + 34)], color, 7)])


def two_loops(im, t, starts, j, dt):
    x0, per = 330, 7.4
    for k, (y, name, sub, parts, color) in enumerate(((210, 'Mesh', '루핑', [(0, WALK_FRAMES, '걷기  네 걸음', WALK_BAR)], GOLD),
                                                      (590, 'MyLevelSequence2', '루프', [(0, 60, '서기', STAND_BAR), (60, 180, '걷기', WALK_BAR)], BLUE))):
        on = j == 0 or j == k + 1
        tx(im, (60, y - 96), name, 46, ivory if on else FADED, 'lm')
        tx(im, (60 + ImageDraw.Draw(im).textlength(name, font=font(46)) + 30, y - 94), sub, 38, color if on else FADED, 'lm')
        for a, b, text, fill in parts:
            r = (round(x0 + a * per), y - 44, round(x0 + b * per) - 4, y + 44)
            box(im, r, fill if on else '#2A2F33', 8, ivory if on else LINE, 3)
            tx(im, ((r[0] + r[2]) / 2, y), text, 36, ivory if on else FADED, 'mm')
        end = x0 + parts[-1][1] * per
        back_arrow(im, x0 + 6, end - 8, y + 56, color if on else FADED)
        f = t * 30 % parts[-1][1]
        x = x0 + f * per
        ln(im, [(x, y - 58), (x, y + 58)], HEAD if on else FADED, 7)
        if on and j:
            clip, s = ('walk', f / 30) if k == 0 or f >= 60 else ('idle', f / 30)
            figure(im, 1780, y + 130, 300, clip, (s - 2) % ROUND if k == 1 and f >= 60 else s, GOLD if clip == 'walk' else '#A48BD0', far='#8A6A20' if clip == 'walk' else '#57467A')


# --- 42-48: forward ----------------------------------------------------------------------------------------------------------------

def rows_x(keys, lit=False):
    return [(1, '트랜스폼', SUB, ()), (2, '위치  X', BLUE if lit else SUB, tuple(k for k, _ in keys))]


def noted_lane(im, rect, keys, f=None, lit=None, **rest):
    at, r = lane(im, rect, [STAND, WALK], f, more=rows_x(keys, True), lit=None, **rest)
    y = (r[3][1] + r[3][3]) / 2
    for k, text in keys:
        w = font(30).getlength(text) + 22
        side = -1 if k == 180 else 1
        x = at(k) + side * (24 + w / 2)
        box(im, (x - w / 2, y - 22, x + w / 2, y + 22), INK, 6)
        tx(im, (x, y), text, 30, ivory, 'mm')
    if lit is not None:
        ring(im, at(lit), y, 34, GOLD, 5)
    return at, r


NOW = '지금 값'
UPPER = (60, 504, 1860, 504 + 76 + 66 * 4 + 8)


def above_lane(im, take, n, x=.5, color=LINE):
    return window(im, (488, 18, 1432, 468), take, n, x, color)


def two_keys(im, t, starts, j, dt):
    above_lane(im, '5.3-forward', 0, .42)
    keys = [(0, NOW), (60, NOW)] if j == 3 and dt > 1. else [(0, NOW)] if j == 3 else []
    rows_ = [PERSON, (1, '애니메이션', SUB, ())]
    if j >= 1:
        rows_ += [(1, '트랜스폼', GOLD if j == 1 else SUB, ()), (2, '위치  X', GOLD if j == 2 else BLUE if j == 3 else SUB, tuple(k for k, _ in keys))]
    at, r = timeline(im, UPPER, rows_, None if j < 3 else keys[-1][0], lit=2 if j == 1 else 3 if j >= 2 else None, plus=(3, j == 3) if j >= 2 else None, **LINE_OF)
    cuts(im, at, r[1], [STAND, WALK])
    if j == 3:
        y = (r[3][1] + r[3][3]) / 2
        for k, text in keys:
            plate(im, at(k) + 96, y, text, BLUE, 30)


def four_hundred(im, t, starts, j, dt):
    keys = [(0, NOW), (60, NOW)] + ([(180, '지금 값  + 400')] if j else [])
    n = 0 if j < 2 else min(359, 100 + round((t - starts[2]) * 60))
    f = 180 if j < 2 else n / 2
    at = above_lane(im, '5.3-forward', n, .5)
    if j == 2 or j == 3:
        x = loc_of('5.3-forward', n, 'Character')[0]
        base.shaft(im, at((x, 40., 90.))[:2], at((x + 120., 40., 90.))[:2], ARROW, 1, 9)
        px, py = at((x + 175., 40., 90.))[:2]
        if px < 1390:
            plate(im, px, py, 'X', RED, 42)
    noted_lane(im, UPPER, keys, f, lit=180 if j == 1 else None)


def without_60(im, t, starts, j, dt):
    keys = [(0, NOW), (60, NOW), (180, '+ 400')]
    if j in (1, 2) and (j == 2 or dt > .5):
        keys.pop(1)
    n = 40 if j < 2 else min(118, round(dt * 60)) if j == 2 else min(300, 40 + round(dt * 60))
    take = '5.3-early' if j == 2 else '5.3-forward'
    at = above_lane(im, take, n, .5, RED if j == 2 else LINE)
    if j == 2:
        x = loc_of(take, n, 'Character')[0]
        a, b = at((0., 60., 2.))[:2], at((x, 60., 2.))[:2]
        if b[0] - a[0] > 26:
            base.shaft(im, a, b, RED, 1, 9)
        plate(im, 260, 250, '서 있어야 할 때', RED, 40)
    noted_lane(im, UPPER, keys, n / 2, lit=60 if j in (0, 3) else None)


def even(im, t, starts, j, dt):
    take = '5.3-forward' if j == 0 else '5.3-ease'
    n = min(359, 120 + round((t if j == 0 else t - starts[1]) * 60))
    straight, curve = (lambda f: g.ahead(min(f, 179.99))), (lambda f: g.eased(min(f, 179.99)))
    lines = [(curve, BLUE if j else FADED, 7 if j else 5), (straight, GOLD, 8 if j == 0 else 5)]
    at, plot, v = duet(im, take, n, lines, n / 2, .53, low=0, high=400, first=60, last=180, across=(60, 90, 120, 150, 180), name='위치  X', keys=((60, 0), (180, 400)), ticks=[(k, str(k)) for k in (0, 100, 200, 300, 400)])
    if j == 0:
        x, y = plot(95, 116)
        plate(im, x + 210, y + 46, '선형  (Linear)', GOLD, 40)
    if j == 2:
        for f, text in ((72, '느림'), (120, '빠름'), (168, '느림')):
            x, y = plot(f, curve(f))
            plate(im, x + (90 if f < 100 else -110), y + (-46 if f < 100 else -30), text, BLUE, 34)


def standing_foot(im, at, take, n, way, color, text=None):
    """The foot on the floor, the place where it came down, and how far it slid since."""
    second = n / 60
    hold = g.stance(second)
    if hold is None:
        return None
    side, came, left = hold
    came = max(0., came)
    if second - came < .03:
        return None
    speed = way / 4

    def spot_of(s):
        p = g.standing(g.pose('walk', s % ROUND), (speed * s, 0., 0.))['ball' + side]
        return p[0], p[1], 1.
    a, b = at(spot_of(came))[:2], at(spot_of(second))[:2]
    sketch(im, [([(a[0], a[1] - 30), (a[0], a[1] + 60)], ivory, 5)])
    if abs(b[0] - a[0]) > 22:
        base.shaft(im, (a[0], a[1] + 44), (b[0], a[1] + 44), color, 1, 10)
    else:
        ring(im, (a[0] + b[0]) / 2, a[1] - 8, 58, color, 7)
    return b


def slips(im, t, starts, j, dt):
    n = min(299, 40 + round(t * 60) % 240)
    at = film(im, '5.3-short', n)
    if j >= 1:
        standing_foot(im, at, '5.3-short', n, g.WAY, RED)
    plate(im, 330, 90, '거리  400', BLUE, 48)
    if j == 2:
        plate(im, 1560, 90, '뒤로 밀린다', RED, 48)


def longer(im, t, starts, j, dt):
    take, way = ('5.3-short', g.WAY) if j < 2 else ('5.3-long', g.LONG)
    n = min(299, 40 + round((t if j < 2 else dt) * 60) % 240)
    at = film(im, take, n)
    standing_foot(im, at, take, n, way, RED)
    plate(im, 330, 90, ('거리  400', '거리  400  ↑', '거리  1000')[j], GOLD if j == 1 else BLUE, 48)
    if j != 1:
        plate(im, 1560, 90, '뒤로 밀린다' if j == 0 else '앞으로 끌린다', RED, 48)


def fits(im, t, starts, j, dt):
    n = min(299, 40 + round(t * 60) % 240)
    at = film(im, '5.3-fit', n)
    standing_foot(im, at, '5.3-fit', n, g.FIT, GREEN)
    plate(im, 330, 90, '거리  770' if j >= 1 else '알맞은 거리', BLUE if j else GREEN, 48)
    if j == 0:
        plate(im, 1560, 90, '발이 멈춘다', GREEN, 48)
    if j == 2:
        plate(im, 1480, 90, '걷기 파일이 바뀌면?', ivory, 44)


# --- 49-52: check ------------------------------------------------------------------------------------------------------------------

def sunken(im, t, starts, j, dt):
    n = min(140, round(t * 30))
    at = film(im, '5.3-sunk', n)
    capsule(im, at, (0., 0., 90.), width=5)
    if j == 1:
        x, y = at((0., 0., 2.))[:2]
        sketch(im, [([at((-90., 0., .5))[:2], at((90., 0., .5))[:2]], GREEN, 7)])
        plate(im, x + 330, y, '바닥', GREEN, 42)
    if j == 2:
        x, y = at((0., 0., 0.))[:2]
        ring(im, x, y, 84, RED, 7)
        plate(im, x + 260, y, '발이 땅속', RED, 44)
    if j == 3:
        plate(im, 330, 300, 'Character  ↑ ?', BLUE, 48)
        plate(im, 1590, 300, 'Mesh  ↑ ?', GOLD, 48)


def lifted(im, t, starts, j, dt):
    n = 120 if j == 0 else min(262, 146 + round(dt * 60)) if j == 1 else min(479, 326 + round(dt * 60))
    at = film(im, '5.3-sunk', n)
    z = loc_of('5.3-sunk', n, 'Character')[2]
    capsule(im, at, (0., 0., z), width=5)
    if j == 0:
        plate(im, 1590, 300, 'Mesh  ↑', GOLD, 52)
    if j == 1:
        plate(im, 330, 300, 'Character  ↑', BLUE, 48)
        if n > 200:
            x, y = at((0., 0., z - 88.))[:2]
            fx, fy = at((0., 0., 0.))[:2]
            sketch(im, [([(x + 150, y), (fx + 150, fy)], RED, 7), ([(x + 132, y), (x + 168, y)], RED, 6), ([(fx + 132, fy), (fx + 168, fy)], RED, 6)])
            plate(im, x + 290, (y + fy) / 2, '떠 있다', RED, 42)
    if j == 2:
        plate(im, 1590, 300, 'Mesh  ↑', GOLD, 48)
        if n > 395:
            x, y = at((0., 0., 0.))[:2]
            ring(im, x, y, 84, GREEN, 7)


def both(im, t, starts, j, dt):
    if j < 2:
        n = endless(t * 60, 600)
        at = film(im, '5.3-spot', n)
        if j == 1:
            bones(im, at, places('5.3-spot', n), width=6, dot=6)
        floor_line(im, at)
    else:
        n = min(719, 130 + round(dt * 60))
        film(im, '5.3-walk', n)
    if j >= 1:
        plate(im, 420, 90, '뼈의 움직임  ○', GOLD, 44)
        plate(im, 1480, 90, '몸의 위치  ' + ('×' if j == 1 else '○'), RED if j == 1 else BLUE, 44)


def by_itself(im, t, starts, j, dt):
    if j == 0:
        n = min(359, 60 + round(t * 60))
        stage(im, '5.3-walk', n, [STAND, WALK], n / 2, lit=0 if n < 120 else 1)
        return
    pressed = j == 1 and dt > 1.6 or j == 2 and dt > .9 or j == 3
    if j == 1:
        n = min(110, round(dt * 60))
    elif j == 2:
        n = min(119, 60 + round(dt * 60)) if not pressed else 120 + round((dt - .9) * 60)
    else:
        n = min(350, 120 + round((t - starts[2] - .9) * 60))
    film(im, '5.3-wait', n)
    if j == 1:
        plate(im, 1500, 200, '언제 걸을까?', ivory, 50)
        return
    x, y = 330, 320
    box(im, (x - 78, y - 78, x + 78, y + 78), GOLD if pressed else '#E9EEF0', 16, ivory, 4)
    tx(im, (x, y), 'W', 84, INK, 'mm')
    plate(im, 330, 480, '걷기' if pressed else '서기', GOLD if pressed else '#A48BD0', 50)


PLAY = chip(330, 100, '▶  플레이', 'green', size=44, screen=True)
SEQ_MENU = dict(pic='5.1-06')
PICKED = [field((3, 180, 131, 242), 'Open World', '#0070E0', '#FFFFFF', at=.35, size=25), field((281, 180, 409, 242), 'Basic', '#2F2F2F', '#C0C0C0', at=.35, size=25)]
SAVE = dialog(1060, 90, 800, '다른 이름으로 레벨 저장', [('MyMap3', 'item')], button='저장', mark=0)
# 5.3-06 was captured before the mesh was turned: its Rotation Z still reads 0.0. The lesson has just set it to -90, so that number is laid over it
TURNED = [field((1660, 450, 1742, 468), '-90.0°', '#0F0F0F', '#E8E8E8', at=-1, pad=3, size=33)]


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

def three_modes(im, t, starts, j, dt):
    rows_ = (('Use Animation Blueprint', '상황을 보고 고르기'), ('Use Animation Asset', '파일 하나를 그대로'), ('Use Custom Mode', '직접 만든 방식'))
    on = None if j == 0 else 0 if j in (1, 2) else 1 if j in (3, 4) else 2 if j in (5, 6) else 0
    for k, (name, what) in enumerate(rows_):
        y = 60 + 280 * k
        box(im, (60, y, 1140, y + 250), '#1A2228', 14, GOLD if on == k else LINE, 5 if on == k else 3)
        base.fit_text(im, 110, y + 84, name, 56, 980, ivory)
        if j >= 2 + 2 * k:
            tx(im, (110, y + 178), what, 48, GOLD if on == k else SUB)
    if on in (None, 2):
        n = endless(t * 60, 300)
        window(im, (1190, 60, 1860, 870), '5.3-rest', min(299, n), .5)
        return
    if on == 1:
        n = round(t * 60) % 300
        window(im, (1190, 60, 1860, 870), '5.3-spot', n, .5, GOLD)
        plate(im, 1525, 800, '걷기 하나만', GOLD, 44)
        return
    moving = int(dt / 1.4) % 2 == 1
    take, n = ('5.3-walk', 130 + round(dt * 60) % 200) if moving else ('5.3-wait', round(dt * 60) % 110)
    window(im, (1190, 60, 1860, 870), take, n, follow(take, n), GOLD)
    plate(im, 1525, 800, '움직이는 중  →  걷기' if moving else '멈춰 있다  →  서 있기', GREEN if moving else ivory, 38)


def mixed_figure(im, x, floor, h, q, second, width=8):
    """A pose between standing and walking, drawn from both files."""
    a, b = g.pose('idle', second % g.length('idle')), g.pose('walk', second % ROUND)
    p = {n: tuple(u + (v - u) * q for u, v in zip(a[n], b[n])) for n in a}
    s, mid = h / 182., p['pelvis'][1]
    tone = tuple(round(u + (v - u) * q) for u, v in zip((164, 139, 208), (224, 176, 74)))
    dark = tuple(round(v * .5) for v in tone)
    for side, col in (('_r', dark), ('_l', tone)):
        strokes = [([(x + (p[m][1] - mid) * s, floor - p[m][2] * s), (x + (p[n][1] - mid) * s, floor - p[n][2] * s)], col, width) for m, n in g.LIMBS if side in m + n or side == '_l' and '_' not in (m + n).replace('spine_0', '')]
        sketch(im, strokes)
    hx, hy = x + (p['head'][1] - mid) * s, floor - p['head'][2] * s
    circle(im, round(hx), round(hy - h * .035), round(h * .055), tone, tone, 1)


def overlapped(im, t, starts, j, dt):
    pull = 0. if j == 0 else 10 * ramp(dt, .4, 1.3) if j == 1 else 10. if j < 5 else 10 * (1 - ramp(dt, .3, 1.))
    f = None if j < 2 or j == 5 else 46 + 18 * (((t - starts[2]) / 2.6) % 1)
    at, r = timeline(im, (60, 40, 1860, 40 + 76 + 66 * 3 + 10), [PERSON, (1, '애니메이션', SUB, ()), (1, '애니메이션', SUB, ())], f, start=40, end=80, first=38, last=84, across=(40, 50, 60, 70, 80), split=.24)
    cuts(im, at, r[1], [(38, 60, 'Tutorial_Idle', STAND_BAR)])
    cuts(im, at, r[2], [(60 - pull, 84, 'Tutorial_Walk_Fwd', WALK_BAR)])
    if pull > .5:
        a, b = at(60 - pull), at(60)
        sketch(im, [([(a, r[1][1] - 4), (a, r[2][3] + 4), (b, r[2][3] + 4), (b, r[1][1] - 4), (a, r[1][1] - 4)], GOLD, 5)])
        if j == 1 and dt > 1.3:
            plate(im, (a + b) / 2, r[2][3] + 50, '10프레임', GOLD, 42)
    if f is not None:
        ln(im, [(at(f), r[1][1]), (at(f), r[2][3])], ivory, 4)
        q = max(0., min(1., (f - 50) / 10))
        mixed_figure(im, 960, 880, 440, q, f / 30)
        tx(im, (430, 640), '서 있는 자세', 44, '#A48BD0', 'mm')
        tx(im, (430, 720), f'{100 * (1 - q):.0f}%', 76, ivory, 'mm')
        tx(im, (1490, 640), '걷는 자세', 44, GOLD, 'mm')
        tx(im, (1490, 720), f'{100 * q:.0f}%', 76, ivory, 'mm')
        return
    mixed_figure(im, 620, 880, 440, 0., 1.6)
    mixed_figure(im, 1300, 880, 440, 1., .1)
    if j == 5:
        plate(im, 960, 640, '다시 맞닿게', GREEN, 50)


def half_speed(im, t, starts, j, dt):
    n = 0 if j < 3 else min(299, round((t - starts[3]) * 60) % 320)
    at = film(im, '5.3-half', n)
    if j < 3:
        if j >= 1:
            box(im, (1080, 90, 1860, 320), '#1D2429', 14, LINE, 3)
            tx(im, (1120, 146), 'Tutorial_Walk_Fwd', 42, ivory)
            tx(im, (1830, 146), '속성', 34, SUB, 'rm')
            tx(im, (1120, 240), '재생 속도', 42, GOLD if j == 2 else ivory)
            tx(im, (1330, 242), 'Play Rate', 34, SUB)
            cell(im, (1560, 204, 1820, 276), '0.5' if j == 2 and dt > 1. else '1.0', GOLD if j == 2 else LINE, ivory, 42)
        if j == 1 and dt < 1.:
            draw_over(im, [mouse(820, 560, 'R')], dt, None)
        return
    for who, y, rate, name, color in (('Character', -130., 1., '속도 1', BLUE), ('Character1', 130., .5, '속도 0.5', GOLD)):
        x = loc_of('5.3-half', n, who)[0]
        p = at((x, y, 205.))[:2]
        if 120 < p[0] < 1800:
            plate(im, p[0], p[1], name, color, 40)
        if j >= 5:          # the line names the whole way, 770 and 385: it stays marked while both walk it again
            x = loc_of('5.3-half', 299, who)[0]
        if j >= 4 and x > 30:
            a, b = at((0., y + 75, 2.))[:2], at((x, y + 75, 2.))[:2]
            base.shaft(im, a, b, color, 1, 9)
            if j >= 5 or n > 200:
                plate(im, (a[0] + b[0]) / 2, a[1] + 42, f'{x:.0f}', color, 40)


def cutscene(im, t, starts, j, dt):
    n = 0 if j == 0 else min(419, round((t - starts[1]) * 60 * 420 / max(420., 60 * (starts[4] - starts[1]) + 60)))
    f = n / 2
    at = film(im, '5.3-meet', n)
    if j >= 1:
        box(im, (0, 0, W, 66), '#000000', 0)
        box(im, (0, EDGE - 66, W, EDGE), '#000000', 0)
    if j == 0:
        plate(im, 960, 110, '어디에 쓸까?', GOLD, 56)
    if j == 1:
        plate(im, 960, 130, '컷신 (Cutscene)', GOLD, 52)
    if j == 3 or j == 2:
        plate(im, *at((-75., 0., 218.))[:2], '정해진 자리', GREEN, 40) if j == 3 else None
        if j == 2:
            plate(im, 300, 130, f'{f / 30:.1f}초', ivory, 46)
    if j >= 4:
        parts = [('Character', [(0, 30, '', STAND_BAR), (30, 90, '걷기', WALK_BAR), (90, 210, '서 있기', STAND_BAR)]), ('Character2', [(0, 210, '서 있기', STAND_BAR)])]
        line, r = timeline(im, (200, 600, 1720, 600 + 76 + 70 * 2 + 10), [(0, name, ivory, ()) for name, _ in parts], f, row=70, split=.22, start=0, end=210, first=-6, last=216, across=(0, 30, 90, 210))
        for k, (_, sections) in enumerate(parts):
            cuts(im, line, r[k], sections)


def three_in_a_row(im, t, starts, j, dt):
    n = 0 if j == 0 else round((t - starts[1]) * 60) % 720
    f = n / 2 % 180
    parts = [(0, 60, 'Tutorial_Idle', STAND_BAR), (60, 120, 'Tutorial_Walk_Fwd', WALK_BAR), (120, 180, 'Tutorial_Idle', STAND_BAR)]
    shown = parts if j else []
    window(im, (482, 24, 1438, 480), '5.3-home', n, .5, LINE)
    keys = ((0, ''), (60, ''), (120, ''), (180, '')) if j >= 4 else ()
    at, r = timeline(im, (60, 510, 1860, 510 + 76 + 66 * 3 + 10), [PERSON, (1, '애니메이션', SUB, ()), (1, '위치  X', BLUE, tuple(k for k, _ in keys))], f if j else None, **LINE_OF)
    cuts(im, at, r[1], shown, None)
    if j:
        ln(im, [(at(f), r[1][1]), (at(f), r[1][3])], ivory, 4)
    if j == 0:
        plate(im, 250, 250, '오늘의 과제', GOLD, 48)
    if j == 2:
        for k, x in enumerate((30, 90, 150)):
            if dt > .5 * k:
                plate(im, at(x), r[2][3] + 46, '2초', GOLD, 40)
    if j >= 4:
        for k in (120, 180):
            ring(im, at(k), (r[2][1] + r[2][3]) / 2, 30, GOLD, 5)
        if j == 5:
            plate(im, at(150), r[2][3] + 46, '같은 값', GOLD, 40)
        if j == 6:
            plate(im, at(90), r[2][3] + 46, '770의 절반', GOLD, 40)


ORDER = [
('5.3 캐릭터 세우고 걷게 하기', [dict(**B(hook), steps=[S(0, '걷는 동작'), S(1, '다리는 부지런히'), S(2, '열 걸음 뒤에도 출발선'), S(3, '무엇이 빠졌을까?')]), dict(**B(today), steps=[S(0, '오늘 할 일'), S(1, '캐릭터를 바닥에 세우기'), S(2, '서 있다가 걷고, 앞으로')]), dict(**B(only_place), steps=[S(0, '위치만 옮기면'), S(1, '미끄러져 간다'), S(2, '사람은 이렇게 걷지 않는다')]), dict(**B(inside), steps=[S(0, '무릎이 굽었다 펴진다'), S(1, '발목도 꺾인다'), S(2, '몸속의 뼈대', 'Skeleton')]), dict(**B(linked), steps=[S(0, '팔꿈치 굽히기'), S(1, '손도 따라간다'), S(2, '이어진 뼈'), S(3, '앞의 뼈가 돌면 뒤의 뼈도')]), dict(**B(recorded), steps=[S(0, '언제, 얼마나 굽는지'), S(1, '시간 순서로 적은 파일'), S(2, '애니메이션 시퀀스', 'Animation Sequence')]), dict(**B(two_things), steps=[S(0, '걷기에 필요한 두 가지'), S(1, '뼈의 움직임, 몸의 위치'), S(2, '하나씩')])]),
('캐릭터 세우기', [[S(0, '새 레벨', 'File  →  New Level', pic='4.3-02'), S(1, 'Open World', focus=(3, 50, 131, 243), pic='4.3-02', over=[*PICKED, frame((434, 517, 517, 543), at=.9)], kind=REMADE), S(2, 'MyMap3로 저장', 'Ctrl + S', pic='5.3-01', over=[SAVE]),
        S(3, '평평한 땅으로', pic='5.3-01', view=(200, 150, 1000, 600))], [S(0, '추가  →  기본  →  캐릭터', 'Basic  →  Character', focus=(0, 249, 248, 276), pic='5.3-02', view=(0, 0, 451, 420), over=[frame((254, 293, 448, 321), at=.8), frame((0, 5, 52, 38))]), S(1, '사람이 없다', pic='5.3-03'),
        S(2, '알약 모양의 선', focus=(150, 105, 290, 450), pic='5.3-03', view=(60, 80, 380, 480))], dict(**B(the_capsule), steps=[S(0, '캡슐', 'Capsule'), S(1, '바닥을 딛고 벽에 부딪히는 몸'), S(2, '보이는 몸은 아직 없다')]), [S(0, '연습용 몸', pic=('5.3-rest', 0, 200)), S(1, '콘텐츠 드로어  →  세팅', 'Settings', pic=('5.3-rest', 200, 201), over=[dialog(1060, 90, 800, '콘텐츠 드로어', [('추가', 'text'), ('임포트', 'text'), ('세팅', 'text')], mark=2)]),
         S(2, '엔진 콘텐츠 표시', 'Show Engine Content', pic=('5.3-rest', 200, 201), over=[dialog(1060, 90, 800, '세팅', [('엔진 콘텐츠 표시', 'check')], mark=0)])], dict(**B(five_names), steps=[S(0, 'TutorialTPP 찾기'), S(1, '비슷한 이름 다섯'), S(2, '종류를 읽고 고르기')]), dict(**B(by_kind), steps=[S(0, '스켈레탈 메시', 'Skeletal Mesh'), S(1, '스켈레톤', 'Skeleton'), S(2, '우리가 쓸 것')]), [S(0, '아웃라이너의 Character', pic='5.3-03', over=[dialog(1060, 90, 800, '아웃라이너    MyMap3', [(a, b) for a, b in PEOPLE if a != 'MyLevelSequence2'], mark=0)]),
         S(1, '디테일의 Mesh', 'Mesh (CharacterMesh0)', focus=(1230, 152, 1790, 179), pic='5.3-06', view=(1225, 60, 1791, 230)), S(2, '스켈레탈 메시 에셋', 'Skeletal Mesh Asset', focus=(15, 275, 540, 345), pic='5.3-04', view=(0, 240, 560, 480)),
         S(3, 'TutorialTPP 넣기', focus=(310, 818, 656, 852), pic='5.3-04', view=(160, 540, 677, 873))], dict(**B(strange), steps=[S(0, '몸이 나타났다'), S(1, '이상한 점은?'), S(2, '발이 캡슐 한가운데'), S(3, '얼굴과 화살표가 다르다')]), dict(**B(pivots), steps=[S(0, '기준점', 'Pivot'), S(1, '캡슐은 한가운데'), S(2, '몸은 발밑'), S(3, '두 기준점이 겹쳤다')]), dict(**B(raised), steps=[S(0, 'Character 고르기'), S(1, '위치 Z   90', 'Location Z'), S(2, '캡슐의 가운데'), S(2, '바닥에서 90센티미터', late=1.7), S(3, '바닥 높이가 0이 아니라면'), S(4, '캡슐 아래 끝을 바닥에')]), dict(**B(lowered), steps=[S(0, 'Mesh 고르기'), S(1, '위치 Z   -90', 'Location Z'), S(2, '몸만 내려간다')]), dict(**B(signs), steps=[S(0, '90에서 90 내리기'), S(1, '발은 0, 바닥'), S(2, '빼기 부호를 빠뜨리면')]), dict(**B(faces), steps=[S(0, '회전 Z   -90', 'Rotation Z'), S(1, '몸이 화살표 쪽을 본다'), S(2, '화살표가 앞')]), [S(0, '플레이', pic=('5.3-rest', 0, 90), over=[PLAY]), S(1, '두 팔을 벌린 채 가만히', pic=('5.3-rest', 90, 230), over=[PLAY]), S(2, '동작은 아직 없다', pic=('5.3-rest', 230, 299), over=[PLAY])]]),
('동작 넣기', [[S(0, '애니메이션 항목', 'Animation', focus=(1228, 512, 1500, 541), pic='5.3-06', view=(1225, 400, 1791, 690), over=TURNED, kind=REMADE), S(1, '애니메이션 모드', 'Animation Mode', focus=(248, 30, 430, 56), pic='5.3-07'),
         S(2, 'Use Animation Asset', focus=(248, 80, 430, 101), pic='5.3-07'), S(3, '파일 하나를 그대로 틀기', pic=('5.3-spot', 0, 240))],
    dict(**B(three_modes), steps=[S(0, '세 가지 방식', 'Animation Mode'), S(1, 'Use Animation Blueprint'), S(2, '상황을 보고 고르기'), S(3, 'Use Animation Asset'), S(4, '방금 고른 방식'), S(5, 'Use Custom Mode'), S(6, '직접 만든 방식'), S(7, '첫 번째는 다음 시간에')]),
    [S(0, '플레이할 애님', 'Anim to Play', focus=(30, 78, 590, 145), pic='5.3-08'), S(1, 'Tutorial_Walk_Fwd', focus=(326, 80, 552, 106), pic='5.3-08'),
         S(2, '루핑, 재생 중', 'Looping, Playing', focus=(30, 150, 280, 173), pic='5.3-08', over=[frame((30, 184, 280, 206), at=1.1)])], dict(**B(same_bones), steps=[S(0, '목록이 비었다면'), S(1, '메시부터 확인'), S(2, '같은 뼈대를 쓰는'), S(3, '몸에만 넣을 수 있다')]), dict(**B(again), steps=[S(0, '루핑', 'Looping'), S(1, '끄면 네 걸음 뒤 멈춘다'), S(2, '파일에는 네 걸음')]), dict(**B(through), steps=[S(0, '파일을 천천히 넘기기'), S(1, '팔은 겨눈 채 그대로'), S(2, '벌어질 때마다 한 걸음'), S(3, '네 걸음이면 끝')]), dict(**B(no_way), steps=[S(0, '걷기 시작했다'), S(1, '출발선을 보면'), S(2, '발은 앞뒤로'), S(3, '허리는 늘 선 위에')]), dict(**B(what_is_in_it), steps=[S(0, '고장이 아니다'), S(1, '파일에 적힌 것: 뼈의 움직임'), S(2, '파일에 없는 것: 간 거리')])]),
('서 있다가 걷기', [dict(**B(first_stand), steps=[S(0, '하나 더 정하기'), S(1, '2초 서 있다가 걷기'), S(2, '시간은 시퀀서가')]), [S(0, '시네마틱', 'Cinematics', (128, 8, 172, 38), pic='5.1-06'), S(1, '레벨 시퀀스 추가', 'Add Level Sequence', (127, 69, 364, 88), pic='5.1-06'),
         S(2, 'MyLevelSequence2로 저장', pic=('5.3-wait', 0, 1), over=[dialog(1060, 90, 800, '에셋을 다른 이름으로 저장', [('MyLevelSequence2', 'item')], button='저장', mark=0)]),
         S(3, '큐브의 시퀀스와 따로', pic=('5.3-wait', 0, 1), over=[dialog(1060, 90, 800, '콘텐츠 드로어', [('MyLevelSequence1    큐브', 'item'), ('MyLevelSequence2    캐릭터', 'item')], mark=1)])], dict(**B(two_kinds), steps=[S(0, '두 가지 시퀀스'), S(1, '이름이 비슷하다'), S(2, '애니메이션 시퀀스: 동작 하나'), S(3, '레벨 시퀀스: 시간표')]), dict(**B(this_one), steps=[S(0, '아웃라이너의 Character'), S(1, '시퀀서에 끌어다 놓기'), S(2, '콘텐츠 드로어의 메시가 아니다'), S(3, '레벨에 서 있는 캐릭터')]), [S(0, 'Character의 더하기', focus=(403, 424, 434, 450), pic='5.3-14', view=(100, 380, 640, 516)), S(1, '애니메이션  →  Tutorial_Idle', 'Animation', focus=(411, 52, 636, 73), pic='5.3-14', view=(400, 30, 1130, 380), over=[frame((676, 122, 850, 168), at=1.1)]),
         S(2, '같은 방법으로', pic='5.3-14', view=(400, 30, 1130, 380)), S(3, 'Tutorial_Walk_Fwd', focus=(676, 175, 850, 222), pic='5.3-14', view=(400, 30, 1130, 380))], dict(**B(bars_and_keys), steps=[S(0, '키가 아니라 막대', 'Section'), S(1, '키: 한 순간의 값'), S(2, '막대: 시작부터 끝까지'), S(3, '이어지는 동작')]), dict(**B(lay), steps=[S(0, '서 있는 막대   0 ~ 60'), S(1, '걷는 막대   60 ~ 180'), S(2, '1초는 30프레임'), S(3, '2초 서고 4초 걷기')]), dict(**B(stretched), steps=[S(0, '4초까지 늘인 걷기'), S(1, '느려지지 않는다'), S(2, '같은 걸음을 되풀이')]), dict(**B(seams), steps=[S(0, '딱 맞닿게'), S(1, '틈: 할 동작이 없다'), S(2, '겹침: 두 자세가 섞인다')]),
    dict(**B(overlapped), steps=[S(0, '일부러 겹쳐 보기'), S(1, '10프레임 앞으로'), S(2, '서 있는 자세가'), S(3, '조금씩 걷는 자세로'), S(4, '부드러운 출발'), S(5, '다시 맞닿게')]),
    dict(**B(one_by_one), steps=[S(0, '끝 선은 180'), S(1, '한 프레임씩'), S(2, '59는 서기, 60은 걷기')]), [S(0, '서지 않고 바로 걷는다면', pic=('5.3-spot', 0, 200), over=[PLAY]), S(1, '시퀀스가 아직 재생되지 않는다', pic=('5.3-spot', 200, 400), over=[PLAY]),
         S(2, 'MyLevelSequence2', '아웃라이너', pic=('5.3-spot', 400, 580), over=[dialog(1060, 90, 800, '아웃라이너    MyMap3', PEOPLE, mark=3)]), S(3, '자동 재생, 무한 루프', 'Auto Play, Loop Indefinitely', focus=(18, 34, 440, 58), pic='5.3-16', over=[frame((18, 60, 440, 85), at=.9)])], dict(**B(whole_round), steps=[S(0, '2초 서고, 4초 걷기'), S(1, '다시 선다'), S(2, '아직은 제자리')]), dict(**B(two_loops), steps=[S(0, '루핑과 루프'), S(1, '메시의 루핑: 네 걸음'), S(2, '시퀀스의 루프: 전체')])]),
('앞으로 보내기', [dict(**B(two_keys), steps=[S(0, '이제 앞으로'), S(1, '트랜스폼 펴기', 'Transform'), S(2, '위치 X에 키', 'Location X'), S(3, '0과 60: 지금 값')]), dict(**B(four_hundred), steps=[S(0, '180프레임에는'), S(1, '400을 더한 값'), S(2, 'X 쪽을 보고 있다'), S(3, '보는 쪽으로 간다')]), dict(**B(without_60), steps=[S(0, '60에는 왜?'), S(1, '60의 키를 빼면'), S(2, '서 있을 때도 미끄러진다'), S(3, '60의 키가 붙잡는다')]), dict(**B(even), steps=[S(0, '걷는 구간은 선형', 'Linear'), S(1, '걸음의 빠르기는 늘 같다'), S(2, '몸만 빨라졌다 느려지면')]), dict(**B(slips), steps=[S(0, '400이면 알맞을까?'), S(1, '바닥에 닿은 발'), S(2, '뒤로 밀린다')]), dict(**B(longer), steps=[S(0, '몸이 덜 갔다'), S(1, '180의 값을 늘리기'), S(2, '너무 늘리면 앞으로 끌린다')]), dict(**B(fits), steps=[S(0, '발이 멈춰 보일 때'), S(1, '이 걷기는 4초에 770쯤'), S(2, '파일마다 다르다')]),
    dict(**B(half_speed), steps=[S(0, '더 느리게 걷게'), S(1, '걷는 막대를 오른쪽 클릭', '속성'), S(2, '재생 속도   0.5', 'Play Rate'), S(3, '다리가 절반 빠르기로'), S(4, '가는 거리도 절반'), S(5, '770이 아니라 385'), S(6, '발이 미끄러지지 않게')]),
    dict(**B(cutscene), steps=[S(0, '어디에 쓸까'), S(1, '컷신', 'Cutscene'), S(2, '정해진 때에'), S(3, '정해진 자리에'), S(4, '여러 사람을 넣으면'), S(5, '서로의 때를 맞춘다')])]),
('확인하기', [dict(**B(sunken), steps=[S(0, '확인하기'), S(1, '캡슐은 바닥에'), S(2, '발은 땅속에'), S(3, 'Character일까, Mesh일까?')]), dict(**B(lifted), steps=[S(0, '답: Mesh'), S(1, 'Character를 올리면 캡슐도 뜬다'), S(2, '몸만 올리기')]),
    dict(**B(three_in_a_row), steps=[S(0, '오늘의 과제'), S(1, '막대 세 개'), S(2, '2초씩, 전부 6초'), S(3, '힌트'), S(4, '걷기가 끝난 뒤의 위치 X'), S(5, '값이 그대로'), S(6, '거리도 절반')]),
    dict(**B(both), steps=[S(0, '처음의 제자리걸음'), S(1, '빠진 것은 위치'), S(2, '둘을 합치면 걸어간다')]), dict(**B(by_itself), steps=[S(0, '정해진 시각에만 걷는다'), S(1, '플레이어는 언제 걸을까?'), S(2, '다음 시간   5.4', '애니메이션 블루프린트'), S(3, '캐릭터가 스스로 고르기')])]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
