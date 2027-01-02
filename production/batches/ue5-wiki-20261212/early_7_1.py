"""Pictures of the scenes added to lesson 7.1: the template, three viewpoints, the wide land in pieces, planting, the pawn, practice.

Films: viewport/takes_7_1.py; the run and the jump are the capture 7.1-07. Drawn fields are seen from above.
No capture shows a level of this lesson while it runs. Those pictures are put together from two captures (place()
and person()) and say so on the screen.
"""
import functools
import random

import numpy as np
from PIL import ImageFilter
from scipy import ndimage

from late_kit import *
from late_kit import _show
from early import field as retyped

GRASS, SAND, LEAF, LEAF2, STONE = '#4E8F3C', '#A58A6B', '#1F5A2C', '#B9C93A', '#8D9499'


def bush(im, x, y, r=16, color=LEAF):
    circle(im, x, y, r, color, '#0F2A15', 2)
    circle(im, x - r // 4, y - r // 4, max(3, r // 3), {LEAF: '#3E8B45', LEAF2: '#E2EE78', STONE: '#C3CACD'}[color], color, 1)


def spots(rect, n, seed, edge=26):
    r = random.Random(seed)
    return [(r.randint(rect[0] + edge, rect[2] - edge), r.randint(rect[1] + edge, rect[3] - edge)) for _ in range(n)]


def pieces(im, t, starts, j):
    """The land from above as a grid; only the pieces near the player are loaded."""
    if j < 4:
        return
    n, side, x0, y0 = 13, 60, 570, 50
    px = 3.5 + 6 * (.5 - .5 * math.cos((t - starts[4]) * .8))
    py = 6.5
    for i in range(n):
        for k in range(n):
            x, y = x0 + i * side, y0 + k * side
            near = math.hypot(i + .5 - px, k + .5 - py) < 2.6
            on = near if j >= 5 else True
            box(im, (x + 3, y + 3, x + side - 3, y + side - 3), GRASS if on and j >= 5 else '#3D4A3A' if on else '#1C2226', 4, LINE, 2)
    circle(im, round(x0 + px * side), round(y0 + py * side), 15, GOLD, INK, 3)
    base.fit_text(im, 285, 380, '땅 조각', 48, 480, ivory, 'mm')
    if j >= 5:
        base.fit_text(im, 285, 460, '가까운 조각만 불러온다', 44, 500, GREEN, 'mm')
        tx(im, (1640, 420), '●', 44, GOLD, 'mm'), tx(im, (1640, 490), '플레이어', 44, ivory, 'mm')


def ground(x):
    """Height of the drawn land at x (0 .. 1920), as a screen y."""
    return 700 - 330 * math.exp(-((x - 1300) / 190) ** 2) - 150 * math.exp(-((x - 1010) / 150) ** 2) - 18 * math.sin(x / 90)


def height(im, t, starts, j):
    """Moving on the map keeps the height: the camera ends inside the hill or far above the land."""
    if j <= 1:
        box(im, (560, 110, 1360, 790), SAND, 10, LINE, 3)
        for i in range(1, 8):
            ln(im, [(560 + 100 * i, 112), (560 + 100 * i, 788)], '#8E7659', 2), ln(im, [(562, 110 + 85 * i), (1358, 110 + 85 * i)], '#8E7659', 2)
        circle(im, 720, 660, 20, GOLD, INK, 4)
        if j:
            base.shaft(im, (746, 640), (1180, 260), COLORS['gold'], ramp(t, starts[1], starts[1] + .9), 12)
            tx(im, (1610, 400), '방향과 거리', 50, GOLD, 'mm')
        tx(im, (290, 400), '지도 (위에서)', 46, ivory, 'mm')
        return
    points = [(x, ground(x)) for x in range(0, 1921, 12)]
    ImageDraw.Draw(im).polygon([*points, (1920, 913), (0, 913)], fill='#7C6448')
    ln(im, points, GRASS, 14)
    def camera(x, y, color):
        box(im, (round(x - 46), round(y - 28), round(x + 46), round(y + 28)), color, 10, INK, 4)
        ImageDraw.Draw(im).polygon([(x + 46, y - 12), (x + 78, y - 28), (x + 78, y + 28), (x + 46, y + 12)], fill=color, outline=INK)
    if j == 2:
        q = ramp(t, starts[2], starts[2] + 1.4)
        x, y = 380 + (1300 - 380) * q, 560
        base.dashes(im, [(380 + 38 * k, 560) for k in range(25)], ivory)
        camera(x, y, '#F2C230')
        tx(im, (380, 480), '높이는 그대로', 46, GOLD, 'mm')
    elif j == 3:
        camera(1300, 560, '#FF8A7E'), tx(im, (1300, 650), '산속', 50, ivory, 'mm')
    elif j == 4:
        camera(420, 150, '#FF8A7E'), tx(im, (420, 240), '하늘 높이', 50, ivory, 'mm')
    else:
        s = t - starts[5]
        up = j == 5
        y = 560 - 390 * ramp(t, starts[5] + .3, starts[5] + 1.6) if up else 170 + 130 * ramp(t, starts[6], starts[6] + 1.3)
        camera(1300, y, '#7BE36B' if j == 7 else '#F2C230')
        press(5, 330, 200, '마우스 오른쪽')(im, t, starts, j), tx(im, (520, 196), '+', 56, ivory, 'mm')
        press(5, 610, 200, 'E', down=lambda _: j == 5)(im, t, starts, j), press(5, 720, 200, 'Q', down=lambda _: j == 6)(im, t, starts, j)
        base.shaft(im, (610, 330), (610, 266), COLORS['green' if j == 5 else 'line'], 1., 9), base.shaft(im, (720, 266), (720, 330), COLORS['green' if j == 6 else 'line'], 1., 9)
        if j == 7:
            tx(im, (1300, 210), '땅이 보이는 높이', 48, GREEN, 'mm')


def green(im, t, starts, j):
    """One piece turns green, or all of them."""
    n, side, x0, y0 = 6, 116, 110, 100
    q = ramp(t, starts[5], starts[5] + 1.) if j >= 5 else 0
    for i in range(n):
        for k in range(n):
            x, y = x0 + i * side, y0 + k * side
            on = (i, k) == (2, 3) or q > 0 and (i + k) / (2 * n) < q * 1.1
            box(im, (x + 3, y + 3, x + side - 3, y + side - 3), GRASS if on else SAND, 5, GOLD if j == 2 and (i, k) == (2, 3) else '#6F5B44', 6 if j == 2 and (i, k) == (2, 3) else 2)


def field(im, rect, plants, soil=GRASS):
    box(im, rect, soil, 10, LINE, 3)
    for x, y, r, color in plants:
        bush(im, x, y, r, color)


def thick(im, t, starts, j):
    """The same bush, planted close and planted far apart."""
    if j < 4:
        return
    for k, (x, n, words) in enumerate(((80, 230, '빽빽한 숲'), (1000, 26, '듬성한 길'))):
        r = (x, 120, x + 840, 660)
        shown = spots(r, n, 3 + k)
        field(im, r, [(*p, 20, LEAF) for p in shown[:round(n * ramp(t, starts[4], starts[4] + 1.2))]])
        tx(im, (x + 420, 720), words, 48, GOLD if j == 5 else ivory, 'mm')


def ways(im, t, starts, j):
    """Single, paint, fill: three ways to plant."""
    for k, (name, below) in enumerate((('싱글 (Single)', '클릭마다 하나'), ('페인트 (Paint)', '붓처럼 문지른 곳'), ('채우기 (Fill)', '고른 땅 전체'))):
        on = {1: 0, 2: 1, 3: 2, 4: 2, 5: 2, 6: 1}.get(j) == k
        x0 = 70 + 610 * k
        r = (x0, 110, x0 + 560, 600)
        s = t - starts[k + 1] if j > k + 1 or j == k + 1 else -1
        plants = []
        if s > 0:
            if k == 0:
                spot = [(x0 + 130, 420), (x0 + 300, 240), (x0 + 430, 460)]
                plants = [(*p, 26, LEAF) for i, p in enumerate(spot) if s > .3 + .55 * i]
                here = spot[min(2, max(0, int((s - .1) / .55)))]
            elif k == 1:
                q = min(1., s / 1.8)
                path = lambda u: (x0 + 80 + 400 * u, 360 + 110 * math.sin(u * 5.2))
                here = path(q)
                rnd = random.Random(4)
                plants = [(round(path(u)[0] + rnd.uniform(-52, 52)), round(path(u)[1] + rnd.uniform(-52, 52)), 18, LEAF) for u in [i / 34 for i in range(35)] if u <= q]
            else:
                count = round((150 if j == 3 else 330) * min(1., s / 1.2))
                plants = [(x, y, 15, LEAF) for x, y in spots(r, 330, 7)[:count]]
        field(im, r, plants)
        if s > 0 and k < 2 and on:
            if k == 1:
                ImageDraw.Draw(im).ellipse((here[0] - 70, here[1] - 70, here[0] + 70, here[1] + 70), outline='#E9E36B', width=5)
            base.pointer(im, (round(here[0]), round(here[1])))
        if on:
            ImageDraw.Draw(im).rounded_rectangle((r[0] - 6, r[1] - 6, r[2] + 6, r[3] + 6), 14, outline='#FF8A7E' if j in (4, 5) else GOLD, width=7)
        tx(im, (x0 + 280, 650), name, 44, GOLD if on else ivory, 'mm')
        tx(im, (x0 + 280, 710), below, 34, SUB, 'mm')
    if j >= 4:
        base.fit_text(im, 960, 810, {4: '넓은 땅 전체를 채우면', 5: '식물이 너무 많아진다', 6: '오늘은 페인트만'}[j], 52, 1700, GREEN if j == 6 else '#FF8A7E', 'mm')


def nothing(im, t, starts, j):
    """Which kinds are ticked and the two densities decide what the brush leaves behind."""
    two, thin = j in (3, 4, 5), j >= 6
    ticks = (j >= 2 and (j > 2 or t > starts[2] + .5), two and (j > 3 or t > starts[3] + .4) or thin)
    box(im, (70, 70, 830, 470), '#22272C', 14, '#56656E', 3)
    tx(im, (104, 116), '심을 식물', 36, GOLD)
    for k, (name, color) in enumerate((('SM_Bush  (관목)', LEAF), ('작은 풀', LEAF2))):
        y = 180 + 140 * k
        box(im, (100, y, 800, y + 116), PANEL, 10, GOLD if j in (1, 2) and k == 0 or j == 3 else LINE, 4)
        m = (130, y + 32, 182, y + 84)
        box(im, m, '#0D1114', 6, '#9FB0B8', 3)
        if ticks[k]:
            ln(im, [(m[0] + 9, y + 60), (m[0] + 22, y + 74), (m[0] + 44, y + 42)], '#4AA8F0', 8)
        bush(im, 250, y + 58, 28, color)
        tx(im, (310, y + 58), name, 44, ivory)
    if j >= 4:
        for k, (name, low) in enumerate((('브러시의 밀도', j == 6), ('식물의 밀도', j == 7))):
            y = 510 + 150 * k
            box(im, (70, y, 830, y + 126), PANEL, 10, GOLD if j in (4, 5) or low else LINE, 4)
            tx(im, (100, y + 63), name, 42, ivory)
            box(im, (440, y + 45, 790, y + 81), '#0D1114', 6, LINE, 2)
            box(im, (444, y + 49, 444 + round(342 * (.06 if low else .6)), y + 77), '#FF8A7E' if low else GREEN, 4)
    if j >= 6:
        tx(im, (70, 850), '페인트 밀도를 올려 다시' if j == 6 else '낮은 쪽을 올리고 다시 칠하기', 38, ivory)
        if j == 6:
            tx(im, (560, 850), '0.01  →  0.1  →  0.5', 44, GOLD)
    r = (930, 70, 1850, 786)
    full = [(x, y) for x, y in spots(r, 110, 11, 60)]
    if j < 2 or not ticks[0]:
        shown = []
    else:
        q = ramp(t, starts[min(j, 3)] + .5, starts[min(j, 3)] + 1.4) if j <= 3 else 1
        shown = [(x, y, 24 if i % 2 == 0 or not ticks[1] else 15, LEAF if i % 2 == 0 or not ticks[1] else LEAF2) for i, (x, y) in enumerate(full[:4 if thin else 110]) if j >= 3 and i % 2 == 0 or i / 110 < q]
    field(im, r, shown)
    ImageDraw.Draw(im).ellipse((1390 - 250, 428 - 250, 1390 + 250, 428 + 250), outline='#E9E36B', width=5)
    if not shown:
        tx(im, (1390, 428), '?', 150, ivory, 'mm')


@functools.lru_cache(None)
def person(side=False):
    """The mannequin of a capture without its background: from behind, or from the side."""
    stem, rect = ('7.1-41', (830, 436, 912, 742)) if side else ('7.1-28', (868, 418, 1084, 1080))
    a = np.asarray(pic_of(stem).convert('RGB').crop(rect)).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    body = ndimage.binary_opening((g - b < 38) & (b - r < 35) & (g < r * 1.22 + 7) & (a.max(2) < 208))          # not grass, not the teal circle, not its rim
    parts, n = ndimage.label(body)
    body = parts == 1 + int(np.argmax(ndimage.sum(body, parts, range(1, n + 1))))
    soft = np.clip(ndimage.gaussian_filter(ndimage.binary_closing(body, iterations=2).astype(float), 1.) * 1.6 - .45, 0, 1)
    a[..., 1] = np.minimum(g, np.maximum(r, b) + 4)
    cut = Image.fromarray(np.dstack([a, soft * 255]).clip(0, 255).astype('uint8'))
    return cut.crop(cut.getbbox())


def stand(im, x, y, h, side=False, flip=False, q=1.):
    """The mannequin with its feet at (x, y), h pixels high, and a soft shadow under it."""
    if q <= 0:
        return
    who = person(side)
    w = round(who.width * h / who.height)
    who = who.resize((w, h), LANCZOS)
    if flip:
        who = who.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    shade = Image.new('L', im.size, 0)
    ImageDraw.Draw(shade).ellipse((x - h * .24, y - h * .055, x + h * .24, y + h * .035), fill=round(150 * q))
    im.paste(Image.new('RGB', im.size, '#101408'), (0, 0), shade.filter(ImageFilter.GaussianBlur(max(3, h * .025))))
    im.paste(who, (round(x - w / 2), round(y - h)), who.split()[3].point(lambda v: round(v * q)))


PORT = (304, 135, 929, 505)          # the viewport inside the editor captures of 1280 x 720


@functools.lru_cache(None)
def place(name):
    """A viewport without the editor's own marks. open: a new Open World level; path: the planted path at eye level; patch: the practice ground."""
    if name == 'open':
        return pic_of('1.1-28').convert('RGB').crop((130, 165, 1278, 811))
    stem, moves = {'path': ('7.1-29', [((660, 160, 712, 230), (610, 160)), ((640, 272, 672, 282), (600, 276)), ((566, 270, 602, 304), (598, 270)), ((596, 346, 646, 378), (588, 313)), ((404, 437, 471, 502), (332, 410))]),
                   'patch': ('7.1-36', [((676, 188, 728, 236), (730, 188)), ((660, 298, 738, 366), (572, 292)), ((530, 250, 578, 306), (572, 244)), ((650, 251, 698, 307), (602, 244)), ((492, 362, 570, 409), (578, 360)), ((376, 412, 436, 484), (308, 412))])}[name]
    im = pic_of(stem).convert('RGB').copy()
    for src, to in moves:
        piece = im.crop(src)
        soft = Image.new('L', piece.size, 0)
        f = max(1, min(5, min(piece.size) // 5))
        ImageDraw.Draw(soft).rectangle((f, f, piece.width - f - 1, piece.height - f - 1), fill=255)
        im.paste(piece, to, soft.filter(ImageFilter.GaussianBlur(f / 2)))
    return im.crop(PORT)


@functools.lru_cache(None)
def forest():
    """The capture 7.1-41 before it runs: no mannequin, no shadow of it. The start circle is drawn again."""
    im = pic_of('7.1-41').convert('RGB').copy()
    for src, to in (((774, 436, 840, 646), (842, 436)), ((1098, 744, 1196, 794), (1094, 670))):
        piece = im.crop(src)
        soft = Image.new('L', piece.size, 0)
        ImageDraw.Draw(soft).rectangle((5, 5, piece.width - 6, piece.height - 6), fill=255)
        im.paste(piece, to, soft.filter(ImageFilter.GaussianBlur(2.5)))
    big = im.crop((600, 600, 1140, 860)).resize((2160, 1040), LANCZOS)
    for rect, color in (((638, 633, 1105.5, 824), (218, 220, 211)), ((661, 638.5, 1082, 811), (0, 135, 136))):
        ImageDraw.Draw(big).ellipse(tuple((v - 600) * 4 for v in rect), fill=color)
    im.paste(big.resize((540, 260), LANCZOS), (600, 600))
    return im


def startmark(im, x, y, h):
    """The capsule by which the editor shows a PlayerStart, its bottom at (x, y)."""
    w, d = h * .2, ImageDraw.Draw(im)
    lw = max(5, round(h * .02))
    d.rounded_rectangle((x - w, y - h, x + w, y), w, outline='#F2A33A', width=lw)
    for part in (.2, .8):
        d.ellipse((x - w, y - h * part - w * .28, x + w, y - h * part + w * .28), outline='#F2A33A', width=lw)


def moving(im, t, starts, j):
    """Play has stopped: only the PlayerStart is there, and it goes to the rock."""
    if j not in (3, 4):
        return
    im.paste(forest().crop((0, 83, 1920, 83 + 914)), (0, 0))
    q = ramp(t, starts[4] + .7, starts[4] + 2.)
    if j == 4:
        base.shaft(im, (872, 600), (806, 210), COLORS['gold'], ramp(t, starts[4] + .1, starts[4] + .6), 10)
    startmark(im, 872 + (800 - 872) * q, 655 + (168 - 655) * q, 300 + (122 - 300) * q)


@functools.lru_cache(None)
def sized(name, crop, size):
    im = place(name) if name in ('open', 'path', 'patch') else pic_of(name).convert('RGB')
    return im.resize(size, LANCZOS, box=crop)


def pane(step, rect, name, crop=None, until=None, title=None, note=None, color=LINE, late=0., over=None):
    """A place() or a capture in a window; over(im, at, t, starts, j) draws on it, at = its pixels to screen pixels."""
    a, b, c, d = rect
    def part(im, t, starts, j):
        box_ = crop or (0, 0, *place(name).size)
        s = (c - a) / (box_[2] - box_[0])
        def paint(to):
            to.paste(sized(name, box_, (c - a, d - b)), (a, b))
            ImageDraw.Draw(to).rectangle((a - 3, b - 3, c + 2, d + 2), outline=color, width=3)
            if over:
                over(to, lambda x, y: (a + (x - box_[0]) * s, b + (y - box_[1]) * s), t, starts, j)
            if title:
                base.fit_text(to, (a + c) / 2, b - 40, title, 44, c - a, ivory, 'mm')
            if note:
                w = font(28).getlength(note) + 36
                box(to, (round(c - w - 10), d - 56, c - 10, d - 10), INK, 8, LINE, 2)
                tx(to, (c - 28, d - 33), note, 28, SUB, 'rm')
        _show(im, t - late, starts, step, paint, until)
    return part


def typed(step, xy, scale, crop, rect, words, until=None):
    """Another value in a box of a capture drawn by shot(0, xy, scale, ..., crop=crop); rect in the capture's pixels."""
    def paint(to):
        at = lambda x, y: (round(xy[0] + (x - crop[0]) * scale), round(xy[1] + (y - crop[1]) * scale))
        (a, b), (c, d) = at(*rect[:2]), at(*rect[2:])
        ImageDraw.Draw(to).rectangle((a, b, c, d), fill='#0F0F0F')
        base.fit_text(to, a + 4, (b + d) / 2, words, round((d - b) * .64), c - a - 6, '#E4E4E4')
    return lambda im, t, starts, j: _show(im, t, starts, step, paint, until)


MODE = dict(xy=(120, 120), scale=2.4, crop=(0, 62, 700, 312))          # the Game Mode rows of the capture 7.1-30
OVERRIDE, PAWN = (464, 93, 561, 111), (464, 147, 561, 165)


def missing(x, y, h):
    """A broken outline where the character would stand."""
    def draw(im):
        w = h * .2
        pts = [(x + w * math.cos(k / 24 * math.tau) * (1 if abs(math.sin(k / 24 * math.tau)) < .8 else .8), y - h / 2 + h / 2 * math.sin(k / 24 * math.tau)) for k in range(25)]
        base.dashes(im, pts, '#FF8A7E', 6)
        cross(0, x, y - h / 2, 34)(im, 9., [0., 99.], 0)
    return draw


def row_(im, rect, words, color=ivory, edge=LINE, width=2):
    box(im, rect, '#1E2226', 8, edge, width)
    base.fit_text(im, rect[0] + 28, (rect[1] + rect[3]) / 2, words, 36, rect[2] - rect[0] - 50, color)


def beforeafter(im, t, starts, j):
    """The list of actors before Play and while the level runs."""
    if j < 2:
        return
    for k, (x0, step) in enumerate(((70, 2), (990, 3))):
        if j < step:
            continue
        for i, name in enumerate(('Landscape', 'PlayerStart', 'BP_ThirdPersonCharacter')[:2 + k]):
            new = i == 2
            if not new or j >= 4 or t > starts[3] + .7:
                row_(im, (x0, 630 + 70 * i, x0 + 860, 690 + 70 * i), name + ('      새로 생긴 행' if new else ''), GOLD if new else ivory, GOLD if new else LINE, 5 if new and j == 4 else 2)
    if j == 4:
        tx(im, (500, 812), '편집할 때는 없었다', 44, SUB, 'mm')


def patchline(im, at, t, starts, j):
    """The edge of the practice ground in the capture 7.1-27."""
    if j < 2:
        return
    pts = [at(*p) for p in ((470, 504), (364, 325), (617, 236), (870, 325), (767, 504))]
    q = ramp(t, starts[2], starts[2] + 1.) * 4
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        u = max(0., min(1., q - k))
        if u:
            end = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            ln(im, [a, end], '#12202A', 13), ln(im, [a, end], GOLD, 7)


def wholeland(im, t, starts, j):
    """Seen from above: the patch of these captures, and the land of somebody who followed the lesson."""
    if j < 4:
        return
    q = ramp(t, starts[4] + .5, starts[4] + 1.7)
    for k, (x0, words) in enumerate(((180, '이 영상의 화면'), (1080, '여러분의 화면'))):
        for i in range(8):
            for m in range(8):
                x, y = x0 + 82 * i, 120 + 82 * m
                on = i in (3, 4) and m in (3, 4) if k == 0 else (i + m) / 14 <= q * 1.05 and q > 0
                box(im, (x + 2, y + 2, x + 80, y + 80), GRASS if on else SAND, 4, '#6F5B44', 2)
        tx(im, (x0 + 328, 62), words, 50, GOLD if k else ivory, 'mm')
        tx(im, (x0 + 328, 836), ('네모난 판에만 잔디', '땅 전체가 잔디')[k], 44, GREEN if k else SUB, 'mm')


def foliagelist(im, t, starts, j):
    """The lower part of the Foliage panel: the list that no capture shows, empty and then with the bush."""
    if not 1 <= j < 6:
        return
    r = (1010, 90, 1860, 820)
    box(im, r, '#1E2226', 12, '#56656E', 3)
    tx(im, (r[0] + 30, r[1] + 44), 'Foliage 패널을 아래로 내린 곳', 36, GOLD)
    box(im, (r[0] + 30, r[1] + 84, r[0] + 250, r[1] + 144), '#33393D', 8)
    tx(im, (r[0] + 56, r[1] + 114), '+', 44, '#8BD14A'), tx(im, (r[0] + 100, r[1] + 114), 'Foliage', 34, ivory)
    box(im, (r[0] + 270, r[1] + 84, r[2] - 30, r[1] + 144), '#0D1114', 26, LINE, 2)
    tx(im, (r[0] + 300, r[1] + 114), 'Search Foliage', 32, SUB)
    box(im, (r[0] + 30, r[1] + 166, r[2] - 30, r[3] - 30), '#14181B', 8, GOLD if j in (1, 2) else LINE, 5 if j in (1, 2) else 2)
    landed = j > 3 or j == 3 and t > starts[3] + 1.3          # the list shows the bush after Save
    slot_ = (r[0] + 70, r[1] + 210)
    if not landed:
        tx(im, ((r[0] + r[2]) // 2, r[1] + 620), '+ Drop Foliage Here', 42, SUB, 'mm')
    leaf = pic_of('2.3-11').convert('RGB').crop((453, 42, 546, 132))
    def tile_(x, y, lit_=False, name=True):
        box(im, (round(x), round(y), round(x) + 260, round(y) + (330 if name else 250)), '#33393D', 8, GOLD if lit_ else '#56656E', 6 if lit_ else 2)
        im.paste(leaf.resize((244, 236), LANCZOS), (round(x) + 8, round(y) + 8))
        if name:
            base.fit_text(im, x + 130, y + 290, 'SM_Bush_Foliage…', 30, 240, ivory, 'mm')
    if landed:
        tile_(*slot_, lit_=j >= 4)
        if j == 4:
            base.pointer(im, (slot_[0] + 170, slot_[1] + 170), (t - starts[4] - .2) / .4)
    elif j == 2 and t > starts[2] + .6:
        q = ramp(t, starts[2] + .7, starts[2] + 1.9)
        x, y = 590 + (slot_[0] - 590) * q, 250 + (slot_[1] - 250) * q
        tile_(x, y, True, False)
        base.pointer(im, (x + 150, y + 150))
    if j == 3:
        draw_dialog(im, dialog(120, 560, 800, 'Save Asset As', [('SM_Bush_FoliageType', 'text')], button='Save', mark='button'))


def tiles(im, t, starts, j):
    """The Blueprints folder: the game mode, its menu and the copy."""
    if not 2 <= j < 5:
        return
    box(im, (90, 90, 1830, 820), '#1E2226', 12, '#56656E', 3)
    tx(im, (130, 138), 'Content Browser', 38, GOLD), tx(im, (520, 138), 'All  ›  Content  ›  ThirdPerson  ›  Blueprints', 34, SUB)
    names_ = ['BP_ThirdPersonCharacter', 'BP_ThirdPersonGameMode', 'BP_ThirdPersonPlayerController']
    if j == 4:
        names_.append('BP_MyMapGameMode')
    for i, name in enumerate(names_):
        x = 140 + 420 * i
        on = i == (3 if j == 4 else 1)
        box(im, (x, 210, x + 380, 560), '#2A3136', 10, GOLD if on else LINE, 6 if on else 2)
        box(im, (x + 110, 240, x + 270, 400), '#3C4A54', 14, '#6B7C85', 3)
        for k, (dx, dy) in enumerate(((136, 274), (204, 342))):
            box(im, (x + dx, dy, x + dx + 42, dy + 32), '#80CBFE' if k else '#F3F5F4', 6)
        ln(im, [(x + 178, 290), (x + 192, 290), (x + 192, 358), (x + 204, 358)], ivory, 5)
        ln(im, [(x + 12, 438), (x + 368, 438)], '#3F7FD0', 6)
        base.fit_text(im, x + 190, 482, name, 32, 352, GOLD if on else ivory, 'mm')
        tx(im, (x + 190, 528), 'Blueprint Class', 26, SUB, 'mm')
    if j == 2:
        base.pointer(im, (790, 330))
    if j == 3:
        box(im, (800, 350, 1290, 700), '#2B3237', 8, '#8FA0AA', 3)
        for i, (words, key_) in enumerate((('Edit…', ''), ('Rename', 'F2'), ('Duplicate', 'Ctrl+D'), ('Save', 'Ctrl+S'))):
            y = 394 + 82 * i
            if i == 2:
                box(im, (812, y - 36, 1278, y + 36), '#2F6FB2', 6)
            tx(im, (840, y), words, 38, ivory), tx(im, (1260, y), key_, 30, ivory if i == 2 else SUB, 'rm')
        if t > starts[3] + .5:
            base.marker(im, (812, 522, 1278, 594))
            base.pointer(im, (1040, 566))


def copied(im, t, starts, j):
    """Why a copy: the original belongs to every other level."""
    if j > 1:
        return
    for k, (x0, name, below) in enumerate(((110, 'BP_ThirdPersonGameMode', '다른 레벨이 함께 쓴다'), (1110, 'BP_MyMapGameMode', 'MyMap1만 쓴다'))):
        if k > j:
            continue
        box(im, (x0, 260, x0 + 700, 600), PANEL, 16, GOLD if k == j else LINE, 5)
        tx(im, (x0 + 350, 330), ('원본', '복제본')[k], 48, GREEN if k else SUB, 'mm')
        base.fit_text(im, x0 + 350, 430, name, 48, 640, ivory, 'mm')
        tx(im, (x0 + 350, 530), below, 40, SUB, 'mm')
    if j == 1:
        base.shaft(im, (830, 430), (1090, 430), COLORS['gold'], ramp(t, starts[1], starts[1] + .6), 12)
        tx(im, (960, 370), '복제', 46, GOLD, 'mm')
    tx(im, (960, 740), '원본은 그대로 두고, 복제본만 바꾼다', 52, GOLD if j else ivory, 'mm') if j else None


def nobody(im, t, starts, j):
    """While the level runs without a pawn: the controller is there, nothing answers the keys."""
    if j < 4:
        return
    for k, (y, name, below, ok) in enumerate(((120, '플레이어 컨트롤러', '그대로 있다', True), (330, '폰 (조종할 캐릭터)', 'None이라 생기지 않는다', False))):
        box(im, (1190, y, 1860, y + 180), PANEL, 14, LINE if j > 4 else GOLD, 3)
        tx(im, (1320, y + 62), name, 46, ivory), tx(im, (1320, y + 124), below, 36, SUB)
        if ok:
            ln(im, [(1222, y + 90), (1246, y + 118), (1288, y + 58)], '#7BE36B', 13)
        else:
            cross(4, 1254, y + 90, 30)(im, t, starts, j)
    if j >= 5:
        for k, (x, y, c) in enumerate(((1525, 610, 'W'), (1430, 700, 'A'), (1525, 700, 'S'), (1620, 700, 'D'))):
            press(5, x, y, c, down=lambda s, k=k: int(s / .45) % 4 == k)(im, t, starts, j)
        tx(im, (1525, 800), '눌러도 움직이는 것이 없다', 42, '#FF8A7E', 'mm')


def rock(im, at, t, starts, j):
    """The practice forest after the Player Start was moved."""
    x, y = at(800, 246)
    grown = ramp(t, starts[5] + 1., starts[5] + 1.5)
    if grown < 1:
        startmark(im, x, y, 240)
    stand(im, x, y, 232, side=True, q=grown)
    plate(im, x, y - 276, '같은 캐릭터' if grown > .5 else 'PlayerStart', GOLD, 36)


def capsule(im, at, t, starts, j):
    x, y = at(616, 349)
    stand(im, x, y, 238, side=True, flip=True, q=ramp(t, starts[4] + .9, starts[4] + 1.5))


def modes(im, t, starts, j):
    """The game mode of the project reaches every level that does not name its own."""
    own = j in (4, 5)
    box(im, (90, 230, 800, 560), PANEL, 16, GOLD if j in (1, 2, 3) else LINE, 5)
    tx(im, (445, 290), '프로젝트 세팅', 50, ivory, 'mm')
    base.fit_text(im, 445, 390, '기본 게임 모드 (Default GameMode)', 38, 660, SUB, 'mm')
    base.fit_text(im, 445, 470, 'BP_ThirdPersonGameMode', 46, 660, GREEN, 'mm')
    for k, (name, y) in enumerate((('Lvl_ThirdPerson', 110), ('새 레벨', 420))):
        box(im, (1130, y, 1830, y + 250), PANEL, 16, GOLD if k and (j == 0 or j >= 4) else LINE, 5)
        tx(im, (1170, y + 52), name, 46, ivory)
        base.fit_text(im, 1170, y + 122, '월드 세팅  →  게임모드 오버라이드', 32, 620, SUB)
        value = '이 레벨만의 게임 모드' if k and own else '비워 둠 (None)'
        base.fit_text(im, 1170, y + 188, value, 42, 620, GOLD if k and own else ivory)
        if j >= 1 and not (k and own):
            base.shaft(im, (816, 395), (1114, y + 125), COLORS['green'], ramp(t, starts[1], starts[1] + .7) if j < 6 or not k else ramp(t, starts[6], starts[6] + .7), 11)
    if own:
        cross(4, 965, 470)(im, t, starts, j)
    base.fit_text(im, 960, 790, {0: '새 레벨에도 왜 캐릭터가 나타날까?', 1: '프로젝트가 정해 둔 값이 있어서', 2: '프로젝트가 정해 둔 값이 있어서', 3: '템플릿이 미리 골라 두었다', 4: '월드 세팅에서 따로 고르면', 5: '이 레벨만 그 값을 쓴다', 6: '비워 두면 프로젝트의 값을 따라간다'}[j], 54, 1760, GOLD, 'mm')


def pawns(im, t, starts, j):
    names_ = (('Pawn', False, False), ('Character', False, False), ('BP_ThirdPersonCharacter', True, True))
    heads = ('몸 (모델)', '입력', '카메라')
    for k, w in enumerate(heads):
        tx(im, (1050 + 300 * k, 130), w, 46, GOLD if j in (1, 2) and k == j - 1 or j == 5 else ivory, 'mm')
    for i, (name, *_) in enumerate(names_):
        y = 200 + 180 * i
        full = i == 2
        box(im, (90, y, 1830, y + 150), PANEL, 14, GOLD if full and j >= 4 or not full and j == 3 else LINE, 5 if full and j >= 4 or not full and j == 3 else 2)
        base.fit_text(im, 130, y + 75, name, 48, 700, ivory)
        for k in range(3):
            if j < (1 if k == 0 else 2) and not full or full and j < 5:
                continue
            x = 1050 + 300 * k
            if full:
                ln(im, [(x - 34, y + 76), (x - 8, y + 104), (x + 40, y + 44)], '#7BE36B', 13)
            else:
                cross(0, x, y + 75, 26)(im, t, starts, j)
    if j == 3:
        tx(im, (960, 790), '나타나도 움직이지 않는다', 54, '#FF8A7E', 'mm')


def stroll(im, t, starts, j):
    """Practice: start at the far end, walk back to the gate, plant where it is dull."""
    r = (90, 90, 1830, 740)
    way = lambda u: (230 + 1460 * u, 420 + 150 * math.sin(u * 6.6))
    keep = [(x, y) for x, y in spots(r, 210, 21, 34) if all(math.hypot(x - way(u / 60)[0], y - way(u / 60)[1]) > 62 for u in range(61))]
    dull = lambda x: 760 < x < 1180
    old = [(x, y, 20, LEAF if i % 4 else STONE) for i, (x, y) in enumerate(keep) if not dull(x)]
    new = [(x, y, 20, LEAF if i % 3 else STONE) for i, (x, y) in enumerate(keep) if dull(x)]
    grown = 0 if j < 4 else ramp(t, starts[4], starts[4] + 1.8)
    box(im, r, GRASS, 12, LINE, 3)
    ln(im, [way(u / 60) for u in range(61)], '#C2A878', 66)
    for x, y, a, c in old + new[:round(len(new) * grown)]:
        bush(im, x, y, a, c)
    gx, gy = way(0)
    for d in (-52, 52):
        box(im, (round(gx - 14), round(gy + d - 14), round(gx + 14), round(gy + d + 14)), ivory, 4, INK, 3)
    tx(im, (round(gx), round(gy) + 108), '입구', 40, ivory, 'mm')
    u = ramp(t, starts[1], starts[1] + 1.5) if j == 1 else 1 if j > 1 else 0
    if j >= 2:
        back = min(1., (t - starts[2]) / 6.5)
        x, y = way(1 - back)
        circle(im, round(x), round(y), 22, GOLD, INK, 4)
    x, y = way(u)
    ln(im, [(x, y), (x, y - 74)], ivory, 7)
    ImageDraw.Draw(im).polygon([(x, y - 76), (x + 58, y - 56), (x, y - 36)], fill='#4AA8F0', outline=INK)
    if j in (3, 4):
        ImageDraw.Draw(im).rounded_rectangle((770, 110, 1170, 720), 20, outline=GOLD, width=6)
        tx(im, (970, 160), '심심한 곳' if j == 3 else '더 심기', 46, ivory, 'mm')
    tx(im, (960, 810), '오늘의 과제', 50, GOLD, 'mm')


PLANTING = list_((1040, 110, 1850, 625), [(2, '얼마나 많이', '밀도'), (2, '얼마나 띄워서', '간격'), (2, '어떤 크기로', '크기')])
HOW = lambda im, t, starts, j: PLANTING(im, t, starts, j) if j < 4 else None
FIG, HERO = '7.1-07', '7.1-views'
NEWP = (1000, 528, 1460, 844)          # the lower right of the new project window
PANEL24, ROWS24 = (0, 60, 480, 500), (0, 285, 302, 420)          # the Foliage panel in the capture 7.1-24
SIZE24, DENS24, IN24 = (106, 335, 206, 356), (106, 361, 206, 381), (109, 363, 204, 379)
BIG, THIN = retyped((109, 337, 204, 354), '1000.0', at=-1, pad=5), retyped(IN24, '0.01', at=.3, pad=5)
WHOLE36, CLOSE36 = (304, 100, 935, 505), (440, 195, 790, 402)
LAND = dict(pic='7.1-10', view=(300, 110, 930, 505))

SCENES, ZONE = table('7.1', {
'왜 템플릿부터 쓸까': B(text(0, 960, 430, '캐릭터 하나를 걷게 하려면?', 64, GOLD, until=2), tile(2, 0, 4, '모델', '몸'), tilefilm(2, 0, 4, FIG, {2: (0, 0)}, .5, 1.5, .52), tile(2, 1, 4, '애니메이션', '걷기와 뛰기'), tilefilm(2, 1, 4, FIG, {2: (0, 60), 3: (0, 60)}, .5, 1.5, .4), tile(3, 2, 4, '키 입력', 'W  A  S  D'),
    press(3, 1187, 190, 'W', down=lambda s: s % 1.6 < .8), press(3, 1092, 280, 'A'), press(3, 1187, 280, 'S'), press(3, 1282, 280, 'D', down=lambda s: s % 1.6 >= .8), tile(3, 3, 4, '카메라', '뒤에서 따라오기'), tilefilm(3, 3, 4, HERO, {3: (0, 179)}, .5, 1.),
    text(4, 960, 690, '처음부터 만들면  며칠', 54, '#FF8A7E', until=5), panel(5, (60, 590, 1860, 700), GOLD, INK), text(5, 960, 645, '삼인칭 템플릿  (Third Person)', 54, GOLD), clip(6, FIG, {6: (0, 219)}))(
    S(0, '캐릭터 하나를 걷게 하려면'), S(1, '필요한 것이 많다'), S(2, '모델과 애니메이션'), S(3, '키 입력과 카메라'), S(4, '처음부터 만들면'), S(5, '템플릿에는 이미 이어져 있다'), S(6, '바로 뛰어 보고 고치기')),
'세 가지 시점': B(stage(HERO, {0: (0, 0), 1: (0, 179), 2: (180, 359), 3: (360, 539)}, until=4), tag(1, 960, 90, '삼인칭  (Third Person)', size=50, until=2), tag(2, 960, 90, '일인칭  (First Person)', size=50, until=3), tag(3, 960, 90, '탑다운  (Top Down)', size=50, until=4),
    *(p for k, (n_, b, f) in enumerate((('삼인칭', '등 뒤에서', (0, 179)), ('일인칭', '캐릭터의 눈으로', (180, 359)), ('탑다운', '위에서', (360, 539)))) for p in (tile(4, k, 3, n_, b), tilefilm(4, k, 3, HERO, {4: f, 5: f}))), text(5, 960, 770, '카메라의 자리가 게임을 바꾼다', 54, GOLD))(
    S(0, '게임 템플릿', '보는 자리부터 구별'), S(1, '삼인칭', 'Third Person'), S(2, '일인칭', 'First Person'), S(3, '탑다운', 'Top Down'), S(4, '같은 곳에 서 있어도'), S(5, '전혀 다른 게임')),
'멀리 보이는 산도 땅': B(shot(0, (106, 0), 2.32, '7.1-10', {0: (310, 118, 925, 235), 1: (310, 226, 925, 480)}, (303, 111, 928, 505), until=4), pieces)(S(0, '멀리 보이는 산'), S(1, '이어진 진짜 땅'), S(2, '걸어서 갈 수도 있다'), S(3, '다만 아주 넓다'), S(4, '여러 조각으로 나눠 두고'), S(5, '필요한 만큼만 불러온다')),
'옮겨 간 곳의 높이': B(height)(S(0, '옮겨 갔더니 이상하다?'), S(1, '지도는 방향과 거리만'), S(2, '높이는 맞춰 주지 않는다'), S(3, '산속에 파묻히거나'), S(4, '하늘 높이 떠 있거나'), S(5, '오른쪽 버튼 + E', '올라간다'), S(6, '오른쪽 버튼 + Q', '내려간다'), S(7, '땅이 보이는 높이')),
'일부만 바뀌었다면': B(green, shot(3, (900, 100), 2.5, '7.1-10', {3: (70, 372, 295, 390), 4: (70, 372, 295, 390)}, (2, 170, 300, 470), until=5), shot(5, (880, 260), 1.45, '7.1-14', {5: (290, 70, 600, 130)}, (0, 30, 700, 160)))(S(0, '일부만 잔디로?'), S(1, '여러 조각으로 나뉜 땅'), S(2, '고른 조각만 바뀐다'), S(3, '아웃라이너에서'), S(4, 'Landscape', '맨 위의 것'), S(5, '모든 조각에 함께 적용')),
'폴리지는 심는 방법까지': B(shot(0, (70, 110), .94, '7.1-15', {1: (270, 220, 660, 620)}, (2, 112, 934, 660), until=4), text(1, 508, 680, '모양: 스태틱 메시', 46, GOLD, until=4), HOW, text(3, 960, 790, '모양  +  심는 방법  =  폴리지 (Foliage)', 54, GOLD, until=4),
    thick)(
    S(0, '폴리지', 'Foliage'), S(1, '모양은 스태틱 메시가'), S(2, '몇 그루, 간격, 크기'), S(3, '방법까지 묶은 것'), S(4, '같은 관목으로'), S(5, '숲도 길도')),
'심는 방법 세 가지': B(ways)(S(0, '심는 도구 셋'), S(1, '싱글', '하나씩'), S(2, '페인트', '문지른 곳에'), S(3, '채우기', '땅 전체에'), S(4, '넓은 땅에 채우기를 쓰면'), S(5, '컴퓨터가 버거워한다'), S(6, '오늘은 페인트만')),
'칠해도 안 나온다면': B(nothing)(S(0, '칠했는데 안 나온다?'), S(1, '관목의 체크부터'), S(2, '체크한 식물만 심어진다'), S(3, '둘을 체크하면 섞인다'), S(4, '그래도 안 보이면', '밀도 (Density)'), S(5, '밀도는 두 군데'), S(6, '하나만 너무 낮아도'), S(7, '거의 심어지지 않는다')),
'새 레벨에도 나타난 까닭': B(modes)(S(0, '처음 질문의 답'), S(1, '새 레벨에도 나타난 까닭'), S(2, '기본 게임 모드', 'Default GameMode'), S(3, '템플릿이 골라 둔 것'), S(4, '월드 세팅', 'World Settings'), S(5, '이 레벨만'), S(6, '비워 두면', '프로젝트의 값')),
'나타나도 못 움직이는 폰': B(pawns, clip(6, FIG, {6: (0, 219)}))(S(0, '다른 폰도 여러 개'), S(1, '몸이 없는 폰'), S(2, '키를 받아 할 일이 없는 폰'), S(3, '나타나도 움직이지 않는다'), S(4, 'BP_ThirdPersonCharacter'), S(5, '몸과 입력과 카메라'), S(6, '고르기만 해도 뛸 수 있다')),
'오늘의 과제': B(stroll, blank(5), *(p for k, (n_, b, f) in enumerate((('플레이어의 눈높이', '걸으면서 보이는 것', (0, 179)), ('위에서', '한눈에 보이는 것', (360, 539)))) for p in (tile(5 + k, k, 2, n_, b), tilefilm(5 + k, k, 2, HERO, {5 + k: f}))))(
    S(0, '오늘의 과제'), S(1, '출발점을 길의 끝으로', 'Player Start'), S(2, '걸어서 입구까지'), S(3, '심심한 곳이 있다면'), S(4, '바위나 관목을 더'), S(5, '플레이어의 눈높이에서'), S(6, '위에서 볼 때와 다르다')),
'기준이 될 샘플 레벨': [S(0, 'Blueprint', 'C++ 대신 블루프린트로 시작', (1185, 566, 1304, 593), '7.1-01', NEWP), S(1, 'Project Name', 'My3rdPerson 입력  →  Create', (1169, 727, 1444, 749), '7.1-01', NEWP, [retyped((1171, 729, 1442, 747), 'My3rdPerson', at=.35)], kind=REMADE),
    S(2, '플레이', 'Play'), S(3, '캐릭터 등 뒤에서', '바닥과 장애물이 함께 보인다', over=[chip(960, 300, '캐릭터의 등 뒤'), chip(300, 480, '장애물', 'green', .4), chip(1440, 600, '바닥', 'green', .4)]),
    S(4, 'SM_Bush', '뒤에서 심을 관목', (452, 41, 548, 202), '2.3-11', (236, 20, 760, 210)), S(5, 'StarterContent 우클릭', 'Migrate (이주)', (24, 107, 200, 123), '2.3-11', (0, 30, 480, 320)), S(6, '1장 프로젝트에서', '이 프로젝트의 Content 폴더로', (24, 107, 200, 123), '2.3-11', (0, 30, 480, 320))],
'편집할 때와 실행할 때': B(shot(0, (320, 40), 2.05, '7.1-11', {0: (60, 372, 232, 391), 1: (60, 392, 232, 411)}, crop=(0, 92, 625, 500), until=2), beforeafter, pane(2, (70, 100, 930, 584), 'open', title='플레이를 누르기 전'),
    pane(3, (990, 100, 1850, 584), 'open', title='누른 뒤', note='실행한 모습을 합성한 그림', color=GOLD, over=lambda im, at, t, starts, j: stand(im, 1420, 470, 240, q=ramp(t, starts[3] + .3, starts[3] + .8))))(
    S(0, 'Landscape', '편집 중인 레벨의 땅'), S(1, 'PlayerStart', '출발점'), S(2, '누르기 전'), S(2, '누른 뒤', '캐릭터가 나타났다', late=1.3), S(3, '어디서 생겼을까?', '목록에 새로 생긴 BP_ThirdPersonCharacter')),
'화면의 네모난 잔디판': B(pane(0, (272, 40, 1648, 855), '7.1-27', PORT, until=4, over=patchline), tag(2, 960, 590, '잔디는 이 판에만', until=3, size=42), tag(3, 960, 590, '연습용으로 따로 놓은 바닥', until=4, size=42), wholeland)(
    S(0, '미리 알려 드려요'), S(1, '이 뒤의 화면에서는'), S(2, '네모난 판에만 잔디'), S(3, '연습용으로 놓은 바닥', '땅 위에 얹은 네모난 판'), S(4, '여러분의 화면은', '땅 전체가 잔디로')),
'Foliage · 반복 배치': B(shot(0, (40, 40), 1.9, '7.1-24', {0: (112, 66, 246, 92)}, crop=(0, 62, 480, 500), until=2), tag(0, 1400, 300, 'Selection Mode   →   Foliage', size=46, until=1), dart(1, (606, 470), (606, 730), until=2, late=.3, width=12), foliagelist,
    shot(2, (60, 120), 2.1, '2.3-11', {2: (452, 41, 548, 202)}, crop=(240, 34, 660, 206), until=4), text(2, 480, 70, '콘텐츠 브라우저', 40, SUB, until=4), shot(4, (60, 300), 1.6, '7.1-21', {5: (378, 73, 568, 98)}, crop=(0, 44, 570, 128), until=6), text(5, 516, 530, 'Mesh  =  SM_Bush', 54, GOLD, until=6),
    pane(6, (260, 50, 1660, 879), 'path'), tag(6, 560, 800, '길 왼쪽', size=42), tag(6, 1400, 800, '길 오른쪽', size=42), tag(6, 960, 130, '같은 관목을 반복해서', size=42))(
    S(0, 'Selection Mode  →  Foliage', '툴바의 모드 목록에서 바꾸기'), S(1, '폴리지 목록', 'Foliage 패널을 아래로 내리기'), S(2, 'SM_Bush', '목록에 끌어다 놓기'), S(3, 'Save Asset As', '그대로 Save'), S(4, '목록의 관목 누르기'), S(5, 'Mesh', 'SM_Bush 확인'), S(6, '길 양쪽에 반복해서')),
'Paint · 브러시 범위': [S(0, 'Paint', 'Foliage 패널의 칠하기 도구', (9, 190, 61, 231), view=PANEL24), S(1, '관목 아이콘의 체크', '패널을 아래로 내려 목록에서 켜기', view=PANEL24, over=[dialog(1120, 270, 720, 'Foliage 패널의 목록', [('SM_Bush  (관목)', 'check')], mark=0)], kind=REMADE),
    S(2, 'Brush Size', '한 번에 칠하는 범위', SIZE24, view=ROWS24), S(3, 'Brush Size  1000', '1000 이상으로 입력', SIZE24, view=ROWS24, over=[BIG, chip(250, 346, '512  →  1000')], kind=REMADE),
    S(4, 'Paint Density  0.01', '아주 낮게 시작', DENS24, view=ROWS24, over=[BIG, THIN, chip(250, 372, '0.5  →  0.01')], kind=REMADE), S(5, '짧게 한 번만', '바닥을 긁듯이 드래그', view=(470, 250, 770, 499), over=[arrow((470, 400), (730, 400), at=.3)]),
    S(6, '거의 안 나오면', 'Paint Density  0.1', DENS24, view=ROWS24, over=[BIG, retyped(IN24, '0.1', at=-1, pad=5), chip(250, 372, '0.01  →  0.1')], kind=REMADE), S(7, '그래도 적으면', 'Paint Density  0.5', DENS24, view=ROWS24, over=[BIG, retyped(IN24, '0.5', at=-1, pad=5), chip(250, 372, '0.1  →  0.5')], kind=REMADE)],
'게임 모드 복제 · 이 레벨에만 지정': B(copied, tiles, shot(5, MODE['xy'], MODE['scale'], '7.1-30', {(5, 6): (455, 91, 585, 113)}, crop=MODE['crop']), typed(6, **MODE, rect=OVERRIDE, words='BP_MyMapGameMode'), text(6, 960, 800, 'MyMap1  →  BP_MyMapGameMode', 54, GOLD))(
    S(0, '다른 레벨은 그대로'), S(1, '게임 모드를 복제해서', '이 레벨에만 쓰기'), S(2, 'ThirdPerson  →  Blueprints', '콘텐츠 브라우저'), S(3, 'BP_ThirdPersonGameMode 우클릭', 'Duplicate (복제)'), S(4, 'BP_MyMapGameMode', '복제본의 이름'), S(5, 'GameMode Override', 'Window  →  World Settings'), S(6, 'BP_MyMapGameMode', '이 레벨에만 지정')),
'Default Pawn Class · 자동 생성 끄기': B(shot(0, MODE['xy'], MODE['scale'], '7.1-30', {0: (6, 120, 130, 139), 1: (38, 146, 585, 166), 2: (455, 146, 585, 166)}, crop=MODE['crop'], until=3), typed(0, **MODE, rect=OVERRIDE, words='BP_MyMapGameMode', until=3), typed(2, **MODE, rect=PAWN, words='None', until=3),
    text(2, 960, 800, 'Default Pawn Class  →  None', 54, GOLD, until=3), pane(3, (60, 120, 1130, 753), 'path', title='플레이를 누르면', note='실행 결과를 설명하는 그림', over=lambda im, at, t, starts, j: missing(600, 690, 400)(im) if j >= 4 else None), nobody)(
    S(0, 'Selected GameMode', '왼쪽 삼각형을 눌러 펼치기'), S(1, 'Default Pawn Class', '만들어 줄 캐릭터'), S(2, 'None', '아무것도 만들지 않기'), S(3, '플레이'), S(4, '조종할 캐릭터가 없다', '컨트롤러는 그대로'), S(5, '키를 눌러도', '움직이는 것이 없다')),
'Player 0 · 카메라 지정': B(shot(0, (255, 250), 3., '7.1-33', {0: (20, 92, 148, 112), 1: (322, 91, 448, 114)}, crop=(0, 26, 470, 125), until=2), pane(2, (60, 150, 930, 665), 'path', title='카메라 미리 보기', note='설명하는 그림'), pane(2, (990, 150, 1860, 665), 'path', title='플레이 화면', note='실행한 모습을 설명하는 그림', color=GOLD, late=.5,
    over=lambda im, at, t, starts, j: missing(1425, 600, 250)(im) if j >= 4 else None), text(3, 960, 750, '같은 구도가 나오는지 확인', 50, GOLD, until=4), text(4, 960, 750, '길은 보인다   ·   캐릭터는 아직 없다', 50, GOLD))(
    S(0, 'Auto Activate for Player', '카메라의 디테일 패널'), S(1, 'Player 0', '목록에서 첫 플레이어 선택'), S(2, '플레이'), S(3, '방금 보던 구도', '미리 보기와 같은지 확인'), S(4, '길은 보이고', '캐릭터는 아직 없다')),
'카메라와 출발점 비교': [S(0, '노란 캡슐', 'PlayerStart', (590, 246, 643, 354), view=WHOLE36), S(1, '카메라를 돌리면', 'CameraActor', (738, 196, 773, 225), view=WHOLE36, over=[chip(755, 180, '카메라', at=.3)]), S(2, '화면에 담기는 풍경이', '바뀐다', (738, 196, 773, 225), view=WHOLE36, over=[chip(755, 180, '보이는 풍경', at=-1)]),
    S(3, '캡슐을 옮기면', '캐릭터가 태어날 자리', (590, 246, 643, 354), view=WHOLE36, over=[chip(616, 375, '태어날 자리', at=.3)])],
'삼인칭 폰 다시 연결': B(shot(0, MODE['xy'], MODE['scale'], '7.1-30', {0: (38, 146, 180, 166), 1: (455, 146, 585, 166)}, crop=MODE['crop'], until=2), typed(0, **MODE, rect=OVERRIDE, words='BP_MyMapGameMode', until=2), typed(0, **MODE, rect=PAWN, words='None', until=1), text(1, 960, 800, 'None   →   BP_ThirdPersonCharacter', 54, GOLD, until=2),
    window(2, (510, 130, 1410, 560), '플레이 버튼 옆 점 세 개  →  Spawn player at...', ['○    Current Camera Location', ('●    Default Player Start', GREEN)], {2: 1, 3: 1}, until=4), text(3, 960, 690, '▶   플레이', 60, GREEN, until=4),
    pane(4, (60, 150, 930, 665), '7.1-36', CLOSE36, title='편집할 때'), pane(4, (990, 150, 1860, 665), 'patch', tuple(v - PORT[i % 2] for i, v in enumerate(CLOSE36)), title='플레이하면', note='실행한 모습을 합성한 그림', color=GOLD, late=.6, over=lambda im, at, t, starts, j: capsule(im, lambda x, y: at(x - PORT[0], y - PORT[1]), t, starts, j)),
    text(4, 960, 750, '캡슐이 있던 곳에 캐릭터', 50, GOLD))(
    S(0, 'Default Pawn Class', '다시 지정하기'), S(1, 'BP_ThirdPersonCharacter', '목록에서 선택'), S(2, 'Default Player Start', '플레이 시작 위치'), S(3, '플레이'), S(4, '캡슐이 있던 곳', '실행하면 여기에 캐릭터')),
'출발점만 옮겨 보기': B(shot(0, (0, -83), 1, '7.1-41', until=5), tag(1, 960, 860, '화면은 따로 만든 연습용 숲', 'line', 40, until=3), tag(2, 1230, 560, '출발점', size=42, until=3), dart(2, (1130, 570), (1030, 600), until=3, late=.3, width=10), moving, tag(3, 1160, 420, 'PlayerStart  (출발점)', size=40, until=4), tag(4, 1240, 330, 'PlayerStart를 바위 옆으로', size=40, until=5), tag(3, 960, 860, '연습용 숲   ·   편집할 때를 설명하는 그림', 'line', 40, until=5), blank(5),
    pane(5, (60, 150, 930, 665), '7.1-41', (560, 400, 1200, 779), title='옮기기 전'), pane(5, (990, 150, 1860, 665), '7.1-41', (560, 40, 1000, 300), title='옮긴 뒤 다시 실행', note='실행한 모습을 합성한 그림', color=GOLD, late=.4, over=rock), text(5, 960, 750, '출발점만 옮겨도 시작하는 자리가 바뀐다', 50, GOLD))(
    S(0, '출발점만 옮겨 보기'), S(1, '연습용 숲', '따로 만든 레벨'), S(2, '청록색 원', '지금의 출발점'), S(3, '플레이를 멈추고'), S(4, 'PlayerStart만', '바위 옆으로'), S(5, '다시 실행', '같은 캐릭터가 바위 옆에서')),
'다음 실습 준비': B(shot(0, (255, 250), 3., '7.1-33', {0: (20, 92, 148, 112), 1: (322, 91, 448, 114)}, crop=(0, 26, 470, 125), until=2), typed(1, (255, 250), 3., (0, 26, 470, 125), (327, 94, 424, 111), 'Disabled', until=2), text(1, 960, 690, 'Player 0   →   Disabled', 54, GOLD, until=2),
    pane(2, (260, 50, 1660, 879), 'path', until=3, over=lambda im, at, t, starts, j: ImageDraw.Draw(im).ellipse((690, 560, 1290, 730), outline=GOLD, width=8)), tag(2, 990, 780, '비워 둘 자리', size=42, until=3), film(3, FULL['rect'], '7.2-18', {3: (0, 232)}, (.06, .125, .94, .875), INK), tag(3, 960, 90, '다음 시간', size=52), tag(3, 960, 850, '화면은 연습용 숲', 'line', 36))(
    S(0, 'Auto Activate for Player', '고정 카메라의 디테일'), S(1, 'Disabled', '자동 활성화 해제'), S(2, '길 앞에 빈자리', '맵 저장'), S(3, '다음 시간', '떨어지는 구'), S(4, '우리를 쫓아오는 구')),
})
