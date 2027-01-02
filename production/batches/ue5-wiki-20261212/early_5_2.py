"""Pictures of lesson 5.2: the colour of the cube, the camera that follows it, and the ball nobody placed.

Format in early.py, takes in viewport/takes_5_2.py. Every number in a graph or on the timeline comes from viewport/curves.py.
Colours: red = Param1, green = Param2, blue = location of the cube, gold = the camera and what is being talked about.
"""
from early_5_1 import *
from nodes import node, wire

P1, P2 = (functools.partial(c.at, keys=k) for k in c.PARAMS)
E1, E2 = (functools.partial(c.at, keys=k) for k in c.EARLY)
COLLECTION, FILE = 'MyMaterialCollection1', '#23343F'
TEAL, STONE = '#2E5552', '#4A4F45'                                       # heads of the drawn nodes: read from the collection, a number
FIRST, SECOND = '#2F5F7A', '#7A5A2F'                                     # sections of the two cameras
SEAT, LENS = (0., 140., 100.), (-500., 0., 100.)
WHOLE = (0., 0., 1., 1.)
ZERO = [(0, '0'), (.5, '0.5'), (1, '1')]


def rgb(v):
    """A colour of the engine as the screen shows it."""
    return tuple(round(255 * x ** (1 / 2.2)) for x in v)


def say(v):
    return f'{v:.0f}' if abs(v - round(v)) < .04 else f'{v:.1f}'


def on_screen(take, n, p):
    """Place of a point in the visible band of a film; None when the camera does not see it."""
    q = seen(states_of(take)[n], p)
    return (q[0], q[1] - 83) if q is not None and -40 < q[0] < W + 40 and -40 < q[1] - 83 < EDGE + 40 else None


def sheet(im, rect, title, kind, color=PANEL, edge=LINE):
    """A file or an actor, drawn as a card: its name and what it is."""
    x0, y0, x1, y1 = rect
    box(im, rect, color, 14, edge, 4 if edge != LINE else 3)
    base.fit_text(im, x0 + 30, y0 + 46, title, 40, x1 - x0 - 80 - font(32).getlength(kind), ivory)
    tx(im, (x1 - 28, y0 + 46), kind, 32, SUB, 'rm')
    ln(im, [(x0 + 20, y0 + 88), (x1 - 20, y0 + 88)], LINE, 3)


def cell(im, rect, text, edge=LINE, color=ivory, size=42):
    """An input field."""
    box(im, rect, '#0F0F0F', 8, edge, 5 if edge != LINE else 3)
    tx(im, ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2), text, size, color, 'mm')


def bars(im, rect, v, lit=(), names=('빨강', '초록', '파랑'), row=None):
    """The numbers of a colour as bars."""
    x0, y0, x1, y1 = rect
    row = row or (y1 - y0) / len(names)
    for k, (name, value, color) in enumerate(zip(names, v, (RED, GREEN, BLUE))):
        y = y0 + row * (k + .5)
        a, b = x0 + 190, x1 - 130
        tx(im, (x0 + 20, y), name, 44, color)
        box(im, (a, y - 32, b, y + 32), '#0F0F0F', 8, LINE, 3)
        if value > .01:
            box(im, (a + 4, y - 28, a + 4 + (b - a - 8) * value, y + 28), color, 6)
        tx(im, (x1 - 24, y), say(value), 54, ivory, 'rm')
        if k in lit:
            base.marker(im, (x0, y - 62, x1, y + 62))


def noted(im, rect, rows, f=None, size=30, **more):
    """timeline() with the value written beside every key. rows: (level, name, colour, ((frame, text), ...))."""
    at, out = timeline(im, rect, [(a, n, col, tuple(k for k, _ in keys)) for a, n, col, keys in rows], f, **more)
    for (_, _, _, keys), (x0, y0, x1, y1) in zip(rows, out):
        for k, text in keys:
            if text:
                w = font(size).getlength(text) + 20
                box(im, (at(k) + 22, (y0 + y1) / 2 - 21, at(k) + 22 + w, (y0 + y1) / 2 + 21), INK, 6)
                tx(im, (at(k) + 32, (y0 + y1) / 2), text, size, ivory)
    return at, out


def cuts(im, at, r, parts, lit=None):
    """Sections in the row of the camera cuts: (first frame, end, name, colour)."""
    for k, (a, b, name, color) in enumerate(parts):
        x0, x1 = round(at(a)) + 1, round(at(b)) - 1
        if x1 - x0 > 8:
            box(im, (x0, r[1] + 3, x1, r[3] - 3), color, 6, GOLD if lit == k else LINE, 5 if lit == k else 2)
            if x1 - x0 > 70:
                base.fit_text(im, x0 + 14, (r[1] + r[3]) / 2, name, 30, x1 - x0 - 24, ivory)


def cone(at, place, length=420., color=GOLD, width=5):
    """What a camera sees, drawn flat at its height: field of view of 90 degrees."""
    (x, y, z), (_, yaw, _) = place
    o = at((x, y, z))
    ends = [at((x + length * math.cos(math.radians(yaw + s)) * 1.414, y + length * math.sin(math.radians(yaw + s)) * 1.414, z)) for s in (-45, 45)]
    return [([o, ends[0]], color, width), ([o, ends[1]], color, width), (ends, color, 2)]


def measure(at, a, b, color=GOLD, width=7, side=(0., 26., 0.)):
    """A dimension line on the floor or in the air, with its two ends."""
    p = [tuple(v + s * d for v, d in zip(q, side)) for q in (a, b) for s in (-1, 1)]
    return [([at(a), at(b)], color, width), ([at(p[0]), at(p[1])], color, width - 1), ([at(p[2]), at(p[3])], color, width - 1)]


# --- 1-7: where the colour lives ---------------------------------------------------------------------------------------------------

def stranger(im, t, starts, j, dt):
    n = running(t, length=400)
    film(im, '5.2-ball', n)
    p = on_screen('5.2-ball', n, SEAT)
    if p and (j or dt > 1.1):
        r = 42 * 960 / max(120., math.dist(states_of('5.2-ball')[n]['eye'], SEAT)) + 12
        ring(im, *p, r, GOLD, 6)
        if j:
            plate(im, p[0], p[1] - r - 60 if p[1] > 260 else p[1] + r + 60, '놓은 적이 없다' if j == 1 else '누가 만들었을까?', GOLD, 46)


def today(im, t, starts, j, dt):
    sequencer_intro(im, t, starts, '5.2 시퀀서로 색과 카메라 바꾸기', [(1, '색', '분홍에서 청록으로', ('5.2-side', 90), (760, 200, 1820, 860)), (2, '카메라', '따라가고, 한순간에 바꾸고', ('5.2-follow', 80), (420, 230, 1480, 890)),
                          (3, '공의 정체', '놓은 적 없는 공', ('5.2-ball', 0), (600, 210, 1660, 870))])


def colours_too(im, t, starts, j, dt):
    if j == 0:
        n = running(t, length=400)
        at = film(im, '5.1-one', n)
        tell(im, at, states_of('5.1-one')[n]['values'])
        return
    n = at_time(dt, 0, 100) if j == 1 else at_time(dt, 100, 200)
    at = film(im, '5.2-side', n)
    v = states_of('5.2-side')[n]['values']
    if 60 < n < 160:
        tell(im, at, v, text='멀어지면 청록색', color='#6FE8E8', size=46)
    elif n >= 160:
        tell(im, at, v, text='돌아오면 분홍색', color='#FF8FD0', size=46)


def tidy(im, t, starts, j, dt):
    """What the end of lesson 5.1 left in the sequence goes away: the keys of the rotation, the sphere. Three keys of X stay."""
    turning = j == 0 or j == 1 and dt < 1.
    ball = j < 3 or j == 3 and dt < 1.5
    rows_ = [(0, 'Cube', ivory, ()), (1, '위치  X', BLUE, (0, 50, 100)), (1, '회전  롤', ivory, (0, 100) if turning else ()), (1, '회전  피치', ivory, (0, 100) if turning else ())]
    if ball:
        rows_ += [(0, 'Sphere', GOLD, ()), (1, '위치  Z', GOLD, (0, 15, 50, 85, 100)), (1, '스케일  Z', GOLD, (0, 15, 50, 85, 100))]
    take = '5.1-long' if turning else '5.1-one'
    n = running(t, length=400)
    if j < 4:
        rect = (60, 46, 1860, 46 + 76 + 60 * 7 + 8)
        at, r = timeline(im, rect, rows_, None, row=60, split=.28)
        window(im, (60, 590, 640, 880), take, n)
        x0, y0, x1, y1 = card = (700, 590, 1860, 880)
        if j == 0:
            plate(im, 1280, 735, '5.1에서 연습한 키와 구', ivory, 48)
        if j == 1:
            base.marker(im, (rect[0] + 12, r[2][1] + 2, x1 - 12, r[3][3] - 2), RED)
            plate(im, 1280, 735, '회전의 키를 모두 골라   →   Delete' if turning else '회전에는 키가 없다', RED if turning else GREEN, 46)
        if j == 2:
            box(im, card, PANEL, 14, LINE, 3)
            for k, (name, text) in enumerate((('회전', '0°'), ('스케일', '1.0'))):
                y = y0 + 145 * k + 72
                tx(im, (x0 + 40, y), name, 46, ivory)
                for i, axis in enumerate(('롤', '피치', '요') if k == 0 else 'XYZ'):
                    x = x0 + 250 + 300 * i
                    tx(im, (x + 64, y), axis, 34, SUB, 'rm')
                    cell(im, (x + 80, y - 40, x + 260, y + 40), text, GREEN)
        if j == 3:
            if ball:
                base.marker(im, (rect[0] + 12, r[4][1] + 2, x1 - 12, r[6][3] - 2), RED)
            for k, where in enumerate(('레벨', '시퀀서')):
                a, b = x0 + 590 * k, x0 + 590 * k + 570
                box(im, (a, y0, b, y1), PANEL, 14, LINE, 3)
                tx(im, (a + 30, y0 + 48), where + ('의 아웃라이너' if k == 0 else '의 목록'), 36, SUB)
                tx(im, (a + 70, y0 + 170), 'Sphere', 48, ivory if ball else '#5E6A72')
                q = ramp(dt, .5 + .6 * k, .8 + .6 * k)
                if q > 0:
                    w = font(48).getlength('Sphere')
                    ln(im, [(a + 58, y0 + 172), (a + 58 + (w + 24) * q, y0 + 172)], RED, 8)
                if q >= 1:
                    tx(im, (b - 40, y0 + 170), 'Delete', 38, RED, 'rm')
        return
    at, r = timeline(im, (60, 46, 1860, 46 + 76 + 70 * 4 + 8), rows_, None, row=70, split=.28, lit=1)
    window(im, (60, 440, 860, 884), take, n)
    plot = graph(im, (900, 440, 1860, 884), [(AUTO, BLUE)], None, bright=(0, 1, 2) if j == 5 else ())
    if j == 4:
        base.marker(im, (72, r[1][1] + 2, 1848, r[1][3] - 2))
        plate(im, at(25), (r[2][1] + r[2][3]) / 2 + 30, '이 키 세 개만 남는다', GOLD, 42)
    if j == 5:
        for k in (0, 50, 100):
            plate(im, at(k), (r[2][1] + r[2][3]) / 2 + 20, f'{k}', GOLD, 40)
    if j == 6:
        plate(im, *plot(50, 200.), '자동 (Auto)', BLUE, 44)


