"""Pictures of lesson 4.3: a landscape is shaped with a brush, then painted. Format in early.py, takes in viewport/takes_4_3.py.

The circles of the brush, the outline of the hills and all weights come from viewport/ground.py, which also made the films.
"""
import sys
from pathlib import Path

import numpy as np

from early_4_1 import *
from nodes import corners, node, paste_at, wire

sys.path.insert(0, str(Path(__file__).resolve().parent / 'viewport'))
import ground as g

ZONE = [(5, '4.3 랜드스케이프 생성하기'), (17, '땅 만들기'), (30, '높이: 스컬프팅'), (46, '무늬: 페인트'), (50, '확인하기')]
RING, HIGH, LOOK = '#8DE9FF', BLUE, GOLD
TEXTURES = Path('D:/YamyamProduction/ue5-wiki/v1/work/textures')


def plate(im, x, y, text, color=GOLD, size=42, anchor='mm'):
    """Text on a dark plate; (x, y) is its middle, or its left end with anchor 'lm'."""
    w = ImageDraw.Draw(im).textlength(text, font=font(size)) + 48
    x = x if anchor == 'mm' else x + w / 2
    x = min(max(x, w / 2 + 24), W - w / 2 - 24)
    y = min(max(y, size), EDGE - size)
    box(im, (x - w / 2, y - size * .82, x + w / 2, y + size * .82), '#10161B', 12, color, 3)
    tx(im, (x, y), text, size, ivory, 'mm')
    return x, y


# --- the brush on the ground -----------------------------------------------------------------------------------------------------

def brush(im, at, state, color=RING, clip=(0, 0, W, EDGE)):
    b = state['values'].get('Brush')
    if not b or not b['on']:
        return None
    strokes = [([at(p) for p in b['outer']], color, 5)]
    if b['inner']:
        strokes.append(([at(p) for p in b['inner']], ivory, 3))
    sketch(im, strokes, clip)
    return b


def brushing(im, t, starts, j, dt, plan, extra=None):
    take, a, b = plan[j]
    n = at_time(dt, a, b)
    at, state = film(im, take, n), states_of(take)[n]
    ring = brush(im, at, state)
    if extra:
        extra(im, at, state, ring, j, dt, n)


def lift(im, at, state, ring, j, dt, n):          # 18
    if j == 0:
        f = paste_at(im, '4.3-11', 60, 60, 2.6, (150, 44, 420, 92))
        corners(im, f, (250, 53, 324, 80))
    if ring and j in (1, 2):
        x, y = at(ring['outer'][10 if j == 1 else 30])
        plate(im, x + (330 if j == 1 else 360), y - 40, '브러시' if j == 1 else '왼쪽 버튼을 누른 채', RING)
        ln(im, [(x + 8, y - 4), (x + 190, y - 34)], RING, 5)


PIT, DEEP = 420., 170.          # 4.3-floor from frame 420: flat ground at height 0 with a pit of this radius and depth, the floor hidden


def sink(im, at, state, ring, j, dt, n):          # 19
    plate(im, 240, 90, 'Shift + 왼쪽 버튼', RED, 44)
    if not j:
        return
    # the pit in flat ground: its rim and the line across it are the first height, the bottom lies below
    plate(im, 1560, 90, '평평한 땅을 판 구덩이', GOLD, 42)
    q = ramp(dt, .1, .8) if j == 1 else 1.
    rim = [at((PIT * math.cos(a), PIT * math.sin(a), 0.)) for a in np.linspace(0, math.tau, 61)]
    sketch(im, [(rim[:max(2, round(len(rim) * q))], ivory, 4)])
    side = (-.508, .861)          # across the view of this take's camera
    a, b = (at((side[0] * PIT * s, side[1] * PIT * s, 0.)) for s in (-1, 1))
    a, b = sorted((a, b))
    if q >= 1:
        base.dashes(im, [(a[0] + (b[0] - a[0]) * k / 40, a[1] + (b[1] - a[1]) * k / 40) for k in range(41)], ivory, 5)
        plate(im, a[0] + 250, a[1] - 58, '처음 높이', ivory, 40)
        top, low = at((0., 0., 0.)), at((0., 0., -DEEP))
        base.shaft(im, top, low, RED, ramp(dt, .9, 1.4) if j == 1 else 1., 9)
        if j == 2 or dt > 1.4:
            plate(im, low[0] + 170, (top[1] + low[1]) / 2 + 30, '더 깊이', RED, 40)


def huge(im, at, state, ring, j, dt, n):          # 20
    if j >= 1:
        plate(im, 1610, 90, '브러시 크기  2048', RED, 46)
    if j >= 2 and ring:
        z = ring['outer'][0][2]
        a, b = at((*ring['at'], z)), at(ring['outer'][10])
        q = ramp(dt, .1, .7) if j == 2 else 1
        base.shaft(im, a, b, RING, q, 8)
        plate(im, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 60, '반지름 약 20 m', RING)
    if j == 3:
        a, b = at((2700., 2750., 0.)), at((2700., -2750., 0.))
        a, b = (max(40, a[0]), min(EDGE - 60, a[1])), (min(W - 40, b[0]), min(EDGE - 60, b[1]))
        base.shaft(im, ((a[0] + b[0]) / 2, a[1]), a, GOLD, ramp(dt, .1, .6), 8)
        base.shaft(im, ((a[0] + b[0]) / 2, b[1]), b, GOLD, ramp(dt, .1, .6), 8)
        plate(im, W / 2, a[1] - 60, '땅의 폭 56 m', GOLD)


def fitting(im, at, state, ring, j, dt, n):       # 21
    if j in (1, 2) and ring:
        x, y = at(ring['outer'][30])
        plate(im, x, y + 80, f'브러시 크기 {ring["size"]:.0f}  =  반지름 {ring["size"] / 100:.0f} m', RING)
    if j == 3:
        q = min(1., (n - 300) / 200)
        for side, text, high in ((900., '툴 강도 0.3', 200.), (-900., '툴 강도 0.6', 400.)):
            x, y = at((0., side, high * q))
            plate(im, x, y - 90, text, GOLD)


def soft(im, at, state, ring, j, dt, n):          # 22
    for k, (side, text) in enumerate(((1600., '0'), (0., '0.5'), (-1600., '1'))):
        x, y = at((0., side, 400. * smooth_(min(1., n / 148))))
        on = j < 2 or (j == 2 and k == 0) or (j == 3 and k == 2)
        plate(im, x, y - 90, f'브러시 감쇠 {text}' if on else text, GOLD if on else SUB, 44 if on else 36)


def smooth_(q):
    return q * q * (3 - 2 * q)


