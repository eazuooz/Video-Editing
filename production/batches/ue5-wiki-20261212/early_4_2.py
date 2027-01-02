"""Pictures of lesson 4.2: two fountains that take turns, a curve read with the age of a drop, a module of our own.

Format in early.py, takes in viewport/takes_4_2.py. The bars, the drops on the curve and all ages come from the clock and the
particle log of the film that is on the screen; the helpers for that log are those of 4.1.
"""
from early_4_1 import *

ZONE = [(3, '4.2 나이아가라 시스템 사용하기'), (9, '이미터 두 개'), (17, '분수의 시계'), (27, '물방울의 시계'), (41, '모듈 만들기'), (44, '레벨에 놓기'), (48, '확인하기')]
LIFE, SIDE = 1.75, 110.
MY, WHITE = GOLD, PALE


def tint(stem, x, y):
    return '#%02X%02X%02X' % pic_of(stem).getpixel((x, y))[:3]


# --- the clock of the scene: a film above, its two emitters as bars below ---------------------------------------------------

BARS, SECS, SCREEN = (430, 1830), 5., (360, 12, 1560, 583)


def sec(s):
    return round(BARS[0] + (BARS[1] - BARS[0]) * s / SECS)


def dim(color, share=.35):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02X%02X%02X' % tuple(round(v * share + w * (1 - share)) for v, w in zip((r, g, b), (19, 26, 32)))


def bars(im, now, delay=1., lit=(0, 1), rest=0., wait=0., end=False, says=()):
    """rest: how much of the last drops' life is drawn; wait: how much of the delay; says: a line inside a bar."""
    box(im, (50, 600, 1870, 894), '#131A20', 14, LINE, 2)
    for s in range(6):
        hot = end and s == round(delay + 2)
        ln(im, [(sec(s), 664), (sec(s), 880)], GOLD if hot else '#2C3942', 5 if hot else 2)
        tx(im, (sec(s), 634), f'{s}초', 40 if hot else 32, GOLD if hot else SUB, 'mm')
    for k, (name, a, b, color) in enumerate((('MyFountain', 0., 1., MY), ('Fountain', delay, delay + 2., WHITE))):
        y = 684 + 100 * k
        on = k in lit
        tx(im, (BARS[0] - 36, y + 36), name, 40, color if on else SUB, 'rm')
        if k == 0 and rest > 0:
            box(im, (sec(1.) + 4, y + 10, sec(1. + LIFE * rest), y + 62), dim(MY, .45), 6)
            if rest > .7:
                tx(im, (sec(1. + LIFE / 2), y + 37), '남은 물방울', 34, ivory, 'mm')
        if k == 1 and wait > 0:
            box(im, (sec(0.), y + 6, sec(delay * wait), y + 66), '#131A20', 6, RED, 4)
            if wait > .7:
                tx(im, (sec(delay / 2), y + 37), '기다림', 34, ivory, 'mm')
        box(im, (sec(a), y, sec(b), y + 72), color if on else dim(color), 8)
        if len(says) > k and says[k]:
            tx(im, ((sec(a) + sec(b)) / 2, y + 37), says[k], 36, INK, 'mm')
    x = sec(min(now, SECS))
    ln(im, [(x, 660), (x, 884)], ivory, 5)
    ImageDraw.Draw(im).polygon([(x - 16, 652), (x + 16, 652), (x, 676)], fill=ivory)


def group(take, side):
    return {who for who, rows in drops(take).items() if rows[0][4] * side > 0}


def circles(im, at, state, who, color, r=13, clip=SCREEN, width=3):
    rings(im, at, state, who, color, r, clip, width)


def last_born(take, side=-1):
    return max(group(take, side), key=lambda who: drops(take)[who][0][0])


def trail(im, at, take, who, n, color=RED, clip=SCREEN):
    rows, here = past(take, who, n)
    if here:
        sketch(im, [([at(q[3:6]) for q in rows], color, 4), (loop(*at(rows[-1][3:6]), 20), color, 5)], clip)


def turns(im, t, starts, j, dt, scene=12):
    """12, 14, 16: the film of the two fountains and its own clock."""
    take = '4.2-turns'
    plan = {12: ((0, 0), (0, 60), (60, 180), (180, 180), (180, 180)), 14: ((0, 30), (30, 30), (30, 90), (90, 90)), 16: ((90, 90), (60, 60), (60, 165), (165, 165))}[scene]
    n = at_time(max(0., dt - .25), *plan[j])
    at, state = window(im, SCREEN, take, n), states_of(take)[n]
    left = group(take, -1)
    if scene == 12:
        bars(im, n / 60, lit=((0, 1), (0,), (1,), (1,), (1,))[j], end=j >= 3, wait=ramp(dt, .1, .7) if j == 4 else 0., says=('0초 ~ 1초' if j == 1 else '1초' if j == 4 else '', '1초 ~ 3초' if j == 2 else '2초 동안' if j == 4 else ''))
    elif scene == 14:
        bars(im, n / 60, lit=((0, 1), (0,), (1,), (0, 1))[j])
        if j == 3:
            circles(im, at, state, {who for i, who in enumerate(sorted(left)) if i % 2 == 0}, RED, 15)
    else:
        bars(im, n / 60, lit=(0,), rest=0. if j < 2 else min(1., max(0., (n - 60) / 105)), says=('마지막 물방울' if j == 1 else '', ''))
        if j in (1, 2):
            trail(im, at, take, last_born(take), n)
        if j == 3:
            x = sec(1 + LIFE)
            box(im, (x + 26, 694, x + 470, 754), '#131A20', 10, GOLD, 4)
            tx(im, (x + 248, 725), '1 + 1.75 = 2.75초', 40, GOLD, 'mm')
    return


def still_there(im, t, starts, j, dt):
    """15: nothing new comes out of the left spout, the drops in the air were born before."""
    take = '4.2-turns'
    n = at_time(max(0., dt - .2), *((90, 90), (90, 90), (90, 118), (118, 118))[j])
    at, state = film(im, take, n), states_of(take)[n]
    x, y = at((0., -SIDE, 78.))
    if j in (1, 2):
        sketch(im, [(loop(x, y, 58), GOLD, 6)])
        base.shaft(im, (470, 730), (x - 72, y + 4), GOLD, 1., 7)
        box(im, (90, 690, 470, 776), INK, 10, GOLD, 3)
        tx(im, (280, 734), '물이 나오는 곳' if j == 1 else '새 물방울 없음', 44, GOLD, 'mm')
    if j == 3:
        left = sorted(group(take, -1))
        for who in left[::3]:
            trail(im, at, take, who, n, GOLD, (0, 0, W, EDGE))
    box(im, (1500, 70, 1850, 160), '#131A20', 12, LINE, 3)
    tx(im, (1675, 116), f'지금  {n / 60:.1f}초', 44, ivory, 'mm')


def later(im, t, starts, j, dt):
    """17: the second fountain waits 2.75 seconds, or 1."""
    if j == 3:
        two(im, ('4.2-turns', at_time(dt, 70, 150)), ('4.2-empty', at_time(dt, 70, 230)), ('Loop Delay 1   잠깐 겹친다', 'Loop Delay 2.75   비었다가 켜진다'), (0, 1))
        return
    take, delay = ('4.2-empty', 2.75) if j < 2 else ('4.2-turns', 1.)
    n = at_time(dt, *((60, 60), (110, 260), (55, 165))[j])
    window(im, SCREEN, take, n)
    bars(im, n / 60, 1 + 1.75 * ramp(dt, .2, 1.) if j == 0 else delay, lit=(0, 1), rest=1., wait=1.)