def where_is(im, t, starts, j, dt):
    window(im, (60, 110, 800, 800), '5.2-numbers', 0)
    sheet(im, (870, 110, 1860, 440), 'Cube', '액터')
    tx(im, (910, 256), '위치  X', 42, BLUE)
    cell(im, (1300, 218, 1640, 294), '0')
    tx(im, (910, 376), '머티리얼', 42, SUB if j < 2 else ivory)
    cell(im, (1300, 338, 1800, 414), 'mymaterial4')
    if j == 0:
        base.marker(im, (890, 206, 1840, 306))
    if j >= 1:
        q = .5 + .5 * math.sin(dt * 6) if j == 1 else 0
        diamond(im, 1730, 256, 24, GOLD if j == 1 else KEY)
        if j == 1:
            ring(im, 1730, 256, 36 + 6 * q, GOLD, 4)
    if j == 2:
        def paper(im):
            sheet(im, (870, 560, 1860, 800), 'mymaterial4', '머티리얼')
            tx(im, (910, 724), '베이스 컬러', 42, ivory)
            box(im, (1300, 684, 1420, 764), rgb((1, 0, 1)), 8, ivory, 3)
            tx(im, (1460, 724), '1,  0,  1', 46, ivory)
            base.marker(im, (890, 672, 1840, 776))
        base.shaft(im, (1550, 420), (1550, 556), GOLD, ramp(dt, .1, .5), 10)
        fade(im, ramp(dt, .4, .8), paper)


def outside(im, t, starts, j, dt):
    left, right = (60, 130, 840, 790), (1080, 130, 1860, 790)
    sheet(im, left, 'mymaterial4', '머티리얼')
    q = 0. if j == 0 else ramp(dt, .3, 1.3) if j == 1 else 1.
    if j:
        fade(im, ramp(dt, 0., .3) if j == 1 else 1, lambda im: sheet(im, right, '?' if j == 1 else COLLECTION, '파일', FILE, GOLD))
    for k, (name, value, color) in enumerate((('빨강', '1', RED), ('초록', '0', GREEN), ('파랑', '1', BLUE))):
        y = 310 + 130 * k
        tx(im, (110, y), name, 46, color)
        moved = k < 2
        cell(im, (420, y - 44, 660, y + 44), '' if moved and q > 0 else value, GOLD if moved and j == 0 else LINE, size=50)
        if moved and q > 0:
            x = 540 + (1620 - 540) * q
            cell(im, (x - 120, y - 44, x + 120, y + 44), value, GOLD, size=50)
        if moved and j == 3:
            fade(im, ramp(dt, .2 + .4 * k, .5 + .4 * k), lambda im: tx(im, (1140, y), f'Param{k + 1}', 50, color))
        if moved and j >= 2:
            base.shaft(im, (1066, y), (676, y), color, ramp(dt, .2, .7) if j == 2 else 1, 8)
    if j >= 2:
        plate(im, 870, 520, '읽는다', ivory, 38)
        fade(im, ramp(dt, .1, .4) if j == 2 else 1, lambda im: (tx(im, (1470, 640), '머티리얼 파라미터 컬렉션', 46, GOLD, 'mm'), tx(im, (1470, 706), 'Material Parameter Collection', 38, SUB, 'mm')))


def lamps(im, t, starts, j, dt):
    n = running(t, length=80) if j < 2 else at_time(dt, 90, 239) if j == 2 else at_time(dt, 240, 359)
    at = film(im, '5.2-lamps', n)
    value = states_of('5.2-lamps')[n]['values'].get('Number', {}).get('value', 0.)
    if j:
        for k in range(5):
            a, b = (960, 748), at((-230. + 260 * k, 110., 200.))
            q = ramp(dt, .1 * k, .1 * k + .4) if j == 1 else 1
            sketch(im, [([a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], GOLD, 4)])
    box(im, (720, 748, 1200, 868), INK, 14, GOLD if j else LINE, 4)
    tx(im, (756, 808), '밝기', 46, SUB)
    tx(im, (1166, 808), f'{.1 + .9 * value:.1f}', 60, ivory, 'rm')


def mixing(im, t, starts, j, dt):
    n = 0 if j == 0 else at_time(dt, 60, 299) if j == 1 else 299
    window(im, (60, 90, 920, 820), '5.2-numbers', n)
    bars(im, (1000, 130, 1860, 780), c.mixed(n), (0, 1) if j == 2 else ())
    if j == 2:
        plate(im, 1460, 846, '파랑은 그대로', BLUE, 40)


# --- 8-23: a file with two numbers -------------------------------------------------------------------------------------------------

def two_params(im, t, starts, j, dt):
    sheet(im, (360, 40, 1560, 880), COLLECTION, '스칼라 파라미터', FILE)
    when = (('Param1', 0, .3), ('1.0', 0, 1.6)), (('Param2', 1, .3), ('0.0', 2, .2))
    for k in range(2):
        y = 160 + 350 * k
        box(im, (400, y, 1520, y + 320), '#1A2228', 12, GOLD if (0, 1, 1, 2)[j] == k and j < 3 else LINE, 3)
        tx(im, (440, y + 46), f'인덱스 [{k}]', 34, SUB)
        for i, name in enumerate(('디폴트 값', '파라미터 이름')):
            text, step, late = when[k][1 - i]
            on = j > step or j == step and dt > late
            tx(im, (480, y + 128 + 118 * i), name, 42, ivory)
            cell(im, (900, y + 84 + 118 * i, 1460, y + 172 + 118 * i), text if on else '', GOLD if on and j == step else LINE, (RED, GREEN)[k] if i else ivory, 46)
    if j == 3:
        at = paste_at(im, '5.2-09', 1610, 60, 2.6, (4, 34, 100, 64))
        corners(im, at, (6, 38, 32, 60))
        plate(im, 1735, 210, '저장', GOLD, 46)


PINS = ('X', 'Y', 'Z', 'A')


def network(im, x=1010, lit=(), colour=None):
    """MakeFloat4 and the material as they stand since lesson 3.2; returns the pins of MakeFloat4."""
    make = node(im, x, 210, 320, 'MakeFloat4', [(p, col) for p, col in zip(PINS, (RED, GREEN, BLUE, SUB))], ['결과'], lit=lit)
    out = node(im, x + 480, 210, 400, 'mymaterial4', ['베이스 컬러', '메탈릭', '스페큘러', '러프니스'], head='#5E5348', swatch=colour)
    wire(im, make['결과'], out['베이스 컬러'])
    for pin, y in (('Z', 560), ('A', 700)):
        one = node(im, x - 380, y, 190, '1', [], [' '], STONE)
        wire(im, one[' '], make[pin], color=SUB)
    return make


def collection(im, rect, lit=None):
    """The file with its two numbers; returns the right end of both rows."""
    x0, y0, x1, y1 = rect
    sheet(im, rect, COLLECTION, '컬렉션', FILE)
    ends = []
    for k, (name, value) in enumerate((('Param1', '1'), ('Param2', '0'))):
        y = y0 + 140 + 84 * k
        tx(im, (x0 + 40, y), name, 42, (RED, GREEN)[k])
        tx(im, (x1 - 50, y), value, 46, ivory, 'rm')
        if lit == k:
            base.marker(im, (x0 + 16, y - 38, x1 - 16, y + 38))
        ends.append(y)
    return ends


def search(im, t, starts, j, dt):
    network(im, 1060)
    if j == 0:
        draw_over(im, [mouse(420, 420, 'R')], dt, None)
        base.pointer(im, (300, 330))
    if j == 1:
        at = paste_at(im, '5.2-06', 60, 90, 2.1)
        corners(im, at, (4, 50, 396, 69))
    if j == 2:
        pin = node(im, 60, 110, 520, 'CollectionParameter', [], ['값'], TEAL, edge=GOLD)
        ends = collection(im, (60, 520, 640, 790))
        base.shaft(im, (320, 516), (320, 262), GOLD, ramp(dt, .5, 1.), 10)
        plate(im, 420, 400, '읽어 온다', GOLD, 40)


def double(im, t, starts, j, dt):
    wrong = j >= 2
    ends = collection(im, (60, 300, 700, 570), None)
    y = 70 + (420 * ramp(dt, .3, 1.1) if j == 0 else 420)
    second = 'Param2' if j == 1 and dt > .5 else 'Param1'
    node(im, 930, y, 420, second, [], ['값'], TEAL, edge=RED if wrong else GOLD)
    node(im, 930, 70, 420, 'Param1', [], ['값'], TEAL)
    base.shaft(im, (706, ends[0]), (922, 140), RED, 1, 8)
    if j == 1 and dt > .5 or wrong:
        base.shaft(im, (706, ends[0 if wrong else 1]), (922, 560), RED if wrong else GREEN, 1 if wrong else ramp(dt, .5, 1.), 8)
    v = .5 + .5 * math.cos(dt * 2.6) if j == 3 else 1.
    if wrong:
        for y_, name, color in ((200, '빨강', RED), (620, '초록', GREEN)):
            tx(im, (1450, y_ - 70), name, 42, color)
            box(im, (1450, y_ - 32, 1850, y_ + 32), '#0F0F0F', 8, LINE, 3)
            if v > .01:
                box(im, (1454, y_ - 28, 1454 + 392 * v, y_ + 28), color, 6)
        plate(im, 1650, 410, '늘 같다' if j == 3 else '같은 숫자', RED, 48)


def joined(im, t, starts, j, dt):
    a = node(im, 60, 70, 400, 'Param1', [], ['값'], TEAL, edge=GOLD if j == 0 else LINE)
    b = node(im, 60, 300, 400, 'Param2', [], ['값'], TEAL, edge=GOLD if j == 0 else LINE)
    make = network(im, lit=() if j in (0, 4) else ('X', 'Y') if j in (1, 2) else ('Z', 'A'), colour=rgb((1, 0, 1)))
    wire(im, a['값'], make['X'], ramp(dt, .2, .9) if j == 0 else 1, RED)
    wire(im, b['값'], make['Y'], ramp(dt, 1.3, 2.) if j == 0 else 1, GREEN)
    if j == 2:
        plate(im, make['X'][0] - 130, make['X'][1] - 78, '빨강', RED, 40)
        plate(im, make['Y'][0] - 130, make['Y'][1] + 66, '초록', GREEN, 40)
    if j == 3:
        plate(im, 860, 640, '1', BLUE, 46)
    if j == 4:
        box(im, (1490, 60, 1790, 150), '#2C343A', 10, GOLD, 5)
        tx(im, (1640, 105), '적용', 46, ivory, 'mm')
        base.pointer(im, (1720, 120))