def rising(im, at, state, ring, j, dt, n):        # 24
    now = g.hills() - g.slope() * (1 - smooth_(min(1., max(0., (n - 288) / 88))))
    spot = lambda x, y, up=20.: at((x, y, g.height_at(now, x, y) + up))
    if j == 1:
        plate(im, *[v - (0, 60)[i] for i, v in enumerate(spot(-1100., 1450.))], '낮게', RING) if n > 100 else None
        plate(im, *[v - (0, 60)[i] for i, v in enumerate(spot(200., -1600.))], '더 높게', RING) if n > 215 else None
    if j == 2:
        q = ramp(dt, .1, 1.)
        sketch(im, [([spot(*g.along(1 - q * k / 40)) for k in range(41)], GOLD, 9)])
        x, y = spot(*g.along(.75))
        plate(im, x + 330, y + 60, '길이 지나갈 자리')
    if j == 3:
        x, y = spot(*g.START)
        base.shaft(im, (x, y - 190), (x, y - 20), GOLD, ramp(dt, .1, .5), 9)
        plate(im, x, y - 230, '시작하는 쪽')


def sagging(im, at, state, ring, j, dt, n):       # 25, 26
    top = states_of('4.3-smooth')[300]['values']['Top']
    if n >= 300:
        a, b = at((0., 700., top)), at((0., -700., top))
        ln(im, [a, b], GOLD, 4)
        plate(im, b[0] + 170, b[1], '아까의 봉우리', GOLD, 36)


def level(im, at, state, ring, j, dt, n):         # 27
    if j == 0:
        x, y = at((*g.FOUNTAIN[:2], 0.))
        sketch(im, [([at((g.FOUNTAIN[0] + 330 * math.cos(a), g.FOUNTAIN[1] + 330 * math.sin(a), 4.)) for a in np.linspace(0, math.tau, 41)], GOLD, 7)])
        plate(im, x + 40, y - 150, '분수를 놓을 자리')
        return
    first, z = ((-60., -60.), (620., 560.))[n >= 240], state['values']['Level']
    x, y = at((*first, z))
    circle(im, x, y, 13, GOLD, INK, 4)
    plate(im, x, y - 110, f'누른 곳  {z / 100:.1f} m', GOLD)


# --- how large the ground is -----------------------------------------------------------------------------------------------------

def net(im, x, y, cell, n, color=SUB, width=2, bold=0, strong=GREEN):
    """n x n cells; every `bold` cells a strong line."""
    for i in range(n + 1):
        on = bold and i % bold == 0
        ln(im, [(x + i * cell, y), (x + i * cell, y + n * cell)], strong if on else color, 5 if on else width)
        ln(im, [(x, y + i * cell), (x + n * cell, y + i * cell)], strong if on else color, 5 if on else width)


def cells(im, t, starts, j, dt):
    """13: quad, section, component, landscape."""
    names = (('쿼드', 'Quad', '네모 한 칸'), ('섹션', 'Section', '쿼드 7 × 7'), ('컴포넌트', 'Component', '이번엔 섹션 1개'), ('랜드스케이프', 'Landscape', '컴포넌트 8 × 8'))
    for k, (name, english, what) in enumerate(names):
        x = 72 + 456 * k
        show = (1, 2, 3, 3)[k]
        q = ramp(t, starts[show] + (.9 if k == 3 else 0), starts[show] + (1.3 if k == 3 else .4))
        if j == 0 and k == 3:
            q = 1.
        if q <= 0:
            continue
        layer = im.copy()
        hot = j == show and (k < 3 or dt > .9) or (j == 0 and k == 3)
        box(layer, (x, 90, x + 408, 860), PANEL, 16, GOLD if hot else LINE, 5 if hot else 2)
        px, py, side = x + 34, 130, 340
        if k == 0:
            box(layer, (px, py, px + side, py + side), '#33502C', 4, ivory, 4)
        elif k == 1:
            net(layer, px, py, side / 7, 7, SUB)
            box(layer, (px, py, px + side / 7, py + side / 7), '#33502C', 2, ivory, 4)
        elif k == 2:
            net(layer, px, py, side / 7, 7, SUB, 2, 7)
        else:
            net(layer, px, py, side / 56, 56, '#2E3B43', 1, 7)
        base.fit_text(layer, x + 204, 536, name, 52, 380, GOLD if hot else ivory, 'mm')
        base.fit_text(layer, x + 204, 606, english, 36, 380, SUB, 'mm')
        base.fit_text(layer, x + 204, 720, what, 46, 380, ivory, 'mm')
        im.paste(Image.blend(im, layer, q))


def extent(im, t, starts, j, dt):
    """14: 7 cells, 8 times."""
    small = j > 0 or dt > 1.2
    box(im, (60, 90, 900, 800), PANEL, 16, LINE, 2)
    tx(im, (100, 150), '새 랜드스케이프', 44, SUB, 'lm')
    for k, (name, value, hot) in enumerate((('섹션 크기', '7x7 쿼드' if small else '63x63 쿼드', j == 0), ('컴포넌트별 섹션', '1x1 섹션', False), ('컴포넌트 수', '8 × 8', j == 1), ('스케일', '100', j == 3))):
        y = 220 + 138 * k
        box(im, (90, y, 870, y + 112), '#0E1418', 10, GOLD if hot else LINE, 5 if hot else 2)
        tx(im, (120, y + 57), name, 42, ivory if hot else SUB, 'lm')
        tx(im, (840, y + 57), value, 46, GOLD if hot else ivory, 'rm')
    x, y, side = 1080, 110, 700
    n = 56
    net(im, x, y, side / n, n, '#3A4A54', 1, 7 if j >= 1 else 0)
    box(im, (x, y, x + side / 8, y + side / 8), '#33502C' if j == 0 else None, 0, GOLD, 5) if j <= 2 else None
    if j == 0:
        tx(im, (x + side / 8 + 24, y + side / 16), '7 × 7칸', 42, GOLD, 'lm')
    if j == 2:
        q = ramp(dt, .1, 1.)
        for i in range(round(8 * q)):
            tx(im, (x + side / 8 * (i + .5), y - 34), '7', 38, GOLD, 'mm')
    if j >= 2:
        base.shaft(im, (x + side / 2, y + side + 40), (x, y + side + 40), GOLD, 1., 6)
        base.shaft(im, (x + side / 2, y + side + 40), (x + side, y + side + 40), GOLD, 1., 6)
        plate(im, x + side / 2, y + side + 42, '7 × 8 = 56칸' if j == 2 else '56 m', GOLD, 40)


POSTS = (0., .1, .45, .85, 1., .9, .6, .5, .62, .4, .1)


