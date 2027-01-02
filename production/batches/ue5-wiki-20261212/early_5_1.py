"""Pictures of lesson 5.1: a cube goes five meters and comes back. Format in early.py, takes in viewport/takes_5_1.py.

Every line in a graph, and the place of the cube in every film, comes from viewport/curves.py, which follows the formula of the
Sequencer. Colours: gold = linear, blue = auto, green = rotation.
"""
import functools
import math
import sys
from pathlib import Path

import numpy as np

from early_2_1 import CUBE_ROW, MENU, SHAPE
from early_4_1 import *
from early_4_3 import plate
from nodes import corners, paste_at

sys.path.insert(0, str(Path(__file__).resolve().parent / 'viewport'))
import curves as c

FILM, PLOT = (40, 110, 1080, 810), (1130, 110, 1880, 810)
BACK, GRID, HEAD, KEY = '#171B1F', '#2B353C', '#E5484D', '#FFB3A8'
AUTO, STRAIGHT, TURN = c.at, functools.partial(c.at, how='linear'), functools.partial(c.at, keys=c.TURN, how='linear')
FADED = '#5E7380'


def fade(im, q, draw):
    """draw(picture) comes in with q."""
    if q >= 1:
        draw(im)
    elif q > 0:
        layer = im.copy()
        draw(layer)
        im.paste(Image.blend(im, layer, q))


def diamond(im, x, y, r=15, color=KEY, edge=ivory):
    ImageDraw.Draw(im).polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=color, outline=edge, width=3)


def ring(im, x, y, r, color=GOLD, width=5):
    sketch(im, [([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, math.tau, 49)], color, width)])


def dashes(a, b, n=16):
    """A dashed line for sketch()."""
    return [[(a[0] + (b[0] - a[0]) * (k + s) / n, a[1] + (b[1] - a[1]) * (k + s) / n) for s in (0., .55)] for k in range(n)]


def head(im, x, top, bottom, f, text=None):
    """The playhead: a white line with the red flag that carries the number of the frame."""
    ln(im, [(x, top), (x, bottom)], ivory, 4)
    box(im, (x - 34, top - 44, x + 34, top - 4), HEAD, 6)
    tx(im, (x, top - 25), text or str(round(f)), 28, ivory, 'mm')


def step_of(low, high):
    return next(s for s in (5, 10, 20, 50, 100, 200) if (high - low) / s <= 7)


def graph(im, rect, lines, f=None, low=0., high=500., first=0, last=100, across=(0, 25, 50, 75, 100), name='위치 X', keys=c.KEYS, bright=(), unit='', ticks=None):
    """The curve editor, drawn large. lines: (function of the frame, colour[, width[, last frame drawn]]). Returns (frame, value) -> screen."""
    x0, y0, x1, y1 = rect
    box(im, rect, BACK, 10, LINE, 3)
    a, b, r, d = x0 + 100, y0 + 122, x1 - 40, y1 - 100

    def at(frame, value):
        return a + (frame - first) / (last - first) * (r - a), d - (value - low) / (high - low) * (d - b)
    tx(im, (x0 + 24, y0 + 36), name, 32, SUB)
    tx(im, ((a + r) / 2, y1 - 26), '시간 (프레임)', 28, SUB, 'mm')
    for k in across:
        x = at(k, low)[0]
        ln(im, [(x, b - 12), (x, d)], GRID, 2)
        tx(im, (x, d + 32), str(k), 28, SUB, 'mm')
    if ticks is None:
        gap = step_of(low, high)
        ticks = [(v, f'{v}{unit}') for v in range(math.ceil(low / gap - .001) * gap, math.floor(high + .001) + 1, gap)]
    for v, text in ticks:
        y = at(first, v)[1]
        ln(im, [(a, y), (r, y)], GRID, 2)
        tx(im, (a - 14, y), text, 26, SUB, 'rm')
    clip = (round(a) - 8, round(b) - 14, round(r) + 9, round(d) + 9)
    for line in lines:
        way, color, width, until = (*line, 7, last)[:4] if len(line) == 2 else (*line, last)[:4]
        if until > first:
            sketch(im, [([at(k, way(k)) for k in np.linspace(first, until, 161)], color, width)], clip)
    for k, (frame, value) in enumerate(keys):
        x, y = at(frame, value)
        if first <= frame <= last and low - 1 <= value <= high + 1:
            diamond(im, x, y, 19 if k in bright else 14, GOLD if k in bright else KEY)
    if f is not None:
        x = at(max(first, min(last, f)), low)[0]
        head(im, x, b - 14, d, f)
        for line in lines:
            y = at(f, line[0](f))[1]
            if b - 14 <= y <= d + 9 and (len(line) < 4 or f <= line[3]):
                circle(im, x, y, 13, line[1], ivory, 4)
    return at


def duet(im, take, n, lines, f, x=.5, rect=FILM, **more):
    """The film on the left, its graph on the right, both at the same moment."""
    at = window(im, rect, take, n, x)
    return at, graph(im, PLOT, lines, f, **more), states_of(take)[n]['values']


def tell(im, at, v, who='Cube', text='X  {:.0f}', color=ivory, up=210., size=40):
    """A plate above an actor with its X."""
    x, y, z = v[who]['loc']
    p = at((x, y, z - 100. + up))
    return plate(im, p[0], p[1], text.format(x), color, size)


def rate_of(way, f):
    return way(min(100., f + .5)) - way(max(0., f - .5))


def dart(im, at, x, y, v, color, z=205., size=16.):
    """An arrow over the cube, as long as the cube is fast (v in centimeters per frame)."""
    a, b = at((x, y, z)), at((x + v * size, y, z))
    if abs(b[0] - a[0]) > 26:
        base.shaft(im, a, b, color, 1, 9)


def running(t, start=0., first=0, length=200):
    """Picture of a take that runs in a loop since `start`."""
    return first + max(0, round((t - start) * 60)) % length


def timeline(im, rect, rows, f=None, start=0, end=101, first=-7, last=113, split=.3, row=66, across=(0, 25, 50, 75, 100), lit=None, plus=None, band=True):
    """The Sequencer, drawn large. rows: (level, name, colour, keys). Returns frame -> x and the rectangles of the rows."""
    x0, y0, x1, y1 = rect
    box(im, rect, BACK, 10, LINE, 3)
    m, top = round(x0 + (x1 - x0) * split), y0 + 76

    def at(frame):
        return m + 24 + (frame - first) / (last - first) * (x1 - m - 48)
    if band:
        box(im, (round(at(start)), top, round(at(end)), y1 - 4), '#1F2B2C', 1)
    for k in across:
        ln(im, [(at(k), top - 14), (at(k), y1 - 6)], GRID, 2)
        tx(im, (at(k), y0 + 34), str(k), 28, SUB, 'mm')
    out = []
    for i, (level, name, color, keys) in enumerate(rows):
        y = top + row * i
        r = (x0 + 4, y + 2, x1 - 4, y + row - 2)
        if lit == i:
            box(im, (x0 + 6, y + 3, m - 4, y + row - 3), '#28455C', 6)
        ln(im, [(x0 + 4, y + row), (x1 - 4, y + row)], GRID, 2)
        tx(im, (x0 + 30 + 38 * level, y + row / 2), name, 34, color)
        if plus is not None and i == plus[0]:
            px, py, q = m - 44, y + row / 2, plus[1]
            box(im, (px - 25, py - 25, px + 25, py + 25), GOLD if q else '#2C343A', 8, '#56656E', 2)
            diamond(im, px, py, 13, INK if q else SUB, INK if q else SUB)
        if len(keys) > 1:
            ln(im, [(at(keys[0]), y + row / 2), (at(keys[-1]), y + row / 2)], '#5B4A48', 4)
        for k in keys:
            circle(im, at(k), y + row / 2, 13, KEY, ivory, 3)
        out.append(r)
    ln(im, [(x0 + 4, top), (x1 - 4, top)], LINE, 3)
    ln(im, [(m, y0 + 4), (m, y1 - 4)], LINE, 4)
    if band:
        ln(im, [(at(start), top - 26), (at(start), y1 - 6)], '#4FBF6B', 5)
        ln(im, [(at(end), top - 26), (at(end), y1 - 6)], '#D8434A', 5)
    if f is not None:
        x = at(f)
        ln(im, [(x, top - 20), (x, y1 - 6)], ivory, 4)
        box(im, (x - 34, y0 + 12, x + 34, y0 + 56), HEAD, 6)
        tx(im, (x, y0 + 33), str(round(f)), 28, ivory, 'mm')
    return at, out


# --- 1-6: what a key is ------------------------------------------------------------------------------------------------------------

def hook(im, t, starts, j, dt):
    n = running(t, starts[1], length=800)
    at, v = film(im, '5.1-two', n), states_of('5.1-two')[n]['values']
    for who, color, text, step, up in (('Auto', BLUE, '부드럽게', 3, 215.), ('Linear', GOLD, '튕기듯', 2, 20.)):
        if j >= step:
            tell(im, at, v, who, text, color, up, 46)
    if j == 4:
        plate(im, 960, 850, '무엇이 다를까?', ivory, 50)


def sequencer_intro(im, t, starts, title, items):
    # Show the actual three exercises even during the voiced greeting. End on
    # the original frame so that the next scene's crossfade is continuous.
    cards(im, t, starts, items, wait=True)
    if t < starts[-1]:
        heading = im.copy()
        tx(heading, (960, 58), title, 48, GOLD, 'mm')
        im.paste(Image.blend(heading, im, ramp(t, starts[-1] - .32, starts[-1])))


def today(im, t, starts, j, dt):
    sequencer_intro(im, t, starts, '5.1 시퀀서로 움직이기', [(1, '큐브 움직이기', '시퀀서 (Sequencer)', ('5.1-one', 62), (380, 260, 1560, 940)), (2, '돌아서는 느낌', '튕기듯, 부드럽게', ('5.1-two', 84), (520, 190, 1700, 870)),
                          (3, '빙글빙글', '회전도 함께', ('5.1-spin', 460), (420, 230, 1600, 910))])


SHOTS = ((0, '출발점', 0, 0), (100, '5미터 앞', 50, 500), (199, '다시 출발점', 100, 0))       # picture of the film, name, frame, X


def photos(im, t, starts, j, dt, second=False):
    for i, (n, name, frame, x) in enumerate(SHOTS):
        left, mid = 60 + 610 * i, 350 + 610 * i

        def one(im):
            play(im, (left, 70, left + 580, 396), '5.1-one', n, (.15, .17, .85, .87))
            tx(im, (mid, 446), name, 42, ivory, 'mm')
        fade(im, 1 if second or j else ramp(dt, .2 + .3 * i, .5 + .3 * i), one)
        if second or j >= 2:
            fade(im, 1 if second or j > 2 else ramp(dt, .2 * i, .2 * i + .3), lambda im: plate(im, mid, 556, f'어디에     X  {x}', GREEN, 40))
        if second and j >= 2:
            fade(im, 1 if j > 2 else ramp(dt, .2 + .3 * i, .5 + .3 * i), lambda im: plate(im, mid, 672, f'언제     {frame}프레임', GOLD, 40))
        elif second or j == 3:
            fade(im, 1 if second else ramp(dt, .2 * i, .2 * i + .3), lambda im: plate(im, mid, 672, '언제     ?', RED, 40))
        if second and j == 3:
            def key_of(im):
                box_ = [(mid - 250, 500), (mid + 250, 500), (mid + 250, 726), (mid - 250, 726), (mid - 250, 500)]
                sketch(im, [(box_, GOLD, 5)])
                diamond(im, mid - 40, 800, 22, GOLD)
                tx(im, (mid + 24, 800), '키', 46, GOLD, 'mm')
            fade(im, ramp(dt, .15, .5), key_of)