def still_pink(im, t, starts, j, dt):
    window(im, (60, 90, 920, 820), '5.2-numbers', 300)
    if j == 1:
        plate(im, 1430, 450, '잘못된 게 아니다', GREEN, 54)
    for k, (title, text, step) in enumerate((('컬렉션에서 읽은 색', 'Param1  1      Param2  0', 2), ('원래 색', '빨강  1      초록  0', 3))):
        if j >= step:
            y = 120 + 360 * k

            def one(im):
                sheet(im, (1000, y, 1860, y + 260), title, '', FILE if k == 0 else PANEL)
                box(im, (1040, y + 126, 1160, y + 226), rgb((1, 0, 1)), 8, ivory, 3)
                tx(im, (1200, y + 176), text, 42, ivory)
            fade(im, ramp(dt, .1, .4) if j == step else 1, one)
    if j == 3:
        plate(im, 1430, 430, '같다', GOLD, 50)


def probe_red(im, t, starts, j, dt):
    n = 300 if j == 0 or j == 1 and dt < 1.7 else 430 if j < 3 or dt < .8 else 560
    blue = n == 430
    window(im, (60, 90, 920, 820), '5.2-numbers', n)
    sheet(im, (1000, 170, 1860, 620), COLLECTION, '컬렉션', FILE)
    for k, (name, text) in enumerate((('Param1', '0.0' if blue else '1.0'), ('Param2', '0.0'))):
        y = 370 + 140 * k
        tx(im, (1050, y), name, 46, (RED, GREEN)[k])
        cell(im, (1420, y - 48, 1800, y + 48), text, GOLD if k == 0 and j else LINE, size=52)
    if j == 2:
        plate(im, 1430, 720, '빨강이 빠진 색', BLUE, 46)
    if j == 3 and not blue:
        plate(im, 1430, 720, '다시 1', GOLD, 46)


ROWS = [(0, 'Cube   위치  X', BLUE, ((0, '0'), (50, '500'), (100, '0'))), (0, 'Param1', RED, ((0, '1'), (50, '0'), (100, '1'))), (0, 'Param2', GREEN, ((0, '0'), (50, '1'), (100, '0')))]


def same_times(im, t, starts, j, dt):
    f = 0. if j else 100 * ramp(dt, .4, 2.)
    rows_ = []
    for k, (a, name, color, keys) in enumerate(ROWS):
        if k == 0 or j >= k:
            q = 9 if k == 0 or j > k else dt
            keys = tuple((x, text) for i, (x, text) in enumerate(keys) if q > .2 + .45 * i)
        else:
            keys = tuple((x, '') for x, _ in keys if f >= x or j) if j == 0 else ()
        rows_.append((a, name, color, keys))
    at, r = noted(im, (60, 60, 1860, 60 + 76 + 92 * 3 + 8), rows_, f if j == 0 else None, 36, row=92, lit=j if j in (1, 2) else None, split=.24)
    if j == 0:
        for x in (0, 50, 100):
            if f >= x:
                sketch(im, [(d, GOLD, 4) for d in dashes((at(x), r[0][3] - 10), (at(x), r[2][3] - 6), 7)])
    top, low = 500, 850
    y = lambda v: low - v * (low - top)
    if j == 3:
        q = 100 * ramp(dt, .1, 1.3)
        for way, color in ((P1, RED), (P2, GREEN)):
            sketch(im, [([(at(k), y(way(k))) for k in np.linspace(0, max(1., q), 101)], color, 9)])
        if q > 30:
            base.shaft(im, (at(12), y(.86)), (at(12), y(.52)), RED, 1, 10)
            base.shaft(im, (at(12) + 60, y(.1)), (at(12) + 60, y(.44)), GREEN, 1, 10)
        for v, text in ((0, '0'), (1, '1')):
            tx(im, (at(0) - 40, y(v)), text, 36, SUB, 'rm')


def both_colours(im, n, f, keys=c.PARAMS, ways=(P1, P2), blue=False, bright=(), take='5.2-side'):
    lines = [(ways[0], RED), (ways[1], GREEN)] + ([(lambda k: 1., BLUE)] if blue else [])
    return duet(im, take, n, lines, f, low=0., high=1., keys=keys[0] + keys[1], bright=bright, ticks=ZERO, name='Param1   Param2')


def fading(im, t, starts, j, dt):
    """Away while the words say so, a stop at the turning point, back during the last words."""
    n = 0 if j == 0 else at_time(max(0., dt - .4), 0, 100) if j == 1 else at_time(max(0., dt - 1.4), 100, 199)
    f = 100. if n == 199 else n / 2
    at, plot, v = both_colours(im, n, f)
    if j:
        plate(im, plot(50, 0)[0], plot(0, .5)[1], f'빨강 {P1(f):.1f}     초록 {P2(f):.1f}', ivory, 40)
    there = n == 100
    if there or n == 199:
        color = '#6FE8E8' if there else '#FF8FD0'
        for v_ in (0., 1.):
            ring(im, *plot(f, v_), 34, color)
        tell(im, at, v, text='청록색' if there else '분홍색', color=color, size=46)


def half(im, t, starts, j, dt):
    at, plot, v = both_colours(im, 50, 25., blue=j == 2)
    x, y = plot(25, .5)
    ring(im, x, y, 34)
    if j == 1:
        plate(im, x + 250, y - 46, '빨강  0.5', RED, 42)
        plate(im, x + 250, y + 50, '초록  0.5', GREEN, 42)
    if j == 2:
        plate(im, plot(60, 0)[0], plot(0, .86)[1], '파랑은 늘 1', BLUE, 42)
        tell(im, at, v, text='연한 보라색', color='#C9C4FF', size=46)


def sooner(im, t, starts, j, dt):
    if j < 2:
        q = ramp(dt, .8, 1.7) if j == 0 else 1.
        mid = 50 - 10 * q
        keys = tuple(((0, a), (mid, b), (100, a)) for a, b in ((1., 0.), (0., 1.)))
        ways = tuple(functools.partial(c.at, keys=k) for k in keys)
        n = running(t, starts[1]) if j else 0
        at, plot, v = both_colours(im, n, c.frame(n), keys, ways, bright=(1, 4), take='5.2-early')
        if j == 0:
            for value in (0., 1.):
                p, g = plot(50, value), plot(mid, value)
                if q > .15:
                    base.shaft(im, p, (g[0] + 18, g[1]), GOLD, 1, 7)
        elif 30 <= c.frame(n) <= 50:
            tell(im, at, v, text='벌써 청록' if c.frame(n) >= 38 else 'X  {:.0f}', color='#6FE8E8', size=44)
        return
    n = running(t, starts[1])
    window(im, (470, 30, 1450, 500), '5.2-early', n)
    line, r = timeline(im, (60, 540, 1860, 540 + 76 + 74 * 3 + 8), [(0, 'Cube   위치  X', BLUE, (0, 50, 100)), (0, 'Param1', RED, (0, 40, 100)), (0, 'Param2', GREEN, (0, 40, 100))], c.frame(n), row=74, split=.24)
    for k, x in ((0, 50), (1, 40), (2, 40)):
        ring(im, line(x), (r[k][1] + r[k][3]) / 2, 28, GOLD, 4)


# --- 24-32: a camera in the level --------------------------------------------------------------------------------------------------

def camera_turn(im, t, starts, j, dt):
    if j == 0:
        at = film(im, '5.2-scene', 0)
        x, y = at(LENS)
        ring(im, x, y, 80)
        plate(im, x + 40, y - 130, '카메라', GOLD, 50)
        return
    n = 0 if j == 1 else at_time(t - starts[2], 0, 299)
    film(im, '5.1-riddle', n)
    if j == 1:
        plate(im, 960, 110, '지난 시간의 질문', ivory, 46)
    if j == 3:
        plate(im, 960, 110, '큐브일까, 카메라일까?', GOLD, 50)


def floor_tells(im, t, starts, j, dt):
    if j == 0:
        n = running(t, length=300)
        two(im, ('5.1-riddle', n), ('5.1-riddle', 300 + n), ('?', '?'), ())
        return
    n = 25 + round(dt * 60) % 145          # the pass through the windows starts again with every step
    at = two(im, ('5.2-who', n), ('5.2-who', 200 + n), ('바닥은 그대로  =  큐브가 간다', '바닥도 밀린다  =  카메라가 간다'), (0, 1) if j == 1 else (j - 2,))
    for k, p in enumerate(at):
        a, b = p((250., -420., 0.)), p((250., 420., 0.))
        clip = (43 + 936 * k, 99, 941 + 936 * k, 877)
        sketch(im, [([a, b], GOLD if j == 1 or j - 2 == k else SUB, 8)], clip)


def look_around(im, t, starts, j, dt):
    if j < 2:
        k = min(2, int(dt / .9)) if j == 0 else 2
        film(im, '5.2-three', 60 * k + min(59, round((dt - .9 * k) * 60) if j == 0 else 59))
        plate(im, 960, 90, '뷰포트: 볼 때마다 다른 자리' if j == 0 else '늘 같은 자리에서 보게 하려면?', ivory if j == 0 else GOLD, 46)
        return
    at = film(im, '5.2-scene', 0)
    x, y = at(LENS)
    ring(im, x, y, 80)
    plate(im, x + 40, y - 130, '카메라를 놓는다', GOLD, 50)


def straight_ahead(im, t, starts, j, dt):
    at = film(im, '5.2-scene', 0)
    x, y, z = LENS
    if j >= 1:
        q = ramp(dt, .1, .7) if j == 1 else 1
        a, b = at((x + 60, y, z)), at((x + 60 + 330 * q, y, z))
        if q > .1:
            base.shaft(im, a, b, RED, 1, 11)
        plate(im, *at((x + 210, y, z + 95)), 'X 방향', RED, 44)
        sketch(im, cone(at, (LENS, (0., 0., 0.)), 560.))
    else:
        plate(im, *at((x + 40, y, z + 130)), '회전  0,  0,  0', GOLD, 46)
    if j == 2:
        sketch(im, measure(at, (x, 170., 2.), (0., 170., 2.), GREEN, 8))
        plate(im, *at((-250., 290., 2.)), '5미터', GREEN, 50)


def small_screen(im, t, starts, j, dt):
    at = film(im, '5.2-scene', 0)
    x, y = at(LENS)
    rect = (1270, 520, 1870, 858)
    if j == 0:
        ring(im, x, y, 80)
    if j or dt > .9:
        box(im, (rect[0] - 6, rect[1] - 58, rect[2] + 6, rect[3] + 6), INK, 8, GOLD if j != 1 else LINE, 5)
        tx(im, (rect[0] + 18, rect[1] - 28), 'CameraActor', 34, ivory)
        play(im, rect, '5.2-front', 0, WHOLE)
    if j == 1:
        plate(im, 700, 90, '큰 화면: 우리가 둘러보는 곳', GOLD, 46)
    if j == 2:
        sketch(im, cone(at, (LENS, (0., 0., 0.)), 500.))
        plate(im, 860, 750, '작은 화면: 카메라에 찍히는 장면', GOLD, 46)


