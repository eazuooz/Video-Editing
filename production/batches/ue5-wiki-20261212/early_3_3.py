"""Pictures of lesson 3.3: places on a surface turned into colors. Format in early.py, takes in viewport/takes_3_3.py."""
import numpy as np

from nodes import *

ZONE = [(3, '3.3 그라데이션 효과 주기'), (6, '표면의 자리'), (15, '자리를 색으로 보기'), (26, '파랑에서 청록으로'), (33, '마름모 무늬'), (43, '원 무늬'), (49, '커졌다 작아지는 원'), (51, '확인과 정리')]
KIND = {'3.1-10': '5.4 화면', '3.1-11': '5.4 화면'}
FULL = (0, 83 / 1080, 1, 997 / 1080)
SQ = (.5 - .2, .5 - .3556, .5 + .2, .5 + .3556)                    # the cube in the middle of a take, square
BOX_ = (0, 0, 60)
TIPPED = lambda x, y, z, a=math.radians(52): (x * math.cos(a) - z * math.sin(a), y, 60 + x * math.sin(a) + z * math.cos(a))      # a corner of the cube at the end of 3.3-ball
# places in the captures' own pixels
TEX, TEX_OUT = (80, 41, 267, 121), (249, 81)                      # 3.3-06 and 3.3-08
TEX2, LINE2, U_, V_ = (40, 111, 228, 196), (311, 124, 522, 208), (505, 163), (505, 193)      # 3.3-10 ... 3.3-12
ZERO, ONE1, ONE2, MAKE = (345, 50, 480, 112), (345, 435, 480, 497), (345, 566, 480, 627), (702, 180, 830, 325)      # 3.3-13 ... 3.3-16
X_, Y_, Z_, A_ = (717, 219), (717, 249), (717, 279), (717, 309)
FALL, D_ZERO1, D_ZERO2, D_ONE, D_MAKE = (49, 123, 182, 185), (363, 258, 497, 318), (363, 398, 497, 458), (363, 538, 497, 599), (709, 148, 837, 296)      # 3.3-21 ... 3.3-28
R_CENTRE, R_RADIUS, R_DENSITY = (50, 125, 163, 241), (64, 386, 207, 450), (64, 555, 200, 618)                          # 3.3-36 ... 3.3-44
LERP = (949, 272, 1071, 402)                                      # 3.3-46
TITLE7, NAME7 = (522, 215, 746, 239), (400, 140, 1040, 445)        # 3.1-11: the title of the result node
PINMENU = [('선택한 핀 링크 끊기', 'text'), ('모든 핀 링크 끊기', 'text')]
RED1, GREEN1, BLUE1 = '#E8261A', '#2FBF4A', '#2F6BFF'


def word(text, x=300, color='gold', at=-1, y=90):
    return chip(x, y, text, color, at, 42, True)


def on(take, index, point, text, color='gold', at=.1, size=40):
    return chip(*spot(take, index, point), text, color, at, size, True)


def panel(*rows, x=1370, w=490, title='노드의 값', at=-1):
    return values(x, 90, title, [(label, lambda s, p=p, d=d: f"{s['values']['Box'][p]:.{d}f}") for label, p, d in rows], w, at)


FALLOFF = panel(('Falloff', 'Falloff', 1))
ROUND = panel(('Density', 'Density', 1), ('Radius', 'Radius', 2), w=480)
CENTRE = panel(('가로', 'Across', 2), ('세로', 'Down', 2), ('Radius', 'Radius', 2), title='중심과 반지름', w=480)


# --- faces ----------------------------------------------------------------------------------------