# --- two clocks ------------------------------------------------------------------------------------------------------------

def face(im, x, y, r, share, color):
    circle(im, x, y, r, '#131A20', color, 6)
    pts = [(x, y)] + [(x + (r - 12) * math.sin(math.tau * share * i / 40), y - (r - 12) * math.cos(math.tau * share * i / 40)) for i in range(41)]
    if share > .004:
        ImageDraw.Draw(im).polygon(pts, fill=dim(color, .55))
    ln(im, [(x, y), pts[-1]], ivory, 6)
    for i in range(12):
        a = math.tau * i / 12
        ln(im, [(x + (r - 14) * math.sin(a), y - (r - 14) * math.cos(a)), (x + (r - 4) * math.sin(a), y - (r - 4) * math.cos(a))], color, 4)


def clocks(im, t, starts, j, dt, lit=((0, 1), (0,), (1,), (1,))):
    """3, 47: the seconds since the fountain was switched on, the seconds since a drop was born."""
    n, m = round(t * 60) % 300, 240 + round(t * 60) % 480
    for k, (take, index) in enumerate((('4.2-duet', n), ('4.2-goal', m))):
        on, x = k in lit[j], 40 + 936 * k
        rect = (x, 40, x + 904, 590)
        at = window(im, rect, take, index, color=GOLD if on else LINE)
        color = GOLD if on else SUB
        value = n / 60 if k == 0 else (m - 240) % 240 / 60
        if k:
            state = states_of(take)[index]
            rings(im, at, state, {r[0] for r in state['fx'].get('Jet', ())}, color, 44, rect, 5)
        face(im, x + 130, 748, 108, value / (5 if k == 0 else 4), color)
        tx(im, (x + 280, 690), ('분수의 시계', '물방울의 시계')[k], 50, color)
        tx(im, (x + 280, 750), ('분수를 켠 뒤로 흐른 시간', '태어난 뒤로 흐른 시간 = 나이')[k], 38, ivory if on else SUB)
        tx(im, (x + 280, 814), f'{value:.1f}초', 48, ivory if on else SUB)


# --- the curve ---------------------------------------------------------------------------------------------------------------

FILM = (1000, 60, 1860, 860)
FALL, ZERO, UP_DOWN, EARLY = ((0, 1), (1, 0)), ((0, 0), (1, 0)), ((0, 0), (.5, 1), (1, 0)), ((0, 0), (.2, 1), (1, 0))


def on_curve(keys, s, smooth):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if a <= s <= b:
            u = (s - a) / (b - a)
            return p + (q - p) * (u * u * (3 - 2 * u) if smooth else u)


def spot_of(s, a):
    x0, y0, x1, y1 = PLOT
    return x0 + (x1 - x0) * s, y1 - (y1 - y0) * a


def graph(im, keys, smooth=True, lit='', color=RED, share=1., diamonds=True, names=('0  태어남', '1  사라짐')):
    x0, y0, x1, y1 = PLOT
    ln(im, [(x0, y0 - 30), (x0, y1), (x1 + 30, y1)], '#7C8E99', 5)
    ln(im, [(x0, y0), (x1, y0)], '#2C3942', 3)
    tx(im, (x0 - 6, y1 + 50), names[0], 38, GOLD if 'x' in lit else SUB)
    tx(im, (x1 + 20, y1 + 50), names[1], 38, GOLD if 'x' in lit else SUB, 'rm')
    tx(im, (x0 - 24, y0 + 2), '1', 42, GOLD if 'y' in lit else SUB, 'rm')
    tx(im, (x0 - 24, y1 - 16), '0', 42, GOLD if 'y' in lit else SUB, 'rm')
    if 'x' in lit:
        base.shaft(im, (x0 + 220, y1 + 50), (x1 - 190, y1 + 50), GOLD, 1., 8)
    if 'y' in lit:
        base.shaft(im, (x0 - 60, y1 - 70), (x0 - 60, y0 + 50), GOLD, 1., 8)
    pts = [spot_of(i / 120, on_curve(keys, i / 120, smooth)) for i in range(round(120 * share) + 1)]
    sketch(im, [(pts, color, 7)])
    if diamonds:
        for s, a in keys:
            key_at(im, s, a)


def key_at(im, s, a, color=RED, r=15):
    x, y = spot_of(s, a)
    ImageDraw.Draw(im).polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=color, outline=ivory, width=3)


def readers(im, take, n, who, colors=(GOLD, GREEN, BLUE, RED, ivory), many=False):
    """The film on the right with rings, and the same drops on the curve at the left."""
    at, state = window(im, FILM, take, n), states_of(take)[n]
    if many:
        for r in state['fx'].get('Jet', ()):
            if r[0] % 2 == 0:
                circle(im, *spot_of(r[1] / r[2], r[7]), 9, PALE, INK, 2)
    for k, one in enumerate(who):
        for r in state['fx'].get('Jet', ()):
            if r[0] == one:
                circle(im, *spot_of(r[1] / r[2], r[7]), 18, colors[k % 5], INK, 3)
                rings(im, at, state, {one}, colors[k % 5], 27, FILM)
    return at


def chain(take, n, count=3, start=0):
    """Drops that are easy to follow, born one after the other all through the take."""
    out = []
    for a in range(start, len(states_of(take)) - 60, 45):
        try:
            out.append(lonely(take, a, a + 30, 1)[0])
        except AssertionError:
            pass
    return tuple(who for who in out if drops(take)[who][0][0] <= n <= drops(take)[who][-1][0])[:count]


def head_line(im, text, color=GOLD, size=46):
    tx(im, ((PLOT[0] + PLOT[2]) / 2, 56), text, size, color, 'mm')


def by_age(im, t, starts, j, dt):
    """20: two seconds or four, half of a life is 0.5."""
    take = '4.2-lives'
    n = 240 if j == 0 else at_time(dt, *((240, 240), (240, 270), (270, 300), (300, 360))[j - 1])
    if j < 2:
        n = 240 + round(t * 60) % 240
    at, state = window(im, FILM, take, n), states_of(take)[n]
    graph(im, FALL, True, 'x')
    for r in state['fx'].get('Jet', ()):
        left = drops(take)[r[0]][0][4] < 0
        if left and j == 4 or not left and j in (2, 3):
            continue
        color = GOLD if left else BLUE
        x, y = spot_of(r[1] / r[2], 0)
        ln(im, [(x, y), (x, y - (PLOT[3] - PLOT[1]) * r[7])], color, 4)
        circle(im, *spot_of(r[1] / r[2], r[7]), 20, color, INK, 3)
        rings(im, at, state, {r[0]}, color, 50, FILM, 6)
        if j >= 2:
            tx(im, (x + 14, y - 34), f'{r[1] / r[2]:.2f}'.rstrip('0').rstrip('.'), 40, color)
    for k, (y, text, color) in enumerate(((-SIDE, '2초', GOLD), (SIDE, '4초', BLUE))):
        x, y = at((0., y, 40.))
        tx(im, (x, y + 64), text, 44, color, 'mm')
    if j >= 3:
        head_line(im, '1초  ÷  2초  =  0.5' if j == 3 else '2초  ÷  4초  =  0.5', GOLD if j == 3 else BLUE, 50)