def only_smaller(im, t, starts, j, dt):
    n = running(t)
    on = (0, 1) if j == 0 else (0,) if j in (1, 3) else (1,)
    out = []
    for k, (rect, take, m, name) in enumerate((((30, 170, 1190, 722), '5.2-scene', 120 + n, '밖에서'), ((1220, 170, 1890, 722), '5.2-front', n, '이 카메라의 화면'))):
        out.append(window(im, rect, take, m, color=GOLD if k in on else LINE))
        tx(im, ((rect[0] + rect[2]) / 2, 120), name, 44, GOLD if k in on else SUB, 'mm')
    a, b = out
    x = states_of('5.2-scene')[120 + n]['values']['Cube']['loc'][0]
    if j == 1:
        sketch(im, measure(a, (0., 170., 2.), (500., 170., 2.), GREEN, 7))
        plate(im, *a((250., 330., 2.)), '5미터', GREEN, 44)
    if j == 2:
        size = 96000 / (x + 450) * 552 / 914
        cx, cy = b((x, 0., 100.))
        s = size / 2 + 12
        sketch(im, [([(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s), (cx - s, cy - s)], GOLD, 5)])
    if j == 3:
        base.shaft(im, a((-440., 0., 100.)), a((560., 0., 100.)), GOLD, ramp(dt, .1, .8), 8)


def fixed(im, t, starts, j, dt):
    n = running(t, length=400)
    film(im, '5.2-front', n)
    plate(im, 300, 90, '▶  플레이 중', GREEN, 44)
    x = 1560 + (110 * math.sin(t * 5) if j < 3 else 0)
    draw_over(im, [mouse(x, 640)], 9., None)
    if j in (1, 2):
        plate(im, 1560, 470, '화면은 꼼짝하지 않는다' if j == 1 else '고장이 아니다', ivory if j == 1 else GREEN, 44)
    if j == 3:
        plate(im, 1300, 90, '보는 자리   CameraActor', GOLD, 46)


# --- 33-39: keys for the camera ----------------------------------------------------------------------------------------------------

ACTORS = [('Cube', 'item'), ('CameraActor', 'item'), ('Floor', 'item'), ('MyLevelSequence1', 'item')]


def camera_in(im, t, starts, j, dt):
    draw_dialog(im, dialog(60, 130, 560, '아웃라이너    MyMap2', ACTORS, mark=1))
    here = (330, 130 + 78 + 74 + 37)
    q = 0 if j == 0 else ramp(dt, .3, 1.4) if j == 1 else 1
    rows_ = [(0, 'Cube', ivory, ()), (1, '위치  X', BLUE, (0, 50, 100))]
    if q >= 1:
        rows_ += [(0, 'CameraActor', GOLD, ()), (1, '트랜스폼', ivory, tuple(k for i, k in enumerate((0, 50, 100)) if j == 2 and dt > .2 + .4 * i))]
    at, r = timeline(im, (700, 130, 1860, 800), rows_, None, row=84, lit=2 if q >= 1 and j == 1 else None, split=.36)
    if 0 < q < 1:
        x, y = here[0] + (900 - here[0]) * q, here[1] + (430 - here[1]) * q
        plate(im, x, y, 'CameraActor', GOLD, 38)
        base.pointer(im, (x + 60, y + 24))
    if j == 0:
        plate(im, 1300, 600, '큐브도, 카메라도 액터', ivory, 44)


def trio(im, left, right, rows_, f, names=('밖에서', '이 카메라의 화면'), lit=None, on=(0, 1), x=(.5, .5)):
    """Two films side by side and the timeline under them."""
    out = []
    for k, (take, n) in enumerate((left, right)):
        out.append(window(im, (40 + 936 * k, 62, 944 + 936 * k, 580), take, n, x[k], GOLD if k in on else LINE))
        tx(im, (492 + 936 * k, 31), names[k], 36, GOLD if k in on else SUB, 'mm')
    line, r = noted(im, (40, 610, 1880, 610 + 76 + 66 * len(rows_) + 8), rows_, f, lit=lit, split=.27)
    return out[0], out[1], line, r


CUBE_X = (0, 'Cube   위치  X', BLUE, ((0, '0'), (50, '500'), (100, '0')))
CAM_X, CAM_Y, CAM_YAW = ((0, f'CameraActor   {name}', GOLD, tuple((k, f'{v:.0f}') for k, v in c.CAMERA[key])) for name, key in (('위치  X', 'x'), ('위치  Y', 'y'), ('회전  요', 'yaw')))


def same_distance(im, t, starts, j, dt):
    n = running(t)
    f = c.frame(n)
    a, b, line, r = trio(im, ('5.2-outside', n), ('5.2-along', n), [CUBE_X, CAM_X], f, lit=1 if j in (0, 1) else None, on=(0,) if j < 3 else (0, 1))
    if j == 2:
        for k in (0, 50, 100):
            sketch(im, [([(line(k), r[0][1] - 4), (line(k), r[1][3] + 2)], GOLD, 5)])
    if j == 3:
        (x, y, _), _ = c.first(f, ('x',))
        sketch(im, measure(a, (x, 150., 2.), (c.at(f), 150., 2.), GREEN, 7))
        plate(im, *a(((x + c.at(f)) / 2, 330., 2.)), '5미터', GREEN, 42)


def steps_aside(im, t, starts, j, dt):
    n = running(t)
    f = c.frame(n)
    a, b, line, r = trio(im, ('5.2-outside', 200 + n), ('5.2-aside', n), [CUBE_X, CAM_X, CAM_Y], f, lit=2 if j == 0 else None, on=(0, 1) if j == 0 else (0,) if j in (1, 3) else (1,), x=(.5, 0.))
    place = c.first(f, ('x', 'y'))
    if j == 1:
        (x, y, _), _ = place
        if y > 40:
            base.shaft(im, a((x, 0., 2.)), a((x, y, 2.)), GREEN, 1, 8)
    if j == 2 and 34 < f < 66:
        p = b((c.at(f), 0., 100.))
        plate(im, max(1160, p[0] + 190), p[1] - 110, '화면 왼쪽 끝', RED, 42)
    if j == 3:
        sketch(im, cone(a, place, 430.), (43, 65, 941, 577))
        (x, y, z), _ = place
        base.shaft(im, a((x + 40, y, z)), a((x + 330, y, z)), RED, 1, 9)


def above(im, n):
    """The film from above with the camera's place and its cone. Returns the function to the screen."""
    at = film(im, '5.2-top', n)
    yaw = states_of('5.2-top')[n]['values']['CameraActor']['rot'][1]
    sketch(im, cone(at, ((0., 500., 100.), (0., yaw, 0.)), 560.))
    return at, yaw


def arc_of(at, a, b, r=190., n=24):
    return [at((r * math.cos(math.radians(a + (b - a) * k / n)), 500. + r * math.sin(math.radians(a + (b - a) * k / n)), 100.)) for k in range(n + 1)]


def from_above(im, t, starts, j, dt):
    at, _ = above(im, 0)
    lens, side_, cube_ = (0., 500., 100.), (500., 500., 100.), (500., 0., 100.)
    plate(im, *(q + d for q, d in zip(at(lens), (-20, 80))), '카메라', GOLD, 40)
    plate(im, *(q + d for q, d in zip(at(cube_), (170, 0))), '큐브', ivory, 40)
    if j >= 1:
        q = ramp(dt, .1, .7) if j == 1 else 1
        sketch(im, [([at(lens), at((500 * q, 500., 100.))], RED, 9)])
        plate(im, *(v + d for v, d in zip(at((290., 500., 100.)), (0, 52))), '앞으로  5미터', RED, 40)
    if j >= 2:
        q = ramp(dt, .1, .7) if j == 2 else 1
        sketch(im, [([at(side_), at((500., 500 - 500 * q, 100.))], GREEN, 9)])
        plate(im, *(v + d for v, d in zip(at((500., 280., 100.)), (190, 0))), '왼쪽으로  5미터', GREEN, 40)
    if j == 3:
        q = ramp(dt, .2, .9)
        sketch(im, [([at(lens), at((500 * q, 500 - 500 * q, 100.))], ivory, 6)])
        if q >= 1:
            sketch(im, [(arc_of(at, 0., -45.), GOLD, 8)])
            plate(im, *(v + d for v, d in zip(at((250., 390., 100.)), (60, 0))), '45°', GOLD, 52)


def turning(im, t, starts, j, dt):
    if j == 3:
        n = running(t, starts[3])
        a, b, line, r = trio(im, ('5.2-outside', 400 + n), ('5.2-follow', n), [CUBE_X, CAM_X, CAM_YAW], c.frame(n), on=(1,))
        sketch(im, cone(a, c.first(c.frame(n)), 430.), (43, 65, 941, 577))
        return
    n = 0 if j < 2 else at_time(dt, 110, 299)
    at, yaw = above(im, n)
    if j == 0:
        for s in (-1, 1):
            p = arc_of(at, 8. * s, 40. * s, 230.)
            base.shaft(im, p[-4], p[-1], GOLD, 1, 9)
            sketch(im, [(p[:-2], GOLD, 9)])
        plate(im, *at((430., 500., 100.)), '요 (Yaw)', GOLD, 52)
    if j == 1:
        noted(im, (40, 690, 1880, 690 + 76 + 84 + 8), [CAM_YAW], None, 36, row=84, split=.27)
    if j == 2:
        plate(im, *at((330., 500., 100.)), f'요  {yaw:.0f}°', GOLD, 52)
        if yaw < -2:
            sketch(im, [(arc_of(at, 0., yaw, 230.), GOLD, 8)])


def two_faces(im, t, starts, j, dt):
    if j < 2:
        at = two(im, ('5.2-follow', 0), ('5.2-follow', 100), ('0프레임     앞면만', '50프레임     두 면'), (0,) if j == 0 else (1,))
        return
    n = running(t, starts[2])
    film(im, '5.2-follow', n)
    noted(im, (40, 690, 1880, 690 + 76 + 84 + 8), [CUBE_X] if j == 2 else [(0, 'CameraActor   위치, 회전', GOLD, ((0, ''), (50, ''), (100, '')))], c.frame(n), 36, row=84, split=.27)
    plate(im, 960, 90, '큐브의 키는 그대로' if j == 2 else '바뀐 것은 보는 자리', BLUE if j == 2 else GOLD, 48)