def posts(im, t, starts, j, dt):
    """15: one height for every corner point; a groove between two points is lost."""
    x0, gap, low, high = 160, 160, 760, 420
    at = lambda i, h: (x0 + gap * i, low - high * h)
    line = [at(i, h) for i, h in enumerate(POSTS)]
    fine = j == 3 and dt > 1.2
    if fine:
        dense = [(i / 4, float(np.interp(i / 4, range(len(POSTS)), POSTS))) for i in range(4 * (len(POSTS) - 1) + 1)]
        dense = [(i, h - .42 if abs(i - 4.5) < .1 else h) for i, h in dense]
        line = [at(i, h) for i, h in dense]
    ImageDraw.Draw(im).polygon([(line[0][0], low + 60), *line, (line[-1][0], low + 60)], fill='#2C4427')
    ln(im, line, '#8CC26E', 8)
    for k, (x, y) in enumerate(line):
        ln(im, [(x, y), (x, low + 60)], '#4C6B45', 2)
        circle(im, x, y, 9 if fine else 14, GOLD, INK, 3)
    if j == 0:
        k = min(len(line) - 1, int(dt / .22))
        x, y = line[k]
        base.shaft(im, (x, low + 56), (x, y + 20), GOLD, 1., 7)
        tx(im, (x, y - 48), f'{POSTS[k] * 4:.1f} m', 44, GOLD, 'mm')
    if 1 <= j <= 2:
        a, b = at(4, 0), at(5, 0)
        ln(im, [(a[0], 210), (a[0], low + 100)], ivory, 3)
        ln(im, [(b[0], 210), (b[0], low + 100)], ivory, 3)
        tx(im, ((a[0] + b[0]) / 2, 180), '1 m', 46, ivory, 'mm')
    if j == 2:
        m = at(4.5, .95)
        sketch(im, [([(m[0] - 30, m[1]), (m[0], m[1] + 190), (m[0] + 30, m[1])], RED, 7)])
        plate(im, m[0] + 520, 110, '사이에 있는 좁은 홈은 만들 수 없다', RED, 42)
        ln(im, [(m[0] + 30, m[1] + 40), (m[0] + 250, 150)], RED, 4)
    if j == 3:
        plate(im, 1430, 120, '점을 더 촘촘하게' if fine else '점 사이 1 m', GOLD, 46)


def stretched(im, t, starts, j, dt):
    """16: a larger scale moves the points apart; more components add points."""
    def dots(x, y, cell, n, color):
        net(im, x, y, cell, n, '#3A4A54', 2)
        for a in range(n + 1):
            for b in range(n + 1):
                circle(im, x + a * cell, y + b * cell, 6, color)
    grow = ramp(dt, .2, 1.4) if j == 0 else 1
    cell = 48 + 42 * grow
    dots(140, 100, cell, 7, GOLD if j < 2 else SUB)
    tx(im, (140, 790), '스케일 200' if grow > .5 else '스케일 100', 48, GOLD if j < 2 else SUB, 'lm')
    if j == 1:
        a, b = (140 + 2 * cell, 100 + 3 * cell), (140 + 3 * cell, 100 + 3 * cell)
        base.shaft(im, a, b, RED, ramp(dt, .1, .5), 9)
        base.shaft(im, b, a, RED, ramp(dt, .1, .5), 9)
        plate(im, 1240, 300, '점의 수는 그대로', ivory, 50)
        plate(im, 1240, 430, '사이는 1 m에서 2 m로', RED, 50)
    if j >= 2:
        n = 7 + round(6 * ramp(dt, .2, 1.2)) if j == 2 else 13
        dots(1090, 100, 48, n, GREEN)
        tx(im, (1090, 790), '컴포넌트를 더 많이', 48, GREEN, 'lm')


def sizes(im, t, starts, j, dt):
    """23: the cut through a mound made with falloff 0.5, then all three."""
    def cut(x0, x1, top, low, share, color):
        d = np.linspace(-1.25, 1.25, 121)
        h = g.falloff(np.abs(d), 1., share)
        pts = [((x0 + x1) / 2 + a * (x1 - x0) / 2.5, low - (low - top) * float(b)) for a, b in zip(d, h)]
        ImageDraw.Draw(im).polygon([(x0, low + 40), *pts, (x1, low + 40)], fill='#2C4427')
        ln(im, pts, color, 8)
        return lambda q: (x0 + x1) / 2 + q * (x1 - x0) / 2.5
    if j < 3:
        x = cut(140, 1780, 300, 700, .5, '#8CC26E')
        for a, b, name, on, color in ((0, .5, '안쪽 절반: 똑같이', j in (0, 1), GREEN), (.5, 1., '바깥 절반: 비탈', j in (0, 2), GOLD)):
            for side in (1, -1):
                color_ = color if on else LINE
                ln(im, [(x(side * a), 770), (x(side * b), 770)], color_, 12)
                ln(im, [(x(side * b), 250), (x(side * b), 790)], color_, 3)
        tx(im, (x(0), 830), '안쪽: 똑같이 솟는다', 44, GREEN if j in (0, 1) else SUB, 'mm')
        tx(im, (x(1.03), 830), '바깥쪽: 비탈', 44, GOLD if j in (0, 2) else SUB, 'mm')
        tx(im, (W / 2, 120), '브러시 감쇠 0.5', 54, ivory, 'mm')
        return
    for k, (share, name) in enumerate(((0., '0   턱'), (.5, '0.5   반반'), (1., '1   모두 비탈'))):
        a = 60 + 610 * k
        cut(a, a + 580, 320, 640, share, GOLD if share == .5 else '#8CC26E')
        tx(im, (a + 290, 760), name, 48, GOLD if share == .5 else ivory, 'mm')
    tx(im, (W / 2, 130), '옆에서 자른 모양', 54, ivory, 'mm')