def by_alpha(im, t, starts, j, dt):
    """21: what the height means, and why the drops of the fountain faded."""
    n = min(299, round(t * 60) % 300)
    readers(im, '4.2-fall', n, chain('4.2-fall', n) if j >= 2 else ())
    graph(im, FALL, True, 'y' if j < 2 else '', share=ramp(dt, .1, 1.) if j == 2 else 1 if j == 3 else 1)
    if j == 1:
        tx(im, (PLOT[0] + 40, PLOT[1] + 60), '그대로 보인다', 42, ivory)
        tx(im, (PLOT[0] + 40, PLOT[3] - 50), '보이지 않는다', 42, ivory)
    if j >= 2:
        readers(im, '4.2-fall', n, chain('4.2-fall', n))


def key_down(im, t, starts, j, dt):
    """22: both keys at 0."""
    q = 0 if j == 0 else ramp(dt, .1, .8) if j == 1 else 1
    n = min(299, round(t * 60)) if j < 2 else at_time(dt, 0, 179)
    take = '4.2-fall' if j < 2 else '4.2-zero'
    graph(im, ((0, 1 - q), (1, 0)), True)
    window(im, FILM, take, n)
    if j == 0:
        for s, a in FALL:
            x, y = spot_of(s, a)
            circle(im, x, y, 34, None, GOLD, 5)
            tx(im, (x + (46 if s == 0 else -46), y - 44), '키', 46, GOLD, 'lm' if s == 0 else 'rm')
    if j >= 2:
        tx(im, (1430, 420), '안 보인다', 54, SUB, 'mm')


def key_added(im, t, starts, j, dt):
    """23: a key in the middle."""
    if j < 2:
        here = paste_at(im, '4.2-22', 250, 40, 1.6, (0, 0, 893, 477))
        x, y = here(410, 292)
        if j == 0:
            circle(im, x, y, 24, None, GOLD, 5)
            box(im, (round(here(364, 0)[0]), round(here(0, 264)[1]), round(here(780, 0)[0]), round(here(0, 477)[1])), '#1B1B1B')
            circle(im, x, y, 24, None, GOLD, 5)
            tx(im, (x + 44, y + 4), '오른쪽 클릭', 44, GOLD)
            return
        (a, b), (c, d) = here(364, 338), here(779, 364)
        return round(a), round(b), round(c), round(d)
    n = at_time(dt, 0, 299)
    q = ramp(dt, .3, 1.) if j == 2 else 1
    graph(im, ((0, 0), (.5, q), (1, 0)), False)
    if j == 2:
        window(im, FILM, '4.2-zero', min(n, 179))
        x, y = spot_of(.5, q)
        circle(im, x, y, 34, None, GOLD, 5)
        tx(im, (x + 60, y + 6), '시간 0.5,  값 1', 44, GOLD)
    else:
        readers(im, '4.2-linear', n, chain('4.2-linear', n))


def between(im, t, starts, j, dt):
    """24: straight or round."""
    n = round(t * 60) % 300
    graph(im, UP_DOWN, False, color=BLUE if j >= 2 else RED)
    window(im, FILM, '4.2-linear' if j < 3 else '4.2-cubic', n)
    if j < 2:
        for s in (.25, .75):
            x, y = spot_of(s, .5)
            circle(im, x, y, 30 + 8 * math.sin(t * 5), None, GOLD, 5)
        return head_line(im, '키와 키 사이를 어떻게 이을까')
    graph(im, UP_DOWN, True, color=RED, share=ramp(dt, .3, 1.2) if j == 2 else 1)
    tx(im, (PLOT[0] + 20, 380), '선형', 44, BLUE)
    tx(im, (PLOT[0] + 230, 300), '큐빅', 44, RED, 'rm')
    if j == 3:
        for y, half, color in ((PLOT[1] - 24, .1435, RED), (PLOT[1] - 54, .1, BLUE)):
            a, b = spot_of(.5 - half, 0)[0], spot_of(.5 + half, 0)[0]
            ln(im, [(a, y), (b, y)], color, 14)
        tx(im, (PLOT[2] + 20, 74), '또렷한 때', 38, ivory, 'rm')


def early_key(im, t, starts, j, dt):
    """25: the brightest moment early in the life."""
    top = .5 - .3 * ramp(dt, .5, 1.4) if j == 0 else .2
    n = round(t * 60) % 300
    graph(im, ((0, 0), (top, 1), (1, 0)), False)
    if j == 0:
        window(im, FILM, '4.2-linear', n)
        x, y = spot_of(top, 1)
        circle(im, x, y, 34, None, GOLD, 5)
        tx(im, (x + 56, y + 4), f'{top:.1f}', 48, GOLD)
    else:
        readers(im, '4.2-early', n, chain('4.2-early', n))


def everybody(im, t, starts, j, dt):
    """26: many drops, one curve, every drop at its own place on it."""
    n = min(299, round(t * 60) % 300)
    graph(im, UP_DOWN, True, diamonds=False)
    readers(im, '4.2-cubic', n, chain('4.2-cubic', n, 5) if j >= 2 else (), many=True)


def not_reading(im, t, starts, j, dt):
    """27: the same curve on the yellow fountain changes nothing as long as the material of 4.1 does not read the particle's colour."""
    if j < 3:
        n = round(t * 60) % 240 + 60
        at = film(im, '4.2-apart', 180 + n % 300)
        x, y = at((0., -SIDE, 330.))
        tx(im, (x - 230, 90), 'MyFountain   그대로' if j == 2 else 'MyFountain', 46, GOLD, 'mm')
        tx(im, (at((0., SIDE, 330.))[0] + 230, 90), 'Fountain   흐려진다' if j == 2 else 'Fountain', 46, PALE, 'mm')
        if j:
            box(im, (40, 136, 290, 296), '#131A20', 12, GOLD, 3)
            tx(im, (165, 168), '같은 곡선', 34, GOLD, 'mm')
            ln(im, [(72, 272), (258, 272)], '#7C8E99', 3)
            ln(im, [(72, 272), (165, 198), (258, 272)], RED, 6)
        return
    return keep_fading(im, t, starts, j - 2, dt)


# --- the module ---------------------------------------------------------------------------------------------------------------

PIN_SIZE, PIN_VALUE = 'Particles.SpriteSize', 'Module.addValue'