def second_camera(im, t, starts, j, dt):
    at = film(im, '5.2-second', 0)
    p, tilt = c.HIGH
    x, y = at(p)
    if j == 0:
        plate(im, 960, 90, '한순간에 다른 자리로', GOLD, 48)
    if j == 1:
        ring(im, x, y, 76)
        plate(im, x + 250, y, 'CameraActor2', GOLD, 44)
    if j == 2:
        sketch(im, [([at((0., 0., 0.)), (x, y + 24)], BLUE, 6)])
        plate(im, *(v + d for v, d in zip(at((0., 0., 210.)), (-150, 0))), 'Z  500', BLUE, 44)
        plate(im, x + 330, y - 6, '피치  -30°', GOLD, 44)
    if j == 3:
        r = 560.
        flat, down = at((r, 0., 500.)), at((r * math.cos(math.radians(30)), 0., 500. - r * math.sin(math.radians(30))))
        sketch(im, [(d, SUB, 5) for d in dashes((x, y), flat, 14)])
        base.shaft(im, (x, y), down, GOLD, ramp(dt, .1, .5), 9)
        pts = [at((r * .6 * math.cos(math.radians(a)), 0., 500. - r * .6 * math.sin(math.radians(a)))) for a in np.linspace(0, 30, 16)]
        sketch(im, [(pts, GOLD, 7)])
        plate(im, pts[8][0] + 90, pts[8][1], '30°', GOLD, 48)
        rect = (1300, 500, 1868, 820)
        if dt > .7:
            box(im, (rect[0] - 6, rect[1] - 58, rect[2] + 6, rect[3] + 6), INK, 8, GOLD, 5)
            tx(im, (rect[0] + 18, rect[1] - 28), 'CameraActor2', 34, ivory)
            play(im, rect, '5.2-second', 220, WHOLE)


# --- 40-44: camera cuts ------------------------------------------------------------------------------------------------------------

ONE_CAMERA = [(0, 101, 'CameraActor', FIRST)]
TWO = [(0, 40, 'CameraActor', FIRST), (40, 101, 'CameraActor2', SECOND)]
THREE = [(0, 40, 'CameraActor', FIRST), (40, 60, 'CameraActor2', SECOND), (60, 101, 'CameraActor', FIRST)]
UNDER = [(0, 'CameraActor', ivory, (0, 50, 100)), (0, 'CameraActor2', ivory, ()), (0, 'Cube', ivory, (0, 50, 100))]
RECT = (60, 60, 1860, 60 + 76 + 84 * 4 + 8)


def script(im, parts, f=None, lit=None, plus=False, part=None, second=True):
    """The timeline with the row of the camera cuts on top; plus: its button is pressed; second: CameraActor2 is in the sequence.
    Returns frame -> x, the rows, the button."""
    at, r = timeline(im, RECT, [(0, '카메라 컷', GOLD, ())] + [row for row in UNDER if second or row[1] != 'CameraActor2'], f, row=84, split=.3, lit=lit)
    cuts(im, at, r[0], parts, part)
    x1 = RECT[0] + (RECT[2] - RECT[0]) * .3 - 14
    y = (r[0][1] + r[0][3]) / 2
    box(im, (x1 - 190, y - 28, x1, y + 28), '#3C4A2B' if plus else '#2C343A', 8, GOLD if plus else '#56656E', 4 if plus else 2)
    tx(im, (x1 - 95, y), '+ 카메라', 32, ivory if plus else SUB, 'mm')
    if f is not None:
        x = at(f)
        ln(im, [(x, r[0][1] - 20), (x, r[0][3])], ivory, 4)
    return at, r, (x1 - 95, y)


def menu(im, x, y, items, active, sub, q=1.):
    """The list of the button: new or existing binding, and beside it the cameras."""
    box(im, (x, y, x + 380, y + 20 + 74 * len(items)), '#22272C', 10, '#56656E', 3)
    for k, name in enumerate(items):
        if k == active:
            box(im, (x + 8, y + 12 + 74 * k, x + 372, y + 80 + 74 * k), '#1A73D9', 6)
        tx(im, (x + 30, y + 46 + 74 * k), name, 38, ivory if k == active else SUB)
        tx(im, (x + 356, y + 46 + 74 * k), '▶', 26, ivory if k == active else SUB, 'rm')
    if q > 0:
        def cameras(im):
            y0 = y + 74 * active
            box(im, (x + 390, y0, x + 790, y0 + 94), '#22272C', 10, '#56656E', 3)
            box(im, (x + 398, y0 + 12, x + 782, y0 + 82), '#1A73D9', 6)
            tx(im, (x + 420, y0 + 47), sub, 38, ivory)
            base.pointer(im, (x + 700, y0 + 56))
        fade(im, q, cameras)


def cut_row(im, t, starts, j, dt):
    at, r, _ = script(im, ONE_CAMERA, None, lit=0 if j == 0 else None, part=0 if j == 2 else None, second=False)
    if j == 0:
        base.marker(im, r[0])
        plate(im, 960, 640, '카메라 컷 (Camera Cuts)', GOLD, 52)
    if j == 1:
        plate(im, 960, 640, '카메라를 넣을 때 함께 생겼다', ivory, 48)
        base.shaft(im, (300, r[1][1] + 30), (300, r[0][3] - 14), GOLD, ramp(dt, .3, .8), 9)
    if j == 2:
        plate(im, 960, 640, '언제, 어느 카메라로', GOLD, 52)


def new_binding(im, t, starts, j, dt):
    f = 40 * ramp(dt, .1, .9) if j == 0 else 40
    done = j == 3 or j == 2 and dt > 1.6
    at, r, button = script(im, TWO if done else ONE_CAMERA, f, plus=j == 1, part=1 if done else None, lit=2 if done else None, second=done)
    if j == 0:
        plate(im, at(f), 640, f'{f:.0f}프레임', GOLD, 50)
    if j == 1:
        base.pointer(im, (button[0] + 30, button[1] + 12))
    if j == 2 and not done:
        menu(im, button[0] - 60, r[0][3] + 10, ('새 바인딩', '기존 바인딩'), 0, 'CameraActor2', ramp(dt, .5, .8))
    if done:
        base.marker(im, r[2])
    if j == 3:
        plate(im, 960, 640, '처음 쓰는 카메라는  새 바인딩', GOLD, 48)


def old_binding(im, t, starts, j, dt):
    f = 40 + 20 * ramp(dt, .1, .8) if j == 0 else 60
    done = j == 2 or j == 1 and dt > 1.7
    at, r, button = script(im, THREE if done else TWO, f if j < 2 else None, plus=j == 1 and not done, part=1 if j == 2 else None)
    if j == 0:
        plate(im, at(f), 640, f'{f:.0f}프레임', GOLD, 50)
    if j == 1 and not done:
        menu(im, button[0] - 60, r[0][3] + 10, ('새 바인딩', '기존 바인딩'), 1, 'CameraActor', ramp(dt, .5, .8))
    if j == 2:
        for k, (n, a, b) in enumerate(((40, 0, 40), (100, 40, 60), (160, 60, 101))):
            x = (at(a) + at(b)) / 2
            x = (620, 1130, 1640)[k]
            play(im, (x - 230, 600, x + 230, 859), '5.2-cut', n, WHOLE, GOLD if k == 1 else LINE)
            sketch(im, [([((at(a) + at(b)) / 2, r[0][3] + 2), (x, 594)], GOLD if k == 1 else SUB, 4)])


def tiles(at, xs=(400., 500.), y=(-190., 190.)):
    """Lines across the way of the cube, to measure where it stands."""
    return [([at((x, y[0], 1.)), at((x, y[1], 1.))], GREEN, 6) for x in xs]


def one_frame(im, t, starts, j, dt):
    if j == 0:
        f = min(41, 36 + int(dt / .4))
        film(im, '5.2-cut', 2 * f)
        plate(im, 960, 90, f'{f}프레임', GOLD, 52)
        return
    a, b = two(im, ('5.2-cut', 78), ('5.2-cut', 80), ('39프레임     CameraActor', '40프레임     CameraActor2'))
    if j == 2:
        for k, (at, x) in enumerate(((a, 438), (b, 448))):
            sketch(im, tiles(at), (43 + 936 * k, 99, 941 + 936 * k, 877))
            plate(im, 492 + 936 * k, 800 if k == 0 else 180, f'큐브   X  {x}', GREEN, 46)


# --- 45-52: the ball ---------------------------------------------------------------------------------------------------------------

def my_body(im, t, starts, j, dt):
    n = 0 if j == 0 else min(249, 60 + max(0, round((t - starts[1] - .5) * 60)))
    at = film(im, '5.2-pawn', n)
    x, y, z = states_of('5.2-pawn')[n]['values']['DefaultPawn']['loc']
    p = at((x, y, z))
    r = 42 * 960 / math.dist(states_of('5.2-pawn')[n]['eye'], (x, y, z)) + 10
    if j == 0:
        ring(im, *p, r)
        plate(im, p[0], p[1] - r - 60, '폰 (Pawn)', GOLD, 50)
    if j in (1, 2):
        draw_over(im, [key(300, 690, 'W')], 9., None)
        ring(im, *p, r, GOLD, 4)
    if j == 3:
        ring(im, *p, r)
        plate(im, p[0] + 40, p[1] - r - 60, '지금의 내 몸', GOLD, 50)


def own_eyes(im, t, starts, j, dt):
    n = running(t, length=260)
    a, b = two(im, ('5.2-inside', n), ('5.2-flight', n), ('내 눈으로 본 화면', '밖에서 본 모습'), ((0, 1), (0,), (0,), (1,))[j])
    p = b(states_of('5.2-flight')[n]['values']['DefaultPawn']['loc'])
    if j in (0, 3) and 980 < p[0] < 1876:
        ring(im, *p, 40)
    if j in (1, 2):
        plate(im, 492, 170, '내 몸은 보이지 않는다', ivory, 44)


def rules(im, t, starts, j, dt):
    if j < 2:
        there = j == 1 and dt > .3 or j == 0 and dt < .7
        film(im, '5.2-pawn' if there else '5.2-front', 0)
        plate(im, 960, 90, '▶  플레이' if there else '■  멈춤', GREEN if there else RED, 52)
        return
    sheet(im, (110, 180, 1000, 720), '게임 모드', 'Game Mode', FILE, GOLD)
    for k, (name, text) in enumerate((('시작할 몸', 'DefaultPawn'), ('조종 방법', ''), ('점수판', ''))):
        y = 350 + 130 * k
        tx(im, (150, y), name, 44, ivory if k == 0 else SUB)
        cell(im, (500, y - 44, 960, y + 44), text or '...', GOLD if k == 0 else LINE, ivory if text else SUB)
    play(im, (1200, 260, 1800, 640), '5.2-pawn', 0, (.55, .37, .75, .37 + .2 * 380 / 600 * 16 / 9), GOLD)
    base.shaft(im, (970, 350), (1192, 440), GOLD, ramp(dt, .2, .8) if j == 2 else 1, 10)
    if j == 3:
        plate(im, 555, 800, '게임의 규칙을 적어 둔 곳', GOLD, 48)


def gone(im, t, starts, j, dt):
    n = running(t, length=400)
    film(im, '5.2-cut', n)
    p = on_screen('5.2-cut', n, SEAT)
    if j == 1 and p:
        r = 42 * 960 / max(120., math.dist(states_of('5.2-cut')[n]['eye'], SEAT)) + 12
        x, y = p
        sketch(im, [([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(s, s + .24, 7)], GOLD, 5) for s in np.arange(0, math.tau, .48)])
        plate(im, x, y - r - 56, '공이 없다', GOLD, 46)
    if j == 0:
        plate(im, 300, 90, '▶  플레이', GREEN, 48)
    if j == 2:
        plate(im, 620, 90, '색', '#6FE8E8', 48)
        plate(im, 1240, 90, '카메라 컷', GOLD, 48)


