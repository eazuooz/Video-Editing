"""Pictures of lesson 4.1: one fountain of particles. Format in early.py, takes in viewport/takes_4_1.py.

Rings, counts, lifetimes and the fading curve are read from the particle log that `fx watch` keeps with a take
(states[i]['fx']['Jet'] = [[id, age, lifetime, x, y, z, size, alpha], ...]), never drawn from memory.
"""
import numpy as np

from nodes import *

ZONE = [(6, '4.1 나이아가라 시스템 이해하기'), (13, '시스템 만들기'), (20, '무엇을 어디에서 정할까'), (23, '몇 개가 보일까'), (26, '분수 잠그기'), (32, '움직임과 사라짐'), (40, '물방울 그리기'), (43, '모양 바꾸기'), (48, '저장하고 놓기'), (51, '확인과 정리')]
SPOUT = (0., 0., 64.)
PALE = '#CFE6FF'
# rows of the emitter box in 4.1-06, the captures' own pixels
ROWS = dict(update=(90, 204, 312, 225), state=(90, 227, 312, 247), rate=(90, 248, 312, 267), spawn=(90, 269, 312, 290), init=(90, 291, 312, 311), shape=(90, 312, 312, 332), speed=(90, 334, 312, 354),
            each=(90, 355, 312, 376), living=(90, 377, 312, 397), gravity=(90, 398, 312, 418), drag=(90, 419, 312, 439), color=(90, 440, 312, 460), solve=(90, 461, 312, 481), draw=(90, 482, 312, 504), sprite=(90, 506, 312, 527))
NODE = dict(pic='4.1-06', view=(20, 160, 390, 540))


# --- the log ----------------------------------------------------------------------------------------

@functools.lru_cache(16)
def drops(take, actor='Jet'):
    """{id: [(frame, age, lifetime, x, y, z, size, alpha), ...]} of every drop in a take."""
    out = {}
    for i, s in enumerate(states_of(take)):
        for row in s.get('fx', {}).get(actor, ()):
            out.setdefault(row[0], []).append((i, *row[1:]))
    return out


def number(take, state):
    return next(i for i, s in enumerate(states_of(take)) if s is state)