def filled(im, t, starts, j, dt):
    if j < 2:
        n = running(t)
        f = c.frame(n)
        until = 100. if j else 100 * ramp(dt, 1., 2.6)
        at, plot, v = duet(im, '5.1-one', n, [(AUTO, BLUE, 7, until)], f if j else None, bright=(0, 1, 2))
        if j:
            x, y = plot(25, 250)
            plate(im, x - 8, y - 120, '보간', BLUE, 46)
        return
    n = running(t, starts[2], length=800)
    at, plot, v = duet(im, '5.1-two', n, [(AUTO, BLUE), (STRAIGHT, GOLD)], c.frame(n), bright=(0, 1, 2))
    for k, (frame, value) in enumerate(c.KEYS):
        x, y = plot(frame, value)
        ring(im, x, y, 34, GOLD, 4)


def tools_of_time(im, t, starts, j, dt):
    cards(im, t, starts, [(0, '시퀀서 (Sequencer)', '시간에 따라 값을 바꾼다', '5.1-32', (0, 730, 1430, 1000)), (1, '나이아가라', '입자의 크기', ('4.2-grow', 200), (420, 160, 1500, 840)), (2, '오늘', '큐브의 위치', ('5.1-one', 62), (380, 260, 1560, 940))])


# --- 13-17: the stage and the script -----------------------------------------------------------------------------------------------

def stage(im, t, starts, j, dt):
    at = window(im, (60, 150, 940, 742), '5.1-rest', 0)
    lamp = at((-60., -260., 560.))
    for text, p, color in (('큐브', at((0., 0., 215.)), ivory), ('바닥', at((520., 160., 0.)), ivory), ('빛', (840, 210), GOLD)):
        plate(im, *p, text, color, 40)
    tx(im, (500, 100), '레벨', 46, GOLD if j != 1 else SUB, 'mm')

    def paper(im):
        box(im, (1000, 150, 1860, 742), '#F2EBD9', 8, '#C9BC9C', 4)
        tx(im, (1050, 206), 'MyLevelSequence1', 40, '#3B3426')
        ln(im, [(1050, 246), (1810, 246)], '#C9BC9C', 3)
        tx(im, (1050, 300), '큐브의 위치 X', 38, '#7A4A1C')
        for k, (frame, value) in enumerate(c.KEYS):
            tx(im, (1090, 390 + 96 * k), f'{frame}프레임', 42, '#3B3426')
            tx(im, (1700, 390 + 96 * k), str(round(value)), 42, '#3B3426', 'rm')
            ln(im, [(1340, 390 + 96 * k), (1580, 390 + 96 * k)], '#C9BC9C', 3)
        tx(im, (1430, 100), '레벨 시퀀스', 46, GOLD if j else SUB, 'mm')
    if j:
        fade(im, 1 if j > 1 else ramp(dt, .1, .5), paper)
    if j == 2:
        fade(im, ramp(dt, .1, .4), lambda im: plate(im, 500, 820, '무대', GOLD, 56))
        fade(im, ramp(dt, .9, 1.2), lambda im: plate(im, 1430, 820, '대본', GOLD, 56))


BUTTONS = dict(play=231, back=183, ahead=256)


def buttons(im, t, starts, j, dt):
    at = paste_at(im, '5.1-14', 60, 70, 3.9)
    f = 0
    if j == 1:
        f = min(3, int(max(0., dt - .3) / .45))
    elif j == 2:
        f = 3
    elif j == 3:
        f = min(100., 3 + dt * 30)
    _, rows_ = timeline(im, (60, 330, 1860, 840), [], f)
    for name in (('play',), ('back', 'ahead'), (), ('play',))[j]:
        corners(im, at, (BUTTONS[name] - 14, 1, BUTTONS[name] + 14, 28))
    if j == 2:
        plate(im, 330, 560, '아직 비어 있다', ivory, 42)


OUTLINER = [('DirectionalLight', 'item'), ('Floor', 'item'), ('Cube', 'item'), ('PlayerStart', 'item')]


def bind(im, t, starts, j, dt):
    box_ = draw_dialog(im, dialog(60, 130, 560, '아웃라이너    MyMap2', OUTLINER, mark=2))
    here = (330, 130 + 78 + 74 * 2 + 37)
    q = 0 if j == 0 else ramp(dt, .2, 1.3) if j == 1 else 1
    rows_ = [(0, 'Cube', ivory, ()), (1, '트랜스폼', SUB, ())] if q >= 1 else []
    at, r = timeline(im, (700, 130, 1860, 800), rows_, 0, lit=0 if q >= 1 else None, split=.36)
    if 0 < q < 1:
        x, y = here[0] + (900 - here[0]) * q, here[1] + (240 - here[1]) * q
        plate(im, x, y, 'Cube', GOLD, 38)
        base.pointer(im, (x + 40, y + 24))
    if j >= 2:
        go = ramp(dt, .1, .9) if j == 2 else 1
        a, b = (620, here[1]), (704, 240)
        sketch(im, [([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s) for s in np.linspace(0, go, 9)], GOLD, 8)])
        if j == 3:
            plate(im, 1280, 560, '이 레벨의  이 큐브', GOLD, 48)


def lost(im, t, starts, j, dt):
    right = j == 3 and dt > .3
    at = window(im, (60, 150, 940, 742), *(('5.1-rest', 0) if right else ('4.3-roll', 60)))
    tx(im, (500, 100), 'MyMap2' if right else 'MyMap1', 46, GREEN if right else RED, 'mm')
    timeline(im, (1000, 150, 1860, 742), [(0, 'Cube' if right or j == 0 else 'Cube  ?', ivory if right else RED, ()), (1, '트랜스폼', SUB if right else FADED, ())], 0, split=.44, lit=0 if right else None, across=(0, 50, 100))
    tx(im, (1430, 100), 'MyLevelSequence1', 46, SUB, 'mm')
    if j in (1, 2):
        plate(im, 1430, 560, '움직일 큐브가 없다' if j == 1 else '아무것도 움직이지 않는다', RED, 44)
    if right:
        ring(im, *at((0., 0., 100.)), 90, GREEN)


# --- 18-26: channels, frames and keys ----------------------------------------------------------------------------------------------

def unfold(im, t, starts, j, dt):
    rows_ = [(0, '▼  Cube', ivory, ()), (1, '▼  트랜스폼' if j else '▶  트랜스폼', GOLD if j == 0 else ivory, ())]
    if j >= 1:
        rows_ += [(2, '▼  위치' if j >= 3 else '▶  위치', GOLD if j in (1, 2) else ivory, ())]
    if j >= 3:
        rows_ += [(3, 'X', RED, ()), (3, 'Y', GREEN, ()), (3, 'Z', BLUE, ())]
    if j >= 1:
        rows_ += [(2, '▶  회전', GOLD if j == 1 else ivory, ()), (2, '▶  스케일', GOLD if j == 1 else ivory, ())]
    at, r = timeline(im, (120, 70, 1800, 70 + 76 + 74 * 8 + 10), rows_, 0, row=74, split=.42, lit=3 if j == 4 else None)
    if j == 4:
        x0, y0, x1, y1 = r[3]
        base.marker(im, (x0, y0, x1, y1))
        plate(im, 1330, (y0 + y1) / 2, '채널 (Channel)', GOLD, 46)


def one_row(im, t, starts, j, dt):
    n = running(t)
    at, v = film(im, '5.1-one', n), states_of('5.1-one')[n]['values']
    x = v['Cube']['loc'][0]
    if j == 0:
        sketch(im, [([at((0., 130., 2.)), at((500., 130., 2.))], RED, 8)] + [([at((k, 110., 2.)), at((k, 150., 2.))], RED, 6) for k in (0., 500.)])
        plate(im, *at((250., 250., 2.)), '위치  X', RED, 46)
        return
    a = at((x, 0., 100.))
    for p, color in (((x, 190., 100.), GREEN), ((x, 0., 270.), BLUE)):
        base.shaft(im, a, at(p), color, 1, 8)
    plate(im, *(q + d for q, d in zip(at((x, 200., 100.)), (0, 60))), 'Y  0', GREEN, 40)
    plate(im, *at((x, 0., 305.)), 'Z  100', BLUE, 40)
    if j == 2:
        sketch(im, [([at((0., 0., 100.)), at((500., 0., 100.))], ivory, 5)])