# --- 53-56 -------------------------------------------------------------------------------------------------------------------------

def jumped(im, t, starts, j, dt):
    n = 50 + running(t, length=100)
    film(im, '5.2-glitch', n)
    if j == 0:
        plate(im, 960, 90, '확인하기', GOLD, 52)
    if j == 1 and 80 <= n < 100:
        x, y = on_screen('5.2-glitch', n, (c.wrong(n / 2), 0., 100.)) or (0, 0)
        ring(im, x, y, 110, RED, 6)
    if j >= 2:
        plate(im, 560, 90, '카메라 컷?', GOLD if j == 2 else SUB, 54)
        plate(im, 1360, 90, '큐브의 키?', GOLD if j == 3 else SUB, 54)


def lines_on_floor(im, t, starts, j, dt):
    a, b = two(im, ('5.2-glitch', 78), ('5.2-glitch', 80), ('39프레임', '40프레임'), (0, 1))
    if j == 0:
        plate(im, 960, 180, '큐브의 키', GREEN, 60)
    if j == 1:
        plate(im, 960, 180, '카메라 컷은 보는 자리만', GOLD, 54)
    if j >= 2:
        for k, at in enumerate((a, b)):
            sketch(im, tiles(at, (400., 500., 600., 700.)), (43 + 936 * k, 99, 941 + 936 * k, 877))
    if j == 3:
        plate(im, 492, 800, 'X  438', GREEN, 50)
        plate(im, 1428, 800, 'X  700', RED, 50)


def one_way(im, t, starts, j, dt):
    n = running(t, length=400)
    f = c.frame(n)
    window(im, (444, 26, 1476, 520), '5.2-cut', n)
    names = (('Cube   위치', BLUE), ('Param1, Param2', '#FF8FD0'), ('CameraActor   위치, 회전', GOLD))
    line, r = timeline(im, (60, 560, 1860, 560 + 76 + 74 * 3 + 8), [(0, name, color, (0, 50, 100)) for name, color in names], f, row=74, split=.27)
    for k in range(3):
        y = (r[k][1] + r[k][3]) / 2
        if j == 0 and dt > .35 * k:
            base.marker(im, (r[k][0] + 6, r[k][1], 60 + 1800 * .27 - 8, r[k][3]))
        if j == 1:
            for x in (0, 50, 100):
                ring(im, line(x), y, 28, GOLD, 4)
        if j == 2:
            q = ramp(dt, .1, 1.2)
            for a, b in ((4, 46), (54, 96)):
                if a < 100 * q:
                    sketch(im, [([(line(a), y), (line(min(b, 100 * q)), y)], GREEN, 9)])
    if j:
        plate(im, 1430, 480, '언제, 얼마' if j == 1 else '그 사이는 시퀀서가', GOLD if j == 1 else GREEN, 44)


# -----------------------------------------------------------------------------------------------------------------------------------

STAND = [('CameraActor', 'item')]
PLACE = values(1290, 70, 'CameraActor', [('위치 X', '-500'), ('위치 Y', '0'), ('위치 Z', '100')], 560)
SPIN = values(1290, 400, '회전', [('롤', '0°'), ('피치', '0°'), ('요', '0°')], 560)
BEFORE = [('Cube', 'item'), ('CameraActor', 'item'), ('CameraActor2', 'item'), ('Floor', 'item'), ('PlayerStart', 'item')]
NAMED = field((386, 437, 590, 459), COLLECTION, '#1A1A1A', pad=2)
ROW19 = dict(pic='5.2-19', view=(0, 0, 512, 64))
NAME19 = field((160, 7, 292, 24), COLLECTION, '#1A1A1A', pad=3, size=38)
NAME20 = field((184, 7, 312, 24), COLLECTION, '#1A1A1A', pad=3, size=36)
DROP19 = field((303, 8, 334, 24), 'MyMa', '#0F0F0F', pad=1, size=36)
DROP20 = field((327, 8, 361, 24), 'MyMa', '#0F0F0F', pad=1, size=34)
OVERRIDE = dict(pic='5.2-41', view=(0, 0, 466, 145))
PAWN45 = field((245, 88, 312, 102), 'DefaultPawn', '#0F0F0F', pad=1)
TRACK18 = dict(pic='5.2-18', view=(0, 200, 792, 472))                 # without the numbers of another project below


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

def good_names(im, t, starts, j, dt):
    plain = [f'Param{k}' for k in range(1, 8)]
    clear_ = ['CubeRed', 'CubeGreen', 'CubeBlue', 'CubeSpeed', 'LampGlow', 'DoorGlow', 'BoxOpacity']

    def file(im, x0, names, color, shown, lit=None):
        sheet(im, (x0, 40, x0 + 840, 880), COLLECTION, '스칼라 파라미터', FILE, color)
        for k in range(shown):
            y = 190 + 98 * k
            cell(im, (x0 + 60, y - 38, x0 + 780, y + 38), names[k], GOLD if lit == k else LINE, ivory, 42)
    many = 2 if j == 0 else 2 + round(5 * ramp(dt, .2, 1.2)) if j == 1 else 7
    file(im, 80, plain, LINE, many, 4 if j == 2 else None)
    if j == 2:
        tx(im, (980, 190 + 98 * 4), '?', 130, RED, 'mm')
        plate(im, 1400, 190 + 98 * 4, '무슨 숫자였지?', RED, 50)
    if j >= 3:
        fade(im, ramp(dt, .1, .5) if j == 3 else 1, lambda im: file(im, 1000, clear_, GREEN, 7, 0 if j == 3 else None))


P3 = functools.partial(c.at, keys=c.BLUE_TOO)


def third(im, t, starts, j, dt):
    if j in (1, 2):
        a = node(im, 60, 70, 400, 'Param1', [], ['값'], TEAL)
        b = node(im, 60, 300, 400, 'Param2', [], ['값'], TEAL)
        make = node(im, 1010, 210, 320, 'MakeFloat4', [(p, col) for p, col in zip(PINS, (RED, GREEN, BLUE, SUB))], ['결과'], lit=('Z',) if j == 2 else ())
        out = node(im, 1490, 210, 400, 'mymaterial4', ['베이스 컬러', '메탈릭', '스페큘러', '러프니스'], head='#5E5348', swatch=rgb((1, 0, 1)))
        wire(im, make['결과'], out['베이스 컬러'])
        wire(im, a['값'], make['X'], 1, RED)
        wire(im, b['값'], make['Y'], 1, GREEN)
        d = node(im, 60, 530, 400, 'Param3', [], ['값'], TEAL, edge=GOLD)
        one = node(im, 630, 700, 190, '1', [], [' '], STONE)
        wire(im, one[' '], make['A'], color=SUB)
        if j == 2:
            wire(im, d['값'], make['Z'], ramp(dt, .2, 1.), BLUE)
        return
    n = 0 if j in (0, 3) else running(t, starts[4], length=400)
    f = c.frame(n)
    if j == 5:
        n, f = 100, 50.
    lines = [(P1, RED), (P2, GREEN)] + ([(lambda k: P3(k) - .012, BLUE)] if j else [])
    keys = c.PARAMS[0] + c.PARAMS[1] + (c.BLUE_TOO if j else ())
    at, plot, v = duet(im, '5.2-green', n, lines, f if j not in (0, 3) else None, low=0., high=1., keys=keys, ticks=ZERO, name='Param1  Param2' + ('  Param3' if j else ''))
    if j == 0:
        plate(im, 1530, 300, '파랑은?', BLUE, 54)
    if j == 3:
        for k, text in ((0, '1'), (50, '0'), (100, '1')):
            x, y = plot(k, P3(k))
            plate(im, x + (60 if k < 100 else -60), y + (60 if k != 50 else -60), text, BLUE, 42)
    if j == 5:
        tell(im, at, v, text='초록', color=GREEN, size=52)


def not_only_colour(im, t, starts, j, dt):
    n = 0 if j == 0 else running(t, starts[1], length=400)
    f = c.frame(n)
    at = film(im, '5.2-effects', n)
    v = states_of('5.2-effects')[n]['values']['Number']['value']
    for step, x, name, value, color in ((1, 480, '발광', v, GOLD), (2, 1440, '불투명도', 1 - v, '#6FC8F0')):
        if j >= step:
            tx(im, (x, 66), name, 46, color, 'mm')
            box(im, (x - 260, 104, x + 260, 150), '#0F0F0F', 8, LINE, 3)
            if value > .01:
                box(im, (x - 256, 108, x - 256 + 512 * value, 146), color, 6)
    if j >= 3:
        line, r = timeline(im, (300, 742, 1620, 742 + 76 + 74 + 8), [(0, 'Param1', GOLD, (0, 50, 100))], f, row=74, split=.2)


def intro(im, t, starts, j, dt):
    n = 0 if j < 2 else min(359, 30 + round((t - starts[2]) * 60 * 330 / max(60, 60 * (starts[5] - starts[2]))))
    film(im, '5.2-opening', n)
    if j == 1:
        plate(im, 960, 90, '4장에서 만든 땅', ivory, 46)
    if j in (2, 3, 4):
        q = states_of('5.2-opening')[n]['values']['Camera']['way']
        line, r = timeline(im, (300, 742, 1620, 742 + 76 + 74 + 8), [(0, 'CameraActor', GOLD, (0, 150))], max(0., min(150., (n - 30) / 2)), row=74, split=.24, start=0, end=150, first=-6, last=158, across=(0, 50, 100, 150))
        if j == 4:
            for k in (0, 150):
                ring(im, line(k), (r[0][1] + r[0][3]) / 2, 30, GOLD, 5)
    if j >= 5:
        q = ramp(dt, .2, 1.) if j == 5 else 1.

        def title(im):
            for dx, color in ((4, '#101010'), (0, '#FFFFFF')):
                tx(im, (960 + dx, 250 + dx), '분수가 있는 골짜기', 128, color, 'mm')
                tx(im, (960 + dx / 2, 366 + dx / 2), 'THE  FOUNTAIN  VALLEY', 44, color, 'mm')
        fade(im, q, title)


def two_starts(im, t, starts, j, dt):
    n = 0 if j < 1 else round(t * 60 - starts[1] * 60) % 420
    n = min(359, n)
    f = max(0., min(150., (n - 30) / 2))
    for k, (part, name, color) in enumerate(((360, '선형', GOLD), (0, '자동', BLUE))):
        on = j < 2 or j == 2 + k or j == 4 and k
        window(im, (40 + 936 * k, 70, 942 + 936 * k, 500), '5.2-opening', part + n, .5, color if on else LINE)
        tx(im, (492 + 936 * k, 36), name, 42, color if on else SUB, 'mm')
        way = functools.partial(c.at, keys=((0, 0.), (150, 1.)), how='linear' if k == 0 else 'auto')
        plot = graph(im, (40 + 936 * k, 520, 944 + 936 * k, 884), [(way, color)], f, name='카메라의 위치', low=0., high=1., last=150, across=(0, 50, 100, 150), keys=((0, 0.), (150, 1.)), ticks=[(0, '처음'), (1, '끝')])
        if j == 2 and k == 0 or j == 3 and k == 1:
            for x, y in (plot(0, 0.), plot(150, 1.)):
                ring(im, x, y, 34, RED if k == 0 else GREEN, 5)