def module(im, t, starts, j, dt, scene=32):
    """32, 35-38: the graph of MyModule1, one wire after the other."""
    now, q = scene * 10 + j, ramp(dt, .2, 1.)
    been = lambda at: 1. if now > at else q if now == at else 0.
    right = [p for p, at in ((PIN_SIZE, 351), (PIN_VALUE, 353)) if now >= at]
    sizes, value, whole = '#4A5560', '#7A3A3A', '#2F6A35'
    first = node(im, 30, 60, 240, 'InputMap', [], ['Input'], value, size=30)
    get = node(im, 30, 330, 590, 'Map Get', ['Source'], right or ['+'], sizes, lit=tuple(p for p, at in ((PIN_SIZE, 351), (PIN_VALUE, 353)) if now == at), edge=GOLD if now in (320, 350) else LINE, size=32)
    put_in = ['Source'] + ([PIN_SIZE] if now >= 381 else ['+'])
    last = node(im, 1270, 60, 400, 'Map Set', put_in, ['Dest'], sizes, lit=(PIN_SIZE,) if now == 381 else (), edge=GOLD if now in (320, 380) else LINE, size=32)
    out = node(im, 1716, 60, 190, 'Output', ['Map'], [], whole, size=30)
    path = GOLD if now in (321, 322) else ivory
    wire(im, first['Input'], last['Source'], 1, path, 9 if path == GOLD else 6)
    wire(im, first['Input'], get['Source'], 1, path, 9 if path == GOLD else 6)
    wire(im, last['Dest'], out['Map'], 1, path, 9 if path == GOLD else 6)
    if now in (321, 322):
        tx(im, (770, 60), '앞 모듈이 정한 값이 지나가는 길', 42, GOLD, 'mm')
    if now >= 362:
        make = node(im, 690, 600, 330, 'Make Vector 2D', ['X', 'Y'], ['Vector'], '#2F5A4A', edge=GOLD if now == 362 else LINE, size=32)
        wire(im, get[PIN_VALUE], make['X'], been(363), GREEN, 7)
        wire(im, get[PIN_VALUE], make['Y'], been(363), GREEN, 7)
    if now >= 370:
        add = node(im, 1090, 400, 200, 'Add', ['A', 'B'], ['='], '#3F5A3A', edge=GOLD if now in (370, 371) else LINE, size=32)
        wire(im, get[PIN_SIZE], add['A'], been(370), GOLD, 7)
        wire(im, make['Vector'], add['B'], been(371), GREEN, 7)
        if now in (372, 373):
            for (x, y), text, color in (((880, 345), '20, 20', GOLD), ((1112, 700), '1, 1', GREEN), ((1440, 520), '21, 21' if now == 373 else '?', ivory)):
                tx(im, (x, y), text, 50, color, 'mm')
    if now >= 382:
        wire(im, add['='], last[PIN_SIZE], been(382) if now == 382 else 0. if now == 383 else 1., GOLD, 8)
        if now == 383:
            a, b = add['='], last[PIN_SIZE]
            x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            ln(im, [(x - 34, y - 34), (x + 34, y + 34)], RED, 10)
            ln(im, [(x - 34, y + 34), (x + 34, y - 34)], RED, 10)
            tx(im, (x + 70, y + 60), '빠지면 물방울은 그대로', 44, RED)
    if now in (360, 361):
        for k, (x, name, rows, color) in enumerate(((700, PIN_SIZE, ('가로', '세로'), GOLD), (1240, PIN_VALUE, ('값 하나',), GREEN))):
            if k > j:
                break
            box(im, (x, 480, x + 480, 780), '#131A20', 14, color, 4)
            tx(im, (x + 240, 530), name, 40, color, 'mm')
            for i, row in enumerate(rows):
                w = 400 // len(rows)
                box(im, (x + 40 + w * i, 600, x + 32 + w * (i + 1), 710), '#0E1418', 8, color, 3)
                tx(im, (x + 36 + w * i + w / 2, 656), row, 42, ivory, 'mm')


def read_count_write(im, t, starts, j, dt):
    """29: what every module does, in three parts of a real one."""
    cards(im, t, starts, [
        (0, 'Map Get', '읽기', '4.2-27', (250, 170, 660, 500)),
        (1, '노드', '계산하기', '4.2-28', (560, 280, 1260, 580)),
        (2, 'Map Set', '적기', '4.2-29', (620, 190, 1090, 490))], top=150)


def needs(im, t, starts, j, dt):
    """33: the size it has, the amount to add."""
    for k, (x, title, below, name, color) in enumerate(((150, '지금 크기', '물방울이 갖고 있다', PIN_SIZE, GOLD), (1050, '얼마씩 더할지', '새로 만든다', 'addValue', GREEN))):
        if j == 0:
            break
        on = j == 1 or j == k + 2
        box(im, (x, 150, x + 720, 800), '#131A20', 16, color if on else LINE, 5 if on else 2)
        tx(im, (x + 360, 220), title, 56, color if on else SUB, 'mm')
        if k == 0:
            r = 104
            circle(im, x + 360, 440, r, '#F6F04A' if on else dim('#F6F04A', .5))
            base.shaft(im, (x + 360 - r, 590), (x + 360 + r, 590), color if on else SUB, 1., 7)
        else:
            for i, r in enumerate((78, 104, 130)):
                circle(im, x + 360, 440, r, None, color if on else SUB, 5)
        if j >= 2 and on:
            tx(im, (x + 360, 668), below, 48, ivory, 'mm')
            tx(im, (x + 360, 742), name, 42, color, 'mm')
    if j:
        tx(im, (960, 440), '+', 110, ivory, 'mm')
    else:
        q = ramp(dt, .3, 1.5)
        circle(im, 560, 440, 70, '#F6F04A')
        circle(im, 1320, 440, 70 + 110 * q, '#F6F04A')
        base.shaft(im, (680, 440), (1080, 440), GOLD, q, 9)
        tx(im, (880, 360), '?', 90, GOLD, 'mm')


def inputs(im, t, starts, j, dt):
    """34: a value of our own for the module. The list is drawn, the words are the editor's."""
    x, y, w = 160, 120, 640
    box(im, (x, y, x + w, y + 620), '#1B1F23', 10, LINE, 2)
    tx(im, (x + 30, y + 46), '파라미터', 40, SUB)
    for i in range(4):
        top = y + 100 + 124 * i
        hot = i == 1
        box(im, (x + 16, top, x + w - 16, top + 78), '#2A3036', 8, GOLD if hot and j == 0 else None, 4)
        if hot:
            tx(im, (x + 44, top + 40), '모듈 입력', 44, ivory)
            circle(im, x + w - 66, top + 39, 24, None, GREEN, 5)
            ln(im, [(x + w - 78, top + 39), (x + w - 54, top + 39)], GREEN, 5)
            ln(im, [(x + w - 66, top + 27), (x + w - 66, top + 51)], GREEN, 5)
        else:
            box(im, (x + 44, top + 28, x + 44 + (260, 0, 300, 220)[i], top + 48), '#46505A', 6)
    if j == 0 and dt > .3:
        base.pointer(im, (x + w - 60, y + 100 + 124 + 46))
    if j >= 1:
        q = ramp(dt, .1, .4) if j == 1 else 1
        if q > 0:
            box(im, (880, 180, 1760, 330), '#1B1F23', 10, GOLD if j == 1 else LINE, 3)
            tx(im, (920, 256), '플로트', 46, GREEN)
            box(im, (1120, 214, 1730, 296), '#0E1418', 8, LINE, 2)
            tx(im, (1150, 256), 'addValue'[:round(8 * ramp(dt, .5, 1.4))] if j == 1 else 'addValue', 46, ivory)
    if j >= 2:
        q = ramp(dt, .1, .5) if j == 2 else 1
        box(im, (880, 430, 1760, 740), '#1B1F23', 10, GOLD, 4)
        tx(im, (920, 486), 'MyModule1', 44, SUB)
        tx(im, (920, 610), 'addValue', 48, ivory)
        box(im, (1230, 566, 1730, 654), '#0E1418', 8, GREEN, 4)
        tx(im, (1260, 610), '여기를 채운다' if j == 3 and q else '0.0', 44, ivory if j == 3 else SUB)