def tools(im, t, starts, j, dt):
    """28: what else is in the tab, then the three films."""
    if j:
        film(im, '4.3-tools', at_time(dt, *((0, 0), (0, 130), (130, 179), (180, 359), (360, 539))[j]))
        return
    for k, name in enumerate(('스컬프팅', '스무드', '플래튼', '융기', '침식', '노이즈')):
        x, y, new = 210 + 510 * (k % 3), 190 + 300 * (k // 3), k > 2
        q = ramp(dt, .15 * (k - 2), .15 * (k - 2) + .3) if new else 1
        box(im, (x, y, x + 470, y + 240), PANEL, 16, GOLD if new and q > 0 else LINE, 5 if new and q > 0 else 2)
        tx(im, (x + 235, y + 90), name, 56, GOLD if new else SUB, 'mm')
        tx(im, (x + 235, y + 170), ('Sculpt', 'Smooth', 'Flatten', 'Ramp', 'Erosion', 'Noise')[k], 40, ivory if new else SUB, 'mm')


# --- two kinds of data -------------------------------------------------------------------------------------------------------------

def data(im, t, starts, j, dt):
    """3: the height of every place, the pattern of every place."""
    two(im, ('4.3-net', 200 + round(t * 60) % 270), ('4.3-edge', round(t * 60) % 300), ('높이', '무늬'), ((0, 1), (0,), (1,))[j])


def mixing(im, t, starts, j, dt):
    """32: the new node between the texture and the material."""
    if j == 2:
        film(im, '4.3-edge', at_time(dt, 0, 299))
        plate(im, W / 2, 90, '자리마다 다른 비율', GOLD, 48)
        return
    a = node(im, 110, 250, 430, 'Texture Sample', ['UVs'], ['RGB'], '#2C5A6B')
    m = node(im, 1330, 200, 470, 'MyLandscapeMaterial1', ['베이스 컬러', '메탈릭', '스페큘러', '러프니스'], [], '#6B5A4A')
    if j == 0:
        wire(im, a['RGB'], m['베이스 컬러'], 1, ivory, 7)
        return
    q = ramp(dt, .1, .5)
    layer = im.copy()
    node(layer, 680, 420, 500, 'LandscapeLayerBlend', [], [' '], '#3F5A3A', edge=GOLD)
    im.paste(Image.blend(im, layer, q))


def naming(im, t, starts, j, dt):
    """33: two layers get names, the node gets two pins."""
    n = 2 if j else 0 if dt < .7 else 1 if dt < 1.3 else 2
    box(im, (70, 110, 1010, 760), PANEL, 16, LINE, 2)
    tx(im, (110, 170), '레이어', 46, ivory, 'lm')
    tx(im, (420, 170), f'{n} 배열 엘리먼트', 42, SUB, 'lm')
    circle(im, 860, 170, 26, '#10161B', GOLD if j == 0 else SUB, 5)
    tx(im, (860, 168), '+', 46, GOLD if j == 0 else SUB, 'mm')
    if j == 0 and dt > .3:
        base.pointer(im, (872, 186))
    for k in range(n):
        y = 240 + 250 * k
        typed = ('Grass', 'Dirt')[k][:max(0, round((dt - .3 - .7 * k) * 12))] if j == 1 else ('Grass', 'Dirt')[k] if j == 2 else 'None'
        box(im, (100, y, 980, y + 220), '#0E1418', 12, GOLD if j == 1 else LINE, 4 if j == 1 else 2)
        tx(im, (130, y + 62), '레이어 이름', 40, SUB, 'lm')
        tx(im, (480, y + 62), typed, 48, GOLD if j else ivory, 'lm')
        tx(im, (130, y + 156), '블렌드 타입', 40, SUB, 'lm')
        tx(im, (480, y + 156), 'LB Weight Blend', 42, ivory, 'lm')
    pins = ['Layer Grass', 'Layer Dirt'] if j == 2 else []
    f = node(im, 1230, 330, 560, 'LandscapeLayerBlend', pins, [' '], '#3F5A3A', lit=pins, edge=GOLD if j == 2 else LINE)
    if j == 2:
        for k, name in enumerate(pins):
            base.shaft(im, (760, 302 + 250 * k), (f[name][0] - 22, f[name][1]), GOLD, ramp(dt, .1 + .4 * k, .7 + .4 * k), 6)


@functools.cache
def ground_texture(name, size=620):
    pic = Image.open(TEXTURES / f'{name}.png').convert('RGB')
    return np.asarray(pic.resize((size, size), LANCZOS), float)


def weights(im, t, starts, j, dt):
    """35: the picture is grass times its weight plus gravel times its weight."""
    w = {0: .3 * smooth_(ramp(dt, .3, 1.5)), 1: .3 * (1 - ramp(dt, .1, .7)), 2: smooth_(ramp(dt, .1, 1.)), 3: .5 + .5 * math.cos(min(dt, 2.6) * 1.9)}[j]
    a, b = ground_texture('Ground_Grass_D'), ground_texture('Ground_Gravel_D')
    im.paste(Image.fromarray(np.clip(a * (1 - w) + b * w, 0, 255).astype('uint8')), (120, 130))
    box(im, (117, 127, 743, 753), None, 6, LINE, 4)
    for k, (name, value, color) in enumerate((('잔디', 1 - w, GREEN), ('자갈', w, GOLD))):
        y = 220 + 240 * k
        tx(im, (880, y), name, 54, color, 'lm')
        tx(im, (1780, y), f'{value:.1f}', 60, ivory, 'rm')
        box(im, (880, y + 50, 1780, y + 110), '#0E1418', 10, LINE, 2)
        if value > .01:
            box(im, (880, y + 50, 880 + 900 * value, y + 110), color, 10)
    tx(im, (880, 700), f'잔디 × {1 - w:.1f}  +  자갈 × {w:.1f}', 50, ivory, 'lm')


BLENDS = ('No Weight Blending', 'Weight Blending (Legacy)', 'Advanced Weight Blending')          # ELandscapeTargetLayerBlendMethod, the display names of 5.8


def method(im, t, starts, j, dt):
    """38: in 5.8 both layer infos are opened from the Content Drawer and get the same blend method; then the menu of older versions.

    The folder is the one the engine proposes when a layer info is saved: the name of the level with _sharedassets.
    """
    if j == 4:
        f = paste_at(im, '4.3-28', 160, 220, 3.1)
        corners(im, f, (326, 66, 511, 88))
        tx(im, (160, 660), '예전 버전의 더하기', 44, SUB, 'lm')
        return
    names = ('Grass', 'Dirt')
    if j < 2:          # the Content Drawer
        box(im, (150, 90, 1770, 840), PANEL, 16, LINE, 2)
        tx(im, (200, 152), '콘텐츠 드로어', 48, GOLD if j else ivory, 'lm')
        tx(im, (1720, 152), '언리얼 5.8', 40, SUB, 'rm')
        box(im, (190, 205, 1730, 303), '#0E1418', 10, GOLD if j else LINE, 4 if j else 2)
        box(im, (222, 232, 252, 244), '#C9A24B', 4)
        box(im, (222, 240, 286, 280), '#C9A24B', 6)
        tx(im, (310, 255), 'MyMap1_sharedassets', 44, ivory, 'lm')
        tx(im, (1700, 255), '레벨 MyMap1 옆에 생긴 폴더  (저장 창의 기본 위치)', 34, SUB, 'rm')
        now = 0 if dt < 1.2 else 1          # the file the pointer is on
        for k, (name, stuff) in enumerate(zip(names, ('Ground_Grass_D', 'Ground_Gravel_D'))):
            x, hot = 350 + 660 * k, j == 1 and dt > .5 + .7 * k
            box(im, (x, 345, x + 560, 735), '#0E1418', 12, GOLD if hot else LINE, 5 if hot else 2)
            disk = Image.new('L', (600, 600), 0)
            ImageDraw.Draw(disk).ellipse((0, 0, 599, 599), fill=255)
            im.paste(Image.fromarray(ground_texture(stuff, 200).astype('uint8')), (x + 180, 372), disk.resize((200, 200), LANCZOS))
            tx(im, (x + 280, 622), f'{name}_LayerInfo', 46, GOLD if hot else ivory, 'mm')
            tx(im, (x + 280, 688), '레이어 정보', 36, SUB, 'mm')
            if hot and k == now:
                base.pointer(im, (x + 430, 520))
        tx(im, (960, 790), '하나씩 더블 클릭해서 엽니다' if j else '방금 저장한 레이어 정보 두 개', 40, ivory if j else SUB, 'mm')
        return
    u = min(.9, (starts[4] - starts[3]) * .3)          # one file is changed in this time, so that both are done before the line ends
    for k, name in enumerate(names):          # both files open, side by side
        x = 60 + 910 * k
        opened = j == 3 and u * k < dt <= u * (k + 1)
        picked = j == 3 and dt > u * (k + 1)
        box(im, (x, 90, x + 890, 840), PANEL, 16, GOLD if opened else LINE, 4 if opened else 2)
        tx(im, (x + 40, 152), f'{name}_LayerInfo', 50, GOLD, 'lm')
        box(im, (x + 30, 205, x + 860, 303), '#0E1418', 10, LINE, 2)
        tx(im, (x + 60, 255), '레이어 이름', 40, SUB, 'lm')
        tx(im, (x + 400, 255), name, 44, ivory, 'lm')
        tx(im, (x + 60, 366), '블렌드 방법', 42, ivory, 'lm')
        tx(im, (x + 830, 366), 'Blend Method', 36, SUB, 'rm')
        box(im, (x + 30, 404, x + 860, 502), '#0E1418', 10, GOLD, 5)
        tx(im, (x + 60, 454), BLENDS[2] if picked else BLENDS[0], 44, GOLD if picked else ivory, 'lm')
        if opened:
            for i, text in enumerate(BLENDS):
                y = 514 + 84 * i
                box(im, (x + 30, y, x + 860, y + 80), '#0070E0' if i == 2 and dt > u * k + u * .45 else '#1D252B', 4, LINE, 2)
                tx(im, (x + 60, y + 41), text, 42, ivory, 'lm')
            if dt > u * k + u * .35:
                base.pointer(im, (x + 700, 728))
    if j == 3 and dt > 2 * u:
        plate(im, W / 2, 680, 'Grass, Dirt 둘 다 바꿉니다', GOLD, 46)


def summed(im, t, starts, j, dt):
    """39: without and with the blending of weights."""
    n = 419 if j else at_time(dt, 200, 419)
    two(im, ('4.3-sum', n), ('4.3-paint', n), ('No Weight Blending', 'Advanced Weight Blending'), ((0,), (0,), (0,), (1,))[j])


def margin(im, t, starts, j, dt):
    """42: weights at three places across the edge of the way."""
    n = at_time(t, 0, 299)
    at = film(im, '4.3-edge', n)
    road = g.road()
    x, y = g.along(.93)
    u, v = g.along(.95)
    far = math.hypot(u - x, v - y)
    across = lambda d: (x + (v - y) / far * -d, y + (u - x) / far * d)
    for k, d in enumerate((0., 200., 330.)):
        if (j == 1 and k) or (j == 2 and k == 0 and False) or j == 0:
            continue
        px, py = across(d)
        w = float(np.clip(g.height_at(road, px, py), 0, 1))
        sx, sy = at((px, py, g.height_at(g.hills(), px, py)))
        circle(im, sx, sy, 14, GOLD, INK, 4)
        text = f'자갈 {w:.1f}   잔디 {1 - w:.1f}'
        plate(im, sx, sy - 70 - 26 * (k % 2), text, GOLD if (j == 1 and k == 0) or (j >= 2 and k) else SUB, 38)


@functools.cache
def skyline(take, index):
    """The highest point of the ground in every column of the screen."""
    h, state = g.hills(), states_of(take)[index]
    top = np.full(W // 8, 9999.)
    at = lambda p: seen(state, p)
    fine = np.linspace(-g.HALF, g.HALF, 169)
    for y in fine:
        for x in fine[::2]:
            q = at((float(x), float(y), g.height_at(h, float(x), float(y))))
            if q and 0 <= q[0] < W:
                k = int(q[0] // 8)
                top[k] = min(top[k], q[1] - 83)
    return [(8 * k + 4, float(v)) for k, v in enumerate(top) if v < 9000]


def outline(im, t, starts, j, dt):
    """44: the way is painted, the outline stays."""
    n = at_time(t, 0, 329)
    film(im, '4.3-side', n)
    if j >= 1:
        line = skyline('4.3-side', 0)
        ln(im, line[:max(2, round(len(line) * (ramp(dt, 0, .8) if j == 1 else 1)))], RING, 6)
        plate(im, 330, 90, '언덕의 높이는 그대로', RING, 44)
    if j == 2:
        plate(im, 1560, 90, '바뀐 것은 가중치', GOLD, 44)


def bumpy(im, t, starts, j, dt):
    """45: only colors, then with normal maps."""
    if j == 0:
        film(im, '4.3-plain', at_time(dt, 0, 299))
        plate(im, 260, 90, '색만 섞은 땅', SUB)
    elif j < 3:
        a = node(im, 110, 130, 430, 'T_Ground_Grass_N', ['UVs'], ['RGB'], '#2C5A6B')
        b = node(im, 110, 500, 430, 'T_Ground_Gravel_N', ['UVs'], ['RGB'], '#2C5A6B')
        c = node(im, 700, 320, 520, 'LandscapeLayerBlend', ['Layer Grass', 'Layer Dirt'], [' '], '#3F5A3A', edge=GOLD)
        m = node(im, 1370, 220, 440, 'MyLandscapeMaterial1', ['베이스 컬러', '메탈릭', '스페큘러', '러프니스', '노멀'], [], '#6B5A4A', lit=('노멀',))
        q = 1 if j == 2 else 0
        wire(im, a['RGB'], c['Layer Grass'], q and ramp(dt, .1, .5), BLUE, 7)
        wire(im, b['RGB'], c['Layer Dirt'], q and ramp(dt, .3, .7), BLUE, 7)
        wire(im, c[' '], m['노멀'], q and ramp(dt, .7, 1.2), BLUE, 7)
    else:
        n = at_time(dt, 0, 299)
        two(im, ('4.3-plain', n), ('4.3-rich', n), ('색만', '색과 노멀 맵'), (1,))


def files(im, t, starts, j, dt):
    """46: four files."""
    if j >= 3:
        film(im, '4.3-black', 60)
        plate(im, W / 2, 90, '레이어 정보가 없으면 칠한 것도 잃는다' if j == 4 else 'Grass_LayerInfo   Dirt_LayerInfo', RED, 46)
        return
    cards(im, t, starts, [((0, 1), 'MyMap1', '레벨', ('4.3-paint', 419), None), ((0, 1), 'MyLandscapeMaterial1', '머티리얼', '4.3-24', (100, 40, 1000, 640)),
                          ((0, 1), 'Grass_LayerInfo', '레이어 정보', '4.3-29', (46, 34, 340, 88)), ((0, 1), 'Dirt_LayerInfo', '레이어 정보', '4.3-29', (46, 98, 340, 152))], wait=True)


def again(im, t, starts, j, dt):
    """49: the two balls of the opening."""
    if j == 3:
        film(im, '4.3-roll', at_time(dt, 180, 700))
        return
    n = round(t * 60)
    two(im, ('4.3-stay', min(359, n)), ('4.3-roll', min(180, n)), ('평평한 땅', '골짜기'), ((0, 1), (0,), (0,))[j])


# --- the table -----------------------------------------------------------------------------------------------------------------------

NAME = [field((316, 182, 488, 200), 'MyLandscapeMaterial1', '#0F0F0F', at=-1)]
SETTINGS = dict(pic='4.3-12', over=NAME, kind=REMADE)
LAYERS = dict(pic='4.3-28', view=(0, 0, 362, 116), over=[field((322, 58, 367, 116), '', '#151515', at=-1), field((366, 0, 512, 116), '', '#16191D', at=-1)], kind=REMADE)
B = functools.partial
AHEAD = [chip(960, 62, '길을 칠한 뒤에 찍은 화면   ·   칠하기는 뒤에서 합니다', 'gold', -1, 38, True)]          # 29: this take was filmed on the painted ground
SCENES = {
    1: [S(0, '언덕 사이를 굴러 내려가는 공', pic=('4.3-roll', 200, 480)), S(1, '이번에는 평평한 풀밭', '똑같은 길', pic=('4.3-stay', 0, 200)), S(2, '꼼짝도 하지 않는다', pic=('4.3-stay', 150, 359)), S(3, '왜 그럴까?', pic=('4.3-stay', 300, 359))],
    2: [S(0, '4.3 랜드스케이프 생성하기', pic=('4.3-end', 0, 160)), S(1, '분수를 놓을 땅', pic=('4.3-end', 380, 599)), S(2, '언덕 두 개', pic=('4.3-hills', 120, 300)), S(3, '그 사이에 자갈길', pic=('4.3-paint', 60, 330))],
    3: dict(board=data, every=1, steps=[S(0, '땅이 가진 정보'), S(1, '자리마다의 높이'), S(2, '자리마다 보여 줄 무늬')]),
    4: [S(0, '공을 굴리는 것은 높이', pic=('4.3-bare', 200, 420)), S(1, '칠하기는 겉모습만', pic=('4.3-paint', 100, 300)), S(2, '땅부터 높이고, 길은 나중에', pic=('4.3-hills', 60, 330))],
    5: dict(take='4.3-net', track=[(0, 179), (60, 179), (180, 479)], steps=[S(0, '랜드스케이프', 'Landscape'), S(1, '큐브를 이어 붙이지 않는다'), S(2, '그물처럼 생긴 땅 하나')]),
    6: [S(0, '연습할 레벨', pic='4.3-02'), S(1, '파일  →  새 레벨', 'File  →  New Level', pic='4.3-02'), S(2, 'Basic 고르고 생성', focus=(282, 50, 408, 242), pic='4.3-02', over=[frame((434, 517, 517, 543), at=.9)]), S(3, '하늘과 빛, 바닥', pic=('4.3-floor', 0, 119))],
    7: [S(0, '원래 있던 바닥 지우기', pic=('4.3-floor', 0, 119)), S(1, '새 땅에 덮여 보이지 않는다', pic=('4.3-floor', 120, 239)), S(2, '땅을 낮추면 드러난다', pic=('4.3-floor', 240, 419)),
        S(3, '아웃라이너에서 Floor', pic=('4.3-floor', 400, 419), over=[dialog(1180, 90, 660, '아웃라이너', [('DirectionalLight', 'text'), ('Floor', 'item'), ('Landscape', 'text'), ('SkyLight', 'text')], mark=1)], kind=REMADE), S(4, 'Delete', pic=('4.3-floor', 420, 539), over=[key(1500, 90, 'Delete', -1)])],
    8: [S(0, '선택 모드 열기', focus=(137, 70, 321, 102), pic='4.3-01'), S(1, '랜드스케이프', 'Shift + 2', (137, 144, 420, 171), pic='4.3-01'), S(2, '선택 모드에서는 액터를 옮긴다', focus=(137, 116, 420, 143), pic='4.3-01'), S(3, '땅을 다듬는 모드', pic=('4.3-raise', 60, 240))],
    9: [S(0, '탭 세 개', focus=(155, 46, 418, 88), pic='4.3-11'), S(1, '관리와 스컬프팅', 'Manage / Sculpt', (163, 53, 324, 80), pic='4.3-11'), S(2, '페인트', 'Paint', (334, 53, 409, 80), pic='4.3-11'), S(3, '왼쪽부터 차례로', focus=(155, 46, 418, 88), pic='4.3-11')],
    10: [S(0, '땅에 입힐 머티리얼', pic='3.1-10', view=(0, 250, 700, 583)), S(1, '추가  →  머티리얼', '+ Add  →  Material', (26, 326, 170, 369), pic='3.1-10', view=(0, 250, 700, 583)),
         S(2, 'MyLandscapeMaterial1', pic='3.1-10', view=(0, 1000, 966, 1460), over=[dialog(1050, 90, 760, '새 머티리얼', [('MyLandscapeMaterial1', 'item')], mark=0)], kind=REMADE)],
    11: [S(0, '머티리얼 열기', '더블 클릭', pic='4.3-09', view=(0, 0, 1625, 900)), S(1, 'T_Ground_Grass_D 끌어다 놓기', 'StarterContent › Textures', focus=(249, 1490, 409, 1713), pic='4.3-09', view=(120, 700, 1625, 1723)), S(2, 'RGB를 베이스 컬러에', focus=(290, 74, 815, 104), pic='4.3-08', view=(90, 30, 1000, 400)),
         S(3, '적용하고 저장', 'Apply / Save', pic='4.3-08', view=(90, 30, 1000, 400))],
    12: [S(0, '레벨의 관리 탭', 'Manage', (163, 53, 246, 80), pic='4.3-11'), S(1, '새로 만들기', 'Create New', (128, 41, 269, 66), **SETTINGS), S(2, '머티리얼', 'Material', (26, 176, 512, 236), **SETTINGS)],
    13: dict(board=cells, steps=[S(0, '칸 수로 정하는 크기'), S(1, '쿼드', 'Quad'), S(2, '섹션', 'Section'), S(3, '컴포넌트', 'Component')]),
    14: dict(board=extent, steps=[S(0, '섹션 크기  7x7 쿼드'), S(1, '컴포넌트  8 × 8'), S(2, '한 줄에 56칸'), S(3, '56미터짜리 땅')]),
    15: dict(board=posts, steps=[S(0, '점마다 높이 하나'), S(1, '점과 점 사이'), S(2, '좁은 홈은 팔 수 없다'), S(3, '점을 더 촘촘하게')]),
    16: dict(board=stretched, steps=[S(0, '스케일을 키우면'), S(1, '점의 수는 그대로'), S(2, '넓고 섬세한 땅'), S(3, '컴포넌트 수 늘리기')]),
    17: [S(0, '생성', 'Create', pic=('4.3-flat', 0, 220)), S(1, '레벨 저장', 'Ctrl + S', pic=('4.3-flat', 160, 300), over=[key(1560, 90, 'Ctrl + S', .2)]), S(2, 'MyMap1', pic=('4.3-flat', 240, 359), over=[dialog(1080, 90, 760, '다른 이름으로 레벨 저장', [('MyMap1', 'item')], '저장', 0)], kind=REMADE)],
    18: dict(board=B(brushing, plan=[('4.3-raise', 0, 0), ('4.3-raise', 0, 0), ('4.3-raise', 0, 110), ('4.3-raise', 110, 299)], extra=lift), every=1, steps=[S(0, '스컬프팅 탭', 'Sculpt'), S(1, '브러시', 'Brush'), S(2, '왼쪽 버튼을 누른 채'), S(3, '지나간 자리가 솟는다')]),
    19: dict(board=B(brushing, plan=[('4.3-raise', 300, 440), ('4.3-floor', 480, 480), ('4.3-floor', 480, 480)], extra=sink), every=1, steps=[S(0, 'Shift를 누르면 낮아진다'), S(1, '처음 높이보다 깊이'), S(2, '연못도 이렇게')]),
    20: dict(board=B(brushing, plan=[('4.3-whole', 0, 120), ('4.3-whole', 120, 260), ('4.3-whole', 299, 299), ('4.3-whole', 299, 299)], extra=huge), every=1, steps=[S(0, '땅이 통째로 솟았다면'), S(1, '브러시 크기  2048', 'Brush Size'), S(2, '반지름 약 20미터'), S(3, '56미터짜리 땅에는 너무 크다')]),
    21: dict(board=B(brushing, plan=[('4.3-size', 0, 60), ('4.3-size', 30, 149), ('4.3-size', 150, 299), ('4.3-size', 300, 539)], extra=fitting), every=1, steps=[S(0, '브러시 크기 줄이기'), S(1, '500에서 1000 사이'), S(2, '반지름 5미터에서 10미터'), S(3, '툴 강도', '솟는 빠르기')]),
    22: dict(board=B(brushing, plan=[('4.3-falloff', 0, 149), ('4.3-falloff', 150, 329), ('4.3-falloff', 330, 569), ('4.3-falloff', 330, 569)], extra=soft), every=1, steps=[S(0, '브러시 감쇠', 'Brush Falloff'), S(1, '가장자리의 부드러움'), S(2, '0이면 턱이 진다'), S(3, '1이면 가운데부터 비탈')]),
    23: dict(board=sizes, steps=[S(0, '처음 값  0.5'), S(1, '안쪽 절반은 똑같이'), S(2, '바깥 절반은 비탈'), S(3, '옆에서 자른 모양')]),
    24: dict(board=B(brushing, plan=[('4.3-hills', 0, 90), ('4.3-hills', 60, 287), ('4.3-hills', 288, 288), ('4.3-hills', 288, 497)], extra=rising), every=1, steps=[S(0, '언덕 두 개 올리기'), S(1, '왼쪽은 낮게, 오른쪽은 더 높게'), S(2, '길이 지나갈 자리'), S(3, '시작하는 쪽은 살짝 높게')]),
    25: dict(board=B(brushing, plan=[('4.3-smooth', 0, 0), ('4.3-smooth', 0, 150), ('4.3-smooth', 150, 299)]), every=1, steps=[S(0, '울퉁불퉁한 자리'), S(1, '스무드', 'Smooth'), S(2, '옆 점과 높이 차이가 줄어든다')]),
    26: dict(board=B(brushing, plan=[('4.3-smooth', 300, 480), ('4.3-smooth', 480, 599)], extra=sagging), every=1, steps=[S(0, '계속 문지르면 봉우리도 낮아진다'), S(1, '손을 떼고 옆에서 확인')]),
    27: dict(board=B(brushing, plan=[('4.3-hills', 497, 497), ('4.3-flatten', 0, 239), ('4.3-flatten', 240, 479)], extra=level), every=1, steps=[S(0, '분수를 놓을 평평한 자리'), S(1, '플래튼', 'Flatten: 처음 누른 곳의 높이로'), S(2, '원하는 높이에서 시작')]),
    28: dict(board=tools, every=1, steps=[S(0, '그 밖의 도구'), S(1, '융기', '두 점을 비탈로'), S(2, '영어로는 Ramp'), S(3, '침식', 'Erosion'), S(4, '노이즈', 'Noise')]),
    29: dict(take='4.3-eye', track=[(0, 119), (120, 330), (330, 370), (360, 629)], steps=[S(0, '위에서 보면 넓어 보인다', over=AHEAD), S(1, '캐릭터의 눈높이로', over=AHEAD), S(2, '비탈이 앞을 막는다', over=AHEAD), S(3, '가운데를 더 낮춘다', over=AHEAD)]),
    30: dict(take='4.3-bare', track=[(30, 120), (120, 270), (270, 430), (430, 839)], steps=[S(0, '공을 놓으면'), S(1, '길을 칠하지 않았는데도'), S(2, '골짜기를 따라 굴러간다'), S(3, '색이 아니라 높이')]),
    31: [S(0, '페인트 탭', 'Paint', (334, 53, 409, 80), pic='4.3-11'), S(1, '타깃 레이어가 비어 있다', 'Target Layers', pic=('4.3-hills', 497), over=[dialog(1100, 110, 740, '타깃 레이어', [('칠할 레이어가 없습니다', 'text')])], kind=REMADE), S(2, '머티리얼에는 풀밭 한 가지', focus=(110, 50, 325, 300), pic='4.3-08', view=(90, 30, 1000, 400))],
    32: dict(board=mixing, every=1, steps=[S(0, '머티리얼 다시 열기'), S(1, 'LandscapeLayerBlend', '우클릭하고 이름으로 찾기'), S(2, '자리마다 다른 비율로 섞는다')]),
    33: dict(board=naming, steps=[S(0, '레이어의 더하기를 두 번', 'Layers'), S(1, 'Grass와 Dirt'), S(2, '이름마다 입력 핀 하나')]),
    34: [S(0, '자갈 텍스처', focus=(113, 392, 324, 640), pic='4.3-24'), S(1, 'T_Ground_Gravel_D', 'StarterContent › Textures', focus=(357, 145, 547, 166), pic='4.3-22'), S(2, '잔디는 Layer Grass에', focus=(290, 82, 560, 158), pic='4.3-24', view=(90, 30, 1000, 663)), S(3, '자갈은 Layer Dirt에', focus=(290, 164, 560, 442), pic='4.3-24', view=(90, 30, 1000, 663)),
         S(4, '섞은 결과는 베이스 컬러로', focus=(610, 72, 815, 158), pic='4.3-24', view=(90, 30, 1000, 663))],
    35: dict(board=weights, every=1, steps=[S(0, '가중치', 'Weight'), S(1, '잔디 1, 자갈 0'), S(2, '잔디 0, 자갈 1'), S(3, '그 사이는 섞인 무늬')]),
    36: [S(0, '땅이 까맣게 보인다', pic=('4.3-black', 0, 179)), S(1, '고장이 아니다', pic=('4.3-black', 60, 179)), S(2, '어느 무늬를 얼마나?', pic=('4.3-black', 60, 179)), S(3, '아직 적혀 있지 않다', pic=('4.3-black', 60, 179), over=[values(1330, 90, '가중치', [('Grass', '?'), ('Dirt', '?')], 520, .1)])],
    37: [S(0, '가중치를 적으려면', **LAYERS), S(1, '레이어 정보', 'Layer Info', (66, 34, 262, 54), **LAYERS), S(2, 'Grass의 더하기', '레이어 인포 생성', (322, 34, 342, 54), **LAYERS), S(3, 'Grass_LayerInfo', focus=(6, 390, 443, 416), pic='4.3-27', view=(0, 230, 452, 477), over=[frame((245, 440, 337, 461), at=.9), chip(1300, 124, '우리 레벨은 MyMap1_sharedassets', 'gold', .5, 34, True)]),
         S(4, 'Dirt도 똑같이', focus=(48, 92, 404, 154), pic='4.3-29')],
    38: dict(board=method, steps=[S(0, '하나 더 확인하기', '언리얼 5.8'), S(1, '콘텐츠 드로어에서', 'Content Drawer'), S(2, '레이어 정보 두 개를 각각 열기', '블렌드 방법 Blend Method'), S(3, 'Advanced Weight Blending', 'Grass, Dirt 둘 다'),
                                          S(4, '예전 버전', '웨이트 블렌딩된 레이어')]),
    39: dict(board=summed, every=1, steps=[S(0, '바꾸지 않으면'), S(1, '잔디가 줄지 않는다'), S(2, '더해져서 너무 밝다'), S(3, '자갈이 는 만큼 잔디가 준다')]),
    40: [S(0, 'Grass 오른쪽 클릭', focus=(48, 32, 404, 90), pic='4.3-29', over=[mouse(1690, 390, 'R', .4)]), S(1, '레이어 채우기', 'Fill Layer', pic='4.3-29', over=[dialog(1130, 330, 680, 'Grass', [('레이어 채우기', 'item'), ('레이어 지우기', 'text')], mark=0)], kind=REMADE), S(2, '온 땅의 잔디 가중치가 1', pic=('4.3-black', 180, 300)), S(3, '풀밭이 돌아왔다', pic=('4.3-black', 300, 419))],
    41: dict(board=B(brushing, plan=[('4.3-paint', 0, 110), ('4.3-paint', 110, 210), ('4.3-paint', 210, 300), ('4.3-paint', 300, 419)]), every=1, steps=[S(0, 'Dirt 고르고 칠하기'), S(1, '브러시 크기는 길의 폭에'), S(2, '감쇠  0.5'), S(3, '언덕 사이로 이어진 자갈길')]),
    42: dict(board=margin, every=1, steps=[S(0, '길의 가장자리'), S(1, '가운데는 자갈 1'), S(2, '바깥으로 갈수록 잔디가 는다'), S(3, '풀 사이로 비치는 자갈')]),
    43: dict(board=B(brushing, plan=[('4.3-back', 0, 60), ('4.3-back', 60, 150), ('4.3-back', 150, 419)]), every=1, steps=[S(0, '너무 넓게 칠했다면'), S(1, '지우개는 필요 없다'), S(2, 'Grass로 다시 칠하기')]),
    44: dict(board=outline, every=1, steps=[S(0, '칠하는 동안 높이는?'), S(1, '옆에서 보면 그대로'), S(2, '바뀐 것은 가중치뿐')]),
    45: dict(board=bumpy, every=1, steps=[S(0, '색만 섞은 땅'), S(1, '노멀 맵', 'Normal Map'), S(2, '같은 방법으로 섞기'), S(3, '햇빛에 도드라진 자갈')]),
    46: dict(board=files, steps=[S(0, '모두 저장', 'Save All'), S(1, '레벨, 머티리얼, 레이어 정보'), S(2, '서로 다른 파일'), S(3, '레이어 정보도 저장'), S(4, '칠한 길을 잃지 않게')]),
    47: [S(0, '확인하기', pic=('4.3-roll', 700, 839)), S(1, '눈 덮인 꼭대기', pic=('4.3-roll', 760, 839)), S(2, '연못', pic=('4.3-roll', 760, 839)), S(3, '어느 탭을 열까?', focus=(155, 46, 418, 88), pic='4.3-11')],
    48: dict(board=B(brushing, plan=[('4.3-snow', 0, 130), ('4.3-snow', 100, 239), ('4.3-snow', 240, 330), ('4.3-snow', 330, 539)]), every=1, steps=[S(0, '눈은 겉모습, 페인트'), S(1, '하얀 레이어 더하기'), S(2, '연못은 높이'), S(3, '스컬프팅과 Shift')]),
    49: dict(board=again, every=1, steps=[S(0, '처음의 공'), S(1, '평평한 땅'), S(2, '어디나 높이가 같다'), S(3, '골짜기를 따라 굴러간다')]),
    50: [S(0, '길 끝의 분수', pic=('4.3-end', 420, 599)),
         S(1, '5.1 시퀀서로 큐브 움직이기', 'Sequencer', pic=('5.1-x', 8, 209)),
         S(2, '5.2 카메라로 풍경 담기', 'Camera Actor', pic=('5.2-opening', 380, 697))],
}