@functools.lru_cache(64)
def face(kind, w, h=None, *v):
    """A flat face colored by its places; brightness as on a screen."""
    h = h or w
    u, d = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
    o, z = np.ones_like(u), np.zeros_like(u)
    if kind == 'uv':
        c = u, d, z
    elif kind == 'cyan':
        c = z, u, o
    elif kind == 'red':
        c = o, z, z
    elif kind == 'paper':
        c = o, o, o
    else:
        a, b, radius, density = v
        m = 1 - np.exp(-density * np.clip(1 - np.hypot(u - a, d - b) / radius, 0, 1) ** 2)
        c = (z, z, m) if kind == 'blue' else (o, z, m)
    return Image.fromarray((np.clip(np.stack(c, -1), 0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8))


def shade(*c):
    return tuple(round(255 * max(0., min(1., x)) ** (1 / 2.2)) for x in c)


def cross(im, x, y, r=20, c=ivory):
    circle(im, x, y, r + 5, None, INK, 5)
    circle(im, x, y, r, None, c, 6)


def meter(im, x, y, w, name, value, color, lit=False):
    """A name, a bar and its number."""
    tx(im, (x, y), name, 40, GOLD if lit else ivory)
    a = x + 170
    box(im, (a, y - 22, a + w, y + 22), PANEL, 8, GOLD if lit else LINE, 3)
    if value > .012:
        box(im, (a + 5, y - 17, a + 5 + round((w - 10) * value), y + 17), color, 6)
    tx(im, (a + w + 26, y), f'{value:.1f}', 40, GOLD if lit else ivory)


def film(im, take, index):
    play(im, (0, 0, 1920, 914), take, index, FULL, None)


def brush(im, t, starts, j, dt):
    """Which color belongs here depends on the place."""
    x, y, w, h = 260, 250, 1400, 400
    im.paste(face('cyan', w, h), (x, y))
    ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + w + 2, y + h + 2), outline=LINE, width=3)
    shows = ((0, starts[0]), (.5, starts[0] + 1.2), (1, starts[1]))
    if j < 2:
        for q, a in shows:
            k = ramp(t, a, a + .35)
            if k > 0:
                px = x + 40 + (w - 80) * q
                layer = im.copy()
                cross(layer, px, y + h // 2)
                tx(layer, (px, y + h + 66), ('왼쪽 끝', '가운데', '오른쪽 끝')[round(q * 2)], 42, ivory, 'mm')
                box(layer, (round(px - 60), y + h + 110, round(px + 60), y + h + 180), shade(0, q, 1), 10, ivory, 3)
                im.paste(Image.blend(im, layer, k))
    else:
        q = .5 - .42 * math.cos((t - starts[2]) * 1.5)
        px = x + w * q
        cross(im, px, y + h // 2, 26, GOLD)
        ln(im, [(px, y + h // 2 + 32), (px, y + h + 60)], GOLD, 5)
        box(im, (round(px - 70), y + h + 60, round(px + 70), y + h + 150), shade(0, q, 1), 10, GOLD, 4)
        tx(im, (960, 150), '지금 어디를 칠하고 있을까?', 54, GOLD, 'mm')


def paper(im, t, starts, j, dt, names=False):
    """Graph paper: how far to the right, how far down."""
    x, y, s = 230, 120, 660
    box(im, (x, y, x + s, y + s), '#F4F1E6', 4)
    for k in range(11):
        c = '#9FB4BE' if k % 5 else '#5C7682'
        ln(im, [(x + s * k / 10, y), (x + s * k / 10, y + s)], c, 2)
        ln(im, [(x, y + s * k / 10), (x + s, y + s * k / 10)], c, 2)
    if not names:
        u, v = .7, .4
        a = 0 if j < 2 else ramp(dt, .1, 1.) if j == 2 else 1
        b = 0 if j < 3 else ramp(dt, .1, .9)
        px, py = x + s * u, y + s * v
        for i in (-1, 1):                                          # the treasure
            ln(im, [(px - 24, py - 24 * i), (px + 24, py + 24 * i)], '#C62A1C', 11)
        circle(im, x, y, 17, GOLD, INK, 4)
        if j == 1:
            tx(im, (x + 34, y - 44), '출발', 42, GOLD)
        if a:
            ln(im, [(x, y), (x + s * u * a, y)], '#E07A00', 11)
        if b:
            ln(im, [(px, y), (px, y + s * v * b)], '#1D63D8', 11)
        if j >= 1:
            circle(im, x + s * u * a, y + s * v * b, 17, GOLD, INK, 4)
        if j == 0:
            tx(im, (1390, 440), '보물은 어디에?', 60, GOLD, 'mm')
        for k, (text, c, q) in enumerate((('오른쪽으로 얼마나', '#FFB35C', a), ('아래로 얼마나', '#80CBFE', b))):
            if q > 0:
                tx(im, (1090, 340 + 150 * k), text, 60, c)
        return
    q = ramp(t, starts[0] + .2, starts[0] + 1.2)
    ln(im, [(x, y - 34), (x + s * q, y - 34)], '#FFB35C', 9)
    tx(im, (x + s + 40, y - 34), 'U', 64, '#FFB35C')
    if j >= 1:
        q = ramp(t, starts[1] + .2, starts[1] + 1.2)
        ln(im, [(x - 34, y), (x - 34, y + s * q)], '#80CBFE', 9)
        tx(im, (x - 34, y + s + 52), 'V', 64, '#80CBFE', 'mm')
    rows_ = (('U', '오른쪽으로 간 만큼', '#FFB35C'), ('V', '아래로 간 만큼', '#80CBFE'))
    for k, (a, b, c) in enumerate(rows_):
        if j >= k:
            tx(im, (1130, 230 + 110 * k), a, 64, c)
            tx(im, (1230, 230 + 110 * k), b, 48, ivory)
    for k, (cx, cy, text, name) in enumerate(((x, y, '0, 0', '왼쪽 위'), (x + s, y + s, '1, 1', '오른쪽 아래'))):
        if j >= 2 + k:
            circle(im, cx, cy, 19, GOLD, INK, 4)
            now_ = j == 2 + k
            tx(im, (1130, 520 + 110 * k), name, 48, GOLD if now_ else ivory)
            tx(im, (1480, 520 + 110 * k), text, 56, GOLD if now_ else ivory)


def readout(im, u, v, lit=()):
    """The place under the mark, its two numbers and the color they make."""
    x, y, s = 200, 110, 690
    im.paste(face('uv', s), (x, y))
    ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + s + 2, y + s + 2), outline=LINE, width=3)
    cross(im, x + s * u, y + s * v, 22)
    meter(im, 1060, 220, 360, 'U', u, RED1, 'u' in lit)
    meter(im, 1060, 320, 360, 'V', v, GREEN1, 'v' in lit)
    box(im, (1230, 440, 1590, 760), shade(u, v, 0), 16, GOLD if 'c' in lit else LINE, 5)
    tx(im, (1060, 600), '색', 40, GOLD if 'c' in lit else ivory)


def as_color(im, t, starts, j, dt):
    u, v = .5 + .33 * math.cos(t * .9 + 2.6), .5 + .33 * math.sin(t * 1.3 + .4)
    readout(im, u, v, (('u', 'v'), ('c',), ('u', 'v', 'c'))[j])
    if j == 2:
        tx(im, (1704, 220), '→  빨강', 40, RED)
        tx(im, (1704, 320), '→  초록', 40, GREEN)


def right(im, t, starts, j, dt):
    u = 0 if j == 0 else ramp(dt, .2, 2.6)
    readout(im, u, 0, ('c',) if j == 0 else ('u', 'c'))
    if j:
        ln(im, [(200, 82), (200 + 690 * u, 82)], GOLD, 8)


def down(im, t, starts, j, dt):
    v = ramp(t, starts[0] + .7, starts[1] + 1.2)
    u = 0 if j < 2 else ramp(dt, .1, 1.3)
    readout(im, u, v, ('v', 'c') if j < 2 else ('u', 'v', 'c'))
    ln(im, [(172, 110), (172, 110 + 690 * v)], GOLD, 8)
    if u:
        ln(im, [(200, 828), (200 + 690 * u, 828)], GOLD, 8)


def three_places(im, t, starts, j, dt):
    """Red and blue stay, green grows from left to right."""
    if j == 0:
        film(im, '3.3-hook', 200)
        return
    q = ramp(t, starts[2] + .2, starts[2] + 1.7) if j == 2 else 0
    for k, name in enumerate(('왼쪽 끝', '가운데', '오른쪽 끝')):
        x = 130 + 580 * k
        g = .5 * k * q
        im.paste(Image.new('RGB', (500, 170), shade(0, g, 1)), (x, 120))
        ImageDraw.Draw(im).rectangle((x - 3, 117, x + 502, 292), outline=LINE, width=3)
        tx(im, (x + 250, 340), name, 44, ivory, 'mm')
        for i, (n, c, v) in enumerate((('빨강', RED1, 0.), ('초록', GREEN1, g), ('파랑', BLUE1, 1.))):
            y = 430 + 96 * i
            lit = j == 1 and i != 1 or j == 2 and i == 1
            tx(im, (x, y), n, 38, GOLD if lit else ivory)
            box(im, (x + 100, y - 22, x + 410, y + 22), PANEL, 8, GOLD if lit else LINE, 3)
            if v > .012:
                box(im, (x + 105, y - 17, x + 105 + round(300 * v), y + 17), c, 6)
            tx(im, (x + 428, y), f'{v:.1f}', 38, GOLD if lit else ivory)
    tx(im, (960, 790), '초록만 바뀐다' if j == 2 else '빨강은 0, 파랑은 1', 50, GOLD, 'mm')


def split(im, t, starts, j, dt):
    """Two numbers on one cable, then one each."""
    a = node(im, 120, 300, 440, 'TexCoord', (), (' ',), head='#7A1F1B', lit=(' ',), edge=GOLD if j in (1, 2) else LINE, size=42)
    e = node(im, 1370, 210 if j < 3 else 380, 430, '초록 자리', ('가로 위치',), (), head='#2E6B3C', lit=('가로 위치',) if j == 0 else (), edge=GOLD if j == 0 else LINE, size=42)
    s = a[' ']
    if j < 3:
        end = 980, s[1]
        wire(im, s, end, 1, ivory, 7)
        for name, c, off in (('U', '#FFB35C', 0.), ('V', '#80CBFE', .13)):
            q = (t * .32 + off) % 1
            x, y = along(s, end, q)
            circle(im, x, y, 30, c, INK, 4)
            tx(im, (x, y), name, 34, INK, 'mm')
        if j == 0:
            tx(im, (1585, 560), '가로 위치만 필요하다', 42, GOLD, 'mm')
        else:
            tx(im, (780, 560), '가로와 세로가 같이 지나간다', 44, GOLD, 'mm')
    else:
        b = node(im, 740, 280, 470, 'LinearGradient', ('UV',), ('가로', '세로'), head='#244A63', lit=('가로', '세로'), edge=GOLD, size=42)
        wire(im, s, b['UV'], 1, ivory, 7)
        out = 1330, b['세로'][1] + 150
        wire(im, b['가로'], e['가로 위치'], ramp(dt, .2, .8), '#FFB35C', 7, (dt * .5) % 1 if dt > .8 else None)
        wire(im, b['세로'], out, ramp(dt, .2, .8), '#80CBFE', 7)
        tx(im, (1350, out[1]), '쓰지 않는다', 38, SUB)


CROP, U_16 = (24, 24, 850, 645), (505, 286)


def slots(im, filled, lit, u='X'):
    """The four places of MakeFloat4 as a list."""
    for k, (name, c, label) in enumerate((('X', RED1, '빨강'), ('Y', GREEN1, '초록'), ('Z', BLUE1, '파랑'), ('A', '#8D949B', '알파'))):
        y = 210 + 136 * k
        on_ = name in lit
        box(im, (1330, y - 50, 1850, y + 50), PANEL, 12, GOLD if on_ else LINE, 4 if on_ else 2)
        circle(im, 1378, y, 15, c)
        tx(im, (1412, y), f'{name}  {label}', 42, GOLD if on_ else ivory)
        v = filled.get(name)
        tx(im, (1816, y), v or '비어 있음', 42 if v else 32, (GOLD if on_ else ivory) if v else SUB, 'rm')


def four_pins(im, t, starts, j, dt):
    """0 into X, the ones into Z and A, the horizontal place into Y."""
    at = paste_at(im, '3.3-13', 60, 16, 1.42, CROP)
    jobs = [((461, 91), X_, 0, .2), ((461, 476), Z_, 0, 1.3), ((461, 607), A_, 0, 1.8), (U_16, Y_, 2, .3)]
    filled, lit = {}, set()
    for (a, b, step, late), name, v in zip(jobs, 'XZAY', ('0', '1', '1', '가로')):
        q = ramp(t, starts[step] + late, starts[step] + late + .7)
        if q > 0:
            wire(im, at(*a), at(*b), q, GOLD if name == 'Y' else ivory, 6)
        if q > .9:
            filled[name] = v
            if j == step:
                lit.add(name)
    if j == 1:
        lit = {'Y'}
        corners(im, at, (702, 236, 760, 262))
    slots(im, filled, lit)


def other_pin(im, t, starts, j, dt):
    if j >= 2:
        film(im, '3.3-across', min(659, 510 + round((t - starts[2]) * 60)))
        return
    at = paste_at(im, '3.3-13', 60, 16, 1.42, CROP)
    q = ramp(t, starts[0] + .4, starts[0] + 1.2)
    z = ramp(t, starts[1] + .1, starts[1] + .8)
    for a, b in (((461, 476), Z_), ((461, 607), A_)):
        wire(im, at(*a), at(*b), 1, ivory, 6)
    wire(im, at(*U_16), at(*X_), q, GOLD, 6)
    if j:
        wire(im, at(461, 91), at(*Y_), z, GOLD, 6)
    slots(im, dict(Z='1', A='1', **(dict(X='가로') if q > .9 else {}), **(dict(Y='0') if z > .9 and j else {})), {'X'} if j == 0 else {'Y'})


def direct(im, t, starts, j, dt):
    """DiamondGradient straight into the base color."""
    if j == 2:
        film(im, '3.3-diamond', min(119, round(dt * 60)))
        return
    at = paste_at(im, '3.3-19', 60, 150, 1.84, (24, 26, 1000, 330))
    if j == 0:
        corners(im, at, (60, 44, 289, 110))
    else:
        q = ramp(dt, .2, 1.2)
        a, b = at(265, 90), at(775, 91)
        wire(im, a, b, q, ivory, 7)
        circle(im, *along(a, b, q), 14, GOLD, INK, 3)


def compass(im, t, starts, j, dt):
    """A compass: the needle and the opening of its legs."""
    cx, cy, r = 700, 560, 250
    q = ramp(t, .2, starts[1] + .4)
    turn = 2 * math.pi * q
    d = ImageDraw.Draw(im)
    if q > 0:
        d.arc((cx - r, cy - r, cx + r, cy + r), 0, 360 * q, fill='#FF7BE5', width=10)
    pen = cx + r * math.cos(turn), cy + r * math.sin(turn)
    top = (cx + pen[0]) / 2, (cy + pen[1]) / 2 * .5 + cy * .5 - 390
    for foot, c in (((cx, cy), '#C9D4DC'), (pen, '#8FA0AA')):
        ln(im, [top, foot], INK, 26)
        ln(im, [top, foot], c, 18)
    circle(im, *top, 26, '#E3EAEE', INK, 4)
    circle(im, cx, cy, 14, GOLD, INK, 4)
    if j == 2:
        k = ramp(dt, .05, .4)
        ring = 44 + 8 * math.sin(dt * 5)
        circle(im, cx, cy, ring * k, None, GOLD, 6)
        tx(im, (1130, 380), '바늘을 꽂을 곳', 54, GOLD if dt < 1.3 else ivory)
        tx(im, (1130, 450), '중심', 42, SUB)
        if dt > 1.2:
            ln(im, [(cx, cy), (cx + (pen[0] - cx) * ramp(dt, 1.2, 1.8), cy + (pen[1] - cy) * ramp(dt, 1.2, 1.8))], GOLD, 7)
            tx(im, (1130, 590), '다리를 벌리는 정도', 54, GOLD)
            tx(im, (1130, 660), '반지름', 42, SUB)


def add_blue(im, t, starts, j, dt):
    """Red everywhere, blue toward the middle."""
    v = .5, .5, .75, 3.
    s = 440
    for k, (kind, x, name) in enumerate((('red', 110, '빨강  1'), ('blue', 740, '파랑  원 무늬'), ('circle', 1370, '더한 색'))):
        if j < k:
            continue
        q = ramp(dt, 0, .4) if j == k else 1
        layer = im.copy()
        layer.paste(face(kind, s, s, *v) if kind != 'red' else face('red', s), (x, 200))
        ImageDraw.Draw(layer).rectangle((x - 3, 197, x + s + 2, 202 + s), outline=GOLD if j == k else LINE, width=4)
        tx(layer, (x + s // 2, 200 + s + 64), name, 46, GOLD if j == k else ivory, 'mm')
        if k:
            tx(layer, (x - 95, 420), '+' if k == 1 else '=', 100, GOLD, 'mm')
        im.paste(Image.blend(im, layer, q))


def window(im, t, starts, j, dt):
    """The circle goes on outside the face."""
    x, y, s = 830, 250, 520
    r = round(s * .5)
    if j:
        q = ramp(dt, .1, .8)
        whole = face('circle', 2 * r, 2 * r, .5, .5, .5, 3.)
        mask = Image.new('L', whole.size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=round(120 * q))
        im.paste(whole, (x - r, y - r), mask)
    im.paste(face('circle', s, s, 0., 0., .5, 3.), (x, y))
    d = ImageDraw.Draw(im)
    d.rectangle((x - 5, y - 5, x + s + 4, y + s + 4), outline=ivory, width=6)
    tx(im, (x + s + 40, y + s - 30), '큐브의 면', 44, ivory)
    if j:
        d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD, width=6)
        tx(im, (x - r - 40, y - 90), '원의 크기는 그대로', 46, GOLD, 'rm')
        tx(im, (x - r - 40, y - 20), '밖은 보이지 않는다', 38, SUB, 'rm')


def chart(im, rect, f, now_, low, high, color=GOLD, marks=()):
    """A value over time, drawn up to now_ (0..1 of the width)."""
    x, y, w, h = rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1]
    box(im, rect, '#12191F', 12, LINE, 2)
    at = lambda v: y + h - 20 - (h - 40) * (v - low) / (high - low)
    for v, name in marks:
        ln(im, [(x + 6, at(v)), (x + w - 6, at(v))], '#3E4F59', 3)
        tx(im, (x - 18, at(v)), name, 36, SUB, 'rm')
    n = max(2, round(120 * now_))
    pts = [(x + 20 + (w - 40) * i / 120, at(f(i / 120))) for i in range(n + 1)]
    ln(im, pts, color, 7)
    circle(im, *pts[-1], 15, color, INK, 4)


def endless(im, t, starts, j, dt):
    """The time itself as the radius."""
    if j == 0:
        return film(im, '3.3-beat', min(359, round(t * 60)))
    now_ = 0. if j == 1 else min(4.98, t - starts[2])
    chart(im, (190, 170, 1050, 700), lambda q: q, .02 + now_ / 5 * .98, 0, 1.05)
    tx(im, (620, 780), '시간  →', 40, SUB, 'mm')
    tx(im, (620, 112), 'Time  →  Radius', 50, GOLD, 'mm')
    play(im, (1180, 130, 1860, 810), '3.3-grow', round(now_ * 60), SQ, GOLD if j > 1 else LINE)
    tx(im, (1520, 90), f'Radius  {now_:.1f}', 50, GOLD if j > 1 else SUB, 'mm')


CHAIN = (50, 100, 840, 222)
CHAIN_BOX = ((60, 110, 183, 186), (289, 121, 380, 200), (499, 110, 614, 206), (707, 113, 827, 214))


def swing(im, t, starts, j, dt):
    """Up and down between -1 and 1, then between 0 and 1."""
    at = paste_at(im, '3.3-45', 367, 24, 1.5, CHAIN)
    corners(im, at, CHAIN_BOX[1] if j < 2 else CHAIN_BOX[2] if j == 2 and dt < 1.4 else CHAIN_BOX[3] if j == 2 else (500, 110, 827, 214))
    half = 1. if j < 2 else 1 - .5 * ramp(dt, .2, 1.1) if j == 2 else .5
    lift = 0. if j < 2 else .5 * ramp(dt, 1.4, 2.3) if j == 2 else .5
    now_ = min(1., .03 + t / max(.1, starts[2] - .3))
    chart(im, (330, 270, 1600, 850), lambda q: math.sin(q * 6 * math.pi) * half + lift, now_, -1.12, 1.12, '#80CBFE' if j < 2 else GOLD,
          ((1, '1'), (0, '0'), (-1, '-1')))
    if j == 3:
        d = ImageDraw.Draw(im)
        a, b = (850 - 20 - 540 * (v + 1.12) / 2.24 for v in (1, 0))
        d.rectangle((336, a, 1594, b), outline=GREEN, width=5)
        tx(im, (1640, (a + b) / 2), '0과 1 사이', 40, GREEN)


def between_two(im, t, starts, j, dt):
    """Lerp: 0 gives A, 1 gives B."""
    if j == 0:
        q = 0.
    elif j == 1:
        q = .5 - .5 * math.cos(dt * 2.2)
    elif j == 2:
        q = 0. if dt < .9 else ramp(dt, .9, 1.5)
    else:
        q = 1 - ramp(dt, 0, .6) * .5
    x, y, w = 260, 640, 860
    box(im, (x, y - 14, x + w, y + 14), PANEL, 14, LINE, 3)
    for k, (name, v) in enumerate((('A', '0.25'), ('B', '0.5'))):
        px = x + w * k
        lit = abs(q - k) < .02 and j >= 1
        circle(im, px, y, 34, GOLD if lit else '#22303A', GOLD if lit else SUB, 4)
        tx(im, (px, y), name, 40, INK if lit else ivory, 'mm')
        tx(im, (px, y + 74), v, 42, GOLD if lit else ivory, 'mm')
    px = x + w * q
    circle(im, px, y, 20, ivory, INK, 4)
    ln(im, [(px, y - 92), (px, y - 24)], ivory, 5)
    tx(im, (px, y - 126), f'Alpha  {q:.1f}', 46, GOLD if j != 1 else ivory, 'mm')
    n = node(im, 480, 90, 420, 'Lerp', ('A', 'B', 'Alpha'), (' ',), head='#33523F', lit=('Alpha',) if j == 0 else (' ',), edge=GOLD if j < 2 else LINE, size=42)
    if j == 0:
        a = 130, n['Alpha'][1]
        wire(im, a, n['Alpha'], ramp(dt, .2, 1.), GOLD, 7)
        tx(im, (130, n['Alpha'][1] - 62), '0과 1 사이의 값', 36, GOLD)
    radius = .25 + .25 * q
    s = 560
    im.paste(face('circle', s, s, .5, .5, round(radius, 3), 3.), (1280, 150))
    ImageDraw.Draw(im).rectangle((1277, 147, 1282 + s, 152 + s), outline=LINE, width=3)
    tx(im, (1560, 770), '반지름', 44, SUB, 'mm')


# --- scenes ---------------------------------------------------------------------------------------

SMALL = dict(view=(40, 0, 700, 314))
WIDE = (10, 46, 1310, 665)
REAL = [('실시간 (Realtime)', 'check'), ('통계 표시', 'text'), ('시야각', 'text')]
UVS = lambda at=-1: chip(250, 84, '맨 위 UVs는 비워 둔다', 'sub', at)          # 3.3-31: the lesson never connects it
SCENES = {
    1: dict(take='3.3-hook', track=[(0, 130), (130, 240), (240, 330), (330, 479)], steps=[
        S(0, '왼쪽은 파랑, 오른쪽은 청록'), S(1, '첫 번째 상자', '경계선이 있다', over=[on('3.3-hook', 185, (0, -84, 146), '첫 번째', 'blue')]),
        S(2, '두 번째 상자', '경계선이 없다', over=[on('3.3-hook', 285, (0, 84, 146), '두 번째')]), S(3, '두 색을 어떻게 이었을까?')]),
    2: [S(0, '3.3 그라데이션 효과 주기', pic=('3.3-trio', 0, 120)), S(1, '지난 시간', '표면 전체가 한 가지 색', pic=('3.2-two', 0, 200)), S(2, '자리마다 색이 달라진다', pic=('3.3-across', 150, 220)), S(3, '그라데이션', pic=('3.3-across', 220, 299)),
        S(4, '마름모와 원', pic=('3.3-trio', 180, 479))],
    3: dict(board=brush, steps=[S(0, '왼쪽 끝과 가운데'), S(1, '오른쪽 끝'), S(2, '색을 칠하려면'), S(3, '자리부터 알아야 한다')]),
    4: dict(board=paper, steps=[S(0, '모눈종이에 위치 적기'), S(1, '왼쪽 위에서 출발'), S(2, '오른쪽으로 얼마나'), S(3, '아래로 얼마나')]),
    5: dict(board=functools.partial(paper, names=True), steps=[S(0, 'U', '오른쪽으로 간 만큼'), S(1, 'V', '아래로 간 만큼'), S(2, '왼쪽 위', '둘 다 0'), S(3, '오른쪽 아래', '둘 다 1')]),
    6: dict(take='3.3-move', track=[(0, 164), (164, 250), (250, 359)], steps=[S(0, '옮기거나 돌려도'), S(1, '겉면에 붙인 종이'), S(2, '상자와 함께 움직인다')]),
    7: [S(0, '추가  →  머티리얼', '+ Add  →  Material', (26, 326, 170, 369), pic='3.1-10', view=(0, 250, 700, 583)), S(1, '이름  MyMaterial2', pic='3.1-10', view=(0, 1000, 966, 1460), over=[dialog(1050, 90, 700, '새 머티리얼', [('MyMaterial2', 'item')], mark=0, at=.1)]),
        S(2, '더블 클릭해서 열기', pic='3.1-11', view=(0, 60, 1280, 670)), S(3, '결과 노드 하나', focus=(516, 210, 740, 660), pic='3.1-11', view=(0, 60, 1280, 670)),
        S(4, '노드의 제목  =  머티리얼 이름', focus=TITLE7, pic='3.1-11', view=NAME7),
        S(5, '이름은 달라도 된다', '이 화면은 M_YamYami', pic='3.1-11', view=NAME7, over=[frame(TITLE7, 'gold', -1), chip(905, 227, '내 화면에서는 MyMaterial2', 'gold', .1)])],
    8: [S(0, '빈 곳을 오른쪽 클릭', pic='3.1-12', view=(0, 50, 485, 281), over=[mouse(230, 620, 'R')]), S(1, 'TextureCoordinate 검색', pic='3.1-12', view=(0, 50, 485, 281), over=[dialog(1090, 120, 760, '검색     texturecoordinate', [('TextureCoordinate', 'text')], mark=0, at=.1)], kind=REMADE),
        S(2, 'TexCoord', '그래프에 나오는 이름', TEX, pic='3.3-06', **SMALL)],
    9: [S(0, '제목 줄 오른쪽 끝의 화살표', focus=(172, 14, 198, 38), pic='3.3-01', view=(0, 8, 215, 110)), S(1, '미리 보기가 펼쳐진다', pic='3.3-02', view=(0, 0, 269, 269)), S(2, '그림 파일 없이 나온 색', focus=(14, 103, 134, 224), pic='3.3-02', view=(0, 0, 269, 269))],
    10: dict(board=as_color, steps=[S(0, '자리를 나타내는 두 숫자'), S(1, '색으로 보여 준 것'), S(2, 'U는 빨강, V는 초록')]),
    11: dict(board=right, steps=[S(0, '왼쪽 위는 검은색', '둘 다 0'), S(1, '오른쪽으로 갈수록 빨강', 'U만 커진다')]),
    12: dict(board=down, steps=[S(0, '왼쪽 위에서 아래로'), S(1, '아래로 갈수록 초록', 'V만 커진다'), S(2, '오른쪽 아래는 노란색', '둘 다 1')]),
    13: [S(0, '베이스 컬러에 잇기', focus=(506, 68, 594, 94), pic='3.3-08', **SMALL), S(1, '구가 노랗게만 보여도', focus=(2, 95, 226, 334), pic='3.3-03', view=(0, 0, 900, 428)), S(2, '고장이 아니다', focus=(2, 95, 226, 334), pic='3.3-03', view=(0, 0, 900, 428)),
         S(3, '구를 돌리면 다른 색', pic=('3.3-ball', 60, 239))],
    14: [S(0, '구에서는 무늬가 휜다', pic=('3.3-ball', 200, 239)), S(1, '도형을 큐브로', '미리 보기 아래쪽 버튼', (192, 480, 300, 500), pic='3.3-03', view=(0, 230, 620, 525)), S(2, '평평한 면', pic=('3.3-ball', 240, 359))],
    15: dict(take='3.3-ball', track=[(330, 440), (440, 500), (500, 539)], steps=[S(0, '큐브를 돌려 보면'), S(1, '옆으로 누운 무늬', over=[on('3.3-ball', 500, TIPPED(60, -60, 60), '여기가 빨강', 'red')]), S(2, '종이를 붙인 방향이 다르다', over=[on('3.3-ball', 500, TIPPED(60, -60, 60), '여기가 빨강', 'red', -1)])]),
    16: dict(board=three_places, steps=[S(0, '처음에 본 상자 만들기'), S(1, '빨강은 0, 파랑은 1'), S(2, '초록만 0에서 1로')]),
    17: dict(board=split, steps=[S(0, '초록에는 가로 위치만'), S(1, 'TexCoord'), S(2, '가로와 세로가 같이'), S(3, 'LinearGradient', '둘을 나눠 준다')]),
    18: [S(0, '베이스 컬러로 가던 선 끊기', '모든 핀 링크 끊기', (506, 68, 594, 94), pic='3.3-08', **SMALL), S(1, 'LinearGradient 놓기', focus=LINE2, pic='3.3-11', view=(20, 60, 560, 317)), S(2, '왼쪽 핀에 잇기', 'UV Channel', (318, 150, 440, 176), pic='3.3-11', view=(20, 60, 560, 317)),
         S(3, 'UGradient', '가로', (436, 150, 520, 176), pic='3.3-11', view=(20, 60, 560, 317)), S(4, 'VGradient', '세로', (436, 180, 520, 206), pic='3.3-11', view=(20, 60, 560, 317))],
    19: dict(take='3.3-across', track=[(0, 50), (50, 100), (100, 149)], steps=[S(0, 'UGradient만 보기'), S(1, '오른쪽으로 갈수록 밝다', over=[arrow((720, 850), (1200, 850), 'gold', .1, True)]), S(2, '같은 세로줄은 같은 밝기', over=[arrow((960, 250), (960, 720), 'blue', .1, True)])]),
    20: [S(0, '숫자를 색 하나로 묶기', pic='3.3-12', view=(480, 20, 1000, 268)), S(1, 'MakeFloat4', '검색해서 놓기', (700, 53, 832, 207), pic='3.3-12', view=(480, 20, 1000, 268)),
         S(2, 'X는 빨강, Y는 초록', pic='3.3-12', view=(480, 20, 1000, 268), over=[chip(636, 98, 'X  빨강', 'red', .1), chip(636, 128, 'Y  초록', 'green', .7)]),
         S(3, 'Z는 파랑, A는 알파', pic='3.3-12', view=(480, 20, 1000, 268), over=[chip(636, 98, 'X  빨강', 'red', -1), chip(636, 128, 'Y  초록', 'green', -1), chip(636, 158, 'Z  파랑', 'blue', .1), chip(636, 188, 'A  알파', 'sub', .7)])],
    21: [S(0, 'Constant 세 개', pic='3.3-13', view=WIDE, over=[frame(ZERO, 'gold', .1), frame(ONE1, 'gold', .3), frame(ONE2, 'gold', .5)]), S(1, '하나는 0, 두 개는 1', pic='3.3-13', view=WIDE, over=[frame(ZERO, 'gold', -1), frame(ONE1, 'blue', .5), frame(ONE2, 'blue', .8)]),
         S(2, '남은 한 자리', '가로 위치가 채운다', MAKE, pic='3.3-13', view=(240, 140, 1000, 502))],
    22: dict(board=four_pins, steps=[S(0, '0은 X에, 1은 Z와 A에'), S(1, 'Y  =  초록 자리'), S(2, 'UGradient를 Y에')]),
    23: [S(0, 'Result를 베이스 컬러에', focus=(1010, 194, 1096, 220), pic='3.3-16', view=(640, 120, 1240, 406)), S(1, '왼쪽은 파랑, 오른쪽은 청록', pic=('3.3-across', 150, 230)), S(2, '경계선이 없다', pic=('3.3-across', 230, 299))],
    24: [S(0, '왜 초록만 바뀔까?', pic=('3.3-across', 240, 299)), S(1, '선을 거꾸로 따라가기', pic='3.3-16', view=WIDE, over=[frame((1008, 192, 1096, 222), 'gold', .1), frame(MAKE, 'gold', .8)]),
         S(2, 'X, Z, A', '정해진 숫자', pic='3.3-16', view=WIDE, over=[frame(ZERO, 'blue', .1), frame(ONE1, 'blue', .4), frame(ONE2, 'blue', .7)]), S(3, 'Y는 TexCoord까지', pic='3.3-16', view=WIDE, over=[frame((702, 236, 760, 262), 'gold', .1), frame((311, 246, 522, 332), 'gold', .5), frame((41, 237, 228, 317), 'gold', .9)])],
    25: [S(0, 'Y에 이은 선', focus=(436, 272, 520, 300), pic='3.3-16', view=(240, 140, 1000, 502)), S(1, 'VGradient로 바꾸면?', pic='3.3-16', view=(240, 140, 1000, 502), over=[arrow((560, 316), (516, 316), 'gold', .1), frame((436, 303, 520, 330), 'gold', .1)]),
         S(2, '위에서 아래로', '색은 그대로', pic=('3.3-across', 390, 509))],
    26: dict(board=other_pin, steps=[S(0, '가로 위치를 X에'), S(1, 'Y에는 0'), S(2, '파랑에서 자홍색으로'), S(3, '핀이 색을 정한다')]),
    27: [S(0, '한쪽에서 반대쪽으로', pic=('3.3-across', 150, 299)), S(1, '가운데가 가장 밝은 무늬', pic=('3.3-diamond', 0, 60)), S(2, '가장자리로 갈수록 어둡게', pic=('3.3-diamond', 60, 119))],
    28: dict(board=direct, steps=[S(0, 'DiamondGradient', '새 머티리얼에 놓기'), S(1, '베이스 컬러에 바로 잇기'), S(2, '가운데가 밝은 무늬')]),
    29: [S(0, 'Falloff', '왼쪽 핀', (336, 74, 414, 102), pic='3.3-21', view=(30, 24, 620, 305)), S(1, '얼마나 빨리 어두워질까', focus=(336, 74, 414, 102), pic='3.3-21', view=(30, 24, 620, 305)), S(2, '1에서 3으로', pic=('3.3-diamond', 110, 270), over=[FALLOFF]),
         S(3, '마름모처럼 보인다', pic=('3.3-diamond', 270, 329), over=[FALLOFF])],
    30: [S(0, 'Falloff는 다시 1', focus=FALL, pic='3.3-26', view=(30, 24, 900, 438)), S(1, '마름모를 X에', '빨강 자리', (714, 174, 776, 202), pic='3.3-26', view=(300, 24, 900, 310)),
         S(2, 'Y와 Z는 0, A는 1', pic='3.3-27', view=(200, 130, 1190, 602), over=[frame(D_ZERO1, 'gold', .1), frame(D_ZERO2, 'gold', .4), frame(D_ONE, 'blue', 1.1)]),
         S(3, 'Result를 베이스 컬러에', '앞에 이은 선은 저절로 끊긴다', (1030, 76, 1118, 102), pic='3.3-28', view=(640, 20, 1240, 306))],
    31: dict(take='3.3-diamond', track=[(330, 420), (420, 500), (500, 569)], steps=[S(0, '검은 바탕에 빨간 무늬'), S(1, '가운데는 빨강이 많다', over=[on('3.3-diamond', 460, BOX_, '빨강이 많다', at=.1)]), S(2, '가장자리는 0', '검은색')]),
    32: [S(0, '1이 두 개', pic='3.3-28', view=(30, 24, 1240, 600), over=[frame(FALL, 'gold', .1), frame(D_ONE, 'blue', .4)]), S(1, '하나는 모양, 하나는 알파', pic='3.3-28', view=(30, 24, 1240, 600), over=[frame(FALL, 'gold', -1), frame(D_ONE, 'blue', -1), chip(115, 222, '무늬의 모양', 'gold', .1), chip(250, 568, '알파', 'blue', .9)]),
         S(2, '따로 고칠 수 있다', pic='3.3-28', view=(30, 24, 1240, 600), over=[frame(FALL, 'gold', -1), frame(D_ONE, 'blue', -1), chip(115, 222, '무늬의 모양', 'gold', -1), chip(250, 568, '알파', 'blue', -1)])],
    33: dict(take='3.3-holes', track=[(0, 150), (150, 200), (200, 300), (300, 419)], steps=[S(0, '뚫린 것이 아니다', over=[on('3.3-holes', 175, (0, -80, 142), '베이스 컬러', 'gold', 1.6)]), S(1, '색이 검을 뿐', over=[on('3.3-holes', 175, (0, -80, 142), '베이스 컬러', 'gold', -1)]),
         S(2, '오파시티에 이으면', over=[on('3.3-holes', 250, (0, 80, 142), '오파시티', 'blue')]), S(3, '가장자리로 뒤가 비친다', over=[on('3.3-holes', 360, (0, 80, 142), '오파시티', 'blue', -1)])]),
    34: dict(board=compass, steps=[S(0, '마지막은 원'), S(1, '컴퍼스로 그릴 때'), S(2, '중심과 반지름')]),
    35: [S(0, '원을 그리는 노드', pic='3.3-31', view=(60, 60, 640, 336)), S(1, 'RadialGradientExponential', '검색해서 놓기', (95, 107, 421, 292), pic='3.3-31', view=(60, 60, 640, 336)),
         S(2, '새 머티리얼을 하나 더', '그래프에는 이 노드와 결과 노드만', pic='3.3-31', view=(0, 0, 1250, 395), over=[frame((95, 107, 421, 292), 'gold', .1), frame((950, 50, 1140, 395), 'blue', .5), chip(686, 150, '새 머티리얼  ·  오늘의 세 번째', 'gold', .9)]),
         S(3, 'CenterPosition', '중심', (104, 169, 240, 195), pic='3.3-31', view=(60, 60, 640, 336), over=[UVS(.5)]), S(4, 'Radius', '반지름', (104, 199, 190, 225), pic='3.3-31', view=(60, 60, 640, 336), over=[UVS()]),
         S(5, 'Density', '무늬의 진하기', (104, 229, 196, 255), pic='3.3-31', view=(60, 60, 640, 336), over=[UVS()])],
    36: [S(0, '숫자 두 개', 'V2  =  값 두 개', (104, 169, 240, 195), pic='3.3-31', view=(60, 60, 640, 336)), S(1, 'Constant2Vector', '중심에 잇기', pic='3.3-34', view=(30, 30, 740, 368), over=[frame((48, 53, 167, 175), 'gold', .1)]), S(2, '둘 다 0.5', pic='3.3-32', view=(0, 0, 420, 200), over=[frame((230, 31, 360, 81), 'gold', .1)]),
         S(3, '면의 한가운데', pic=('3.3-circle', 0, 90), over=[on('3.3-circle', 40, (-60, 0, 60), '0.5, 0.5')])],
    37: [S(0, 'Radius  0.75', focus=(63, 311, 209, 380), pic='3.3-34', view=(30, 200, 740, 538)), S(1, 'Density  3', focus=(63, 484, 200, 547), pic='3.3-34', view=(30, 240, 740, 578)), S(2, '하나씩 바꿔 보기', pic='3.3-36', view=(30, 100, 1050, 586)),
         S(3, 'Constant도 따로', pic='3.3-36', view=(30, 100, 1050, 586), over=[frame(R_RADIUS, 'gold', .1), frame(R_DENSITY, 'blue', .4)])],
    38: [S(0, '원을 Z에', pic='3.3-37', view=(360, 30, 1440, 544), over=[frame((886, 404, 950, 430), 'gold', .1)]), S(1, 'Z  =  파랑 자리', pic='3.3-37', view=(620, 200, 1220, 486), over=[frame((886, 404, 950, 430), 'gold', -1)]),
         S(2, 'X와 A는 1, Y는 0', pic='3.3-37', view=(330, 30, 1550, 670), over=[frame((635, 41, 770, 103), 'gold', .1), frame((650, 594, 784, 657), 'gold', .4), frame((635, 179, 770, 241), 'blue', 1.)]),
         S(3, 'Result를 베이스 컬러에', focus=(1244, 269, 1334, 295), pic='3.3-38', view=(860, 190, 1460, 476))],
    39: dict(board=add_blue, steps=[S(0, '빨강은 어디에서나 1'), S(1, '가운데로 갈수록 파랑'), S(2, '자홍색 원')]),
    40: dict(take='3.3-circle', track=[(40, 119), (119, 239), (239, 299)], steps=[S(0, '빨강은 귀퉁이에만', over=[ROUND]), S(1, 'Radius만 0.5로', over=[ROUND]), S(3, '중심은 그대로', over=[ROUND])]),
    41: dict(take='3.3-circle', track=[(270, 419), (419, 479), (479, 539)], steps=[S(0, 'Density만 3에서 8로', over=[ROUND]), S(1, '진해지고 또렷해진다', over=[ROUND]), S(2, '다시 3으로', over=[ROUND])]),
    42: dict(take='3.3-circle', track=[(500, 539), (539, 659), (659, 710), (710, 839)], steps=[S(0, '중심 바꾸기', 'CenterPosition', over=[CENTRE]), S(1, '가로를 0으로', '왼쪽 끝', over=[CENTRE]), S(2, '세로까지 0으로', over=[CENTRE]), S(3, '왼쪽 위 귀퉁이', over=[CENTRE])]),
    43: dict(board=window, steps=[S(0, '작아진 것이 아니다'), S(1, '면 밖은 보이지 않는다')]),
    44: dict(take='3.3-area', track=[(0, 50), (50, 119), (119, 270), (270, 419)], steps=[S(0, '둥근 무늬가 쓰이는 곳'), S(1, '스킬 범위 표시'), S(2, '커졌다 작아지게'), S(3, '반지름이 시간에 따라')]),
    45: dict(board=endless, steps=[S(0, 'Time', '시간을 내보내는 노드'), S(1, '반지름에 바로 이으면'), S(2, '숫자가 계속 커진다'), S(3, '1초쯤 지나면 면을 다 덮는다')]),
    46: dict(board=swing, steps=[S(0, 'Sine'), S(1, '-1과 1 사이를 오르내린다'), S(2, '0.5를 곱하고 0.5를 더하기'), S(3, '0과 1 사이')]),
    47: dict(board=between_two, steps=[S(0, 'Lerp의 Alpha에 잇기'), S(1, 'Lerp', '두 값 사이를 이어 준다'), S(2, '0이면 A, 1이면 B'), S(3, '그 사이면 중간값')]),
    48: [S(0, 'A  0.25,  B  0.5', pic='3.3-46', view=(700, 190, 1500, 571), over=[frame((958, 304, 1044, 330), 'gold', .1), frame((958, 338, 1044, 364), 'gold', .6)]), S(1, '출력을 Radius에', focus=(1374, 376, 1440, 402), pic='3.3-46', view=(900, 220, 1700, 601)),
         S(2, '제자리에서 커졌다 작아진다', pic=('3.3-beat', 0, 359), over=[panel(('Radius', 'Radius', 2))])],
    49: [S(0, '원이 멈춰 있다면', pic=('3.3-beat', 70)), S(1, '실시간 (Realtime)', '미리 보기 메뉴', pic=('3.3-beat', 70), over=[dialog(1250, 100, 600, '미리 보기 옵션', REAL, mark=0, at=.1)], kind=REMADE), S(2, 'Radius로 들어간 선', focus=(1374, 376, 1440, 402), pic='3.3-46', view=(900, 220, 1700, 601))],
    50: dict(take='3.3-trio', track=[(0, 120), (120, 240), (240, 479)], steps=[S(0, '머티리얼 세 개'), S(1, '큐브 세 개에 나란히'), S(2, '어느 노드로 만들었을까?', over=[
        on('3.3-trio', 360, (0, -145, 148), 'LinearGradient', 'blue', .2, 32), on('3.3-trio', 360, (0, 0, 176), 'DiamondGradient', 'red', .8, 32), on('3.3-trio', 360, (0, 145, 148), 'RadialGradientExponential', 'gold', 1.4, 32)])]),
    51: [S(0, '자리를 숫자로', pic=('3.3-ball', 240, 330)), S(1, '숫자를 색에', pic=('3.3-across', 150, 299)), S(2, '한쪽에서 반대쪽으로', pic=('3.3-across', 300, 389)), S(3, '가운데에서 퍼져 나가게', pic=('3.3-trio', 240, 400)), S(4, '다음 시간  3.4', '그림 파일 입히기', pic=('3.1-three', 0, 200))],
}