def grower(im, x, title, ticks, dt, grown, color, start=.3, each=''):
    """A drop that grows at every picture of one second."""
    k = max(0, min(ticks, round((dt - start) * ticks)))
    tx(im, (x, 76), title, 48, color, 'mm')
    r = 46 + 1.9 * grown * k / ticks
    circle(im, x, 390, 46 + 1.9 * grown, None, '#33414A', 3)
    circle(im, x, 390, r, '#F6F04A')
    for i in range(ticks):
        a = x - 380 + 760 * (i + .5) / ticks
        ln(im, [(a, 668), (a, 720)], color if i < k else '#33414A', max(4, 300 // ticks))
    tx(im, (x, 770), f'1초에 {ticks}번', 42, SUB, 'mm')
    tx(im, (x, 836), f'+{grown * k / ticks:.0f}', 60, ivory, 'mm')
    if each:
        tx(im, (x, 628), each, 42, color, 'mm')


def updates(im, t, starts, j, dt):
    """40: an update for every picture."""
    if j < 2:
        t0 = dt if j else t
        grower(im, 960, '업데이트', 60, t0 % 1.5, 60 if j else 0, GOLD, 0.)
        return
    grower(im, 500, '1초에 60번 그리는 컴퓨터', 60, dt if j == 2 else 9, 60, GOLD)
    if j == 3:
        grower(im, 1420, '1초에 30번 그리는 컴퓨터', 30, dt, 30, BLUE)


def seconds(im, t, starts, j, dt):
    """41: times the seconds since the last picture. addValue is then an amount for one second: 1 is too little, the take has 40."""
    if j < 2:
        a = node(im, 120, 170, 460, 'Map Get', [], [PIN_VALUE, 'Engine.DeltaTime'], '#4A5560', lit=('Engine.DeltaTime',) if j else ())
        m = node(im, 800, 200, 320, 'Multiply', ['A', 'B'], ['='], '#3F5A3A', edge=GOLD)
        v = node(im, 1330, 200, 430, 'Make Vector 2D', ['X', 'Y'], ['Vector'], '#2F5A4A')
        wire(im, a[PIN_VALUE], m['A'], 1, GREEN, 7)
        wire(im, a['Engine.DeltaTime'], m['B'], ramp(dt, .2, 1.) if j else 0, GOLD, 7)
        wire(im, m['='], v['X'], 1 if j else 0, ivory, 7)
        wire(im, m['='], v['Y'], 1 if j else 0, ivory, 7)
        return
    if j >= 4:
        n = at_time(dt + (starts[5] - starts[4] if j == 5 else 0), 0, 299)
        film(im, '4.2-second', n)
        box(im, (1300, 90, 1860, 230 if j == 5 else 172), '#131A20', 14, GOLD, 3)
        tx(im, (1330, 130), 'addValue   40', 44, GOLD)
        if j == 5:
            tx(im, (1330, 188), '1초에 40만큼 커진다', 40, ivory)
        return
    # addValue is still the 1 of scene 39: one second adds 1 on both computers
    grower(im, 500, '1초에 60번 그리는 컴퓨터', 60, dt if j == 3 else 0, 1, GOLD, each='한 번에 1/60초')
    grower(im, 1420, '1초에 30번 그리는 컴퓨터', 30, dt if j == 3 else 0, 1, BLUE, each='한 번에 1/30초')


# --- the padlock of the timeline ---------------------------------------------------------------------------------------------

@functools.lru_cache(8)
def timeline(locked=False, view=(0, 0, 1121, 218), s=1.66):
    """13: the timeline of 4.2-07 (UE 5.8, the wiki's own project) with the lesson's two emitters: MyFountain from 0 to 1 second,
    Fountain from 1 to 3. locked: the padlock at the top right is closed and red, the way the engine draws a locked timeline."""
    arr = np.asarray(pic_of('4.2-07').convert('RGB')).copy()
    one, three, green = 537, 665, (0, 137, 0)          # 0 seconds is at 472, a second is 64.25 pixels
    arr[66:92, 286:320] = arr[95:121, 286:320]          # the icons of the row below: no warning sign
    arr[68:90, 68:190] = 47
    arr[97:119, 68:190] = 47
    arr[65:93, one:604] = arr[125:153, one:604]
    arr[65:93, 474:one] = green
    arr[94:122, 473:one] = arr[125:153, 473:one]
    head = arr[125:153, one:three].copy()          # keeps the playhead in front of the new bar
    arr[94:122, one:three] = np.where(head.min(axis=2, keepdims=True) > 200, head, np.array(green, np.uint8))
    if locked:
        arr[9:27, 1052:1072] = 36
    a, b, c, d = view
    pic = Image.fromarray(arr).crop(view).resize((round((c - a) * s), round((d - b) * s)), LANCZOS)
    at = lambda x, y: ((x - a) * s, (y - b) * s)
    size = round(12.5 * s)
    if a <= 68 and c >= three:          # the names, when the view shows the rows
        for (x, y), text in (((72, 79), 'MyFountain'), ((72, 108), 'Fountain'), ((one + 14, 108), 'Fountain')):
            tx(pic, at(x, y), text, size, '#C0C0C0')
        tile = Image.new('RGB', (round((one - 1 - 486) * s), round(24 * s)), green)          # the name on the short bar ends with the bar
        tx(tile, (0, tile.height / 2), 'MyFountain', size, '#C0C0C0')
        pic.paste(tile, tuple(round(v) for v in at(486, 67)))
    if locked:
        pen, red, w = ImageDraw.Draw(pic), '#EF3535', max(2, round(1.5 * s))
        (x0, y0), (x1, y1) = at(1055, 18), at(1066, 25)
        pen.rounded_rectangle((x0, y0, x1, y1), radius=round(1.2 * s), fill=red)
        (p, q), (r, _) = at(1057.5, 14.5), at(1063.5, 14.5)
        pen.arc((p - w / 2, q - (r - p) / 2 - w / 2, r + w / 2, q + (r - p) / 2 + w / 2), 180, 360, fill=red, width=w)
        pen.line((p, q, p, y0 + 1), fill=red, width=w)
        pen.line((r, q, r, y0 + 1), fill=red, width=w)
        kx, ky = at(1060.5, 20.2)
        pen.line((kx, ky, kx, ky + 2.6 * s), fill=(36, 36, 36), width=max(1, round(s)))
    return pic


def locking(im, t, starts, j, dt):
    """13: the bars can be dragged unless the padlock at the top right of the timeline is closed."""
    shut = (0., ramp(dt, 0, .25), 1., 1 - ramp(dt, .35, .6), ramp(dt, .9, 1.15), 1.)[j]
    mix = lambda *how: timeline(shut > .5, *how) if shut in (0., 1.) else Image.blend(timeline(False, *how), timeline(True, *how), shut)
    s, x, y = 1.66, 29, 50
    pic = mix()
    im.paste(pic, (x, y))
    ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + pic.width + 2, y + pic.height + 2), outline=LINE, width=3)
    on = lambda rect, s=s, x=x, y=y, a=0, b=0: (round(x + (rect[0] - a) * s), round(y + (rect[1] - b) * s), round(x + (rect[2] - a) * s), round(y + (rect[3] - b) * s))
    bars_at, lock = (468, 69, 670, 124), (1051, 7, 1073, 29)          # below the numbers of the ruler
    if j == 0:
        a, b = on((665, 136, 665, 136))[:2]
        base.shaft(im, (a - 12, b), (a - 110, b), GOLD, 1., 7)
        base.shaft(im, (a + 12, b), (a + 110, b), GOLD, 1., 7)
        draw_mouse(im, mouse(960, 660, 'L'))
    if j < 2:
        return on(bars_at)
    view, big = (961, 0, 1121, 50), 6.5
    zoom = mix(view, big)
    zx, zy = W - zoom.width - 40, 540
    im.paste(zoom, (zx, zy))
    ImageDraw.Draw(im).rectangle((zx - 3, zy - 3, zx + zoom.width + 2, zy + zoom.height + 2), outline=LINE, width=3)
    tx(im, (zx, zy - 34), '오른쪽 위를 크게 본 모습', 34, SUB)
    base.marker(im, on(lock))
    tx(im, (420, 650), '잠김' if shut > .5 else '풀림', 64, RED if shut > .5 else GREEN, 'mm')
    tx(im, (420, 744), '막대가 끌리지 않는다' if shut > .5 else '막대를 끌 수 있다', 44, ivory, 'mm')
    return on(bars_at) if j == 5 else on(lock, big, zx, zy, view[0], view[1])