def frames(im, t, starts, j, dt):
    left, cell = 160, 16
    at = lambda f: left + f * cell
    go = min(100., t * 30)
    for k in range(100):
        on = k < 30 if j == 1 else k < 50 if j == 2 else True if j == 3 else k <= go
        color = ('#C99B3B' if k % 2 else '#E0B04A') if on else ('#2B353C' if k % 2 else '#34414A')
        box(im, (at(k), 330, at(k + 1) - 1, 450), color, 1)
    tx(im, (left, 250), '프레임', 40, SUB)
    for f in (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
        ln(im, [(at(f), 296), (at(f), 330)], SUB, 3)
        if f:
            tx(im, (at(f), 268), str(f), 34 if f not in (30, 50, 100) else 42, SUB if f not in (30, 50, 100) else ivory, 'mm')
    for s in range(4):
        ln(im, [(at(30 * s), 450), (at(30 * s), 500)], BLUE, 5)
        tx(im, (at(30 * s), 540), f'{s}초', 40, BLUE, 'mm')
    if j == 0:
        head(im, at(go), 232, 480, go)
    text, f = (('', 0), ('30프레임  =  1초', 30), ('50프레임     약 1.7초', 50), ('100프레임     약 3.3초', 100))[j]
    if f:
        q = ramp(dt, .1, .5)
        sketch(im, [([(at(0), 610), (at(0) + (at(f) - at(0)) * q, 610)], GOLD, 8)] + [([(at(k), 590), (at(k), 630)], GOLD, 6) for k in ((0, f) if q >= 1 else (0,))])
        plate(im, max(520, at(f / 2)), 710, text, GOLD, 56)


XYZ = [(0, '위치', ivory, ()), (1, 'X', RED, ()), (1, 'Y', GREEN, ()), (1, 'Z', BLUE, ())]


def put_keys(im, t, starts, j, dt):
    f = 40 * (1 - ramp(dt, .1, .7)) if j == 0 else 0. if j == 1 else 100 * ramp(dt, .8, 1.9) if j == 2 else 100.
    keys = () if j == 0 or j == 1 and dt < .8 else (0,) if j < 3 or dt < .7 else (0, 100)
    rows_ = [r if r[1] != 'X' else (1, 'X', RED, keys) for r in XYZ]
    at, r = timeline(im, (100, 110, 1820, 110 + 76 + 84 * 4 + 10), rows_, f, row=84, lit=1 if j else None, plus=(1, j in (1, 3)))
    x0, y0, x1, y1 = r[1]
    if j == 1:
        px = 100 + 1720 * .3 - 44
        base.pointer(im, (px + 8, (y0 + y1) / 2 + 10))
        plate(im, px, y1 + 190, '키 추가', GOLD, 44)
    if keys:
        plate(im, at(0) + 30, 640, 'X  0', GREEN, 44)
    if len(keys) > 1:
        plate(im, at(100), 640, 'X  0', GREEN, 44)


def still(im, t, starts, j, dt):
    at = window(im, (430, 30, 1490, 540), '5.1-rest', 0)
    f = t * 30 % 100
    line, r = timeline(im, (60, 580, 1860, 580 + 76 + 74 + 8), [(0, '위치  X', RED, (0, 100))], f, row=74, split=.2)
    y = (r[0][1] + r[0][3]) / 2
    if j >= 1:
        for k in (0, 100):
            plate(im, line(k) + (24 if k == 0 else 0), 810, 'X  0', GREEN, 42)
        if j == 1:
            plate(im, line(50), 810, '같은 자리', ivory, 42)
    if j == 2:
        q = .5 + .5 * math.sin(dt * 5)
        diamond(im, line(50), y, 20, GOLD)
        ring(im, line(50), y, 30 + 8 * q, GOLD, 4)
        plate(im, line(50), 810, 'X  ?', GOLD, 46)


CHANNELS = [(0, '▼  Cube', ivory), (1, '▼  트랜스폼', ivory), (2, '▼  위치', ivory), (3, 'X', RED), (3, 'Y', GREEN), (3, 'Z', BLUE), (2, '▶  회전', ivory), (2, '▶  스케일', ivory)]


def tree(im, rect, rows, lit=None, row=66):
    """The list at the left of the curve editor, drawn large. rows: (level, name, colour). Returns the rectangles of the rows."""
    x0, y0, x1, y1 = rect
    box(im, rect, BACK, 10, LINE, 3)
    out = []
    for i, (level, name, color) in enumerate(rows):
        y = y0 + 18 + row * i
        r = (x0 + 10, y, x1 - 10, y + row - 6)
        if lit == i:
            box(im, r, '#28455C', 6)
        tx(im, (x0 + 34 + 42 * level, y + row / 2 - 3), name, 34, color)
        out.append(r)
    return out


def open_editor(im, t, starts, j, dt):
    """From the X row of the Sequencer to the curve editor, and there X alone. The toolbar and the editor are captures, the rest is drawn."""
    if j < 2:
        strip = paste_at(im, '5.1-10', 38, 70, 2.)
        tx(im, (960, 240), '시퀀서 위쪽 도구 모음  ·  영문 화면', 26, SUB, 'mm')
        rect = (120, 300, 1800, 300 + 76 + 62 * 8 + 10)
        rows_ = [(level, name, color, (0, 100) if name == 'X' else ()) for level, name, color in CHANNELS]
        at, r = timeline(im, rect, rows_, 100, row=62, split=.42, lit=3)
        if j == 0:
            base.marker(im, (rect[0] + 12, r[3][1] + 2, rect[0] + round((rect[2] - rect[0]) * .42) - 10, r[3][3] - 2))
        else:
            corners(im, strip, (832, 36, 860, 62))
            base.pointer(im, strip(852, 57))
        return
    if j == 2:
        paste_at(im, '5.1-20', 251, 28, .97)
        return
    chosen = j > 3 or dt > .9
    rows_ = tree(im, (60, 60, 600, 860), CHANNELS, 3 if chosen else 1)
    tx(im, (330, 690), '▶ 를 누르면 펼쳐진다', 28, SUB, 'mm')
    more = dict(low=-20., high=120., keys=((0, 0.), (100, 0.)))
    rect = (640, 60, 1860, 860)
    plot = graph(im, rect, [(lambda f: 100., FADED, 5), (lambda f: 1., FADED, 5), (lambda f: 0., BLUE)], None, name='위치 X' if chosen else '트랜스폼', **more)
    if j == 3:
        plate(im, *plot(50, 62.), '채널마다 선 하나', ivory, 40)
        plate(im, plot(84, 100.)[0], plot(84, 100.)[1] - 50, '위치 Z  100', FADED, 32)
        (ax, ay), (bx, by) = [((r[0] + r[2]) / 2 + 40, (r[1] + r[3]) / 2 + 4) for r in (rows_[1], rows_[3])]
        q = ramp(dt, .3, .9)
        base.pointer(im, (ax + (bx - ax) * q, ay + (by - ay) * q))
        return
    fade(im, ramp(dt, .1, .5) if j == 4 else 1, lambda im: graph(im, rect, [(lambda f: 0., BLUE)], None, name='위치 X', **more))
    if j == 4:
        x, y = plot(50, 0.)
        plate(im, x, y - 84, '위치 X', BLUE, 44)
    if j == 5:
        a, b = plot(14, 44.), plot(86, 44.)
        base.shaft(im, a, b, GOLD, ramp(dt, .1, .6), 9)
        plate(im, (a[0] + b[0]) / 2, a[1] - 58, '시간', GOLD, 42)
        if dt > 1.:
            a, b = plot(7, 10.), plot(7, 112.)
            base.shaft(im, a, b, BLUE, ramp(dt, 1., 1.5), 9)
            plate(im, a[0] + 96, (a[1] + b[1]) / 2, '값', BLUE, 42)


def ahead(im, t, starts, j, dt):
    q = 0 if j == 0 else ramp(dt, .2, 1.1) if j == 1 else 1
    n = 0 if j < 2 else min(100, max(0, round((dt - .3) * 60)))
    f = c.frame(n)
    at, plot, v = duet(im, '5.1-one', n, [(AUTO, BLUE, 7, 50 * q)] if q else [], f if j == 2 else None, last=50, across=(0, 10, 20, 30, 40, 50), keys=c.KEYS[:1] + (c.KEYS[1:2] if q >= 1 else ()))
    if j == 0:
        plate(im, 1530, 460, 'X의 값', BLUE, 50)
        base.shaft(im, (1290, 640), (1290, 300), BLUE, ramp(dt, .6, 1.2), 10)
    if j == 1:
        base.shaft(im, (1300, 640), (1300, 640 - 340 * q), BLUE, 1, 10)
    if j == 2:
        x = v['Cube']['loc'][0]
        base.shaft(im, at((x + 70, 0., 100.)), at((x + 230, 0., 100.)), GOLD, ramp(dt, .1, .4), 10)
        tell(im, at, v, text='앞으로     X  {:.0f}', color=GOLD)


def middle(im, t, starts, j, dt):
    low, high = -20., 20.
    zero = [(lambda f: 0., BLUE)]
    keys = ((0, 0.), (100, 0.)) if j == 0 or j == 1 and dt < .7 else ((0, 0.), (50, 0.), (100, 0.))
    if j == 3 and dt > .5:
        zero = [(AUTO, BLUE)]
        keys = ((0, 0.), (100, 0.))
    at = graph(im, (60, 60, 1160, 860), zero, None, low, high, keys=keys)
    x, y = at(50, 0.)
    if j < 2 and not (j == 1 and dt > .7):
        base.pointer(im, (x, y))
        if j == 1 or dt > 1.2:
            box(im, (x + 26, y + 22, x + 376, y + 202), '#22272C', 10, '#56656E', 3)
            box(im, (x + 32, y + 34, x + 370, y + 98), '#1A73D9' if j == 1 else '#2C343A', 6)
            tx(im, (x + 56, y + 66), '키 추가', 36, ivory)
            tx(im, (x + 56, y + 146), '붙여넣기', 36, SUB)
    strip = paste_at(im, '5.1-17', 1200, 90, 1.3, (0, 32, 510, 78))
    corners(im, strip, (256, 42, 388, 68))
    for k, (name, text, when) in enumerate((('시간', '50', j >= 2 and (j > 2 or dt > 1.)), ('값', '500', j == 3))):
        r = (1200 + 340 * k, 330, 1510 + 340 * k, 420)
        box(im, r, '#0F0F0F', 8, GOLD if when else LINE, 5 if when else 3)
        tx(im, (r[0] + 24, 286), name, 38, SUB)
        tx(im, (r[0] + 28, 376), text if when else '', 48, ivory)
    if j >= 2:
        plate(im, 1530, 540, '방금 찍은 키의 칸', ivory, 40)


def lost_key(im, t, starts, j, dt):
    q = ramp(dt, 1.7, 2.6) if j == 2 else 0
    low, high = -20. - 15 * q, 20. + 520. * q
    at = graph(im, (200, 60, 1720, 860), [(AUTO, BLUE)], None, low, high)
    if q == 0:
        x = at(50, high)[0]
        if j < 2:
            plate(im, x, 470, '가운데 키는?' if j == 0 else f'값  500     보던 범위  -20 ~ 20', GOLD if j == 0 else RED, 46)
        if j >= 1:
            base.shaft(im, (x, 330), (x, 160), RED, ramp(dt, .1, .6) if j == 1 else 1, 12)
    if j == 2:
        draw_over(im, [key(1815, 780, 'F', 1.3)], dt, None)
        if q >= 1:
            ring(im, *at(50, 500.), 40)


# --- 27-34: how the space between the keys is filled -------------------------------------------------------------------------------

def trip(im, t, starts, j, dt):
    n = running(t, length=400)
    f = c.frame(n)
    at, plot, v = duet(im, '5.1-one', n, [(AUTO, BLUE)], f, bright=(0, 1, 2) if j == 2 else ())
    if j == 1:
        sketch(im, [([at((0., 170., 2.)), at((500., 170., 2.))], GOLD, 7)] + [([at((k, 145., 2.)), at((k, 195., 2.))], GOLD, 6) for k in (0., 500.)])
        plate(im, *at((250., 320., 2.)), '5미터', GOLD, 46)
    if j == 2:
        for k, p in enumerate(c.KEYS):
            ring(im, *plot(*p), 34)
            fade(im, ramp(dt, .25 * k, .25 * k + .3), lambda im: plate(im, plot(*p)[0], plot(*p)[1] + (80 if p[1] else -70), str(k + 1), GOLD, 40))
    if j == 3:
        until = 100 * ramp(dt, .1, 1.2)
        for k in range(1, 100):
            if k != 50 and k <= until:
                circle(im, *plot(k, AUTO(k)), 5, ivory)
    if j != 1:
        tell(im, at, v)


def smooth_turn(im, t, starts, j, dt):
    n = running(t, length=400)
    f = c.frame(n)
    at, plot, v = duet(im, '5.1-one', n, [(AUTO, BLUE)], f, bright=(1,) if j == 0 else ())
    x, y = plot(50, 500.)
    if j == 0:
        plate(im, x, y + 110, '자동 (Auto)', BLUE, 46)
    if j == 1:
        sketch(im, [([plot(k, AUTO(k)) for k in np.linspace(36, 64, 41)], GOLD, 13)])
        plate(im, x, y + 120, '둥글다', GOLD, 46)
    if j >= 2:
        dart(im, at, v['Cube']['loc'][0], 0., rate_of(AUTO, f), GOLD)
        plate(im, 560, 180, '화살표가 길수록 빠르다', ivory, 38)
        a, b = (25, 50) if j == 2 else (50, 75)
        sketch(im, [([plot(k, AUTO(k)) for k in np.linspace(a, b, 41)], GOLD, 13)])


MODES = ('스마트 자동', '자동', '사용자', '꺾임', '선형', '상수')          # the menu of the button, in the order of the editor (CurveEditorCommands, ko)
MODE = (1080, 38, 1224, 72)          # the button that names the interpolation of the chosen keys, in 5.1-22


def mode_button(im, j, dt):
    """The upper right of the curve editor (capture 5.1-22), its button for the interpolation, and the drawn menu under it."""
    at = paste_at(im, '5.1-22', 251, 28, .97) if j == 0 else paste_at(im, '5.1-22', 50, 60, 2.8, (812, 30, 1462, 308))
    corners(im, at, MODE)
    if j == 2:
        x, y = at(MODE[0], MODE[3])

        def menu(im):
            box(im, (x, y + 14, x + 430, y + 14 + 66 * len(MODES) + 20), '#22272C', 10, '#56656E', 3)
            for k, name in enumerate(MODES):
                top = y + 24 + 66 * k
                if name == '선형':
                    box(im, (x + 8, top, x + 422, top + 62), '#1A73D9', 6)
                tx(im, (x + 34, top + 30), name, 36, ivory if name == '선형' else SUB)
        fade(im, ramp(dt, .15, .45), menu)
        if dt > .45:
            base.pointer(im, (x + 300, y + 24 + 66 * 4 + 34))


def straight(im, t, starts, j, dt):
    if j in (1, 2, 3):
        return mode_button(im, j - 1, dt)
    j = max(0, j - 3)
    q = 0 if j == 0 else ramp(dt, .2, .8) if j == 1 else 1
    n = running(t, length=200) + (400 if q > .5 else 0)
    f = c.frame(n)
    way = lambda k: AUTO(k) * (1 - q) + STRAIGHT(k) * q
    color = BLUE if q < .5 else GOLD
    at, plot, v = duet(im, '5.1-one', n, [(way, color)], f, bright=() if j > 1 else tuple(k for k in range(3) if j or dt > .5 + .3 * k))
    if j == 0:
        for k, p in enumerate(c.KEYS):
            if dt > .5 + .3 * k:
                ring(im, *plot(*p), 34, GOLD, 4)
    if j == 1:
        x, y = plot(50, 500.)
        plate(im, x, y + 130, '선형 (Linear)' if q > .5 else '자동 (Auto)', color, 46)
    if j >= 2:
        dart(im, at, v['Cube']['loc'][0], 0., rate_of(STRAIGHT, f), GOLD)
        if j == 3:
            x, y = plot(50, 500.)
            ring(im, x, y, 40, RED)
            plate(im, x, y + 120, '갑자기', RED, 46)


def ten(im, t, starts, j, dt):
    at = graph(im, (60, 60, 1120, 860), [(STRAIGHT, GOLD)], None, last=50, across=(0, 10, 20, 25, 30, 40, 50), keys=c.KEYS[:2])
    if j == 0:
        q = ramp(dt, .2, 1.)
        a, b, d = at(0, 0.), at(50, 0.), at(50, 500.)
        sketch(im, [([a, (a[0] + (b[0] - a[0]) * q, a[1])], ivory, 7)] + ([([b, (b[0], b[1] + (d[1] - b[1]) * ramp(dt, 1., 1.8))], GREEN, 7)] if q >= 1 else []))
    near = graph(im, (1180, 200, 1860, 860), [(STRAIGHT, GOLD)], None, 240., 270., 24, 27, (24, 25, 26, 27), keys=()) if j else None
    if j:
        tx(im, (1520, 130), '한 프레임에  10 cm', 50, GOLD, 'mm')
        a, b, d = near(25, 250.), near(26, 250.), near(26, 260.)
        q = ramp(dt, .2, .8) if j == 1 else 1
        sketch(im, [([a, (a[0] + (b[0] - a[0]) * min(1, q * 2), a[1])], ivory, 6)] + ([([b, (b[0], b[1] + (d[1] - b[1]) * (q * 2 - 1))], GREEN, 6)] if q > .5 else []))
        tx(im, ((a[0] + b[0]) / 2, a[1] + 34), '1프레임', 32, ivory, 'mm')
        tx(im, (b[0] + 18, (b[1] + d[1]) / 2), '10', 38, GREEN)
        x, y = at(25.5, 255.)
        ring(im, x, y, 26, ivory, 4)
    for step, f in ((2, 25), (3, 26)):
        if j >= step:
            x, y = near(f, 10. * f)
            circle(im, x, y, 14, GOLD, ivory, 4)
            plate(im, x - 40, y - 62, str(10 * f), GOLD, 42)


def trail(im, t, starts, j, dt):
    n = at_time(t, 0, 499)
    at = film(im, '5.1-marks', n)
    for step, y, color, way in ((1, 285., GOLD, STRAIGHT), (2, -55., BLUE, AUTO)):
        if j == step or j == 3:
            pts = [way(5 * k) for k in range(11)]
            for k, (a, b) in enumerate(zip(pts, pts[1:])):
                if (j == 3 or dt > .06 * k) and n > 10 * k + 10:
                    p, q = at((a, y + 34, 2.)), at((b, y + 34, 2.))
                    sketch(im, [([(p[0] + 3, p[1]), (q[0] - 3, q[1])], color, 7)] + [([(x, y_ - 13), (x, y_ + 13)], color, 5) for x, y_ in (p, q)])
    if n > 110:
        for text, y, color in (('선형', 160., GOLD), ('자동', -190., BLUE)):
            plate(im, *(q + d for q, d in zip(at((-120., y, 100.)), (-90, 0))), text, color, 44)
    if j == 3:
        a = at((455., -55., 2.))
        ring(im, a[0], a[1], 78, RED, 6)
        plate(im, a[0] + 330, a[1], '촘촘하면 느리다', RED, 46)


def slope(im, t, starts, j, dt):
    if j == 0:
        f = c.frame(running(t, length=400))
    elif j == 1:
        f = 21. + 5 * min(1., dt / 1.5) if dt < 1.5 else 42. + 4 * min(1., (dt - 1.5) / 1.5)
    else:
        f = min(50., 46. + dt * 6)
    at, plot, v = duet(im, '5.1-one', min(399, round(2 * f)), [(AUTO, BLUE)], f)
    m = rate_of(AUTO, f) if 0 < f < 100 else 0.
    if abs(f - 50) < .01:
        m = 0.
    a, b = plot(f - 13, AUTO(f) - 13 * m), plot(f + 13, AUTO(f) + 13 * m)
    sketch(im, [([a, b], GOLD, 8)], (PLOT[0] + 8, PLOT[1] + 8, PLOT[2] - 8, PLOT[3] - 8))
    dart(im, at, v['Cube']['loc'][0], 0., m, GOLD)
    if j:
        text = '멈춘 순간' if j == 2 else '가파르다   빠르다' if dt < 1.5 else '완만하다   느리다'
        plate(im, 1530, 640, text, GOLD, 46)


def handles(im, t, starts, j, dt):
    q = 0. if j == 0 else ramp(dt, .3, 1.2) if j == 1 else ramp(dt, .4, 1.6) if j == 2 else 1.
    first, last = (25 * q, 0.) if j == 1 else (25., 25 * q) if j == 2 else (25 * q, 25 * q)
    how = [(0., first), (0., 0.), (-last, 0.)]
    way = functools.partial(c.at, how=how)
    n = running(t, starts[3]) if j == 3 else 0
    at, plot, v = duet(im, '5.1-steep', n, [(way, BLUE)], c.frame(n) if j == 3 else None, bright=(0, 2) if j == 2 else ())
    for frame, value, m, sides in ((0, 0., first, (1,)), (50, 500., 0., (-1, 1)), (100, 0., -last, (-1,))):
        for s in sides:
            d = 13 / math.hypot(1, abs(m) / 9)
            a, b = plot(frame, value), plot(frame + s * d, value + s * d * m)
            sketch(im, [([a, b], ivory, 5)])
            circle(im, *b, 12, GOLD if j < 3 else ivory, ivory, 3)
            if j == 1 and frame == 0:
                base.pointer(im, b)
    if j == 0:
        plate(im, plot(50, 500.)[0], plot(50, 500.)[1] + 110, '손잡이', GOLD, 46)
    if j == 3:
        a, b = plot(33, 470.), plot(67, 470.)
        sketch(im, [([a, b], GOLD, 8)] + [([(x, y - 16), (x, y + 16)], GOLD, 6) for x, y in (a, b)])
        plate(im, (a[0] + b[0]) / 2, a[1] + 90, '반환점 가까이', GOLD, 42)


def beyond(im, t, starts, j, dt):
    n = running(t, length=400)
    f = c.frame(n)
    way = functools.partial(c.at, how=c.OVER)
    at, plot, v = duet(im, '5.1-over', n, [(way, BLUE)] + ([(AUTO, FADED, 5)] if j == 3 else []), f, high=600.)
    a, b = plot(0, 500.), plot(100, 500.)
    sketch(im, [([a, b], RED, 5)])
    if j < 3:
        sketch(im, [([plot(k, way(k)) for k in np.linspace(50, 69, 41)], RED, 13)])
    over_ = v['Cube']['loc'][0] > 501
    tell(im, at, v, color=RED if over_ else ivory)
    if j >= 2:
        plate(im, *at((552., 260., 0.)), '500', RED, 46)


def range_end(im, t, starts, j, dt):
    """Where playing starts and ends, with the numbers of the lesson: keys at 0, 50 and 100, the red line at 101."""
    rect = (60, 50, 1860, 50 + 76 + 84 * 2 + 10)
    f = (t * 30) % 101 if j < 2 else 100.
    at, r = timeline(im, rect, [(0, 'Cube', ivory, ()), (1, '위치  X', RED, (0, 50, 100))], f, row=84, split=.2)
    window(im, (60, 420, 720, 880), '5.1-one', min(200, round(2 * f)))
    for step, k, text, color in ((0, 0, '여기서 시작', GREEN), (1, 101, '이 앞에서 끝', RED)):
        if j == step:
            base.marker(im, (round(at(k)) - 16, rect[1] + 60, round(at(k)) + 16, rect[3] - 10), color)
            plate(im, at(k), rect[3] + 64, text, color, 42)
    if j < 2:
        return
    x0, y0, x1, y1 = near = (760, 420, 1880, 880)
    top, mid = y0 + 76, y0 + 76 + (y1 - y0 - 76) / 2
    close = lambda k: x0 + 60 + (k - 96.5) / 7. * (x1 - x0 - 120)

    def inset(im):
        sketch(im, [(seg, GOLD, 3) for a, b in (((at(97), rect[3]), (x0, y0)), ((at(103), rect[3]), (x1, y0))) for seg in dashes(a, b, 9)])
        box(im, near, BACK, 10, GOLD, 3)
        box(im, (x0 + 4, top, round(close(101)), y1 - 4), '#1F2B2C', 1)
        for k in range(97, 104):
            ln(im, [(close(k), top - 14), (close(k), y1 - 6)], GRID, 2)
            if k != 100:
                tx(im, (close(k), y0 + 36), str(k), 36 if k == 101 else 30, ivory if k == 101 else SUB, 'mm')
        ln(im, [(x0 + 4, top), (x1 - 4, top)], LINE, 3)
        ln(im, [(x0 + 4, mid), (close(100), mid)], '#5B4A48', 5)
        ln(im, [(close(101), top - 8), (close(101), y1 - 6)], '#D8434A', 8)
        ln(im, [(close(100), top - 20), (close(100), y1 - 6)], ivory, 4)
        box(im, (close(100) - 44, y0 + 12, close(100) + 44, y0 + 60), HEAD, 6)
        tx(im, (close(100), y0 + 35), '100', 32, ivory, 'mm')
        circle(im, close(100), mid, 22, KEY, ivory, 4)
    fade(im, ramp(dt, .1, .5) if j == 2 else 1, inset)
    base.marker(im, (round(at(97)), rect[1] + 60, round(at(103)), rect[3] - 10))
    if j == 2 and dt > .5 or j == 3:
        ring(im, close(100), mid, 42, GOLD)
        plate(im, close(100) - 270, mid + 96, '마지막 키  100', GOLD, 42)
    if j == 3:
        base.marker(im, (round(close(101)) - 20, top + 4, round(close(101)) + 20, y1 - 12), RED)
        plate(im, close(101) + 210, mid - 96, '빨간 선  101', RED, 42)


# --- 36-45: at play, and rotation --------------------------------------------------------------------------------------------------

def nothing_moves(im, t, starts, j, dt):
    film(im, '5.1-rest', 0)
    plate(im, 960, 90, f'▶  플레이     {min(9.9, t):.1f}초', GREEN if j < 2 else SUB, 48)
    if j == 1:
        plate(im, *(q for q in at_rest(230.)), '그대로', ivory, 46)
    if j >= 2:
        at = paste_at(im, '5.1-14', 60, 720, 3.9)
        corners(im, at, (BUTTONS['play'] - 14, 1, BUTTONS['play'] + 14, 28))
        plate(im, 961, 650, '시퀀서의 재생  =  미리 보기', GOLD, 46)


def at_rest(z):
    x, y = seen(states_of('5.1-rest')[0], (0., 0., z))
    return x, y - 83


def rates(im, t, starts, j, dt):
    n = running(t, length=800)
    at, v = film(im, '5.1-rate', n), states_of('5.1-rate')[n]['values']
    tell(im, at, v, 'Two', '재생 속도  2', GREEN, 215.)
    tell(im, at, v, 'One', '재생 속도  1', '#FF8FD0', 20.)
    if j >= 1:
        plate(im, *at((552., 420., 0.)), 'X  500', RED, 46)
    if j == 3:
        plate(im, 420, 90, '한 번 왕복     3.3초', '#FF8FD0', 42)
        plate(im, 1060, 90, '한 번 왕복     1.7초', GREEN, 42)


def offsets(im, t, starts, j, dt):
    n = running(t, length=600)
    at, v = film(im, '5.1-steps', n), states_of('5.1-steps')[n]['values']
    if j == 0:
        f = paste_at(im, '5.1-31', 60, 60, 2.2, (0, 108, 440, 168))
        corners(im, f, (12, 137, 426, 161))
    else:
        for k, text in enumerate(('0초', '1.1초', '2.2초')):
            x, y, z = v[f'Step_{k}']['loc']
            fade(im, 1 if j > 1 else ramp(dt, .3 * k, .3 * k + .3), lambda im: plate(im, *at((x, y, z + 52.)), text, (GOLD, '#FF8FD0', BLUE)[k], 44))


def roll_keys(im, t, starts, j, dt):
    if j in (1, 2):
        window(im, (1010, 250, 1780, 640), '5.1-spin', 0)
        o = dialog(140, 250, 760, '콘텐츠 드로어', [('MyMap2', 'item'), ('MyLevelSequence1', 'item')], mark=1 if j == 2 else None)
        fade(im, ramp(dt, .1, .4) if j == 1 else 1, lambda im: draw_dialog(im, o))
        if j == 2:
            base.pointer(im, (700, 250 + 78 + 74 + 50))
            plate(im, 520, 250 + 78 + 74 * 2 + 90, '더블 클릭  →  시퀀서가 다시 열린다', GOLD, 40)
        return
    first, j = starts[5], max(0, j - 2)
    keys = () if j == 0 else (0,) if j == 1 and dt < 1.4 else (0, 100)
    line, r = timeline(im, (60, 80, 1090, 80 + 76 + 70 * 4 + 8), [(0, '회전', ivory, ()), (1, '롤', GREEN, keys if not (j == 1 and dt < .7) else ()), (1, '피치', SUB, ()), (1, '요', SUB, ())], None, row=70, split=.34, lit=1 if j else None)
    q = ramp(dt, .3, 1.) if j == 3 else 0.
    way = lambda f: c.at(f, c.TURN, 'auto') * (1 - q) + TURN(f) * q
    plot = graph(im, PLOT, [(way, GREEN)] if len(keys) > 1 and (j > 1 or dt > 1.4) else [], None, 0., 180., keys=[p for p in c.TURN if p[0] in keys] if j > 1 or dt > .7 else [], name='롤', unit='°')
    if j == 2:
        for p, text in zip(c.TURN, ('0°', '180°')):
            x, y = plot(*p)
            ring(im, x, y, 34)
            plate(im, x + (70 if p[0] == 0 else -110), y - (60 if p[0] == 0 else -20), text, GOLD, 44)
    if j == 3:
        plate(im, *(v + d for v, d in zip(plot(50, 90.), (-120, -90))), '선형' if q > .5 else '자동', GREEN, 44)
        spot = paste_at(im, '5.1-22', 1470, 128, 2., (1076, 36, 1228, 74))
        if q > .5:
            (ax, ay), (bx, by) = spot(1084, 42), spot(1204, 68)
            box(im, (ax, ay, bx, by), '#2B2B2B', 1)
            tx(im, ((ax + bx) / 2, (ay + by) / 2), '선형', 30, ivory, 'mm')
        corners(im, spot, MODE)
    n = 0 if j < 3 else running(t, first)
    window(im, (190, 480, 960, 870), '5.1-spin', n)


def arc(at, x, roll, turn, r=112., n=24):
    """Points of an arc around the X axis, in the direction in which Roll turns the top of the cube."""
    return [at((x, r * math.sin(math.radians(roll + turn * k / n)), 100. + r * math.cos(math.radians(roll + turn * k / n)))) for k in range(n + 1)]


def spinning(im, t, starts, j, dt):
    n = min(100, 20 + round(t * 60)) if j == 0 else 100 if j == 1 else min(399, 100 + round(dt * 60))
    if j == 1:
        n = min(n, 100)
    at, v = film(im, '5.1-spin', n), states_of('5.1-spin')[n]['values']
    x, roll = v['Cube']['loc'][0], v['Cube']['rot'][2]
    ways = ((110., GREEN),) if j != 1 else ((110., GREEN), (-110., RED))
    for turn, color in ways:
        pts = arc(at, x, roll, turn)
        sketch(im, [(pts[:-1], color, 9)])
        base.shaft(im, pts[-5], pts[-1], color, 1, 9)
    if j == 1:
        plate(im, *at((x, 0., 320.)), '거꾸로 돌까?', GOLD, 48)
    if j == 2:
        plate(im, *at((x, 0., 320.)), f'롤  {roll:.0f}°', GREEN, 46)


def two_lines(im, t, starts, j, dt):
    n = running(t, length=400)
    f = c.frame(n)
    high = lambda k: TURN(k) * 500 / 180
    at, plot, v = duet(im, '5.1-spin', n, [(AUTO, BLUE, 12 if j == 1 else 7), (high, GREEN, 12 if j == 2 else 7)], f, keys=c.KEYS + ((100, 500.),), name='위치 X   와   롤')
    if j == 1:
        x, y = plot(50, 500.)
        ring(im, x, y, 40, BLUE)
        plate(im, plot(80, 0)[0] - 10, plot(0, 330.)[1], 'X는 내려온다', BLUE, 42)
    if j == 2:
        x, y = plot(50, 250.)
        ring(im, x, y, 40, GREEN)
        plate(im, x + 120, y + 74, '90°', GREEN, 46)
        plate(im, *(q + d for q, d in zip(plot(100, 500.), (-70, 70))), '180°', GREEN, 42)


def long_side(at, v, r=118.):
    """The Y axis of the cube, both ends, in the engine's order of rotations (yaw 0)."""
    pitch, _, roll = (math.radians(a) for a in v['rot'])
    way = (math.sin(roll) * math.sin(pitch), math.cos(roll), -math.sin(roll) * math.cos(pitch))
    return [at(tuple(p + s * r * w for p, w in zip(v['loc'], way))) for s in (-1, 1)]


def both(im, t, starts, j, dt):
    take, n = ('5.1-spin', 400 + running(t, length=400)) if j < 2 else ('5.1-long', running(t, starts[2], length=400))
    at, v = film(im, take, n), states_of(take)[n]['values']
    if j == 0:
        plate(im, 960, 90, f"롤  {v['Cube']['rot'][2]:.0f}°     피치  {v['Cube']['rot'][0]:.0f}°", GREEN, 48)
    if j >= 2:
        plate(im, 960, 90, '스케일  Y  1.5', GOLD, 48)
    if j == 3:
        a, b = long_side(at, v['Cube'])
        sketch(im, [([a, b], GOLD, 9)])
        for p in (a, b):
            circle(im, *p, 13, GOLD, ivory, 3)


# --- 47-50 -------------------------------------------------------------------------------------------------------------------------

CRASH = functools.partial(c.at, keys=c.CRASH, how=c.CRASHING)


def riddle(im, t, starts, j, dt):
    n = running(t, starts[1]) if j else 0
    f = min(50., n / 2)
    at, plot, v = duet(im, '5.1-wall', n, [], f if j else None, last=50, across=(0, 10, 20, 30, 40, 50), keys=c.CRASH)
    if j == 3:
        plate(im, 1540, 460, '어떤 선?', GOLD, 56)
    if j in (1, 2):
        dart(im, at, v['Cube']['loc'][0], 0., rate_of(CRASH, f) if f < 50 else 0., GOLD)


def answer(im, t, starts, j, dt):
    n = running(t)
    f = min(50., n / 2)
    lines = [(CRASH, BLUE)] + ([(STRAIGHT, FADED, 5)] if j == 2 else [])
    at, plot, v = duet(im, '5.1-wall', n, lines, f, last=50, across=(0, 10, 20, 30, 40, 50), keys=c.CRASH, bright=(0, 1) if j == 1 else ())
    dart(im, at, v['Cube']['loc'][0], 0., rate_of(CRASH, f) if f < 50 else 0., GOLD)
    if j == 0:
        sketch(im, [([plot(k, CRASH(k)) for k in np.linspace(0, 14, 21)], GREEN, 13)])
        plate(im, plot(13, 0)[0], plot(0, 90.)[1], '눕는다', GREEN, 42)
        if dt > .9:
            sketch(im, [([plot(k, CRASH(k)) for k in np.linspace(38, 50, 21)], GOLD, 13)])
            plate(im, plot(32, 0)[0], plot(0, 440.)[1], '가파르다', GOLD, 42)
    if j == 1:
        for p in c.CRASH:
            ring(im, *plot(*p), 36)


def same_keys(im, t, starts, j, dt):
    n = running(t, length=800)
    f = c.frame(n)
    at, plot, v = duet(im, '5.1-two', n, [(AUTO, BLUE), (STRAIGHT, GOLD)] if j else [], f, bright=(0, 1, 2) if j == 0 else ())
    if j == 0:
        for p in c.KEYS:
            ring(im, *plot(*p), 34)
    if j == 2:
        q = 100 * ramp(dt, .2, 1.4)
        sketch(im, [([plot(k, AUTO(k)), plot(k, STRAIGHT(k))], '#9FD8C8', 4) for k in range(3, 100, 3) if k <= q and abs(AUTO(k) - STRAIGHT(k)) > 4])
        plate(im, 1505, 690, '키 사이', '#9FD8C8', 44)
    if j:
        tell(im, at, v, 'Auto', '자동', BLUE, 215.)
        tell(im, at, v, 'Linear', '선형', GOLD, 20.)


def who_moved(im, t, starts, j, dt):
    if j < 2:
        film(im, '5.1-riddle', at_time(t - starts[1], 0, 299) if j else 0)
        return
    n = min(299, max(0, round(dt * 60 - 12)))
    two(im, ('5.1-riddle', n), ('5.1-riddle', 300 + n), ('큐브가 움직였다?', '카메라가 움직였다?'), (0, 1))


# -----------------------------------------------------------------------------------------------------------------------------------

LIST = [('MyMap2', 'text'), ('Cube', 'item'), ('Floor', 'item'), ('MyLevelSequence1', 'item'), ('PlayerStart', 'item')]
X_IS = values(1330, 70, 'Cube', [('위치 X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}"), ('위치 Y', '0'), ('위치 Z', lambda s: f"{s['values']['Cube']['loc'][2]:.0f}")], 520)
PLAYBACK = dict(pic='5.1-31')
MOBILITY = dialog(1100, 90, 740, 'Cube     모빌리티', [], tabs=(('스태틱', '스테이셔너리', '무버블'), '무버블'), mark='tab')
GRAPH_3, FROM_3 = (330, 30, 1550, 670), '3.3 화면'
PINK_NOTE = [chip(330, 730, '내 큐브에는 3장의 원 무늬가 보인다', 'gold', .3, 30, True), chip(330, 804, '화면의 한 가지 분홍은 5.2에서 만든다', 'white', .9, 30, True)]


def B(board, **more):
    return dict(board=functools.partial(board, **more) if more else board, every=1)


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

def follow(take, n):
    """Where the body stands across the picture, for a window that goes along with it."""
    v = states_of(take)[n]['values']['Character']['loc']
    return min(.95, max(.05, seen(states_of(take)[n], (v[0], v[1], 90.))[0] / W))


def kinds(im, t, starts, j, dt):
    left, right = (60, 170, 930, 740), (990, 170, 1860, 740)
    on = 0 if j in (1, 2, 3) else 1 if j >= 4 else None

    def sheet(im):
        n = running(t)
        window(im, left, '5.1-one', n, .5, GOLD if on == 0 else LINE)
        tx(im, (495, 110), '시퀀서', 54, GOLD if on == 0 else ivory, 'mm')
        if j >= 2:
            timeline(im, (100, 540, 890, 720), [(0, '위치 X', RED, (0, 50, 100))], c.frame(n), split=.24, row=60, across=(0, 50, 100), band=False)
        tx(im, (495, 806), '시간표대로, 늘 똑같이', 44, ivory if j >= 3 else INK, 'mm') if j >= 3 else None
    if j >= 1:
        fade(im, 1 if j > 1 else ramp(dt, .1, .5), sheet)

    def choose(im):
        moving = j >= 5 and int((t - starts[min(5, len(starts) - 1)]) / 1.6) % 2 == 1
        take = '5.3-walk' if moving else '5.3-wait'
        n = 130 + round(t * 60) % 200 if moving else round(t * 60) % 110
        window(im, right, take, n, follow(take, n), GOLD if on == 1 else LINE)
        tx(im, (1425, 110), '애니메이션 블루프린트', 54, GOLD if on == 1 else ivory, 'mm')
        if j >= 5:
            tx(im, (1425, 806), '움직이는 중  →  걷기' if moving else '멈춰 있다  →  서 있기', 44, GREEN if moving else ivory, 'mm')
    if j >= 4:
        fade(im, 1 if j > 4 else ramp(dt, .1, .5), choose)
    if j == 0:
        tx(im, (960, 380), '움직임을 만드는 방법', 64, SUB, 'mm')
        tx(im, (960, 500), '두 가지', 110, GOLD, 'mm')


def later(im, t, starts, j, dt):
    if j == 0:
        q = ramp(dt, 1.2, 2.2)
        q = q * q * (3 - 2 * q)
        keys = ((0, 0.), (50 + 25 * q, 500.), (100, 0.))
        at, plot, v = duet(im, '5.1-late', 0, [(functools.partial(c.at, keys=keys, how='linear'), GOLD)], None, keys=keys, bright=(1,))
        return
    way = functools.partial(c.at, keys=c.LATE, how='linear')
    n = running(t, starts[1], length=400)
    f = c.frame(n)
    at, plot, v = duet(im, '5.1-late', n, [(way, GOLD)], f, keys=c.LATE, bright=(1,))
    if j in (1, 2):
        going = f < 75
        plate(im, *plot(30 if going else 84, 250 if going else 330), '천천히' if going else '3배 빠르게', ivory if going else RED, 42)
        dart(im, at, v['Cube']['loc'][0], 0., rate_of(way, f), GOLD if going else RED)
    if j == 3:
        x, y = plot(75, 500)
        plate(im, x - 40, y - 56, '500', GREEN, 42)
    if j >= 4:
        x, y = plot(75, 500)
        if j == 4:
            base.shaft(im, (x - 110, y + 60), (x - 14, y + 60), GOLD, 1, 9)
            plate(im, x - 170, y + 130, '옆으로: 언제', GOLD, 40)
        else:
            base.shaft(im, (x - 60, y + 170), (x - 60, y + 40), GREEN, 1, 9)
            plate(im, x - 170, y + 240, '위아래로: 어디에', GREEN, 40)


HIGH_ = functools.partial(c.at, keys=c.RISE)


BALL_LIST = [('Cube', 'item'), ('Floor', 'item'), ('MyLevelSequence1', 'item'), ('Sphere', 'item')]


def up_down(im, t, starts, j, dt):
    if j == 1:
        draw_dialog(im, dialog(60, 130, 560, '아웃라이너    MyMap2', BALL_LIST, mark=3))
        here = (330, 130 + 78 + 74 * 3 + 37)
        plate(im, 340, 130 + 78 + 74 * 4 + 90, '구  =  Sphere', ivory, 40)
        q = ramp(dt, .4, 1.5)
        rows_ = [(0, 'Cube', ivory, ()), (1, '트랜스폼', SUB, (0, 50, 100))] + ([(0, 'Sphere', ivory, ()), (1, '트랜스폼', SUB, ())] if q >= 1 else [])
        timeline(im, (700, 130, 1860, 800), rows_, 0, lit=2 if q >= 1 else None, split=.36)
        if 0 < q < 1:
            x, y = here[0] + (900 - here[0]) * q, here[1] + (372 - here[1]) * q
            plate(im, x, y, 'Sphere', GOLD, 38)
            base.pointer(im, (x + 40, y + 24))
        if q >= 1:
            plate(im, 1280, 620, '큐브 아래에 줄이 생긴다', GOLD, 44)
        return
    first, j = starts[5], j - 1 if j else 0
    more = dict(name='위치 Z', low=0., high=350., keys=c.RISE)
    if j < 2:
        at, plot, v = duet(im, '5.1-ball', 0, [], None, **{**more, 'keys': ()})
        if j == 1:
            a, b = at((250., 0., 110.)), at((250., 0., 310.))
            base.shaft(im, a, b, BLUE, ramp(dt, .2, .8), 10)
            plate(im, b[0] + 130, b[1] + 40, '위치  Z', BLUE, 44)
        else:
            plate(im, *at((250., 0., 190.)), '구', ivory, 46)
        return
    if j < 4:
        shown = c.RISE[:2] if j == 2 else c.RISE
        at, plot, v = duet(im, '5.1-ball', 0, [(HIGH_, BLUE, 7, 50 if j == 2 else 100 if dt > .5 else 50)], None, **{**more, 'keys': shown})
        for f, z in shown:
            x, y = plot(f, z)
            plate(im, x + (56 if f < 100 else -60), y - 48, f'{z:.0f}', BLUE, 38)
        return
    n = running(t, first, length=400)
    at, plot, v = duet(im, '5.1-ball', n, [(HIGH_, BLUE)], c.frame(n), **more)
    if j == 5:
        a, b = at((420., 0., 0.)), at((420., 0., v['Ball']['loc'][2]))
        sketch(im, [([a, b], BLUE, 9)])
        x, y = plot(c.frame(n), 0)
        sketch(im, [([(x, y), (x, plot(c.frame(n), v['Ball']['loc'][2])[1])], BLUE, 9)])


def pressed(im, t, starts, j, dt):
    top, low = (1130, 60, 1880, 455), (1130, 475, 1880, 870)
    plain = j == 0
    n = running(t, starts[0], length=400) if plain else 400 if j in (1, 2, 3, 4, 5) else running(t, starts[6], 400, 400)
    f = c.frame(n)
    held = {1: 0., 2: 15. * ramp(dt, .2, .9), 3: 15. + 70. * ramp(dt, .2, .9), 4: 85. + 15. * ramp(dt, .2, .9), 5: 100. - 50. * ramp(dt, .2, .9)}.get(j)
    if held is not None:
        n, f = 400 + round(2 * held), held
    at = window(im, FILM, '5.1-ball', n, .5)
    show = f if j != 1 else None
    a = graph(im, top, [(HIGH_ if plain else lambda k: c.at(k, c.JUMP, c.LEVEL), BLUE)], show, name='위치 Z', low=0., high=350., keys=c.RISE if plain else c.JUMP, bright=() if plain else (1,), ticks=[(0, '0'), (150, '150'), (300, '300')])
    if not plain:
        b = graph(im, low, [(lambda k: 100 * c.at(k, c.FLAT, c.LEVEL), GREEN)], show, name='스케일 Z', low=50., high=120., keys=[(k, 100 * v) for k, v in c.FLAT], bright=(1,), ticks=[(50, '0.5'), (70, '0.7'), (100, '1.0')])
    if j in (1, 2):
        x, y = a(15, 35)
        plate(im, x + 90, y - 60, 'Z  35', BLUE, 38)
        if j == 2:
            x, y = b(15, 70)
            plate(im, x + 130, y - 10, '0.7', GREEN, 38)
    if j == 3:
        x, y = a(85, 35)
        plate(im, x - 90, y - 60, 'Z  35', BLUE, 38)
        x, y = b(85, 70)
        plate(im, x - 130, y - 10, '0.7', GREEN, 38)
    if j in (4, 5):
        for k, v, dx in ((0, '1', 60), (100, '1', -60)) + (((50, '1.1', 0),) if j == 5 else ()):
            x, y = b(k, 100 if v == '1' else 110)
            plate(im, x + dx, y - 44, v, GREEN, 38)
    if j == 7 and 2 < f < 22:
        plate(im, *at((250., 0., 170.)), '꾹', GOLD, 52)
    if j == 9:
        plate(im, 560, 180, '위치 키 다섯 개  +  스케일 키 다섯 개', GOLD, 40)


def together(im, t, starts, j, dt):
    n = running(t)
    window(im, (405, 30, 1515, 560), '5.1-pair', n, .5)
    rows_ = [(0, 'Cube     위치 X', PINK_, (0, 50, 100)), (0, '구 (Sphere)     위치 Z', GOLD, (0, 15, 50, 85, 100))]
    timeline(im, (60, 600, 1860, 600 + 76 + 70 * 2 + 10), rows_, c.frame(n), row=70, split=.24, lit=1 if j == 1 else None)


PINK_ = '#F067C6'


def usage(im, t, starts, j, dt):
    n = round(t * 60) % 720
    at, v = film(im, '5.1-uses', n), states_of('5.1-uses')[n]['values']
    for k, (who, text, color, up, step) in enumerate((('Step', '발판', PINK_, 120., 1), ('Lift', '엘리베이터', BLUE, 130., 1), ('Coin', '동전', GOLD, 130., 2))):
        if j >= step and (j != 1 or k == 0 or dt > .9):
            x, y, z = v[who]['loc']
            p = at((x, y, z + up))
            plate(im, p[0], p[1], text, color, 44)
    if j == 3:
        plate(im, 960, 850, '키 몇 개로', ivory, 48)


def elevator_home(im, t, starts, j, dt):
    way = functools.partial(c.at, keys=c.LIFT, how='linear')
    n = running(t, starts[1] if j else 0., length=720) if j else 0
    f = c.frame(n, length=180)
    at = window(im, FILM, '5.1-elevator', n, .5)
    if j == 0:
        tx(im, (1505, 360), '오늘의 과제', 76, GOLD, 'mm')
        tx(im, (1505, 480), '엘리베이터', 64, ivory, 'mm')
        return
    plot = graph(im, PLOT, [(way, BLUE)] if j >= 4 else [], f if j >= 4 else None, name='위치 Z', low=0., high=350., last=180, across=(0, 30, 90, 120, 180), keys=(), ticks=[(0, '아래층'), (300, '위층')])
    for step, (a, b, y, text) in ((1, (0, 30, 40, '1초')), (1, (30, 90, 150, '2초')), (2, (90, 120, 330, '1초')), (3, (120, 180, 150, '2초'))):
        if j >= step:
            x = (plot(a, y)[0] + plot(b, y)[0]) / 2
            plate(im, x + (10 if text == '2초' else 0), plot(a, y)[1] - (6 if text == '1초' else 0), text, GOLD if step == min(j, 3) else ivory, 34)
    if j == 5:
        for a, b, z in ((0, 30, 0.), (90, 120, 300.)):
            for k in (a, b):
                x, y = plot(k, z)
                diamond(im, x, y, 20, GOLD)
        plate(im, 1505, 850, '같은 값의 키 두 개', GOLD, 42)


ORDER = [
('5.1 시퀀서로 움직이기', [dict(**B(hook), steps=[S(0, '똑같은 큐브 두 개'), S(1, '함께 출발해서 함께 돌아온다'), S(2, '하나는 튕기듯'), S(3, '하나는 부드럽게'), S(4, '무엇이 다를까?')]), dict(board=today, steps=[S(0, '5.1 시퀀서로 움직이기'), S(1, '큐브 움직이기'), S(2, '돌아서는 느낌 바꾸기'), S(3, '빙글빙글 돌리기')]), dict(**B(photos), steps=[S(0, '사진 세 장'), S(1, '출발점, 5미터 앞, 출발점'), S(2, '어디까지 갔는지는 보인다'), S(3, '얼마나 빨랐을까?')]), dict(**B(photos, second=True), steps=[S(0, '사진만으로는 알 수 없다'), S(1, '찍은 시각이 없다'), S(2, '언제, 어디에'), S(3, '키 (Key)', '언제, 어디에 있는지 적은 한 쌍')]), dict(**B(filled), steps=[S(0, '키와 키 사이는 언리얼이'), S(1, '보간 (Interpolation)', '키 사이를 채우기'), S(2, '적어 준 키는 세 개뿐')]), dict(board=tools_of_time, steps=[S(0, '시퀀서', 'Sequencer'), S(1, '나이아가라: 입자의 크기'), S(2, '시퀀서: 큐브의 위치')]),
    dict(**B(kinds), steps=[S(0, '움직임을 만드는 방법', ''), S(1, '두 가지', ''), S(2, '시퀀서', 'Sequencer'), S(3, '늘 그대로', '시간표대로'), S(4, '애니메이션 블루프린트', 'Animation Blueprint'), S(5, '상황을 보고 고른다', ''), S(6, '5장 끝에서', '')])]),
('무대와 대본', [[S(0, '새 레벨에서 Basic', 'File  →  New Level', (282, 50, 408, 242), pic='4.3-02', over=[frame((434, 517, 517, 543), at=1.4)]), S(1, 'MyMap2로 저장', 'Ctrl + S', pic=('5.1-near', 90, 91), over=[dialog(1060, 90, 800, '다른 이름으로 레벨 저장', [('MyMap2', 'item')], button='저장', mark=0)]),
        S(2, '추가  →  셰이프  →  큐브', 'Shapes  →  Cube', CUBE_ROW, pic='2.1-04', view=MENU, over=[frame(SHAPE)])], [S(0, 'X와 Y는 0', pic=('5.1-x', 0, 60), over=[X_IS]), S(1, 'Z는 100', '1미터 위', pic=('5.1-x', 20, 89), over=[X_IS]), S(2, '바닥에 붙여 놓으면', pic=('5.1-low', 0, 179)),
        S(3, '모서리가 바닥을 뚫는다', pic=('5.1-low', 45, 110)), S(3, '1미터 위에서는 괜찮다', late=1.5, pic=('5.1-low', 180, 359))], [S(0, '모빌리티  →  무버블', 'Movable', pic='5.1-04', over=[MOBILITY], kind=REMADE), S(1, '움직일 물건이라는 뜻', pic='5.1-04', over=[MOBILITY], kind=REMADE),
        S(2, '3장에서 만든 머티리얼', 'MakeFloat4', pic='3.3-38', view=GRAPH_3, over=[frame((884, 319, 1011, 465), at=.3), chip(300, 70, '3.3에서 만든 그래프', 'white', screen=True)], kind=FROM_3),
        S(3, '원 무늬를 그린 머티리얼', 'RadialGradientExponential  →  MakeFloat4', pic='3.3-38', view=GRAPH_3, over=[frame((884, 319, 1011, 465), at=-1), frame((384, 303, 703, 478), 'blue', .1), chip(300, 70, '3.3에서 만든 그래프', 'white', -1, screen=True)], kind=FROM_3),
        S(3, '큐브에 입혀 두기', late=1.4, pic='5.1-05', over=PINK_NOTE), S(4, '다음 시간에 이 색을 바꾼다', '5.2', pic='5.1-05', over=[dict(o, at=-1) for o in PINK_NOTE])], [S(0, '큐브를 고르고 F', pic=('5.1-near', 0, 30), over=[key(1700, 780, 'F', .8)]), S(1, '화면 가운데로 온다', pic=('5.1-near', 30, 89), over=[key(1700, 780, 'F')]), S(2, '조금 물러나기', pic=('5.1-near', 240, 359)),
         S(3, '너무 가까우면 화면 밖으로', pic=('5.1-near', 90, 239))], [S(0, 'X에 500', pic=('5.1-x', 0, 89), over=[X_IS]), S(1, '5미터 앞', pic=('5.1-x', 90, 239), over=[X_IS, trace(lambda s: [([(0, 150, 2), (500, 150, 2)], 'gold', 7), ([(0, 125, 2), (0, 175, 2)], 'gold', 6), ([(500, 125, 2), (500, 175, 2)], 'gold', 6)], .3)]),
         S(2, '다시 0', pic=('5.1-x', 240, 359), over=[X_IS]), S(3, '이 두 자리를 오가기', pic=('5.1-one', 0, 399))], [S(0, '움직임을 적을 곳', pic='5.1-06'), S(1, '시네마틱', 'Cinematics', (128, 8, 172, 38), pic='5.1-06'), S(2, '레벨 시퀀스 추가', 'Add Level Sequence', (127, 69, 364, 88), pic='5.1-06'),
         S(3, 'MyLevelSequence1', '저장할 이름', (64, 355, 360, 379), pic='5.1-07', view=(0, 200, 700, 386), over=[field((68, 359, 988, 375), 'MyLevelSequence1')], kind=REMADE)], dict(**B(stage), steps=[S(0, '레벨: 바닥, 빛, 큐브'), S(1, '시퀀스: 무엇을 언제'), S(2, '무대와 대본')]), [S(0, '시퀀서 창', 'Sequencer', pic='5.1-08'), S(1, '왼쪽은 물건, 오른쪽은 시간', pic='5.1-08', over=[frame((4, 88, 416, 270)), frame((426, 64, 1396, 270), at=1.2)]), S(2, '재생 헤드', 'Playhead', (494, 60, 522, 274), pic='5.1-08', view=(300, 40, 900, 306)),
         S(3, '지금 보고 있는 순간', focus=(494, 60, 522, 274), pic='5.1-08', view=(300, 40, 900, 306))], dict(**B(buttons), steps=[S(0, '재생 버튼'), S(1, '한 장씩 넘기는 버튼'), S(2, '목록이 비어 있다'), S(3, '재생 헤드만 움직인다')]), dict(**B(bind), steps=[S(0, '아웃라이너의 Cube'), S(1, '시퀀서 왼쪽에 끌어다 놓기'), S(2, '시퀀스와 큐브가 이어진다'), S(3, '이 레벨의 이 큐브')]), dict(**B(lost), steps=[S(0, '다른 레벨에서 열면'), S(1, '큐브를 찾지 못한다'), S(2, '아무것도 움직이지 않으면'), S(3, 'MyMap2가 열려 있는지')])]),
('키로 왕복하기', [dict(**B(unfold), steps=[S(0, 'Cube  →  트랜스폼', 'Transform'), S(1, '위치, 회전, 스케일', 'Location, Rotation, Scale'), S(2, '위치 펼치기'), S(3, 'X, Y, Z가 한 줄씩'), S(4, '채널 (Channel)', '값 하나가 바뀌는 한 줄')]), dict(**B(one_row), steps=[S(0, '위치의 X 한 줄'), S(1, 'Y와 Z는 그대로'), S(2, '같은 높이에서 곧게')]), dict(**B(frames), steps=[S(0, '시간은 프레임으로'), S(1, '30프레임이 1초', '30 fps'), S(2, '50프레임   약 1.7초'), S(3, '100프레임   약 3.3초')]), dict(**B(put_keys), steps=[S(0, '재생 헤드를 0에'), S(1, 'X 줄의 키 추가', 'Add Key'), S(2, '100프레임으로'), S(3, '값이 0인 키 하나 더')]), dict(**B(still), steps=[S(0, '재생해도 가만히'), S(1, '출발점 = 도착점'), S(2, '가운데에 들를 곳')]), dict(**B(open_editor), steps=[S(0, 'X 줄을 고른 채로'), S(1, '곡선 모양 버튼'), S(2, '커브 에디터', 'Curve Editor', kind='에디터 안내'), S(3, '왼쪽 목록에서도 위치의 X만', kind=REMADE), S(4, '선이 하나만 남는다', kind=REMADE), S(5, '가로는 시간, 세로는 값', kind=REMADE)]), dict(**B(ahead), steps=[S(0, '높이가 아니라 X의 값'), S(1, '선이 위로 올라가면'), S(2, '큐브는 앞으로')]), dict(**B(middle), steps=[S(0, '선을 오른쪽 클릭', '50프레임쯤'), S(1, '키 추가', 'Add Key'), S(2, '시간  50'), S(3, '값  500')]), dict(**B(lost_key), steps=[S(0, '키가 사라졌다?'), S(1, '보던 범위 밖으로'), S(2, 'F로 전체 맞추기', '또 찍지 않기')]), dict(**B(trip), steps=[S(0, '재생'), S(1, '5미터를 갔다가 돌아온다'), S(2, '우리가 적은 세 순간'), S(3, '나머지는 보간이')])]),
('키 사이 채우기', [dict(**B(smooth_turn), steps=[S(0, '자동', 'Auto'), S(1, '둥근 꼭대기'), S(2, '반환점에 가까울수록 느리게'), S(3, '돌아선 뒤에 다시 빠르게')]), dict(**B(straight), steps=[S(0, '키 세 개를 모두 고르기'), S(1, '커브 에디터 위쪽 오른편', kind='에디터 안내'), S(2, '큐빅(자동)이라고 적힌 버튼', 'Cubic (auto)', kind='에디터 안내'), S(3, '눌러서 선형 고르기', 'Linear', kind=REMADE), S(3, '곧은 선이 된다', '선형 (Linear)', late=1.7), S(4, '늘 같은 빠르기'), S(5, '갑자기 돌아선다')]), dict(**B(ten), steps=[S(0, '50프레임에 500센티미터'), S(1, '한 프레임에 10센티미터'), S(2, '25프레임에 250'), S(3, '26프레임에 260')]), dict(**B(trail), steps=[S(0, '다섯 프레임마다 표시'), S(1, '선형은 같은 간격'), S(2, '자동은 점점 촘촘하게'), S(3, '촘촘하면 느리다')]), dict(**B(slope), steps=[S(0, '그래프에서는 기울기'), S(1, '가파르면 빠르고, 완만하면 느리다'), S(2, '수평이면 멈춘 순간')]), dict(**B(handles), steps=[S(0, '키 양옆의 손잡이'), S(1, '기울기를 직접 고치기'), S(2, '첫 키와 끝 키를 세우면'), S(3, '반환점에 오래')]), dict(**B(beyond), steps=[S(0, '500보다 위로 올라가면'), S(1, '지나쳤다가 돌아온다'), S(2, '딱 멈춰야 한다면'), S(3, '500을 넘지 않게')]),
    dict(**B(later), steps=[S(0, '가운데 키를 75프레임으로', ''), S(1, '갈 때는 천천히', ''), S(2, '올 때는 세 배 빠르게', '75프레임  →  25프레임'), S(3, '반환점은 그대로 500', ''), S(4, '옆으로 옮기면', '때가 바뀐다'), S(5, '위아래로 옮기면', '자리가 바뀐다')]),
    dict(**B(range_end), steps=[S(0, '녹색 선에서 시작'), S(1, '빨간 선 앞에서 끝'), S(2, '마지막 키  100프레임'), S(3, '빨간 선  101')])]),
('플레이하면 움직이기', [dict(**B(nothing_moves), steps=[S(0, '레벨을 플레이하면'), S(1, '큐브는 가만히'), S(2, '시퀀서의 재생 버튼'), S(3, '만드는 동안의 미리 보기')]), [S(0, '아웃라이너', pic=('5.1-rest', 0, 119), over=[dialog(1160, 70, 680, '아웃라이너', LIST)]), S(1, 'MyLevelSequence1', pic=('5.1-rest', 0, 119), over=[dialog(1160, 70, 680, '아웃라이너', LIST, mark=3)]), S(2, '대본을 틀어 주는 액터', 'Level Sequence Actor', pic='5.1-09'),
         S(3, '자동 재생', 'Auto Play', (12, 28, 330, 52), **PLAYBACK, over=[field((298, 58, 362, 75), '루프 않음', '#2A2A2A')], kind=REMADE)], [S(0, '무한 루프', 'Loop Indefinitely', (12, 55, 385, 80), **PLAYBACK), S(1, '저장하고 플레이', pic=('5.1-one', 0, 130)), S(2, '창을 닫아도 계속 오간다', pic=('5.1-one', 130, 399))], dict(**B(rates), steps=[S(0, '재생 속도  2', 'Play Rate'), S(1, '두 배 멀리?'), S(2, '반환점은 그대로 500'), S(3, '절반의 시간에')]), dict(**B(offsets), steps=[S(0, '시작 오프셋', 'Start Offset'), S(1, '발판마다 다르게'), S(2, '엇갈려 움직이는 길')]), [S(0, '한 번만 움직이는 문', pic=('5.1-door', 20, 190)), S(1, '루프 않음, 끝나면 일시정지', 'Pause at End', (12, 191, 330, 214), **PLAYBACK, over=[field((298, 58, 362, 75), '루프 않음', '#2A2A2A'), frame((12, 55, 394, 80), at=.2), field((294, 193, 312, 211), '', '#00B1F1', at=1.5, pad=2, size=14)], kind=REMADE), S(2, '마지막 장면에서 멈춘다', pic=('5.1-door', 90, 299))]]),
('회전 더하기', [dict(**B(roll_keys), steps=[S(0, '큐브 돌리기'), S(1, '시퀀서 창을 닫았다면', kind=REMADE), S(2, 'MyLevelSequence1 더블 클릭', '콘텐츠 드로어', kind=REMADE), S(4, '회전의 롤에 키 두 개', 'Rotation  →  Roll'), S(5, '0도에서 180도로'), S(6, '둘 다 선형', '아까 그 버튼에서')]), dict(**B(spinning), steps=[S(0, '돌아오기 시작하면'), S(1, '회전도 거꾸로?'), S(2, '돌던 쪽으로 계속')]), dict(**B(two_lines), steps=[S(0, '채널마다 다른 선'), S(1, 'X는 50프레임부터 내려온다'), S(2, '롤은 90도를 지나 계속')]), dict(**B(both), steps=[S(0, '피치에도 같은 키', 'Pitch'), S(1, '방향이 헷갈리면'), S(2, 'Y 스케일  1.5'), S(3, '긴 쪽을 눈으로 따라가기')])]),
('다른 채널도', [
    dict(**B(up_down), steps=[S(0, '구를 하나 놓고', ''), S(1, '시퀀서 왼쪽에 끌어다 놓기', '큐브처럼'), S(2, '위치의 Z', ''), S(3, '0프레임 50, 50프레임 300', ''), S(4, '100프레임은 다시 50', ''), S(5, '올라갔다가 내려온다', ''), S(6, '세로가 정말로 높이', '')]),
    dict(**B(pressed), steps=[S(0, '조금 밋밋하다', ''), S(1, '15프레임, 위치 Z는 35', ''), S(2, '스케일 Z는 0.7', ''), S(3, '85프레임에도 같은 값', '위치 Z 35  ·  스케일 Z 0.7'), S(4, '스케일 Z  ·  처음과 끝은 1', ''), S(5, '50프레임은 1.1', ''), S(6, '눌렸다가 튀어 오른다', ''), S(7, '힘을 모으는 것처럼', ''), S(8, '정말로 힘이 생긴 것은 아니다', ''), S(9, '키 몇 개로', '')]),
    dict(**B(together), steps=[S(0, '시퀀스 하나에 여러 물건', ''), S(2, '구도 같은 시퀀스에', ''), S(3, '재생 헤드는 하나', ''), S(4, '박자가 늘 맞는다', '')]),
    dict(**B(usage), steps=[S(0, '어디에 쓸까', ''), S(1, '발판, 엘리베이터', ''), S(2, '동전', ''), S(3, '모두 키 몇 개', '')])]),
('확인하기', [[S(0, '모두 저장', 'Save All', pic=('5.1-one', 0, 60), over=[dialog(1060, 90, 800, '콘텐츠 저장', [('MyMap2     레벨', 'check'), ('MyLevelSequence1     시퀀스', 'check')], button='선택 저장', mark='button')]),
         S(1, '레벨과 시퀀스는 다른 파일', pic=('5.1-one', 150, 260), over=[dialog(1060, 90, 800, '콘텐츠 저장', [('MyMap2     레벨', 'check'), ('MyLevelSequence1     시퀀스', 'check')], button='선택 저장')])], dict(**B(riddle), steps=[S(0, '확인하기'), S(1, '점점 빨라지다가'), S(2, '벽에 부딪혀 멈춘다'), S(3, '어떤 모양의 선일까?')]), dict(**B(answer), steps=[S(0, '처음에는 눕고, 끝에서 가파르게'), S(1, '키의 자리는 그대로'), S(2, '사이의 모양만 바꾸기')]), dict(**B(same_keys), steps=[S(0, '똑같은 키 세 개'), S(1, '하나는 선형, 하나는 자동'), S(2, '키 사이를 채우는 방법')]),
    dict(**B(elevator_home), steps=[S(0, '오늘의 과제', '엘리베이터'), S(1, '1초 기다리고, 2초 올라가기', ''), S(2, '위층에서 1초', ''), S(3, '2초 내려오기', ''), S(4, '힌트', ''), S(5, '같은 값의 키 두 개', '')]),
    dict(**B(who_moved), steps=[S(0, '다음 시간  5.2', '카메라와 색 움직이기'), S(1, '큐브가 왼쪽으로 지나갔다'), S(2, '큐브일까, 카메라일까?')])]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