@functools.lru_cache(64)
def lonely(take, first, last, n=1, side=0, near=None):
    """The n drops born between two frames that stay farthest from the others and in the picture: easy to follow with the eye."""
    states, total, found = states_of(take), len(states_of(take)), []
    for who, rows in drops(take).items():
        if not first <= rows[0][0] <= last or rows[0][1] > .06 or rows[-1][0] >= total - 1:
            continue
        if any(abs(r[4]) > 330 or r[5] > 405 for r in rows) or side and rows[len(rows) // 2][4] * side < 0:
            continue
        gaps = [min(math.hypot(q[4] - r[4], q[5] - r[5]) for q in states[r[0]]['fx']['Jet'] if q[0] != who) for r in rows[len(rows) // 5::6]]
        found.append((sum(gaps) / len(gaps) + 1.2 * rows[0][6], who))
    out = []
    for _, who in sorted(found, reverse=True):
        if all(abs(drops(take)[who][0][0] - drops(take)[o][0][0]) >= (near or 0) for o in out):
            out.append(who)
        if len(out) == n:
            break
    assert len(out) == n, (take, first, last, n, len(found))
    return tuple(out)


def past(take, who, n):
    """The drop's rows up to frame n, and whether it is still there."""
    rows = [r for r in drops(take)[who] if r[0] <= n]
    return rows, bool(rows) and rows[-1][0] == n


def speed_of(take, who, k):
    rows = drops(take)[who]
    a, b = rows[max(0, k - 1)], rows[min(len(rows) - 1, k + 1)]
    return tuple((b[i] - a[i]) * 60 / max(1, b[0] - a[0]) for i in (3, 4, 5))


def ring3(p, r=15, n=36):
    return [(p[0], p[1] + r * math.cos(math.tau * i / n), p[2] + r * math.sin(math.tau * i / n)) for i in range(n + 2)]


def dart(p, v, color, width=6, head=11):
    """An arrow in the plane that faces the camera, as strokes."""
    tip, long = tuple(a + b for a, b in zip(p, v)), math.hypot(v[1], v[2])
    if long < 4:
        return []
    uy, uz = v[1] / long, v[2] / long
    side = [(tip[0], tip[1] - head * (uy * math.cos(.5) - s * uz * math.sin(.5)), tip[2] - head * (uz * math.cos(.5) + s * uy * math.sin(.5))) for s in (1, -1)]
    return [([p, tip], color, width), ([side[0], tip, side[1]], color, width)]


# --- marks on a take ----------------------------------------------------------------------------------

def follow(take, first, last, n=1, color='gold', tail=True, at=0., side=0, near=None, r=15):
    """A ring that stays with a drop, and the way it came."""
    def lines(state):
        i, out = number(take, state), []
        for who in lonely(take, first, last, n, side, near):
            rows, here = past(take, who, i)
            if here:
                if tail and len(rows) > 1:
                    out.append(([q[3:6] for q in rows], color, 3))
                out.append((ring3(rows[-1][3:6], r), color, 5))
        return out
    return trace(lines, at)


def drop_panel(take, first, last, x=1400, w=460, side=0, at=0.):
    def text(what):
        def value(state):
            rows, here = past(take, lonely(take, first, last, 1, side)[0], number(take, state))
            if not rows:
                return '–'
            return f'{rows[-1][1]:.1f}초' if what == 'age' else '사라짐' if not here else '날아가는 중'
        return value
    return values(x, 90, '물방울 하나', [('나이', text('age')), ('상태', text('state'))], w, at)


def batches(state, take='4.1-count'):
    """A ring for every drop; the colour is the second it was born in."""
    n, out = number(take, state), []
    for row in state['fx'].get('Jet', ()):
        out.append((ring3(row[3:6], 13), (BLUE, GREEN, GOLD, RED, ivory, SUB)[min(5, drops(take)[row[0]][0][0] // 60)], 5))
    return out


def only(born):
    """Rings only for the drops of one second."""
    def lines(state, take='4.1-count'):
        return [q for row, q in zip(state['fx'].get('Jet', ()), batches(state)) if drops(take)[row[0]][0][0] // 60 == born]
    return lines


COUNT = values(1390, 90, '지금', [('지난 시간', lambda s: f"{number('4.1-count', s) / 60 + 1 / 60:.1f}초"), ('보이는 물방울', lambda s: f"{len(s['fx'].get('Jet', ()))}개")], 470, -1)


def tally(first, take='4.1-hook'):
    """Births and deaths since a frame."""
    def born(state):
        n = number(take, state)
        return f"{sum(first < r[0][0] <= n for r in drops(take).values())}개"

    def gone(state):
        n = number(take, state)
        return f"{sum(first <= r[-1][0] < n for r in drops(take).values())}개"
    return values(1330, 90, '세어 보면', [(('새로 태어난 물방울', 'green'), born), (('사라진 물방울', 'red'), gone), ('지금 보이는 물방울', lambda s: f"{len(s['fx']['Jet'])}개")], 530, 0)


def newborn(state):
    """Rings where drops have just come out."""
    return [(ring3(r[3:6], 12), 'green', 5) for r in state['fx']['Jet'] if r[1] < .1]


def goodbye(take):
    """A ring that opens where a drop has just vanished."""
    def lines(state):
        n, out = number(take, state), []
        for rows in drops(take).values():
            age = n - rows[-1][0]
            if 0 < age <= 12 and rows[-1][5] > 10:
                out.append((ring3(rows[-1][3:6], 8 + age * 1.3), 'red', 4))
        return out
    return lines


@functools.lru_cache(4)
def opening(take='4.1-hook'):
    """Half the angle of the cone the drops leave in, in degrees."""
    out = []
    for who, rows in drops(take).items():
        if rows[0][1] < .05 and len(rows) > 3:
            v = speed_of(take, who, 0)
            out.append(math.degrees(math.atan2(math.hypot(v[0], v[1]), v[2])))
    return sorted(out)[round(.98 * (len(out) - 1))]


def cone(state, high=300.):
    a = math.radians(opening())
    top = [(high * math.tan(a) * math.cos(math.tau * i / 48), high * math.tan(a) * math.sin(math.tau * i / 48), SPOUT[2] + high) for i in range(50)]
    return [(top, 'gold', 5), ([SPOUT, (0, high * math.tan(a), SPOUT[2] + high)], 'gold', 5), ([SPOUT, (0, -high * math.tan(a), SPOUT[2] + high)], 'gold', 5)]


def pushes(state, take='4.1-hook'):
    """The velocity a drop gets when it is born."""
    out = []
    for r in state['fx']['Jet']:
        if r[1] < .22:
            v = speed_of(take, r[0], 0)
            out += dart(r[3:6], tuple(x * .13 for x in v), 'gold', 5, 13)
    return out


def flight(first, last, side):
    """Velocity (gold) and pull (blue) of one drop, frame by frame."""
    def lines(state, take='4.1-hook'):
        n, who = number(take, state), lonely(take, first, last, 1, side)[0]
        rows, here = past(take, who, n)
        if not here:
            return []
        p, v = rows[-1][3:6], speed_of(take, who, len(rows) - 1)
        return [([q[3:6] for q in rows], SUB, 3), (ring3(p, 13), ivory, 4), *dart(p, tuple(x * .2 for x in v), 'gold', 7, 15), *dart(p, (0, 0, -70), 'blue', 7, 15)]
    return lines


# --- films on a board -----------------------------------------------------------------------------------

def at_time(dt, a, b):
    return min(b, a + round(dt * 60))


def window(im, rect, take, index, x=.5, color=LINE):
    """One frame of a take in rect, its visible band at full height. Returns the function from the level to the screen."""
    x0, y0, x1, y1 = rect
    s = (y1 - y0) / 914
    half = (x1 - x0) / s / 1920 / 2
    left = max(0., min(1 - 2 * half, x - half))
    play(im, rect, take, index, (left, 83 / 1080, left + 2 * half, 997 / 1080), color)
    state = states_of(take)[index]

    def at(p):
        q = seen(state, p)
        return x0 + (q[0] - left * 1920) * s, y0 + (q[1] - 83) * s
    return at


def film(im, take, index):
    _, pic = moment((take, index, index), 0)
    im.paste(pic.crop((0, 83, W, 997)), (0, 0))
    state = states_of(take)[index]

    def at(p):
        q = seen(state, p)
        return q[0], q[1] - 83
    return at


def sketch(im, strokes, clip=(0, 0, W, EDGE)):
    """Smooth lines in screen pixels: [(points, colour, width), ...]."""
    for pts, color, width in strokes:
        if len(pts) < 2:
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        a, b = max(clip[0], int(min(xs)) - width - 2), max(clip[1], int(min(ys)) - width - 2)
        c, d = min(clip[2], int(max(xs)) + width + 3), min(clip[3], int(max(ys)) + width + 3)
        if c - a < 2 or d - b < 2:
            continue
        mask = Image.new('L', ((c - a) * 3, (d - b) * 3), 0)
        ImageDraw.Draw(mask).line([((x - a) * 3, (y - b) * 3) for x, y in pts], fill=255, width=width * 3, joint='curve')
        im.paste(Image.new('RGB', (c - a, d - b), COLORS.get(color, color)), (a, b), mask.resize((c - a, d - b), LANCZOS))


def loop(x, y, r):
    return [(x + r * math.cos(math.tau * i / 40), y + r * math.sin(math.tau * i / 40)) for i in range(42)]


def rings(im, at, state, who, color=GOLD, r=24, clip=(0, 0, W, EDGE), width=5):
    """A ring around some of a frame's drops."""
    for row in state['fx']['Jet']:
        if row[0] in who:
            x, y = at(row[3:6])
            sketch(im, [(loop(x, y, r), color, width)], clip)


def head(im, text, color=GOLD, y=48, size=46, x=960):
    tx(im, (x, y), text, size, color, 'mm')


def two(im, left, right, names, on=(0, 1), top=96):
    """Two takes side by side: (name, frame). Returns both functions from the level to the screen."""
    out = []
    for k, (take, index) in enumerate((left, right)):
        rect = (40 + 936 * k, top, 944 + 936 * k, 880)
        out.append(window(im, rect, take, index, color=GOLD if k in on else LINE))
        tx(im, (492 + 936 * k, top / 2 + 2), names[k], 44, GOLD if k in on else SUB, 'mm')
    return out


# --- particle, emitter, system ------------------------------------------------------------------------------

FROZEN = 330


@functools.lru_cache(2)
def three_drops(take='4.1-hook'):
    """One that rises on the left, one near the top on the right, one that falls."""
    rows = {r[0]: r for r in states_of(take)[FROZEN]['fx']['Jet']}
    out = []
    for test in (lambda v, y: v > 250 and y < -14, lambda v, y: abs(v) < 170 and y > 60, lambda v, y: v < -200 and y < -60):
        best = None
        for who, r in rows.items():
            k = FROZEN - drops(take)[who][0][0]
            if who in out or r[5] < 40 or r[5] > 400 or r[7] < .25 or not test(speed_of(take, who, k)[2], r[4]):
                continue
            gap = min(math.hypot(q[4] - r[4], q[5] - r[5]) for q in rows.values() if q[0] != who)
            if best is None or gap > best[0]:
                best = gap, who
        out.append(best[1])
    return tuple(out)


def each_has(im, t, starts, j, dt):
    """3: every particle carries its own place, speed, size, colour and age."""
    index = min(FROZEN, FROZEN - 200 + round(t * 60)) if j < 2 else FROZEN
    at, state = film(im, '4.1-hook', index), states_of('4.1-hook')[index]
    if j < 2:
        if j:
            rings(im, at, state, {r[0] for k, r in enumerate(sorted(state['fx']['Jet'], key=lambda r: r[0])) if k % 9 == 0}, r=20)
        return
    rows = {r[0]: r for r in state['fx']['Jet']}
    places = ((50, 470), (1430, 60), (50, 60))
    for k, who in enumerate(three_drops()):
        q = ramp(dt, .15 + .35 * k, .5 + .35 * k) if j == 2 else 1
        if q <= 0:
            continue
        r, (x, y) = rows[who], places[k]
        v = speed_of('4.1-hook', who, FROZEN - drops('4.1-hook')[who][0][0])
        px, py = at(r[3:6])
        layer = im.copy()
        edge = x + 440 if x < 900 else x
        sketch(layer, [(loop(px, py, 25), GOLD, 5), ([(px + (25 if edge > px else -25), py), (edge, y + 190)], GOLD, 3)])
        box(layer, (x, y, x + 440, y + 384), '#131A20', 14, GOLD, 3)
        for i, (name, value) in enumerate((('자리', f'높이 {r[5] / 100:.1f} m'), ('속도', f"{'위로' if v[2] > 0 else '아래로'} {abs(v[2]) / 100:.1f} m/s"), ('크기', f'{r[6]:.1f}'), ('색', f'흰색, 진하기 {r[7]:.1f}'), ('나이', f'{r[1]:.1f}초'))):
            tx(layer, (x + 28, y + 46 + 73 * i), name, 34, SUB)
            tx(layer, (x + 412, y + 46 + 73 * i), value, 36, ivory, 'rm')
        im.paste(Image.blend(im, layer, q))


def words(im, t, starts, j, dt):
    """6: particle, emitter, system."""
    cards(im, t, starts, [(0, '파티클 (Particle)', '알갱이 하나', drop_close(), None), (1, '이미터 (Emitter)', '알갱이를 내보내는 장치', ('4.1-hook', 300), (690, 560, 1230, 890)), ((2, 3), '시스템 (System)', '이미터를 묶은 것', ('4.1-rocket', 240), (250, 130, 1670, 1000))], size=(560, 400), top=130)
    if j == 3:
        q = ramp(dt, .1, .5)
        layer = im.copy()
        tx(layer, (960, 800), '레벨에 놓는 것은  시스템', 56, GOLD, 'mm')
        im.paste(Image.blend(im, layer, q))


@functools.lru_cache(2)
def drop_close():
    """One drop of the film, large."""
    take = '4.1-hook'
    who = lonely(take, 200, 330, 1)[0]
    r = drops(take)[who][len(drops(take)[who]) // 3]
    x, y = seen(states_of(take)[r[0]], r[3:6])
    pic = pic_of((take, r[0]))
    return pic.crop((round(x - 46), round(y - 33), round(x + 46), round(y + 33)))


# --- groups -----------------------------------------------------------------------------------------------------

GROUPS = (('update', '이미터 업데이트', '분수가', '매 순간'), ('spawn', '파티클 스폰', '물방울이', '태어날 때 한 번'), ('each', '파티클 업데이트', '물방울마다', '매 순간'), ('draw', '렌더', '물방울을', '화면에 그리기'))
PARTS = dict(update=(90, 204, 312, 268), spawn=(90, 269, 312, 354), each=(90, 355, 312, 481), draw=(90, 482, 312, 528))


def groups(im, t, starts, j, dt, show=(None, 0, 1), base_frame=0):
    """14-16: which part of the list acts on what, and when. show[j] = group, None or '?'."""
    at = paste_at(im, '4.1-06', 60, 52, 2.28, (87, 180, 315, 535))
    index = base_frame + round(t * 60)
    index %= 640
    k = show[j]
    rect = (640, 52, 1860, 633)
    here, state = window(im, rect, '4.1-hook', index), states_of('4.1-hook')[index]
    if k is None or k == '?':
        if k == '?':
            for g in GROUPS[:3]:
                corners(im, at, PARTS[g[0]]) if (t * 1.4) % 3 // 1 == GROUPS.index(g) else None
            tx(im, (1250, 752), '1초에 몇 개를 만들지는?', 60, GOLD, 'mm')
        return
    part, name, who, when = GROUPS[k]
    if k == 0:
        x, y = here(SPOUT)
        sketch(im, [(loop(x, y - 6, 44 + 5 * math.sin(t * 7)), GOLD, 7)], rect)
    elif k == 1:
        rings(im, here, state, {r[0] for r in state['fx']['Jet'] if r[1] < .09}, r=20, clip=rect)
    else:
        rings(im, here, state, {r[0] for i, r in enumerate(sorted(state['fx']['Jet'], key=lambda r: r[0])) if r[0] % 5 == 0}, r=17, clip=rect, width=4)
    layer = im.copy()
    tx(layer, (1250, 698), name, 46, GREEN, 'mm')
    tx(layer, (1250, 800), f'{who}   ·   {when}', 62, ivory, 'mm')
    im.paste(Image.blend(im, layer, ramp(dt, .1, .45)))
    a, b, c, d = PARTS[part]
    (a, b), (c, d) = at(a, b), at(c, d)
    return round(a), round(b), round(c), round(d)


def together(im, t, starts, j, dt):
    """20: drops born together, gone at different moments."""
    take, first = '4.1-hook', 200
    who = [w for w, r in sorted(drops(take).items(), key=lambda x: x[1][0][0]) if first <= r[0][0] <= first + 6][:6]
    lives = [drops(take)[w] for w in who]
    n = min(first + 118, first + round(t * 60 * .62))
    at, state = window(im, (40, 60, 900, 860), take, n), states_of(take)[n]
    rings(im, at, state, set(who), r=22, clip=(40, 60, 900, 860))
    x0, x1, secs = 1010, 1840, 2.
    to = lambda s: x0 + (x1 - x0) * s / secs
    if j:
        box(im, (round(to(1.4)), 110, round(to(1.75)), 780), '#2A2E1C', 6)
        tx(im, ((to(1.4) + to(1.75)) / 2, 78), '1.4 ~ 1.75초', 36, GOLD, 'mm')
    for s in (0, .5, 1, 1.5, 2):
        ln(im, [(to(s), 110), (to(s), 780)], '#33414A', 2)
        tx(im, (to(s), 816), f'{s:g}초', 30, SUB, 'mm')
    for i, rows in enumerate(sorted(lives, key=lambda r: r[0][2])):
        y, seconds = 162 + 104 * i, min(rows[-1][1], max(0., (n - rows[0][0]) / 60))
        box(im, (x0, y - 17, max(x0 + 20, round(to(seconds))), y + 17), PALE if n <= rows[-1][0] else '#61737E', 8)
        if n > rows[-1][0]:
            sketch(im, [(loop(to(rows[-1][1]), y, 19), RED, 5)])


def product(im, t, starts, j, dt):
    """23: how many are seen."""
    head(im, '보이는 개수', GOLD, 130, 74)
    q = ramp(t, starts[1], starts[1] + .4)
    layer = im.copy()
    for x0, x1, name, small, c in ((150, 830, '1초에 태어나는 개수', 'Spawn Rate', GREEN), (1090, 1770, '수명', 'Lifetime', BLUE)):
        box(layer, (x0, 280, x1, 480), PANEL, 16, c, 4)
        tx(layer, ((x0 + x1) / 2, 350), name, 56, ivory, 'mm')
        tx(layer, ((x0 + x1) / 2, 430), small, 38, c, 'mm')
    tx(layer, (960, 380), '×', 90, ivory, 'mm')
    tx(layer, (960, 214), '=', 60, SUB, 'mm')
    if q > 0:
        im.paste(Image.blend(im, layer, q))
    if j >= 1 and t > starts[1] + 1.2:
        q = ramp(t, starts[1] + 1.2, starts[1] + 1.6)
        layer = im.copy()
        tx(layer, (960, 600), '방금 본 분수:   1초에 10개  ×  2초  =  20개', 50, ivory, 'mm')
        im.paste(Image.blend(im, layer, q))
    if j == 2:
        layer = im.copy()
        tx(layer, (960, 740), '성겨 보이면   →   둘 다 살펴보기', 56, GOLD, 'mm')
        im.paste(Image.blend(im, layer, ramp(dt, .1, .5)))


# --- the tap -------------------------------------------------------------------------------------------------------

def lifelines(im, take, n, cut=False):
    """Every bar is one drop of the film, from its birth to its end; the bar on top is the emitter."""
    x0, x1, secs = 1080, 1850, 4.
    to = lambda s: x0 + (x1 - x0) * s / secs
    now = n / 60
    for s in range(5):
        ln(im, [(to(s), 150), (to(s), 822)], '#33414A', 2)
        tx(im, (to(s), 852), f'{s}초', 30, SUB, 'mm')
    tx(im, (x0 - 20, 118), '분수', 38, GOLD, 'rm')
    tx(im, (x0 - 20, 214), '물방울', 38, PALE, 'rm')
    box(im, (x0, 98, max(x0 + 12, round(to(min(now, 2.)))), 138), GOLD, 8)
    lives = sorted(drops(take).values(), key=lambda r: r[0][0])
    for i, rows in enumerate(lives[::max(1, len(lives) // 16)][:16]):
        y, a, b = 196 + 39 * i, rows[0][0] / 60, (rows[-1][0] + 1) / 60
        if now > a:
            box(im, (round(to(a)), y - 11, max(round(to(a)) + 8, round(to(min(b, now)))), y + 11), PALE if now <= b else '#61737E', 5)
        if now > b:
            circle(im, to(b), y, 9, RED)
    ln(im, [(to(min(now, secs)), 84), (to(min(now, secs)), 822)], ivory, 4)


def tap(im, t, starts, j, dt, runs=(), names=()):
    """24, 26: the film on the left, everybody's lifetime on the right. runs[j] = (take, from, to)."""
    take, a, b = runs[j]
    n = at_time(dt, a, b) if isinstance(b, int) else a                       # a row's name instead of a frame: where the setting is
    if isinstance(b, str):
        here = paste_at(im, '4.1-06', 170, 60, 2.105, (20, 160, 305, 540))
        lifelines(im, take, n)
        (x0, y0), (x1, y1) = here(*ROWS[b][:2]), here(*ROWS[b][2:])
        return round(x0) - 4, round(y0) - 4, round(x1) - 14, round(y1) + 4
    window(im, (40, 60, 900, 860), take, n)
    lifelines(im, take, n)
    if names and names[j]:
        x = 470
        w = font(46).getlength(names[j]) + 60
        box(im, (round(x - w / 2), 80, round(x + w / 2), 164), INK, 12, GOLD, 4)
        tx(im, (x, 121), names[j], 46, ivory, 'mm')


# --- fading ----------------------------------------------------------------------------------------------------------

@functools.lru_cache(2)
def fade_curve(take='4.1-hook'):
    """(share of the lifetime, alpha) as the drops of the film really had it."""
    marks = sorted((r[1] / r[2], r[7]) for rows in drops(take).values() for r in rows[::5])
    grid = [i / 60 for i in range(61)]
    out = []
    for g in grid:
        close = [a for s, a in marks if abs(s - g) < .02]
        out.append((g, sum(close) / len(close)) if close else None)
    return [p for p in out if p]


PLOT = (150, 130, 860, 740)


def plot(im, lit=''):
    x0, y0, x1, y1 = PLOT
    ln(im, [(x0, y0 - 30), (x0, y1), (x1 + 30, y1)], GOLD if False else '#7C8E99', 5)
    sketch(im, [([(x0 + (x1 - x0) * s, y1 - (y1 - y0) * a) for s, a in fade_curve()], RED, 7)])
    for x, name in ((x0, '태어남'), (x1, '사라짐')):
        tx(im, (x + (30 if x == x0 else -10), y1 + 48), name, 38, GOLD if 'x' in lit else SUB, 'mm')
    tx(im, (x0 - 24, y0 + 4), '진함', 38, GOLD if 'y' in lit else SUB, 'rm')
    tx(im, (x0 - 24, y1 - 24), '투명', 38, GOLD if 'y' in lit else SUB, 'rm')
    if 'x' in lit:
        base.shaft(im, (x0 + 130, y1 + 48), (x1 - 110, y1 + 48), GOLD, 1., 8)
    if 'y' in lit:
        base.shaft(im, (x0 - 60, y1 - 70), (x0 - 60, y0 + 50), GOLD, 1., 8)


def fading(im, t, starts, j, dt, many=False):
    """31, 32: the curve of Scale Color and the drops that read it."""
    take, rect = '4.1-hook', (1000, 60, 1860, 860)
    if not many and j == 0:
        n = at_time(dt, 90, 330)
        at, state = film(im, take, n), states_of(take)[n]
        rings(im, at, state, set(lonely(take, 90, 110, 1)) | set(lonely(take, 180, 200, 1)), r=28)
        return
    first = 340 if many else 200
    n = min(719, first + round((t - (0 if many else starts[1])) * 60))
    who = set(lonely(take, first - 80, first + 40, 5, 0, 14)) if many else set(lonely(take, first, first + 8, 1)) | set(lonely(take, first + 118, first + 126, 1)) | set(lonely(take, first + 236, first + 244, 1))
    at, state = window(im, rect, take, n), states_of(take)[n]
    if not many and j == 1:
        here = paste_at(im, '4.1-17', 60, 60, 2.02, (0, 152, 409, 545))
        rings(im, at, state, who, r=26, clip=rect)
        a, b = here(70, 318), here(396, 449)
        return round(a[0]), round(a[1]), round(b[0]), round(b[1])
    everybody = many and j == 2
    plot(im, '' if many else 'x' if j == 2 else 'xy')
    x0, y0, x1, y1 = PLOT
    for row in state['fx']['Jet']:
        if everybody and row[0] % 2 == 0 or row[0] in who:
            x, y = x0 + (x1 - x0) * row[1] / row[2], y1 - (y1 - y0) * row[7]
            circle(im, x, y, 10 if everybody else 17, PALE if everybody and row[0] not in who else GOLD, INK, 3)
    if not everybody:
        rings(im, at, state, who, r=26, clip=rect)


# --- the plate and its material -------------------------------------------------------------------------------------------

@functools.lru_cache(8)
def slope(n):
    """RadialGradientExponential with centre 0.5, 0.5 and radius 0.5 over a square, as measured for lesson 3.3."""
    y, x = np.mgrid[0:n, 0:n] / (n - 1)
    return 1 - np.exp(-2.333333 * np.clip(1 - np.hypot(x - .5, y - .5) / .5, 0, 1) ** 2)


@functools.lru_cache(16)
def tile(n, color=(255, 255, 0), round_=False, share=1.):
    """A square of one colour over a checkerboard, see-through where the slope is low."""
    y, x = np.mgrid[0:n, 0:n]
    ground_ = np.where(((x // (n // 8)) + (y // (n // 8))) % 2, 44, 30)[..., None] * np.ones(3)
    a = (slope(n) if round_ else np.ones((n, n)))[..., None]
    a = 1 - share + share * np.clip(a * 1.1, 0, 1) if round_ else a
    return Image.fromarray(np.uint8(ground_ * (1 - a) + np.array(color) * a))


def grey_slope(n):
    return Image.fromarray(np.uint8(np.clip(slope(n) * 1.1, 0, 1) * 255)).convert('RGB')


def put(im, pic, x, y, color=LINE, width=3):
    im.paste(pic, (round(x), round(y)))
    ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + pic.width + 2, y + pic.height + 2), outline=color, width=width)


def corner_cut(im, t, starts, j, dt):
    """34: a square plate that looks round."""
    if j == 0:
        n = at_time(dt, 60, 230)
        film(im, '4.1-plates', n)
        under = im.copy()
        film(im, '4.1-rounds', n)
        im.paste(Image.blend(under, im, ramp(dt, .9, 1.5)))
        return
    s, y = 440, 190
    q = 0 if j == 1 else ramp(dt, .2, 1.1)
    white = (225, 238, 255)
    put(im, tile(s, white), 120, y)
    put(im, grey_slope(s), 740, y)
    put(im, tile(s, white, True, round(q, 2)), 1360, y, GOLD if j == 2 else LINE, 5 if j == 2 else 3)
    for x, name in ((340, '네모난 판'), (960, '머티리얼의 불투명한 정도'), (1580, '눈에 보이는 모습')):
        tx(im, (x, y - 60), name, 44, ivory, 'mm')
    for x, name in ((650, '×'), (1270, '=')):
        tx(im, (x, y + s / 2), name, 90, SUB, 'mm')
    if j == 2:
        for cx, cy in ((800, 60), (1120, 60), (800, 380), (1120, 380)):
            sketch(im, [(loop(cx, y + cy, 46), RED, 5)])
        tx(im, (960, y + s + 84), '하얀 곳은 남고, 까만 귀퉁이는 투명해진다', 48, GOLD, 'mm')


def round_nodes(im, t, starts, j, dt):
    """37: the circle, its centre and its radius."""
    if j < 3:
        at = paste_at(im, '4.1-37', 120, 40, 1.3, (60, 0, 846, 642))
        return tuple(round(v) for v in (*at(100, 368), *at(432, 548)))
    at = paste_at(im, '4.1-41', 60, 40, 1.54, (40, 100, 740, 640))
    if j < 5:
        a, b, c, d = (62, 358, 180, 482) if j == 3 else (114, 542, 238, 612)
        return tuple(round(v) for v in (*at(a, b), *at(c, d)))
    q = ramp(dt, .1, .6)
    layer = im.copy()
    put(layer, grey_slope(560), 1250, 130, GOLD, 5)
    tx(layer, (1530, 754), '가운데가 1, 가장자리가 0', 46, GOLD, 'mm')
    im.paste(Image.blend(im, layer, q))


def to_opacity(im, t, starts, j, dt):
    """38: the circle decides how opaque the square is."""
    at = paste_at(im, '4.1-41', 40, 60, 1.18, (30, 30, 1100, 695))
    q = 0 if j == 0 else 1 if j == 2 else ramp(dt, .2, 1.)
    put(im, tile(500, (255, 255, 0), True, round(q, 2)), 1366, 130, GOLD if j else LINE, 5 if j else 3)
    tx(im, (1616, 74), '노란 네모' if q < .6 else '둥근 노란빛', 44, ivory, 'mm')
    if j == 1:
        tx(im, (1616, 690), '가운데는 진하고 귀퉁이는 투명', 40, GOLD, 'mm')
    if j == 2:
        for k, name in enumerate(('적용', '저장')):
            x = 1460 + 310 * k
            box(im, (x - 130, 690, x + 130, 780), '#1A73D9', 12)
            tx(im, (x, 734), name, 46, ivory, 'mm')
    if j == 0:
        (a, b), (c, d) = at(814, 248), at(908, 276)
        return round(a), round(b), round(c), round(d)


def thumb(n=120):
    return tile(n, (255, 255, 0), True)


def assign(im, t, starts, j, dt):
    """39: drag the material into the slot."""
    s = 2.3
    at = paste_at(im, '4.1-31', 50, 90, s, (0, 0, 372, 140))
    q = 0 if j < 2 else ramp(dt, .3, 1.5) if j == 2 else 1
    slot = at(115, 82)
    x, y = 330 + (slot[0] - 330) * q, 610 + (slot[1] - 610) * q
    if q >= .98:
        im.paste(thumb(108), (round(slot[0]), round(slot[1])))
        a, b = at(172, 82), at(324, 102)
        box(im, (round(a[0]) + 6, round(a[1]), round(b[0]) - 40, round(b[1])), '#0F0F0F', 4)
        tx(im, (a[0] + 18, (a[1] + b[1]) / 2), 'MySpriteMaterial', 28, ivory)
    else:
        box(im, (290, 560, 760, 790), '#20272C', 14, LINE, 3)
        im.paste(thumb(120), (330, 610))
        tx(im, (480, 650), '머티리얼', 30, SUB)
        tx(im, (290 + 235, 760), 'MySpriteMaterial', 34, ivory, 'mm')
        if 0 < q:
            im.paste(thumb(108), (round(x), round(y)))
            base.pointer(im, (round(x) + 60, round(y) + 60), 0)
    n = 60 + round(t * 60)
    under = im.copy()
    window(under, (960, 60, 1870, 860), '4.1-plain', min(470, n))
    if j == 3:
        window(im, (960, 60, 1870, 860), '4.1-yellow', min(410, n), color=GOLD)
        im.paste(Image.blend(under, im, ramp(dt, 0, .4)))
    else:
        im.paste(under)
        (a, b), (c, d) = at(28, 76), at(345, 130)
        return (round(a), round(b), round(c), round(d)) if j == 1 else None


def keep_fading(im, t, starts, j, dt):
    """40: the own material does not read the particle's colour yet."""
    if j == 0:
        n = at_time(dt, 40, 300)
        at = two(im, ('4.1-plain', n), ('4.1-yellow', n), ('처음 머티리얼   서서히', '내 머티리얼   그대로 있다가 뚝'), (1,))
        state, who = states_of('4.1-plain')[n], set(lonely('4.1-plain', 40, 70, 1)) | set(lonely('4.1-plain', 150, 180, 1))
        for k in (0, 1):
            rings(im, at[k], state, who, r=26, clip=(40 + 936 * k, 96, 944 + 936 * k, 880))
        return
    if j == 4:
        at = two(im, ('4.1-yellow', at_time(dt, 40, 300)), ('4.1-fades', at_time(dt, 40, 300)), ('고치기 전', '고친 뒤   서서히'), (1,))
        return
    a = node(im, 120, 120, 560, 'RadialGradientExponential', ['CenterPosition', 'Radius'], [' '], '#3A5F7A')
    b = node(im, 120, 480, 560, 'ParticleColor', [], ['RGB', ('R', RED), ('G', GREEN), ('B', BLUE), 'A'], '#7A3A3A', ('A',) if j == 3 else (), edge=GOLD if j == 1 else LINE)
    out = node(im, 1430, 200, 400, 'MySpriteMaterial', ['이미시브 컬러', '오파시티'], [], '#5C5348', ('오파시티',))
    if j == 1:
        wire(im, a[' '], out['오파시티'])
        tx(im, (1090, 690), '아직 읽지 않는 값', 48, GOLD, 'mm')
        return
    m = node(im, 890, 420, 330, 'Multiply', ['A', 'B'], ['  '], '#3F5A3A', edge=GOLD)
    q = 1 if j == 3 else ramp(dt, .2, .8)
    wire(im, a[' '], m['A'], q)
    wire(im, m['  '], out['오파시티'], q)
    if j == 3:
        wire(im, b['A'], m['B'], ramp(dt, .2, .9), GOLD, 7)
        tx(im, (1420, 700), '원  ×  파티클의 진하기', 50, GOLD, 'mm')


# --- saving, placing, checking ---------------------------------------------------------------------------------------------

def overview(im, added=False, old=1.):
    """The System Overview of 4.1-09 with the lesson's names. added: the saved emitter stands at the right;
    old: how much of the first Fountain box is still there. Returns the function from capture pixels to the screen."""
    s = 1.5
    at = paste_at(im, '4.1-09', 60, 40, s, (277, 180, 1092, 740))
    if old < 1:
        # the grid of the graph repeats every 160 pixels: an empty cell laid over the box and its shadow
        # (the cell starts at 442 because the line at 440 is the darker middle line of the graph)
        a, b, c, d = 745, 252, 992, 740
        cell, patch = pic_of('4.1-09').crop((442, 580, 602, 740)), Image.new('RGB', (c - a, d - b))
        for x in range(442 + (a - 442) // 160 * 160, c, 160):
            for y in range(260 + (b - 260) // 160 * 160, d, 160):
                patch.paste(cell, (x - a, y - b))
        patch = patch.resize((round((c - a) * s), round((d - b) * s)), LANCZOS)
        x, y = (round(v) for v in at(a, b))
        im.paste(Image.blend(patch, im.crop((x, y, x + patch.width, y + patch.height)), old), (x, y))
    (a, b), (c, d) = at(452, 270), at(640, 290)
    box(im, (round(a), round(b), round(c), round(d)), '#1F6377', 3)
    tx(im, (a + 4, (b + d) / 2), 'MyNiagara', 27, ivory)
    if added:
        copy = pic_of('4.1-09').crop((757, 264, 976, 742)).resize((round(219 * s), round(478 * s)), LANCZOS)
        x, y = 1400, round(at(757, 264)[1])
        im.paste(copy, (x, y))
        box(im, (x + round(68 * s), y + round(8 * s), x + round(200 * s), y + round(28 * s)), '#8C4A22', 4)
        tx(im, (x + 70 * s, y + 18 * s), 'MyFountain', 27, ivory)
    return at


def rebase(part, was, now, ink, ink_now=None):
    """Give a row of a capture another ground colour and keep its letters: part is a view into the picture's array."""
    p, was, now, ink = part.astype(float), np.array(was, float), np.array(now, float), np.array(ink, float)
    v = ink - was
    share = (p - was) @ v / (v @ v)
    ok = (np.abs(p - was - share[..., None] * v).max(axis=2) < 16) & (share > -.1) & (share < 1.1)
    out = now + np.clip(share, 0, 1)[..., None] * ((ink if ink_now is None else np.array(ink_now, float)) - now)
    part[ok] = out[ok].round().astype(np.uint8)


ADD = (0, 30, 870, 790)          # the part of 4.2-02 that scene 45 shows
ADD_S = 1.12


@functools.lru_cache(2)
def add_window(found=False):
    """The window that adds an emitter (4.2-02: UE 5.8, the wiki's own project) with the lesson's name on the saved emitter.
    found: All is chosen on the left and the name is typed, so only that emitter is left."""
    a, b, c, d = ADD
    src = pic_of('4.2-02').convert('RGB')
    arr = np.asarray(src.crop(ADD)).copy()
    x, y = 425, 550          # the tile of the saved emitter
    if found:
        rebase(arr[121 - b:146 - b, 0:259], (64, 87, 111), (26, 26, 26), (255, 255, 255), (192, 192, 192))
        rebase(arr[96 - b:121 - b, 0:259], (26, 26, 26), (64, 87, 111), (192, 192, 192), (255, 255, 255))
        arr[70 - b:, 264:] = 36
        arr[76 - b:310 - b, 266:422] = np.asarray(src.crop((416, 546, 572, 780)))
        arr[40 - b:61 - b, 354:480] = 15
        x, y = 275, 80
    s = ADD_S
    pic = Image.fromarray(arr).resize((round((c - a) * s), round((d - b) * s)), LANCZOS)
    box(pic, tuple(round(v * s) for v in (x + 2, y + 142 - b, x + 138, y + 172 - b)), '#383838', 0)
    tx(pic, ((x + 5) * s, (y + 157 - b) * s), 'MyFountain', round(15 * s), '#C0C0C0')
    if found:
        tx(pic, (359 * s, (50 - b) * s), 'MyFountain', round(15 * s), '#E0E0E0')
    return pic


def second_emitter(im, t, starts, j, dt):
    """45: Add Emitter on an empty place, then the saved emitter in the window that opens."""
    if j < 2:
        at = overview(im)
        x, y = at(480, 560)
        draw_dialog(im, dialog(round(x), round(y) - 120, 420, '빈 곳 메뉴', [('이미터 추가', 'text'), ('코멘트 추가', 'text')], mark=0 if j == 1 else None))
        if j == 0:
            draw_mouse(im, mouse(round(x) - 110, round(y), 'R'))
        return
    pic = add_window(False) if j < 4 else Image.blend(add_window(False), add_window(True), ramp(dt, .7, 1.))
    x, y = (W - pic.width) // 2, 30
    im.paste(pic, (x, y))
    ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + pic.width + 2, y + pic.height + 2), outline=LINE, width=3)
    a, b, c, d = ((425, 550, 564, 773), (0, 96, 259, 121), (330, 37, 866, 63))[j - 2]
    return tuple(round(v) for v in (x + a * ADD_S, y + (b - ADD[1]) * ADD_S, x + c * ADD_S, y + (d - ADD[1]) * ADD_S))


@functools.lru_cache(2)
def emitter_menu(delete=False):
    """The menu of the emitter's title (4.1-50) without the highlight of scene 44; delete: Delete is the row under the mouse."""
    arr = np.asarray(pic_of('4.1-50').convert('RGB')).copy()
    rebase(arr[336:370, 131:468], (0, 112, 224), (56, 56, 56), (255, 255, 255))
    if delete:
        rebase(arr[457:487, 133:468], (56, 56, 56), (0, 112, 224), (255, 255, 255))
    return Image.fromarray(arr).resize((round(468 * 1.45), round(585 * 1.45)), LANCZOS)


def leave_one(im, t, starts, j, dt):
    """46: the first Fountain box is deleted and the saved emitter stays."""
    if j in (2, 3):
        pic = emitter_menu(j == 3 and dt > .45)
        x, y = (W - pic.width) // 2, 33
        im.paste(pic, (x, y))
        ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + pic.width + 2, y + pic.height + 2), outline=LINE, width=3)
        if j == 2:
            draw_mouse(im, mouse(x + pic.width + 190, 300, 'R'))
        a, b, c, d = (4, 2, 180, 30) if j == 2 else (131, 457, 466, 486)
        return tuple(round(v) for v in (x + a * 1.45, y + b * 1.45, x + c * 1.45, y + d * 1.45))
    at = overview(im, True, 1. if j < 2 else 1 - ramp(dt, .15, .7))
    if j < 2:
        (a, b), (c, d) = at(757, 264), at(976, 740)
        return round(a) - 6, round(b) - 6, round(c) + 6, round(d) + 6


def which(im, t, starts, j, dt):
    """48: what looks wrong tells which module to open."""
    cards(im, t, starts, [(0, 'Initialize Particle', '너무 작을 때', ('4.1-yellow', 200), (640, 200, 1280, 700)), (1, 'Gravity Force', '자꾸 떨어질 때', ('4.1-hook', 420), (560, 300, 1360, 930)), ((2, 3), 'Add Velocity', '엉뚱한 쪽으로 갈 때', ('4.1-wide', 200), (300, 120, 1620, 990))], size=(560, 420), top=110)
    if j == 3:
        layer = im.copy()
        tx(layer, (960, 790), '달라진 점   →   열어 볼 모듈', 56, GOLD, 'mm')
        im.paste(Image.blend(im, layer, ramp(dt, .1, .5)))


def halves(im, t, starts, j, dt, answer=False):
    """49, 50: half the lifetime or half the number."""
    n = round(t * 60) % 330
    names = ('수명을 반으로', '개수를 반으로')
    if not answer and j < 1:
        film(im, '4.1-plain', min(470, n))
        return
    on = (1,) if j == 3 and not answer or j >= 2 and answer else (0, 1) if j == 4 and not answer or j == 0 else (0,)
    if not answer and j in (1, 2):
        left, right = ('4.1-short', n), ('4.1-plain', n)
        two(im, left, right, (names[0], '처음 분수'), (0,) if j == 1 else (1,))
        return
    at = two(im, ('4.1-short', n), ('4.1-half', n), names, on)
    for k, take in enumerate(('4.1-short', '4.1-half')):
        if answer and k in on:
            state = states_of(take)[n]
            clip = (40 + 936 * k, 96, 944 + 936 * k, 880)
            who = {r[0] for r in state['fx']['Jet'] if r[0] % 6 == 0}
            for row in state['fx']['Jet']:
                if row[0] in who:
                    rows = [q for q in drops(take)[row[0]] if q[0] <= n]
                    sketch(im, [([at[k](q[3:6]) for q in rows], GOLD, 2), (loop(*at[k](row[3:6]), 17), GOLD, 4)], clip)
    if not answer:
        tx(im, (960, 480), '?', 150, GOLD, 'mm')


# --- scenes --------------------------------------------------------------------------------------------------------------------

def part(name, title, note='', cue=0, over=(), **more):
    return S(cue, title, note, ROWS[name], over=over, **NODE, **more)


PLACES = [chip(x, y, name, 'gold', .1, 40) for x, y, name in ((136, 560, '미리 보기'), (560, 700, '시스템 개요'), (1230, 430, '디테일'), (690, 1130, '타임라인'))]
# 4.1-09, 4.1-51 and 4.1-52 are captures of the wiki's own project (YamYami_Niagara, YamYam_Fountain): wherever such a name shows,
# the name the lesson says is laid over it and the step is labelled as a remade screen
SYSTEM_TITLE = field((452, 270, 640, 290), 'MyNiagara', '#1F6377', at=-1)
NAMED = [field((118, 33, 288, 59), 'MyNiagara', '#242424', '#F0F0F0', at=-1, pad=3), field((586, 154, 782, 184), 'MyNiagara', '#131313', '#8A8A8A', at=-1, pad=47), SYSTEM_TITLE]
TILE = field((527, 267, 660, 290), 'MyNiagara', '#383838', '#C0C0C0', at=-1, pad=3)
SAVED = [field((94, 30, 252, 51), 'MyFountain', '#242424', '#F0F0F0', at=-1, pad=3), field((850, 124, 1030, 151), 'MyFountain', '#101010', '#8A8A8A', at=-1, pad=44), field((880, 236, 998, 258), 'MyFountain', '#4A2611', '#E8E8E8', at=-1, pad=2)]
CONE = [field((122, 218, 222, 237), 'Cone', at=-1), field((8, 243, 372, 458), '', '#242424', at=-1)]          # the rows below are those of Sphere: covered
SCENES = {
    1: dict(take='4.1-hook', track=[(0, 170), (170, 370), (370, 520), (520, 640)], steps=[
        S(0, '분수에서', '물방울 하나만 따라가기', over=[follow('4.1-hook', 18, 40, side=1), drop_panel('4.1-hook', 18, 40, side=1)]), S(1, '위로 솟았다가 사라진다', over=[follow('4.1-hook', 176, 200, side=-1), drop_panel('4.1-hook', 176, 200, side=-1)]),
        S(2, '분수는 끊기지 않는다'), S(3, '왜 그럴까?')]),
    2: [S(0, '4.1 나이아가라 시스템 이해하기', pic=('4.1-hook', 60, 200)), S(1, '이펙트를 만드는 도구', pic=('4.1-rocket', 0, 100)), S(2, '나이아가라 (Niagara)', pic=('4.1-rocket', 100, 260)), S(3, '분수 만들기', pic=('4.1-plain', 0, 150)), S(4, '노란빛으로 바꾸기', pic=('4.1-cone', 40, 240))],
    3: dict(board=each_has, steps=[S(0, '이펙트를 이루는 작은 알갱이'), S(1, '파티클 (Particle)'), S(2, '자리, 속도, 크기, 색, 나이', '한순간을 멈춘 모습'), S(3, '파티클마다 따로')], every=1),
    4: dict(take='4.1-hook', track=[(240, 380), (380, 480), (480, 620), (620, 719)], steps=[S(0, '이미터 (Emitter)', '파티클을 내보내는 장치', over=[chip(960, 800, '이미터', 'gold', .2, 44, True)]), S(1, '물방울이 사라지는 동안에도', over=[trace(goodbye('4.1-hook')), tally(380)]),
        S(2, '새 물방울을 계속 내보낸다', over=[trace(newborn), tally(380)]), S(3, '그래서 끊기지 않는다', over=[tally(380)])]),
    5: dict(take='4.1-rocket', track=[(0, 170), (170, 330), (330, 420), (420, 479)], steps=[S(0, '불꽃과 연기'), S(1, '불꽃은 금방, 연기는 오래', over=[chip(1030, 300, '불꽃', 'red', .1, 42, True), chip(420, 230, '연기', 'white', .7, 42, True)]),
        S(2, '이미터를 따로', over=[chip(1030, 300, '이미터 1', 'red', -1, 42, True), chip(420, 230, '이미터 2', 'white', -1, 42, True)]), S(3, '시스템 하나로 묶기', over=[frame((60, 150, 1240, 780), 'gold', .1, True), chip(650, 120, '시스템', 'gold', .1, 46, True)])]),
    6: dict(board=words, steps=[S(0, '파티클은 알갱이'), S(0, '이미터는 내보내는 장치', late=1.3), S(1, '시스템은 이미터를 묶은 것'), S(2, '레벨에는 시스템을 놓는다')]),
    7: [S(0, '나이아가라 시스템 만들기', pic='4.1-04'), S(1, '콘텐츠 드로어의 빈 곳', '오른쪽 클릭', pic='4.1-04', over=[mouse(300, 460, 'R', .2)]), S(2, '나이아가라 시스템', 'Niagara System', (265, 57, 563, 92), pic='4.1-04', view=(140, 0, 603, 220))],
    8: [S(0, 'Fountain 검색', focus=(328, 44, 1243, 70), pic='4.1-05', view=(270, 30, 1290, 560), over=[field((352, 47, 700, 67), 'Fountain', '#0F0F0F', at=.5)], kind=REMADE), S(1, '같은 이름이 둘 있으면', pic='4.1-05', view=(270, 30, 1290, 560)),
        S(2, '나이아가라 이미터', '아래에 적힌 종류 보기', (281, 88, 416, 315), pic='4.1-05', view=(270, 30, 1290, 560)), S(3, '만들기', 'Create', (1303, 927, 1505, 959), pic='4.1-05')],
    9: [S(0, '이름은 MyNiagara', pic='4.1-05', view=(270, 30, 1290, 560), over=[dialog(1000, 120, 760, '새 나이아가라 시스템', [('MyNiagara', 'item')], mark=0, at=.1)]), S(1, '더블 클릭해서 열기', pic='4.1-09', over=NAMED, kind=REMADE), S(2, '왼쪽 위 미리 보기', focus=(0, 193, 272, 667), pic='4.1-09', view=(0, 130, 1092, 720), over=NAMED, kind=REMADE),
        S(3, '솟았다가 떨어지는 알갱이', pic=('4.1-plain', 0, 220))],
    10: [S(0, '미리 보기', focus=(0, 193, 272, 667), pic='4.1-09', over=[*NAMED, PLACES[0]], kind=REMADE), S(1, '시스템 개요', focus=(279, 150, 1090, 934), pic='4.1-09', over=[*NAMED, PLACES[0], PLACES[1]], kind=REMADE),
         S(2, '고른 것의 설정', '디테일', (1096, 150, 1364, 934), pic='4.1-09', over=[*NAMED, *PLACES[:3]], kind=REMADE), S(3, '타임라인', focus=(279, 945, 1090, 1219), pic='4.1-09', over=[*NAMED, *PLACES], kind=REMADE)],
    11: [S(0, '상자 두 개', pic='4.1-09', view=(300, 220, 1080, 720), over=[SYSTEM_TITLE], kind=REMADE), S(1, 'MyNiagara', '파란 상자는 시스템', (441, 264, 652, 449), pic='4.1-09', view=(300, 220, 1080, 720), over=[SYSTEM_TITLE], kind=REMADE),
         S(2, 'Fountain', '주황색 상자는 이미터', (757, 264, 974, 716), pic='4.1-09', view=(300, 220, 1080, 720), over=[SYSTEM_TITLE], kind=REMADE), S(3, '둘을 선으로 잇지 않는다', pic='4.1-09', view=(300, 220, 1080, 720), over=[SYSTEM_TITLE], kind=REMADE)],
    12: [S(0, 'Fountain 안에 늘어선 이름', **NODE), S(1, '모듈 (Module)', over=[frame(ROWS[k], 'gold', .1 + .12 * i) for i, k in enumerate(('state', 'rate', 'init', 'shape', 'speed', 'living', 'gravity', 'drag', 'color', 'solve'))], **NODE), S(2, '모듈 하나가 일 하나', over=[frame(ROWS['gravity'], 'gold', .1)], **NODE),
         part('init', 'Initialize Particle', cue=3), S(4, '오른쪽에 나오는 설정', pic='4.1-26')],
    13: [S(0, '설정을 바꿨다면', pic='4.1-13'), S(1, '처음으로 옮기고 다시 재생', focus=(76, 320, 102, 346), pic='4.1-13'), S(2, '재생 헤드', '빨간 표시', (468, 78, 488, 112), pic='4.1-13'), S(3, '같은 시각끼리 견주기', pic=('4.1-plain', 0, 200))],
    14: dict(board=functools.partial(groups, show=(None, 0, 1, 1), base_frame=0), every=1, steps=[S(0, '모듈은 묶음으로 나뉜다'), S(1, '이미터 업데이트', '분수가 매 순간 하는 일'), S(2, '파티클 스폰'), S(3, '태어날 때 한 번')]),
    15: dict(board=functools.partial(groups, show=(2, 2, 3), base_frame=250), every=1, steps=[S(0, '파티클 업데이트'), S(1, '살아 있는 물방울마다 매 순간'), S(2, '렌더', '화면에 그리는 일')]),
    16: dict(board=functools.partial(groups, show=('?', 0, 0), base_frame=120), every=1, steps=[S(0, '1초에 몇 개를 만들까?'), S(1, '분수가 정할 일'), S(2, '이미터 업데이트')]),
    17: [part('rate', 'Spawn Rate', '이미터 업데이트'), S(1, 'SpawnRate', focus=(28, 24, 246, 50), pic='4.1-24', view=(0, 0, 372, 100)), S(2, '1초에 태어나는 개수', focus=(118, 24, 246, 50), pic='4.1-24', view=(0, 0, 372, 100))],
    18: dict(take='4.1-rate', track=[(100, 239), (300, 420), (420, 479)], steps=[S(0, '100  →  10', over=[values(1390, 90, 'Spawn Rate', [('1초에 태어나는 개수', lambda s: '100' if number('4.1-rate', s) < 240 else '10')], 470, -1)]),
        S(1, '듬성듬성해진다', over=[values(1390, 90, 'Spawn Rate', [('1초에 태어나는 개수', lambda s: '100' if number('4.1-rate', s) < 240 else '10')], 470, -1)]), S(2, '크기와 사는 시간은 그대로', over=[values(1390, 90, 'Spawn Rate', [('1초에 태어나는 개수', lambda s: '10')], 470, -1)])]),
    19: [part('spawn', '사는 시간', '파티클 스폰'), part('init', 'Initialize Particle', cue=1), S(2, 'Lifetime Mode', 'Random', (28, 76, 246, 100), pic='4.1-26', view=(0, 20, 372, 200)), S(3, '최솟값과 최댓값 사이', focus=(40, 103, 258, 156), pic='4.1-26', view=(0, 20, 372, 200)), S(4, '물방울마다 다르게', focus=(40, 103, 258, 156), pic='4.1-26', view=(0, 20, 372, 200))],
    20: dict(board=together, every=1, steps=[S(0, '1.4초에서 1.75초 사이'), S(1, '같이 태어난 물방울'), S(2, '조금씩 다른 때에 사라진다')]),
    21: dict(take='4.1-count', track=[(0, 0), (0, 0), (0, 121), (121, 121)], steps=[S(0, '1초에 10개씩', '세기 쉽게 중력을 껐습니다', over=[values(60, 90, '설정', [('Spawn Rate', '10'), ('Lifetime', '2초')], 420, .1)]), S(1, '모두 2초씩 산다면', '세기 쉽게 중력을 껐습니다', over=[values(60, 90, '설정', [('Spawn Rate', '10'), ('Lifetime', '2초')], 420, -1)]),
        S(2, '1초 뒤 10개, 2초 뒤 20개', '세기 쉽게 중력을 껐습니다', over=[values(60, 90, '설정', [('Spawn Rate', '10'), ('Lifetime', '2초')], 420, -1), COUNT, trace(batches, -1)]),
        S(3, '3초 뒤에는 몇 개일까?', '세기 쉽게 중력을 껐습니다', over=[values(60, 90, '설정', [('Spawn Rate', '10'), ('Lifetime', '2초')], 420, -1), COUNT, trace(batches, -1), chip(960, 780, '3초 뒤에는?', 'gold', .2, 52, True)])]),
    22: dict(take='4.1-count', track=[(121, 181), (121, 181), (121, 181)], steps=[S(0, '그대로 20개', over=[COUNT, trace(batches, -1)]), S(1, '새로 태어난 10개', over=[COUNT, trace(only(2), -1), chip(960, 780, '새로 태어난 10개', 'gold', .2, 48, True)]),
        S(2, '먼저 태어난 10개는 사라진다', over=[COUNT, trace(only(0), -1), chip(600, 240, '먼저 태어난 10개', 'blue', .2, 48, True)])]),
    23: dict(board=product, steps=[S(0, '보이는 개수'), S(1, '1초에 태어나는 개수  ×  수명'), S(2, '성겨 보이면 둘 다 살펴보기')]),
    24: dict(board=functools.partial(tap, runs=(('4.1-finish', 0, 150), ('4.1-finish', 150, 230), ('4.1-finish', 299, 'state'), ('4.1-finish', 299, 'update'))), every=1, steps=[S(0, '물방울의 수명과 분수의 수명', '막대 하나가 물방울 하나'), S(1, '분수를 언제까지 켜 둘까'), S(2, 'Emitter State'), S(3, '이미터 업데이트에 있다')]),
    25: [S(0, 'Life Cycle Mode', 'Self', (28, 74, 246, 101), pic='4.1-25', view=(0, 20, 372, 200)), S(1, '이 이미터가 스스로', focus=(180, 74, 244, 101), pic='4.1-25', view=(0, 20, 372, 200)), S(2, 'Infinite', '계속', (118, 131, 176, 157), pic='4.1-25', view=(0, 20, 372, 200)), S(3, 'Once', '한 번만', (177, 131, 226, 157), pic='4.1-25', view=(0, 20, 372, 200))],
    26: dict(board=functools.partial(tap, runs=(('4.1-finish', 90, 135), ('4.1-finish', 100, 160), ('4.1-finish', 160, 290), ('4.1-kill', 90, 220)), names=('', 'Complete', 'Complete', 'Kill')), every=1, steps=[S(0, '잠가도 남아 있는 물방울'), S(1, 'Complete', 'Inactive Response'), S(2, '끝까지 떨어진다'), S(3, 'Kill', '곧바로 사라진다')]),
    27: [S(0, '이제 움직임', pic=('4.1-hook', 0, 90)), S(1, '태어날 때 속도를 한 번', pic=('4.1-hook', 90, 260), over=[trace(pushes)]), part('speed', 'Add Velocity', '파티클 스폰', 2), S(3, 'In Cone', '원뿔 안의 한 방향', pic=('4.1-hook', 260, 380), over=[trace(cone)]), S(3, '각도를 키우면', pic=('4.1-wide', 60, 200), late=2.)],
    28: dict(take='4.1-hook', track=[(420, 540), (540, 640), (600, 719), (600, 719)], steps=[S(0, '왜 다시 떨어질까?', over=[trace(flight(422, 440, 1))]), S(1, 'Gravity Force', '파티클 업데이트', over=[trace(flight(540, 556, -1)), chip(960, 820, '파란 화살표: 아래로 당기는 힘', 'blue', .2, 42, True)]), S(2, '매 순간 아래로 당긴다', over=[trace(flight(602, 616, 1))]),
        S(3, 'Z 값이 음수', over=[values(1390, 90, 'Gravity Force', [('Gravity', '0,  0,  -980')], 470, 0)])]),
    29: [S(0, '중력을 끄면', 'Gravity Force의 체크', pic='4.1-46', view=(0, 0, 372, 60), over=[field((327, 3, 345, 20), '', '#101010', at=.4), frame((321, 0, 351, 24), 'gold', .1)], kind=REMADE), S(0, '꺾이지 않고 계속 날아간다', pic=('4.1-float', 0, 200), late=1.), S(1, '수명이 다하면 사라진다', pic=('4.1-float', 200, 359))],
    30: [S(0, 'Drag', '공기처럼 속도를 줄인다', (28, 164, 246, 190), pic='4.1-28', view=(0, 0, 372, 210)), S(1, '값을 키우면', pic='4.1-28', view=(0, 0, 372, 210), over=[field((131, 168, 236, 186), '2.0', at=.3)], kind=REMADE), S(1, '물줄기가 낮아진다', pic=('4.1-drag', 0, 200), late=1.)],
    31: dict(board=fading, every=1, steps=[S(0, '서서히 흐려진다'), S(1, 'Scale Color의 커브'), S(2, '가로는 태어나서 사라질 때까지'), S(3, '세로는 진한 정도')]),
    32: dict(board=functools.partial(fading, many=True), every=1, steps=[S(0, '물방울마다 나이가 다르다'), S(1, '읽는 자리도 다르다'), S(2, '한꺼번에 흐려지지 않는다')]),
    33: [S(0, '물방울을 그리는 모듈', focus=(20, 683, 199, 707), pic='4.1-32'), S(1, 'Sprite Renderer', focus=(255, 66, 955, 92), pic='4.1-32'), S(2, '스프라이트 (Sprite)', '네모난 판', pic=('4.1-plates', 0, 130)), S(3, '언제나 카메라를 바라본다', pic=('4.1-plates', 130, 419))],
    34: dict(board=corner_cut, every=1, steps=[S(0, '왜 둥글게 보일까?'), S(1, '판에 입힌 머티리얼'), S(2, '네 귀퉁이가 투명하다')]),
    35: [S(0, '새 머티리얼', pic='3.1-10', view=(0, 1000, 966, 1460)), S(1, 'MySpriteMaterial', pic='3.1-10', view=(0, 1000, 966, 1460), over=[dialog(1050, 90, 760, '새 머티리얼', [('MySpriteMaterial', 'item')], mark=0, at=.1)]), S(2, '귀퉁이를 비우려면', pic='4.1-33', view=(0, 50, 720, 130)),
         S(3, '블렌드 모드  Translucent', 'Blend Mode', (300, 86, 428, 114), pic='4.1-33', view=(0, 50, 720, 130))],
    36: [S(0, 'Constant4Vector', focus=(130, 142, 314, 354), pic='4.1-36'), S(1, '1, 1, 0, 1', focus=(130, 142, 314, 172), pic='4.1-36'), S(2, '이미시브 컬러', '빛나는 색', (536, 218, 668, 244), pic='4.1-36'), S(3, '노란빛, 아직은 네모', pic='4.1-36', over=[field((705, 170, 835, 300), '', '#FFFF00', at=.1)])],
    37: dict(board=round_nodes, steps=[S(0, '동그라미를 그릴 때 쓴 노드'), S(1, 'RadialGradientExponential'), S(2, 'Constant4Vector 아래에'), S(3, '중심  0.5, 0.5', 'CenterPosition'), S(4, '반지름  0.5', 'Radius'), S(5, '한가운데에 꽉 차는 원')]),
    38: dict(board=to_opacity, steps=[S(0, '원  →  오파시티', 'Opacity'), S(1, '가운데는 진하고 귀퉁이는 투명'), S(2, '적용과 저장')]),
    39: dict(board=assign, every=1, steps=[S(0, 'MyNiagara로 돌아가기'), S(1, 'Sprite Renderer의 머티리얼'), S(2, '끌어다 놓기'), S(3, '노란빛이 된다')]),
    40: dict(board=keep_fading, every=1, steps=[S(0, '이제 서서히 흐려지지 않는다'), S(1, '파티클의 색을 읽지 않는다'), S(2, '흐려지게 하려면'), S(3, 'ParticleColor의 A를 곱하기'), S(3, '다시 서서히 흐려진다', late=1.5)]),
    41: [S(0, '모양 바꾸기', pic=('4.1-yellow', 0, 160)), part('init', 'Initialize Particle', cue=1), S(2, '10에서 100 사이', focus=(44, 55, 258, 107), pic='4.1-27', view=(0, 10, 372, 160), over=[field((139, 58, 246, 76), '10.0', at=.3, pad=5), field((139, 86, 246, 104), '100.0', at=1., pad=5)], kind=REMADE), S(3, '큰 빛과 작은 빛', pic=('4.1-sizes', 0, 200)),
         S(4, 'Sprite Size Mode', '그대로 Random Uniform', (30, 26, 246, 51), pic='4.1-27', view=(0, 10, 372, 160), over=[field((139, 58, 246, 76), '10.0', at=-1, pad=5), field((139, 86, 246, 104), '100.0', at=-1, pad=5)], kind=REMADE)],
    42: [part('gravity', '중력 끄기', 'Gravity Force', over=[field((297, 401, 311, 415), '', '#101010', at=.3)], kind=REMADE), S(1, 'From Point', 'Velocity Mode', (30, 24, 246, 50), pic='4.1-30', view=(0, 10, 372, 160), over=[field((122, 27, 222, 46), 'From Point', at=.3), field((8, 193, 372, 330), '', '#242424', at=.3)], kind=REMADE), S(2, '한 점에서 바깥으로', pic=('4.1-point', 0, 160)),
         S(3, '속도  100 ~ 1000', focus=(44, 81, 258, 133), pic='4.1-30', view=(0, 10, 372, 160), over=[field((122, 27, 222, 46), 'From Point', at=-1), field((8, 193, 372, 330), '', '#242424', at=-1), field((139, 84, 246, 102), '100.0', at=.3, pad=5), field((139, 112, 246, 130), '1000.0', at=.9, pad=5)], kind=REMADE), S(4, '빠른 빛과 느린 빛', pic=('4.1-point', 160, 419))],
    43: [S(0, 'Shape Location', '태어나는 자리', (30, 215, 246, 241), pic='4.1-29', view=(0, 190, 372, 330)), S(1, 'Sphere  →  Cone', focus=(30, 215, 246, 241), pic='4.1-29', view=(0, 190, 372, 330), over=[field((122, 218, 222, 237), 'Cone', at=.4), field((8, 243, 372, 458), '', '#242424', at=.4)], kind=REMADE),
         S(2, '길이 1, 각도 90, 안쪽 각도 0', pic='4.1-29', view=(0, 190, 372, 330), over=[*CONE, dialog(470, 440, 980, 'Cone을 고르면 아래에 생기는 칸', [('Cone Length   1', 'text'), ('Cone Angle   90', 'text'), ('Cone Inner Angle   0', 'text')], at=.1)], kind=REMADE), S(3, '출발한 자리가 바뀌면', pic=('4.1-cone', 0, 130)), S(4, '퍼지는 방향도 달라진다', pic=('4.1-cone', 130, 359))],
    44: [S(0, '만든 이미터', pic='4.1-50'), S(1, '따로 저장해 두고 다시 쓰기', pic='4.1-50'), S(2, '제목을 오른쪽 클릭', focus=(4, 2, 180, 30), pic='4.1-50'), S(3, '여기에서 에셋 생성', 'Create Asset From This', (131, 339, 466, 368), pic='4.1-50'),
         S(4, '이름은 MyFountain', focus=(78, 798, 1234, 830), pic='4.1-51', over=[TILE, field((82, 802, 700, 826), 'MyFountain', '#0F0F0F', at=.3)], kind=REMADE),
         S(5, '이 이미터만 고치는 화면', '저장하면 따로 열린다', (65, 25, 275, 56), pic='4.1-52', view=(0, 0, 1100, 420), over=SAVED, kind=REMADE), S(6, 'MyNiagara로 돌아가기', focus=(81, 27, 344, 66), pic='4.1-09', view=(0, 0, 1092, 520), over=NAMED, kind=REMADE)],
    45: dict(board=second_emitter, steps=[S(0, '시스템 개요의 빈 곳', '오른쪽 클릭'), S(1, '이미터 추가'), S(2, 'MyFountain 찾아 고르기', '자리는 다를 수 있다', kind=REMADE), S(3, '안 보이면 전체', 'All', kind=REMADE), S(4, '검색 칸에 MyFountain', kind=REMADE)]),
    46: dict(board=leave_one, steps=[S(0, '원래의 Fountain'), S(1, '이제 쓰지 않으니 지우기'), S(2, '제목을 오른쪽 클릭', kind=REMADE), S(2, '삭제', 'Delete', late=1.4, kind=REMADE), S(3, 'MyFountain만 남는다', '다음 시간에 Fountain을 새로 넣는다')]),
    47: dict(take='4.1-placed', track=[(0, 40), (40, 89), (90, 400)], steps=[S(0, '저장한 MyNiagara'), S(1, '레벨에 끌어다 놓기'), S(2, '그 안의 이미터가 함께 켜진다')]),
    48: dict(board=which, steps=[S(0, '너무 작으면'), S(1, '자꾸 떨어지면'), S(2, '엉뚱한 쪽으로 가면'), S(3, '달라진 점으로 모듈 고르기')]),
    49: dict(board=halves, every=1, steps=[S(0, '확인'), S(1, '수명만 반으로'), S(2, '되돌리기'), S(3, 'Spawn Rate만 반으로'), S(4, '어디가 다를까?')]),
    50: dict(board=functools.partial(halves, answer=True), every=1, steps=[S(0, '떨어지는 물방울'), S(1, '떨어지기 전에 사라진다'), S(2, '개수를 줄이면'), S(3, '끝까지 떨어지고 사이가 벌어진다')]),
    51: dict(take='4.1-hook', track=[(0, 110), (110, 260), (260, 390), (390, 520), (520, 719)], steps=[S(0, '하나하나는 곧 사라진다', over=[trace(goodbye('4.1-hook')), tally(0)]), S(1, '새 물방울을 계속 내보낸다', over=[trace(newborn), tally(0)]), S(2, '사라지는 만큼 새로 태어난다', over=[tally(0)]), S(3, '그래서 끊기지 않는다', over=[tally(0)]), S(4, '다음 시간  4.2', '나이아가라 시스템 사용하기')]),
}