def three_cameras(im, t, starts, j, dt):
    views = ((0, 149, '멀리'), (156, 252, '가까이'), (278, 398, '위에서'))          # while the cube is in the picture
    if j in (1, 2, 3, 0):
        for k, (a, b, name) in enumerate(views):
            on = j == k + 1
            x = 40 + 624 * k
            n = a + round(max(0., t - starts[1]) * 60) % (b - a) if j else a + 20
            window(im, (x, 230, x + 592, 563), '5.2-shots', n, .5, GOLD if on else LINE)
            if j == 0 or j >= k + 1:
                plate(im, x + 296, 160, name, GOLD if on else ivory, 50)
        if j == 0:
            tx(im, (960, 720), '오늘의 과제', 70, GOLD, 'mm')
        return
    n = round((t - starts[4]) * 60) % 400
    f = n / 2
    window(im, (352, 30, 1568, 610), '5.2-shots', n, .5)
    at, r = timeline(im, (60, 660, 1860, 660 + 76 + 84 + 8), [(0, '카메라 컷', GOLD, ())], f, row=84, split=.2, start=0, end=200, first=-6, last=206, across=(0, 50, 100, 150, 200))
    cuts(im, at, r[0], [(0, 75, '멀리', FIRST), (75, 135, '가까이', SECOND), (135, 200, '위에서', '#4F6B3A')], 0 if f < 75 else 1 if f < 135 else 2)
    ln(im, [(at(f), r[0][1]), (at(f), r[0][3])], ivory, 4)
    if j >= 5:
        plate(im, at(37), 868, '2.5초', GREEN, 34)
        plate(im, at(105), 868, '2초', GREEN, 34)
        plate(im, at(167), 868, '2초 남짓', GREEN, 34)