# --- the table -------------------------------------------------------------------------------------------------------------------

BOX = dict(pic='4.1-09', view=(300, 220, 1080, 720), kind=REMADE)
NAMES = [field((452, 270, 640, 290), 'MyNiagara', '#1F6377', at=-1)]
LEFT = lambda text, at=-1: field((768, 270, 966, 290), text, tint('4.1-09', 962, 282), at=at)
STATE = dict(pic='4.2-09', view=(0, 20, 372, 280), kind=REMADE)
ONCE = [field((121, 165, 178, 186), 'Infinite', '#111111', '#8E8E8E', at=-1), field((182, 165, 240, 186), 'Once', '#383838', at=-1)]
LENGTH = lambda text, at=-1: field((123, 196, 238, 212), text, '#0F0F0F', at=at)
DELAY = lambda text, at=-1: [field((31, 251, 48, 268), '√', '#0070E0', at=at), field((123, 252, 238, 268), text, '#0F0F0F', at=at)]
SPOT = dict(pic='4.2-05', view=(0, 200, 580, 535), kind=REMADE)
BLUES = [field((345, 462, 486, 482), '10.0', '#0F0F0F', at=.1), field((345, 497, 486, 517), '30.0', '#0F0F0F', at=.5)]
MINE = [field((68, 98, 180, 117), 'MyFountain', tint('4.2-07', 66, 108), at=-1), field((480, 98, 598, 118), 'MyFountain', tint('4.2-07', 478, 108), at=-1)]
TIME = dict(pic='4.2-07', over=MINE, kind=REMADE)
SCENES = {
    1: dict(take='4.2-duet', track=[(0, 75), (75, 240), (90, 170), (100, 285), (300, 470)], steps=[S(0, '왼쪽 분수'), S(1, '한 박자 뒤에 오른쪽 분수'), S(2, '물방울은?', over=[follow('4.2-duet', 60, 100, 3, near=8, r=19)]),
        S(3, '저마다 다른 때에 또렷하다', over=[follow('4.2-duet', 110, 170, 4, near=12, r=19)]), S(4, '이때를 정하는 것은?')]),
    2: [S(0, '4.2 나이아가라 시스템 사용하기', pic=('4.2-duet', 0, 170)), S(1, '분수 두 개를 차례로', pic=('4.2-turns', 0, 200)), S(2, '또렷해지는 때를 곡선으로', pic='4.2-26', view=(0, 160, 372, 300)), S(3, '물방울을 키우는 모듈', '직접 만들기', pic=('4.2-grow', 0, 299))],
    3: dict(board=clocks, every=1, steps=[S(0, '시계 두 개'), S(1, '분수를 켠 뒤로 흐른 시간'), S(2, '물방울이 태어난 뒤로 흐른 시간'), S(3, '나이', 'Age')]),
    4: [S(0, '이미터 하나 더', pic=('4.1-yellow', 0, 160)), S(1, 'MyNiagara 열기', focus=(441, 264, 652, 449), over=[*NAMES, LEFT('MyFountain')], **BOX), S(2, '시스템 개요의 빈 곳', '오른쪽 클릭', over=[*NAMES, LEFT('MyFountain'), mouse(560, 600, 'R', .3)], **BOX),
        S(3, '이미터 추가', 'Add Emitter', (6, 39, 233, 67), pic='4.2-01')],
    5: [S(0, '템플릿', 'Template', (0, 118, 260, 144), pic='4.2-02', view=(0, 30, 1300, 650)), S(1, 'Hanging Particulates', focus=(1026, 82, 1163, 301), pic='4.2-02', view=(560, 30, 1300, 420)), S(2, '공중에 떠 있는 먼지', pic=('4.2-hanging', 0, 239))],
    6: [S(0, '새 이미터의 Initialize Particle', focus=(1, 287, 275, 310), pic='4.2-04', view=(0, 200, 279, 339)), S(1, '색은 파랗게', focus=(36, 243, 517, 275), **SPOT), S(2, '크기는 10에서 30 사이', focus=(56, 459, 490, 522), over=BLUES, **SPOT), S(3, 'MyFountain은 그대로', pic=('4.2-hanging', 240, 420)),
        S(4, '설정은 이미터마다 따로', pic=('4.2-hanging', 420, 599))],
    7: [S(0, '타임라인', 'Timeline', **TIME), S(1, '이미터마다 한 줄', focus=(66, 64, 610, 122), **TIME), S(2, '위에 있으면 먼저일까?', focus=(66, 64, 610, 94), **TIME), S(3, '막대의 왼쪽 끝이 켜지는 때', focus=(464, 62, 486, 124), **TIME), S(4, '둘이 함께 켜진다', focus=(464, 62, 610, 124), **TIME)],
    8: [S(0, '이제 분수 두 개로', pic=('4.2-duet', 0, 140)), S(1, 'Hanging Particulates 끄기', '체크 풀기', (38, 5, 60, 27), pic='4.2-04', view=(0, 0, 279, 140), over=[field((42, 9, 56, 23), '', '#101010', at=.4)], kind=REMADE), S(2, 'Fountain 하나 더', '지난 시간에 지운 것과 같은 템플릿', (875, 82, 1012, 301), pic='4.2-02', view=(560, 30, 1300, 420)),
        S(3, '하얀 분수', pic=('4.2-apart', 0, 179))],
    9: [part('gravity', 'MyFountain의 중력 켜기', 'Gravity Force'), S(1, '다시 In Cone', 'Velocity Mode', (30, 24, 246, 50), pic='4.1-30', view=(0, 10, 372, 160)), S(2, '둘이 겹친다', pic=('4.2-apart', 60, 179)), S(3, 'Position Offset으로 벌리기', pic=('4.2-apart', 180, 330)),
        S(4, 'Position Offset', 'Initialize Particle', (56, 315, 575, 343), over=[field((58, 319, 75, 339), '√', '#0070E0', at=.4)], pic='4.2-05', view=(0, 200, 580, 535), kind=REMADE),
        S(5, 'Y는 -110과 110', pic=('4.2-apart', 330, 539), over=[values(60, 90, 'MyFountain', [('Position Offset  Y', '-110')], 520, .1), values(1340, 90, 'Fountain', [('Position Offset  Y', '110')], 520, .5)])],
    10: [S(0, '먼저 켤 분수', 'MyFountain', pic=('4.2-turns', 0, 90)), S(1, 'Emitter State', focus=(28, 30, 124, 53), pic='4.2-09', view=(0, 0, 372, 280)), S(2, 'Self와 Once', focus=(30, 107, 245, 189), over=[*ONCE], **STATE), S(3, 'Loop Duration  1', '켜 두는 시간', (30, 191, 245, 217), over=[*ONCE, LENGTH('1.0', .3)], **STATE),
         S(4, '1초 동안만 내보낸다', pic=('4.2-turns', 0, 150))],
    11: [S(0, '하얀 Fountain도 Self와 Once', focus=(30, 107, 245, 189), over=[*ONCE], **STATE), S(1, 'Loop Duration  2', '켜 두는 시간', (30, 191, 245, 217), over=[*ONCE, LENGTH('2.0', .3)], **STATE), S(2, 'Loop Delay  1', '기다리는 시간', (26, 247, 245, 272), over=[*ONCE, LENGTH('2.0'), *DELAY('1.0', .3)], **STATE),
         S(3, '1초 기다렸다가 2초 동안', pic=('4.2-turns', 0, 240))],
    12: dict(board=functools.partial(turns, scene=12), every=1, steps=[S(0, '타임라인'), S(1, 'MyFountain', '0초에서 1초까지'), S(2, 'Fountain', '1초에서 3초까지'), S(3, '왜 3초에 끝날까?'), S(4, '1초를 기다리고 2초 동안')]),
    13: dict(board=locking, every=1, steps=[S(0, '막대를 끌어서 정하기', kind=REMADE), S(1, '막대가 끌리지 않으면', kind=REMADE), S(2, '자물쇠가 잠겨 있다', '타임라인 오른쪽 위', kind=REMADE), S(3, '눌러서 풀기', kind=REMADE),
        S(4, '다 맞췄다면 다시 잠그기', kind=REMADE), S(5, '시간이 바뀌지 않는다', kind=REMADE)]),
    14: dict(board=functools.partial(turns, scene=14), every=1, steps=[S(0, '재생 헤드 움직이기'), S(1, '0.5초', '왼쪽만'), S(2, '1.5초', '오른쪽'), S(3, '왼쪽에도 물방울이 보인다')]),
    15: dict(board=still_there, every=1, steps=[S(0, '덜 꺼진 걸까?'), S(1, '물이 나오는 곳'), S(2, '새로 솟는 물방울은 없다'), S(3, '꺼지기 전에 태어난 물방울')]),
    16: dict(board=functools.partial(turns, scene=16), every=1, steps=[S(0, '언제 텅 빌까?'), S(1, '1초에 태어난 마지막 물방울'), S(2, '길어야 1.75초'), S(3, '늦어도 2.75초')]),
    17: dict(board=later, every=1, steps=[S(0, 'Loop Delay  2.75'), S(1, '텅 빈 다음에 켜진다'), S(2, 'Loop Delay  1', '잠깐 겹친다'), S(3, '장면에 맞는 쪽 고르기')]),
    18: [S(0, '물방울의 시계', pic=('4.2-goal', 240, 400)), S(1, '가운데에서 가장 또렷하게', pic=('4.2-goal', 480, 719)), part('each', 'Fountain의 파티클 업데이트', cue=3), part('color', 'Scale Color', cue=4)],
    19: [S(0, 'Scale Alpha', '진한 정도', (17, 218, 392, 247), pic='4.1-17', view=(0, 140, 409, 545)), S(1, 'Float from Curve', focus=(134, 218, 333, 247), pic='4.1-17', view=(0, 140, 409, 545)), S(2, '곡선에서 값을 읽는다', focus=(75, 320, 392, 450), pic='4.1-17', view=(0, 140, 409, 545)),
         S(3, '곡선은 여기에서 고친다', '바로 아래의 작은 그래프', (75, 320, 392, 450), pic='4.1-17', view=(0, 140, 409, 545)), S(4, '커브 탭', '타임라인 옆', (172, 3, 228, 24), pic='4.2-08', view=(0, 0, 440, 69)),
         S(5, 'Fountain의 Scale Color', '커브 탭의 왼쪽 목록', pic='4.2-08', view=(0, 0, 440, 69), over=[frame((172, 3, 228, 24), 'gold', -1), dialog(600, 610, 720, '커브 탭의 왼쪽 목록', [('Fountain', 'text'), ('      Scale Color', 'text')], mark=1, at=.1)], kind=REMADE)],
    20: dict(board=by_age, every=1, steps=[S(0, '가로는 물방울의 나이'), S(1, '0은 태어난 때, 1은 사라지는 때'), S(2, '2초를 사는 물방울'), S(3, '1초가 지나면 0.5'), S(4, '4초를 산다면 2초가 지나야 0.5')]),
    21: dict(board=by_alpha, every=1, steps=[S(0, '세로는 알파에 곱하는 값'), S(1, '1이면 그대로, 0이면 안 보인다'), S(2, '처음 곡선'), S(3, '그래서 서서히 흐려졌다')]),
    22: dict(board=key_down, every=1, steps=[S(0, '키', 'Key'), S(1, '두 키를 모두 0으로'), S(2, '사이도 모두 0'), S(3, '아예 보이지 않는다')]),
    23: dict(board=key_added, every=1, steps=[S(0, '가운데를 오른쪽 클릭'), S(1, '키 추가', 'Add Key'), S(2, '시간 0.5, 값 1'), S(3, '또렷해졌다가 흐려진다')]),
    24: dict(board=between, every=1, steps=[S(0, '키와 키 사이'), S(1, '보간', 'Interpolation'), S(2, '선형은 곧게, 큐빅은 둥글게', 'Linear / Cubic'), S(3, '또렷한 때가 더 오래간다')]),
    25: dict(board=early_key, every=1, steps=[S(0, '가운데 키를 0.2로'), S(1, '바로 또렷해지고 천천히 흐려진다'), S(2, '카메라 플래시 같은 빛')]),
    26: dict(board=everybody, every=1, steps=[S(0, '곡선 하나를 함께 쓴다'), S(1, '왜 한꺼번에 깜박이지 않을까?'), S(2, '나이가 저마다 다르다'), S(3, '곡선에서 읽는 자리도 다르다')]),
    27: dict(board=not_reading, every=1, steps=[S(0, '노란 MyFountain의 Scale Color'), S(1, '같은 곡선으로 바꿔 보면'), S(2, '그대로라면', '고장이 아니다'), S(3, '머티리얼이 파티클의 색을 읽지 않는다'), S(4, '지난 시간에 곱해 두지 않았다면'),
        S(5, 'ParticleColor의 A를 곱하기')]),
    28: [part('rate', 'Spawn Rate 같은 모듈'), part('rate', '오른쪽 클릭', cue=1, over=[mouse(190, 257, 'R', .9)]), S(2, '에셋 열고 포커스', 'Open and Focus Asset', pic='4.2-27'), S(3, '노드가 이어져 있다', pic='4.2-28')],
    29: dict(board=read_count_write, steps=[S(0, 'Map Get', '값을 꺼낸다'), S(1, '가운데에서 계산'), S(2, 'Map Set', '결과를 적는다'), S(3, '읽고, 계산하고, 적기')]),
    30: [S(0, '하나 만들어 보기', pic=('4.2-small', 0, 100)), S(1, '날아가면서 점점 커지는 빛', pic=('4.2-grow', 0, 200)), S(2, '계속 커져야 한다', pic=('4.2-grow', 200, 299)), part('each', '파티클 업데이트', cue=3)],
    31: [S(0, '파티클 업데이트 옆', 'Particle Update', (5, 5, 236, 27), pic='4.2-33', view=(0, 0, 242, 130)), S(1, '더하기', focus=(212, 5, 234, 27), pic='4.2-33', view=(0, 0, 242, 130)), S(2, '새 스크래치 패드 모듈', 'New Scratch Pad Module', (22, 174, 572, 199), pic='4.2-34'),
         S(3, 'MyModule1', '모듈의 이름', pic='4.2-34', over=[dialog(1050, 120, 760, '스크래치 패드 모듈', [('MyModule1', 'item')], mark=0, at=.1)], kind=REMADE)],
    32: dict(board=functools.partial(module, scene=32), steps=[S(0, 'Map Get과 Map Set만 있는 모듈'), S(1, '흰 선', '빈 모듈'), S(2, '앞 모듈이 정한 값을 나른다'), S(3, '그대로 두기')]),
    33: dict(board=needs, steps=[S(0, '필요한 값 두 개'), S(1, '지금 크기와 더할 값'), S(2, '물방울이 이미 갖고 있다'), S(3, '더할 값은 새로 만들기')]),
    34: dict(board=inputs, every=2, steps=[S(0, '모듈 입력 옆의 더하기', '왼쪽 목록'), S(1, '플로트  addValue', 'Float'), S(2, '모듈의 입력', '우리가 만든 칸'), S(3, '쓰는 사람이 채우는 칸')]),
    35: dict(board=functools.partial(module, scene=35), steps=[S(0, 'Map Get의 더하기'), S(1, '물방울의 크기'), S(2, 'Particles.SpriteSize'), S(3, 'Module.addValue')]),
    36: dict(board=functools.partial(module, scene=36), steps=[S(0, '크기는 가로와 세로'), S(1, 'addValue는 하나'), S(2, 'Make Vector 2D'), S(3, 'X와 Y에 둘 다 잇기')]),
    37: dict(board=functools.partial(module, scene=37), steps=[S(0, 'A에는 지금 크기'), S(1, 'B에는 묶은 값'), S(2, '20에 1을 더하면'), S(3, '21')]),
    38: dict(board=functools.partial(module, scene=38), steps=[S(0, 'Map Set'), S(1, 'Particles.SpriteSize'), S(2, 'Add의 결과를 잇기'), S(3, '빠뜨리면 그대로')]),
    39: [S(0, '적용하고 돌아가기', 'Apply', pic=('4.2-small', 0, 140)), S(1, 'addValue  1', pic=('4.2-small', 140, 299), over=[values(1390, 90, 'MyModule1', [('addValue', '1.0')], 470, .4)]), S(2, '날아가면서 커진다', pic=('4.2-grow', 0, 140), over=[values(1390, 90, 'MyModule1', [('addValue', '1.0')], 470, -1)]),
         S(3, '너무 빨리 커진다?', pic=('4.2-grow', 140, 299), over=[values(1390, 90, 'MyModule1', [('addValue', '1.0')], 470, -1)])],
    40: dict(board=updates, every=1, steps=[S(0, '1초에 한 번이 아니다'), S(1, '화면을 그릴 때마다'), S(2, '60번 그리면 60'), S(3, '30번 그리면 30')]),
    41: dict(board=seconds, every=1, steps=[S(0, 'addValue에 곱하기'), S(1, 'Engine.DeltaTime'), S(2, '바로 앞 화면 뒤로 흐른 시간'), S(3, '1초에 커지는 크기', 'addValue 1이면 어디서나 1초에 1'), S(4, 'addValue를 40으로', '1은 너무 작다'),
        S(5, '1초에 40만큼 커진다')]),
    42: [S(0, '레벨에 끌어다 놓기', pic=('4.2-placed', 0, 90)), S(1, '차례로 솟았다가 그친다', pic=('4.2-placed', 90, 330)), S(2, 'Once라서 한 번만', pic=('4.2-placed', 330, 420)), S(3, '다시 보려면 플레이', pic=('4.2-placed', 90, 300))],
    43: [S(0, '자동 활성화', 'Auto Activate', (18, 86, 322, 113), pic='4.2-37', view=(0, 30, 420, 131)), S(1, '시작하자마자 솟는다', pic=('4.2-duet', 0, 170)), S(2, '끄면 신호를 기다린다', focus=(18, 86, 322, 113), pic='4.2-37', view=(0, 30, 420, 131), over=[field((301, 92, 317, 108), '', '#101010', at=.2)], kind=REMADE),
         S(3, '문이 열릴 때 켜기', pic=('4.2-placed', 0, 90)), S(4, '블루프린트에서 배운다', pic=('4.2-placed', 90, 300))],
    44: [S(0, '같은 시스템 두 개', pic=('4.2-twins', 0, 100)), S(1, '서로 다르게 튄다', pic=('4.2-twins', 100, 209)), S(2, '결정론', 'Determinism', pic=('4.2-twins', 210, 419)), S(3, '랜덤 시드 오프셋', 'Random Seed Offset', (18, 88, 430, 112), pic='4.2-38', view=(0, 30, 450, 140)), S(4, '서로 다르게', pic=('4.2-twins', 420, 629))],
    45: [S(0, '확인하기', pic=('4.2-turns', 0, 90)), S(1, '하얀 분수를 1초 더 늦게', pic=('4.2-answer', 0, 200)), S(2, '태어나자마자 또렷하게', pic=('4.2-answer', 130, 330)), S(3, '어디를 열어야 할까?', pic=('4.2-answer', 200, 359))],
    46: [S(0, '늦게 켜는 것은 분수의 시계', pic=('4.2-answer', 0, 160)), S(1, 'Loop Delay', 'Emitter State', (26, 247, 245, 272), over=[*ONCE, LENGTH('2.0'), *DELAY('1.0')], **STATE), S(2, 'Loop Delay  2', 'Emitter State', (26, 247, 245, 272), over=[*ONCE, LENGTH('2.0'), *DELAY('2.0', .1)], **STATE),
         S(3, '또렷해지는 때는 물방울의 시계', pic=('4.2-answer', 130, 300)), part('color', 'Scale Color', cue=4), S(5, '꼭대기를 앞으로', pic='4.2-26', view=(50, 165, 372, 300), over=[arrow((200, 192), (142, 192), at=.3)])],
    47: dict(board=functools.partial(clocks, lit=((0,), (1,), (0,), (1,))), every=1, steps=[S(0, '분수를 켜는 때는 타임라인'), S(1, '또렷해지는 때는 나이'), S(2, '분수는 차례로'), S(3, '물방울은 저마다')]),
    48: [S(0, '다음 시간', '분수를 놓을 땅', pic=('4.2-duet', 0, 200)), S(1, '4.3 랜드스케이프', 'Landscape', pic=('4.2-duet', 200, 420))],
}