ORDER = [
('5.2 색과 카메라 바꾸기', [dict(**B(stranger), steps=[S(0, '플레이를 눌렀더니'), S(1, '놓은 적 없는 공', '지난 시간에 놓은 구와 다른 공'), S(2, '누가 만들었을까?')]), dict(board=today, steps=[S(0, '5.2 색과 카메라 바꾸기'), S(1, '큐브의 색'), S(2, '카메라'), S(3, '공의 정체')]), dict(**B(colours_too), steps=[S(0, '지난 시간: 위치'), S(1, '멀어지면 청록색'), S(2, '돌아오면 분홍색')]),
    dict(**B(tidy), steps=[S(0, '지난 시간에 연습한 것 정리하기'), S(1, '회전의 키 지우기', 'Delete'), S(2, '회전은 0, 스케일은 1'), S(3, '구 지우기', '레벨과 시퀀서에서'), S(4, '위치 X의 키 세 개'), S(5, '0, 50, 100프레임'), S(6, '보간은 자동', 'Auto')])]),
('머티리얼의 숫자에 키 찍기', [dict(**B(where_is), steps=[S(0, '위치는 큐브가 가진 값'), S(1, '그래서 바로 키를 찍었다'), S(2, '색은 머티리얼 안에')]), dict(**B(outside), steps=[S(0, '머티리얼이 쓰는 숫자를'), S(1, '바깥의 파일로'), S(2, '머티리얼 파라미터 컬렉션', 'Material Parameter Collection'), S(3, '이름을 붙인 숫자들')]), dict(**B(lamps), steps=[S(0, '가로등 다섯 개'), S(1, '숫자 하나를 함께 읽는다'), S(2, '숫자를 키우면 함께 밝아진다'), S(3, '하나씩 고칠 필요가 없다')]), dict(**B(mixing), steps=[S(0, '분홍  =  1, 0, 1'), S(1, '빨강을 빼고 초록을 넣으면 청록'), S(2, '바꿀 숫자는 두 개')]), [S(0, '추가', 'Add', (14, 22, 70, 44), pic='5.2-02'), S(1, '머티리얼', 'Material', (74, 117, 296, 140), pic='5.2-02'), S(2, '머티리얼 파라미터 컬렉션', 'Material Parameter Collection', (298, 186, 522, 209), pic='5.2-02'),
        S(3, 'MyMaterialCollection1', '파일 이름', pic='5.2-02', over=[dialog(1060, 560, 800, '새 파일의 이름', [(COLLECTION, 'item')], mark=0)])], [S(0, '스칼라와 벡터', 'Scalar, Vector', (4, 87, 592, 140), pic='5.2-03'), S(1, '스칼라: 숫자 하나', 'Scalar', (4, 87, 592, 112), pic='5.2-03'), S(2, '벡터: 여러 숫자 묶음', 'Vector', (4, 115, 592, 140), pic='5.2-03'),
        S(3, '스칼라의 더하기를 두 번', '', (420, 89, 445, 111), pic='5.2-03', view=(0, 60, 560, 180)), S(3, '칸이 두 개 생긴다', '', (4, 87, 556, 112), late=1.5, pic='5.2-10', view=(0, 60, 560, 180))], dict(**B(two_params), steps=[S(0, '첫 칸:  Param1  =  1'), S(1, '둘째 칸:  Param2'), S(2, '디폴트 값  0', 'Default Value'), S(3, '저장', 'Save')]),
    dict(**B(good_names), steps=[S(0, '연습용 이름'), S(1, '숫자가 일곱 개라면'), S(2, '다섯 번째는 무엇?'), S(3, 'CubeRed, LampGlow'), S(4, '뜻이 보이는 이름')]),
    [S(0, '큐브에 입힐 머티리얼 열기', '3장에서 원 무늬를 그린 머티리얼', (889, 40, 1078, 622), pic='5.2-05'), S(1, 'MakeFloat4', '3장에서 쓴 노드', (578, 154, 712, 306), pic='5.2-05', view=(180, 100, 1080, 560)),
         S(3, '숫자 네 개  →  색 하나', '', (578, 154, 712, 306), pic='5.2-05', view=(180, 100, 1080, 560), over=[arrow((560, 230), (584, 230)), arrow((706, 199), (742, 199), at=.5)]),
         S(4, 'Z의 무늬 선 대신 Constant 1', 'X와 Y의 선은 그대로 둬도 됩니다', (222, 364, 620, 424), pic='5.2-05', view=(180, 100, 1080, 560)), S(6, '한 가지 분홍', '빨강 1 · 초록 0 · 파랑 1', pic='5.2-05', view=(180, 100, 1080, 560)),
         S(7, '적용  →  큐브에 끌어다 놓기', 'Apply', pic='5.2-05', view=(180, 100, 1080, 560))], dict(**B(search), steps=[S(0, '빈 곳을 오른쪽 클릭'), S(1, 'CollectionParameter'), S(2, '컬렉션의 숫자를 읽는 노드')]), [S(0, '디테일', 'Details', pic='5.2-11'), S(1, '컬렉션', 'Collection', (4, 88, 590, 140), pic='5.2-11', view=(0, 60, 640, 240)), S(2, '파라미터 이름   Param1', 'Parameter Name', (4, 145, 590, 167), pic='5.2-11', view=(0, 60, 640, 240)),
         S(3, '어느 파일의, 어느 숫자', '', (4, 88, 590, 167), pic='5.2-11', view=(0, 60, 640, 240))], dict(**B(double), steps=[S(0, '노드 복제하기', 'Ctrl + D'), S(1, '이름만 Param2로'), S(2, '바꾸지 않으면 같은 숫자'), S(3, '빨강과 초록이 늘 같다')]), dict(**B(joined), steps=[S(0, 'Param1  →  X,   Param2  →  Y'), S(1, '꽂혀 있던 선은 저절로 빠진다'), S(2, 'X는 빨강, Y는 초록'), S(3, '파랑 Z와 A는 1'), S(4, '적용', 'Apply')]), dict(**B(still_pink), steps=[S(0, '아직 그대로 분홍'), S(1, '잘못된 게 아니다'), S(2, '컬렉션에서 읽은 색'), S(3, '원래 색과 같은 숫자')]), dict(**B(probe_red), steps=[S(0, '잘 이어졌는지 시험하기'), S(1, 'Param1을 0으로'), S(2, '파란 큐브'), S(3, '1로 돌려놓기')]), [S(0, '시퀀서의 추가', 'Add', (8, 415, 64, 439), **TRACK18, over=[NAMED], kind=REMADE), S(1, '머티리얼 파라미터 컬렉션 트랙', 'Material Parameter Collection Track', (0, 301, 289, 325), **TRACK18, over=[NAMED], kind=REMADE),
         S(2, '방금 만든 컬렉션', '', (332, 427, 700, 468), **TRACK18, over=[NAMED], kind=REMADE), S(3, '큐브와는 따로, 한 줄', '', (128, 2, 372, 31), **ROW19, over=[NAME19, DROP19], kind=REMADE)], [S(0, '그 줄의 더하기', '', (410, 3, 432, 28), **ROW19, over=[NAME19, DROP19], kind=REMADE), S(1, 'Param1, Param2', 'Parameter', (150, 32, 380, 88), pic='5.2-20', over=[NAME20, DROP20], kind=REMADE),
         S(2, '숫자에도 키', '', (464, 32, 526, 88), pic='5.2-20', over=[NAME20, DROP20], kind=REMADE)], dict(**B(same_times), steps=[S(0, '위치와 같은 시각에'), S(1, 'Param1    1,  0,  1'), S(2, 'Param2    0,  1,  0'), S(3, '하나가 내려갈 때 하나가 올라간다')]), dict(**B(fading), steps=[S(0, '재생'), S(1, '빨강이 빠지고 초록이 찬다', '0  →  50프레임'), S(2, '청록에서 다시 분홍으로', '50  →  100프레임')]), dict(**B(half), steps=[S(0, '25프레임에서 만난다'), S(1, '절반과 절반'), S(2, '연한 보라색')]), dict(**B(sooner), steps=[S(0, '색의 가운데 키만 40으로'), S(1, '반환점 전에 벌써 청록'), S(2, '위치와 색은 다른 줄')]),
    dict(**B(third), steps=[S(0, '파랑까지 바꾸려면'), S(1, 'Param3'), S(2, 'MakeFloat4의 Z에 잇기'), S(3, 'Param3    1,  0,  1'), S(4, '빨강도 파랑도 빠지면'), S(5, '초록'), S(6, '하는 일은 같다')]),
    dict(**B(not_only_colour), steps=[S(0, '색에만 쓰는 것이 아니다'), S(1, '빛나는 세기', 'Emissive'), S(2, '불투명도', 'Opacity'), S(3, '시간에 맞춰 숫자를'), S(4, '특수 효과')])]),
('카메라에 키 찍기', [dict(**B(camera_turn), steps=[S(0, '이제 카메라'), S(1, '지난 시간의 질문'), S(2, '큐브가 왼쪽으로 지나갔다'), S(3, '움직인 것은?')]), dict(**B(floor_tells), steps=[S(0, '하늘만 보이면 알 수 없다'), S(1, '바닥을 함께 보기'), S(2, '큐브만 움직인다'), S(3, '바닥까지 함께 밀린다')]), dict(**B(look_around), steps=[S(0, '뷰포트로 둘러보기'), S(1, '늘 같은 자리에서'), S(2, '카메라 놓기')]), [S(0, '모든 클래스  →  카메라 액터', 'All Classes  →  Camera Actor', pic=('5.2-scene', 0, 119), over=[dialog(1200, 70, 640, '추가   →   모든 클래스', STAND, mark=0)]), S(1, 'X   -500', '위치', pic=('5.2-scene', 0, 119), over=[PLACE]),
         S(2, 'Y  0,   Z  100', '위치', pic=('5.2-scene', 0, 119), over=[PLACE]), S(3, '회전은 모두 0', 'Rotation', pic=('5.2-scene', 0, 119), over=[PLACE, SPIN])], dict(**B(straight_ahead), steps=[S(0, '회전이 모두 0이면'), S(1, 'X 방향을 본다'), S(2, '큐브는 정면으로 5미터 앞')]), dict(**B(small_screen), steps=[S(0, '카메라를 고르면 작은 화면'), S(1, '큰 화면은 우리가 보는 곳'), S(2, '작은 화면은 카메라가 찍는 장면')]), dict(**B(only_smaller), steps=[S(0, '재생'), S(1, '큐브는 5미터를 간다'), S(2, '화면에서는 작아지기만'), S(3, '보는 방향으로 곧장')]), [S(0, '플레이할 때도 이 카메라로', pic=('5.2-front', 0, 110)), S(1, '플레이어 자동 활성화', 'Auto Activate for Player', (0, 28, 186, 53), pic='5.2-28', over=[field((197, 34, 246, 48), 'Disabled', '#0F0F0F', pad=1)], kind=REMADE), S(2, 'Player 0', '', (190, 28, 316, 53), pic='5.2-28'),
         S(3, '첫 번째 플레이어', '0부터 센다', (190, 28, 316, 53), pic='5.2-28')], dict(**B(fixed), steps=[S(0, '마우스를 움직여도'), S(1, '화면이 꼼짝하지 않는다'), S(2, '고장이 아니다'), S(3, '보는 자리는 카메라가')]), dict(**B(camera_in), steps=[S(0, '카메라도 액터'), S(1, '시퀀서에 끌어다 놓기'), S(2, '키를 찍는 방법도 같다')]), dict(**B(same_distance), steps=[S(0, '카메라의 위치  X'), S(1, '-500,  0,  -500'), S(2, '같은 시각에, 같은 만큼'), S(3, '간격은 늘 5미터')]), dict(**B(steps_aside), steps=[S(0, '위치  Y    0,  500,  0'), S(1, '옆으로 비켜서기'), S(2, '큐브가 화면 왼쪽 끝으로'), S(3, '카메라는 앞만 본다')]), dict(**B(from_above), steps=[S(0, '위에서 내려다보면'), S(1, '앞으로 5미터'), S(2, '왼쪽으로 5미터'), S(3, '딱 45도 왼쪽')]), dict(**B(turning), steps=[S(0, '요', 'Yaw'), S(1, '0,  -45,  0'), S(2, '마이너스는 왼쪽'), S(3, '카메라가 큐브를 바라본다')]), dict(**B(two_faces), steps=[S(0, '앞면만 보이던 큐브'), S(1, '두 면이 보인다'), S(2, '큐브의 키는 그대로'), S(3, '보는 자리만 바뀌었다')])]),
('카메라 컷', [dict(**B(second_camera), steps=[S(0, '한순간에 다른 자리로'), S(1, '카메라를 한 대 더'), S(2, '위치 0, 0, 500    피치 -30', 'Pitch'), S(3, '30도 내려다보기')]), dict(**B(cut_row), steps=[S(0, '카메라 컷', 'Camera Cuts'), S(1, '카메라와 함께 생긴 줄'), S(2, '어느 카메라로 보여 줄지')]), dict(**B(new_binding), steps=[S(0, '재생 헤드를 40에'), S(1, '카메라 컷 줄의 더하기'), S(2, '새 바인딩  →  CameraActor2', 'New Binding'), S(3, '처음 쓰는 카메라', '줄이 새로 생긴다')]), dict(**B(old_binding), steps=[S(0, '60프레임에서'), S(1, '기존 바인딩  →  CameraActor', 'Existing Binding'), S(2, '40부터 59까지만 위에서')]), dict(**B(one_frame), steps=[S(0, '한 프레임씩 넘기기'), S(1, '39에서 40으로'), S(2, '큐브는 가던 길을 이어서')]), [S(0, '카메라 버튼', '뷰포트를 카메라 컷에 잠그기', (404, 91, 431, 117), pic='5.2-34', view=(0, 60, 760, 240)), S(1, '뷰포트도 컷을 따라간다', pic=('5.2-cut', 50, 190)), S(2, '뷰포트를 돌려 볼 수 없다면', pic=('5.2-cut', 0, 90), over=[mouse(1640, 640, 'R')]),
         S(3, '다시 눌러 끄기', '', (404, 91, 431, 117), pic='5.2-34', view=(0, 60, 760, 240))]]),
('풍경을 여는 카메라', [
    dict(**B(intro), steps=[S(0, '영화의 첫 장면처럼'), S(1, '4장의 땅에 카메라'), S(2, '가까운 곳에서 시작'), S(3, '뒤로, 위로'), S(4, '키는 두 개'), S(5, '제목 얹기'), S(6, '포트폴리오의 첫 장면')]),
    dict(**B(two_starts), steps=[S(0, '키를 선형으로'), S(1, '나란히 놓기'), S(2, '선형: 갑자기 출발, 뚝 멈춤', 'Linear'), S(3, '자동: 천천히 출발, 천천히 멈춤', 'Auto'), S(4, '풍경에는 자동')])]),
('공의 정체', [[S(0, '그 공을 찾아보기', pic=('5.2-pawn', 0, 59)), S(1, '플레이하는 동안의 아웃라이너', 'Outliner', pic=('5.2-pawn', 0, 59), over=[dialog(60, 60, 560, '아웃라이너', BEFORE)]),
         S(2, 'DefaultPawn', '새로 생긴 이름', pic=('5.2-pawn', 0, 59), over=[dialog(60, 60, 560, '아웃라이너', BEFORE + [('DefaultPawn', 'item')], mark=5)])], dict(**B(my_body), steps=[S(0, '폰: 플레이어가 조종하는 몸', 'Pawn'), S(1, 'W를 누르면'), S(2, '공이 앞으로'), S(3, '지금의 내 몸')]), dict(**B(own_eyes), steps=[S(0, '지금까지 날아다닌 것도 이 공'), S(1, '내 몸은 내 눈에 안 보인다'), S(2, '그래서 몰랐다'), S(3, '밖에서 보니 드러났다')]), dict(**B(rules), steps=[S(0, '플레이를 멈추면 사라진다'), S(1, '다시 누르면 생긴다'), S(2, '시작할 몸은 게임 모드가', 'Game Mode'), S(3, '게임의 규칙')]), [S(0, '규칙 하나 만들기', pic='5.2-42'), S(1, '추가', 'Add', (10, 102, 64, 124), pic='5.2-42'), S(2, '블루프린트 클래스', 'Blueprint Class', (295, 33, 498, 60), pic='5.2-42'), S(3, '게임 모드 베이스 (Game Mode Base)', '부모 클래스 = 새로 만들 것의 바탕', (9, 221, 210, 246), pic='5.2-43'),
         S(4, 'MyGameMode1', '파일 이름', pic='5.2-43', over=[dialog(1060, 560, 800, '새 파일의 이름', [('MyGameMode1', 'item')], mark=0)])], [S(0, '창  →  월드 세팅', 'Window  →  World Settings', (160, 3, 306, 28), **OVERRIDE), S(1, '게임 모드 오버라이드', 'GameMode Override', (0, 95, 360, 119), **OVERRIDE),
         S(2, 'MyGameMode1', '', (0, 95, 360, 119), **OVERRIDE, over=[field((240, 99, 330, 114), 'MyGameMode1', '#0F0F0F', at=.3)], kind=REMADE),
         S(3, '다른 레벨은 그대로', '', (0, 95, 360, 119), **OVERRIDE, over=[field((240, 99, 330, 114), 'MyGameMode1', '#0F0F0F'), dialog(1100, 620, 720, 'MyMap1', [('게임 모드   그대로', 'item')])], kind=REMADE),
         S(4, '이 레벨만', 'MyMap2', (0, 95, 360, 119), **OVERRIDE, over=[field((240, 99, 330, 114), 'MyGameMode1', '#0F0F0F'), dialog(1100, 620, 720, 'MyMap2', [('게임 모드   MyGameMode1', 'item')], mark=0)], kind=REMADE)], [S(0, '선택된 게임 모드 펼치기', 'Selected GameMode', (0, 122, 360, 144), **OVERRIDE, over=[field((240, 99, 330, 114), 'MyGameMode1', '#0F0F0F')], kind=REMADE),
         S(1, '디폴트 폰 클래스', 'Default Pawn Class', (34, 83, 364, 106), pic='5.2-45', over=[PAWN45], kind=REMADE), S(2, 'DefaultPawn  →  None', 'Default Pawn Class', (34, 83, 364, 106), late=.8, pic='5.2-45'),
         S(3, '몸 없이 시작하기', '', (240, 83, 364, 106), pic='5.2-45'), S(4, '맨 위 칸은 그대로', 'GameMode Override', (0, 28, 364, 50), pic='5.2-45')], dict(**B(gone), steps=[S(0, '다시 플레이'), S(1, '공이 사라졌다'), S(2, '색도, 카메라 컷도 그대로')])]),
('확인하기', [dict(**B(jumped), steps=[S(0, '화면이 바뀌는 순간에'), S(1, '큐브가 튀었다'), S(2, '카메라 컷을 고칠까?'), S(3, '큐브의 키를 고칠까?')]), dict(**B(lines_on_floor), steps=[S(0, '큐브의 키'), S(1, '카메라 컷은 보는 자리만'), S(2, '바닥의 줄을 기준으로'), S(3, '큐브가 정말 튀었다')]),
    dict(**B(three_cameras), steps=[S(0, '오늘의 과제', '카메라 세 대'), S(1, '멀리: 전체'), S(2, '가까이: 큐브'), S(3, '위에서'), S(4, '카메라 컷으로 잇기', 'Camera Cuts'), S(5, '한 화면은 1초보다 길게'), S(6, '너무 빠르면 볼 곳을 모른다')]),
    dict(**B(one_way), steps=[S(0, '위치도, 색도, 카메라도'), S(1, '언제, 얼마'), S(2, '그 사이는 시퀀서가')]), [S(0, '다음 시간  5.3', '사람을 데려오기', pic=('5.3-spot', 0, 200)), S(1, '걷는 동작을 넣었더니', pic=('5.3-spot', 60, 260)), S(2, '왜 제자리에서만 걸을까?', pic=('5.3-spot', 0, 300))]]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
