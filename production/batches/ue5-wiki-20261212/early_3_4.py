"""Pictures of lesson 3.4: image files on a flat wall. Format in early.py, takes in viewport/takes_3_4.py."""
import numpy as np

from nodes import *

KIND = {'3.1-10': '5.4 화면', '3.1-11': '5.4 화면', '3.1-12': '5.4 화면'}
TEX = Path('D:/YamyamProduction/ue5-wiki/v1/work/textures')           # StarterContent pictures, exported from the editor
BEV, CLAY = 'Brick_Clay_Beveled_D', 'Brick_Clay_New_'
FULL = (0, 83 / 1080, 1, 997 / 1080)
REDS, GREENS, BLUES = '#FF4A3D', '#42D65B', '#4C7BFF'
# pins in the captures' own pixels
A_RGB, A_BASE = (194, 70, 262, 96), (442, 97, 540, 122)                # 3.4-07
STEEL = lambda at=-1: chip(1495, 662, '금속 그림을 고른 모습', 'sub', at, 28, True)     # 3.4-06: the box holds T_Metal_Steel_D, the first picture take 3.4-swap changes to
MINE = lambda at=-1: chip(540, 45, '내 화면에서는 MyTextureMaterial1', 'sub', at)      # 3.4-07: the result node is named M_Clay_23 there
B_UVS = (332, 112, 392, 142)                                            # 3.4-09
C_RGB, C_BLUE, C_BASE, C_MASK = (220, 78, 272, 100), (238, 484, 272, 506), (468, 178, 556, 200), (468, 408, 580, 430)      # 3.4-19
D_RGB, D_BASE, M_R, D_ROUGH, N_RGB, D_NORMAL = (664, 90, 722, 114), (940, 74, 1036, 98), (692, 404, 722, 428), (940, 186, 1036, 210), (664, 652, 722, 676), (940, 360, 1014, 384)      # 3.4-22
E_BLUE, E_DEPTH = (240, 454, 276, 476), (468, 798, 592, 822)            # 3.4-25
F_COORD, F_HEIGHT, F_RATIO, F_OUT = (372, 136, 484, 164), (372, 170, 436, 194), (372, 202, 530, 228), (610, 136, 636, 160)      # 3.4-28


def word(text, x=300, color='gold', at=-1, y=90):
    return chip(x, y, text, color, at, 42, True)


def on(take, index, point, text, color='gold', at=.1, size=40):
    return chip(*spot(take, index, point), text, color, at, size, True)


def panel(*rows, x=1390, w=470, title='노드의 값', at=-1, who='Wall'):
    return values(x, 90, title, [(label, lambda s, p=p, d=d: f"{s['values'][who][p]:.{d}f}") for label, p, d in rows], w, at)


TILING = panel(('U 타일링', 'U', 1), ('V 타일링', 'V', 1), title='TexCoord')
# scene 12 (take 3.4-grey): the pin that goes into the base color, and what the two walls are
PIN_ALL = lambda at=-1: chip(960, 62, '베이스 컬러에 이은 핀   RGB', 'gold', at, 40, True)
PIN_RED = lambda at=-1: chip(960, 62, '베이스 컬러에 이은 핀   R', 'red', at, 40, True)
WALLS = lambda at=-1, brick='벽돌 그림', wood='나무 그림으로 같은 실험': (chip(590, 850, brick, 'gold', at, 34, True), chip(1300, 850, wood, 'blue', at, 34, True))
RATIO = panel(('높이 비율', 'Ratio', 2), title='BumpOffset')


# --- pictures -------------------------------------------------------------------------------------

@functools.lru_cache(40)
def tex(name, w, h=None, channel=None, crop=None):
    """A picture of StarterContent; channel 0..3 = only that one, as grey; crop in the file's own pixels."""
    with Image.open(TEX / (name + '.png')) as im:
        im = im.convert('RGBA')
        im = im.crop(crop) if crop else im
        im = im.convert('RGB') if channel is None else im.getchannel(channel).convert('RGB')
        return im.resize((w, h or w), LANCZOS)


def put(im, pic, x, y, lit=False):
    im.paste(pic, (round(x), round(y)))
    ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + pic.width + 2, y + pic.height + 2), outline=GOLD if lit else LINE, width=5 if lit else 3)


def cross(im, x, y, r=20, c=ivory):
    circle(im, x, y, r + 5, None, INK, 5)
    circle(im, x, y, r, None, c, 6)


def film(im, take, index):
    play(im, (0, 0, 1920, 914), take, index, FULL, None)


def at_time(dt, a, b):
    return min(b, a + round(dt * 60))


@functools.lru_cache(8)
def row_of(name, channel, y, x0, x1, n):
    """Mean of a thin horizontal strip of the file, 0..1, n places."""
    with Image.open(TEX / (name + '.png')) as im:
        part = im.convert('RGB').getchannel(channel).crop((x0, y - 12, x1, y + 12)).resize((n, 1), Image.Resampling.BOX)
        return [v / 255 for v in part.getdata()]


def sample(name, u, v):
    with Image.open(TEX / (name + '.png')) as im:
        s = im.width
        x, y = u * s, v * s
        return im.convert('RGB').crop((round(x - 14), round(y - 14), round(x + 14), round(y + 14))).resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))


# --- one picture ----------------------------------------------------------------------------------

BRICKS_ = ((.25, .208), (.583, .458), (.417, .708))                     # inside three bricks
JOINTS = ((.4, .25), (.66, .5), (.24, .75))                             # on the lines between them


def needs(im, t, starts, j, dt):
    """What a brick wall is made of, and how many numbers that would be."""
    x, y, s = 130, 100, 710
    put(im, tex(BEV, s), x, y)
    if j < 2:
        for k, (u, v) in enumerate(BRICKS_ if j == 0 else JOINTS):
            q = ramp(dt, .15 + .35 * k, .5 + .35 * k)
            if q <= 0:
                continue
            px, py, cy = x + s * u, y + s * v, 190 + 220 * k
            ln(im, [(px, py), (px + (1010 - px) * q, py + (cy - py) * q)], GOLD, 5)
            cross(im, px, py, 20, GOLD)
            if q > .95:
                box(im, (1010, cy - 74, 1250, cy + 74), sample(BEV, u, v), 12, ivory, 3)
                tx(im, (1290, cy), f'벽돌  {k + 1}' if j == 0 else '줄눈', 54, ivory)
    elif j == 2:
        n = 9
        for k in range(n * 3):
            if dt * 14 < k:
                break
            r, c = k % n, k // n
            rgb = sample(BEV, (.05 + .09 * r) % 1, (.04 + .31 * c + .03 * r) % 1)
            tx(im, (930 + 316 * c, 150 + 78 * r), '  '.join(f'{v / 255:.2f}' for v in rgb), 36, ivory if k % 2 else SUB)
        tx(im, (1390, 866), '자리마다 숫자 셋', 46, GOLD, 'mm')
    else:
        q = ramp(dt, 0, .4)
        a, b = 1140, 210
        layer = im.copy()
        box(layer, (a, b, a + 460, b + 500), '#F1EFE6', 14, '#C9C4B2', 3)
        layer.paste(tex(BEV, 400), (a + 30, b + 30))
        tx(layer, (a + 230, b + 466), '벽돌 그림', 42, INK, 'mm')
        tx(layer, (a + 230, b + 570), '그림 파일 한 장', 52, GOLD, 'mm')
        im.paste(Image.blend(im, layer, q))


def lookup(im, t, starts, j, dt):
    """U and V choose a place, the picture gives its color, the wall gets it."""
    s, n, px, wx, y = 600, 20, 130, 1190, 130
    c = s // n
    put(im, tex(BEV, s), px, y)
    ImageDraw.Draw(im).rectangle((wx - 3, y - 3, wx + s + 2, y + s + 2), fill='#20272C', outline=LINE, width=3)
    tx(im, (px + s / 2, 78), '텍스처 (Texture)', 48, GOLD if j == 0 else ivory, 'mm')
    tx(im, (wx + s / 2, 78), '벽', 48, ivory, 'mm')
    if j == 0:
        return
    first = (12, 6)
    done = 0 if j == 1 else min(n * n, round(max(0., dt - 1.) * 40 + max(0., dt - 1.6) ** 2 * 160))
    if done:
        wall = tex(BEV, s)
        full, rest = done // n, done % n
        if full:
            im.paste(wall.crop((0, 0, s, full * c)), (wx, y))
        if rest:
            im.paste(wall.crop((0, full * c, rest * c, full * c + c)), (wx, y + full * c))
    cx, cy = first if not done else ((min(done, n * n) - 1) % n, (min(done, n * n) - 1) // n)
    u, v = (cx + .5) / n, (cy + .5) / n
    q = ramp(dt, .1, .7) if j == 1 else 1
    p = ramp(dt, .7, 1.3) if j == 1 else 1
    ln(im, [(px, y + s + 34), (px + s * u * q, y + s + 34)], '#FFB35C', 9)
    ln(im, [(px - 34, y), (px - 34, y + s * v * p)], '#80CBFE', 9)
    tx(im, (960, 330), f'U  {u * q:.2f}', 52, '#FFB35C', 'mm')
    tx(im, (960, 410), f'V  {v * p:.2f}', 52, '#80CBFE', 'mm')
    a = px + s * u * q, y + s * v * p
    cross(im, *a, 18, GOLD)
    b = wx + s * u, y + s * v
    if j == 2:
        rgb = sample(BEV, u, v)
        k = ramp(dt, .1, .8)
        box(im, (870, 500, 1050, 640), rgb, 12, GOLD, 4)
        ln(im, [(a[0] + 24, a[1]), (870, 570)], GOLD, 5)
        if k > 0:
            ln(im, [(1050, 570), (1050 + (b[0] - 1050) * k, 570 + (b[1] - 570) * k)], GOLD, 5)
        if k > .95:
            box(im, (round(b[0] - c / 2), round(b[1] - c / 2), round(b[0] + c / 2), round(b[1] + c / 2)), rgb, 0, GOLD, 3)
    else:
        cross(im, *b, 18, GOLD)


def drag_in(im, t, starts, j, dt):
    """The brick picture goes from the drawer into the graph and a Texture Sample node appears where it lands.

    Drawn, because capture 3.4-03 of this step drags T_Metal_Steel_D into another material. The four pictures
    in the drawer are the real first row of the Textures folder (3.4-02).
    """
    box(im, (60, 60, 900, 850), '#1B2126', 16, LINE, 3)
    tx(im, (100, 116), '콘텐츠 드로어   ›   Textures', 42, ivory)
    at = paste_at(im, '3.4-02', 100, 180, 1.4, (548, 36, 1090, 232))
    corners(im, at, (552, 40, 673, 229))
    tx(im, (100, 520), 'T_Brick_Clay_Beveled_D', 50, GOLD)
    tx(im, (100, 590), '맨 앞의 회색 벽돌 그림', 38, SUB)
    box(im, (960, 60, 1860, 850), '#15181B', 16, GOLD if j else LINE, 4 if j else 3)
    tx(im, (1000, 116), '머티리얼 그래프', 42, ivory)
    node(im, 1500, 250, 330, 'MyTextureMaterial1', ('Base Color', 'Metallic', 'Specular', 'Roughness'), (), head='#6B5A43', size=30)
    if j == 0:
        return
    a, b = at(612, 100), (1205, 310)                                  # straight, above the names of the other pictures
    q = ramp(dt, .3, 1.7) if j == 1 else 1.
    x, y = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
    ln(im, [a, (x, y)], GOLD if j == 1 else '#6E6238', 7 if j == 1 else 5)
    put(im, tex(BEV, 110), x - 55, y - 55, True)
    if j == 1:
        return

    def landed(layer):
        node(layer, 1010, 250, 400, 'Texture Sample', ('UVs',), [('RGB', ivory), ('R', REDS), ('G', GREENS), ('B', BLUES), ('A', '#C9D0D4'), ('RGBA', ivory)], head='#1D4B63', edge=GOLD, size=40)
        put(layer, tex(BEV, 190), 1040, 440)

    fade(im, ramp(dt, 0, .35), landed)
    tx(im, (1210, 760), '끌어다 놓은 자리', 38, GOLD, 'mm')


def pins(im, t, starts, j, dt):
    """The six outputs of the node and what each one sends."""
    names = [('RGB', ivory), ('R', REDS), ('G', GREENS), ('B', BLUES), ('A', '#C9D0D4'), ('RGBA', ivory)]
    lit = [('RGB', 'R', 'G', 'B', 'A', 'RGBA'), ('RGB',), ('R', 'G'), ('B', 'A'), ('RGBA',)][j]
    node(im, 90, 190, 470, 'Texture Sample', ('UVs',), names, head='#1D4B63', lit=lit, edge=GOLD if j == 0 else LINE, size=42)
    cards_ = [('RGB', None, 690, 70, 330, 1), ('R', 0, 690, 520, 260, 2), ('G', 1, 990, 520, 260, 2), ('B', 2, 1290, 520, 260, 3), ('A', 3, 1590, 520, 260, 3), ('RGBA', None, 1180, 70, 330, 4)]
    late = {'G': .7, 'A': 1.}
    for name, channel, x, y, s, step in cards_:
        if j < step:
            continue
        k = late.get(name, 0.)
        q = ramp(dt, .1 + k, .4 + k) if j == step else 1
        if q <= 0:
            continue
        layer = im.copy()
        now_ = j == step
        put(layer, tex(BEV, s, channel=channel), x, y, now_)
        tx(layer, (x + s / 2, y + s + 40), {'RGB': '색 전체', 'R': 'R  빨강', 'G': 'G  초록', 'B': 'B  파랑', 'A': 'A  알파', 'RGBA': '네 값을 모두 묶은 것'}[name], 40, GOLD if now_ else ivory, 'mm')
        im.paste(Image.blend(im, layer, q))


def sampler(im, t, starts, j, dt):
    """What is written in a picture: a color, a direction, plain numbers."""
    at = paste_at(im, '3.4-06', 90, 150, 1.62, (0, 290, 457, 536))
    corners(im, at, (18, 392, 356, 426))
    if j == 0:
        tx(im, (90 + 370, 640), '이 그림에 들어 있는 것은?', 46, GOLD, 'mm')
    for k, (name, title) in enumerate(((CLAY + 'D', '색'), (CLAY + 'N', '방향'), (CLAY + 'M', '숫자'))):
        a = .1 if k == 0 else .5 + .7 * k
        q = 0 if j == 0 else ramp(dt, a, a + .3) if j == 1 else 1
        if q > 0:
            layer = im.copy()
            y = 60 + 276 * k
            put(layer, tex(name, 236, crop=(0, 0, 700, 700)), 1080, y, j == 1)
            tx(layer, (1370, y + 118), title, 62, GOLD if j == 1 else ivory)
            im.paste(Image.blend(im, layer, q))
    if j == 2:
        tx(im, (90 + 370, 640), '알맞게 정해지니 그대로', 46, GREEN, 'mm')


def mips(im, t, starts, j, dt):
    """Smaller copies of the same picture, and which one a wall far away uses."""
    if j == 0:
        return film(im, '3.4-far', at_time(dt, 60, 299))
    sizes = [2048 >> k for k in range(7)]
    x, base_, spots = 120, 560 if j < 3 else 850, []
    k0 = 470 if j < 3 else 330
    for k, n in enumerate(sizes):
        s = max(6, k0 >> k)
        q = 1 if j > 2 else 0 if j == 1 and k > 1 else ramp(dt, .1 + .5 * k, .4 + .5 * k) if j == 1 else 1 if k < 2 else ramp(dt, .1 + .25 * (k - 2), .3 + .25 * (k - 2))
        spots.append((x, s))
        if q > 0:
            layer = im.copy()
            put(layer, tex(BEV, s), x, base_ - s)
            tx(layer, (x + max(s, 90) / 2, base_ - s - 40 if j > 2 else base_ + 50), str(n), 38, ivory, 'mm')
            im.paste(Image.blend(im, layer, q))
        x += max(s, 96) + 46
    if j < 3:
        return
    index = at_time(t - starts[3], 90, 299) if j == 3 else 299
    play(im, (1010, 40, 1010 + 850, 40 + 404), '3.4-far', index, FULL, LINE)
    s = states_of('3.4-far')[index]
    tall = 200 * 960 / math.dist(s['eye'], (0, 0, 100)) * math.tan(math.pi / 4) / math.tan(math.radians(s['fov'] / 2))
    k = max(0, min(6, round(math.log2(2048 / tall))))
    a, b = spots[k]
    ImageDraw.Draw(im).rectangle((a - 9, base_ - b - 9, a + b + 8, base_ + 8), outline=GOLD, width=7)
    tx(im, (120, 120), f'화면에서 벽의 높이   {tall:.0f} 픽셀', 44, ivory)
    tx(im, (120, 200), f'읽는 그림   {sizes[k]}', 50, GOLD)
    if j == 4:
        tx(im, (120, 330), '밉맵 (Mipmap)', 66, GOLD)


# --- how often ------------------------------------------------------------------------------------

def strip(im, t, starts, j, dt):
    """The wall is painted from left to right; the place in the picture runs twice as fast."""
    pw, h, wx, px = 700, 233, 260, 610
    part = tex(BEV, pw, h, crop=(0, 0, 2048, 683))
    q = 0. if j == 0 else .5 * ramp(dt, .1, max(1.2, starts[2] - starts[1] - .3)) if j == 1 else .5 if j == 2 else .5 + .5 * ramp(dt, .1, 1.6) if j == 3 else 1.
    if j == 1:
        q = .5 * min(1., max(0., dt - .1) / max(1.2, starts[2] - starts[1] - .3))
    y1, y2 = 150, 580
    wall = Image.new('RGB', (2 * pw, h), '#20272C')
    wall.paste(part, (0, 0)), wall.paste(part, (pw, 0))
    dark = Image.new('RGB', wall.size, '#20272C')
    dark.paste(wall.crop((0, 0, max(1, round(2 * pw * q)), h)), (0, 0)) if q > 0 else None
    put(im, dark, wx, y1)
    put(im, part, px, y2, j == 2)
    u = q
    v = 1. if j == 2 else (2 * q) % 1 if q not in (.5, 1.) else 1.
    if j == 0:
        v = 0.
    a, b = wx + 2 * pw * u, px + pw * v
    ln(im, [(a, y1 - 26), (a, y1 + h + 26)], GOLD, 7)
    ln(im, [(b, y2 - 26), (b, y2 + h + 26)], GOLD, 7)
    tx(im, (130, y1 + h / 2), '벽', 50, ivory, 'mm')
    tx(im, (440, y2 + h / 2), '그림', 50, ivory, 'mm')
    tx(im, (wx, y1 - 62), f'벽의 자리   {u:.2f}', 44, ivory)
    tx(im, (px, y2 - 66), f'읽는 자리   {u:.2f} × 2  =  {2 * u:.2f}', 44, GOLD)
    if j == 2:
        tx(im, (px + pw + 60, y2 + h / 2), '그림의 끝', 48, GOLD)
    if j == 4:
        for k, name in enumerate(('첫 번째', '두 번째')):
            c = wx + pw * k
            ImageDraw.Draw(im).rectangle((c, y1, c + pw, y1 + h), outline=(GOLD, BLUE)[k], width=7)
            tx(im, (c + pw / 2, y1 + h + 56), name, 46, (GOLD, BLUE)[k], 'mm')


# --- holes ----------------------------------------------------------------------------------------

def two_files(im, t, starts, j, dt):
    for k, (name, file_, role) in enumerate((('Ceramic_Tile_M', 'T_Ceramic_Tile_M', '겉에 보일 그림'), ('Tech_Dot_M', 'T_Tech_Dot_M', '잘라낼 곳'))):
        x = 330 + 760 * k
        now_ = j >= 1 and (j <= 2) == (k == 0)
        put(im, tex(name, 500), x, 110, now_)
        tx(im, (x + 250, 670), file_, 46, GOLD if now_ else ivory, 'mm')
        if j >= 2 + k:
            tx(im, (x + 250, 750), role, 54, GOLD if now_ else ivory, 'mm')


@functools.lru_cache(4)
def cut_tiles(s):
    look, mask = tex('Ceramic_Tile_M', s), tex('Tech_Dot_M', s).getchannel(2).point(lambda v: 255 if (v / 255) ** 2.2 >= .3333 else 0)
    ground = Image.new('RGB', (s, s), '#2A3238')
    d = ImageDraw.Draw(ground)
    c = 26
    for i in range(0, s, c):
        for k in range(0, s, c):
            if (i + k) // c % 2:
                d.rectangle((i, k, i + c - 1, k + c - 1), fill='#39444B')
    ground.paste(look, (0, 0), mask)
    return ground


def cut(im, t, starts, j, dt):
    """The blue of the dot picture decides what stays."""
    s, y = 520, 130
    put(im, tex('Tech_Dot_M', s), 90, y)
    put(im, tex('Tech_Dot_M', s, channel=2), 700, y)
    tx(im, (350, 76), '점무늬 그림', 46, ivory, 'mm')
    tx(im, (960, 76), 'B만 꺼낸 것', 46, BLUE, 'mm')
    q = ramp(t, starts[1] + .2, starts[1] + .9)
    done = Image.blend(tex('Ceramic_Tile_M', s), cut_tiles(s), q)
    put(im, done, 1310, y, j == 1 or j == 3)
    tx(im, (1570, 76), '벽에 남는 부분', 46, ivory, 'mm')
    marks = [(.5, .07, '0', RED)] if j < 2 else [(.5, .5, '1', GREEN), (.07, .07, '1', GREEN)]
    for u, v, text, c in marks:
        for x in (90, 700, 1310):
            cross(im, x + s * u, y + s * v, 24, c)
    text = '빨간 곳은 파랑이 0' if j == 0 else '0인 곳은 잘려 나간다' if j == 1 else '하얀 곳, 자홍색인 곳은 파랑이 1' if j == 2 else '1인 곳은 그대로 남는다'
    tx(im, (960, 760), text, 56, RED if j < 2 else GREEN, 'mm')


def clip(im, t, starts, j, dt):
    """Values between 0 and 1 against the clip value."""
    x, y, w, h = 260, 130, 1400, 170
    n = 28
    limit = .3333
    d = ImageDraw.Draw(im)
    q = ramp(dt, .2, 1.) if j == 1 else 0 if j == 0 else 1
    for k in range(n):
        v = (k + .5) / n
        a = x + w * k / n
        g = round(255 * v ** (1 / 2.2))
        d.rectangle((a, y, a + w / n - 5, y + h), fill=(g, g, g), outline='#4A565E')
        gone = v < limit
        if j == 0 or not gone or q < 1:
            r = 1 - q if gone else 1
            c = '#D98D5B'
            if r > 0:
                m = (1 - r) * h / 2
                d.rectangle((a, y + 330 + m, a + w / n - 5, y + 330 + h - m), fill=c)
        else:
            d.rectangle((a, y + 330, a + w / n - 5, y + 330 + h), outline='#4A565E', width=2)
    for v, name in ((0, '0'), (1, '1')):
        tx(im, (x + w * v, y - 44), name, 46, ivory, 'mm')
    tx(im, (x - 30, y + h / 2), '값', 46, ivory, 'rm')
    tx(im, (x - 30, y + 330 + h / 2), '결과', 46, ivory, 'rm')
    if j >= 1:
        a = x + w * limit
        ln(im, [(a, y - 20), (a, y + 330 + h + 20)], GOLD, 7)
        tx(im, (a, y - 50), '클립 값', 42, GOLD, 'mm')
        tx(im, (x + w * limit / 2, y + 330 + h + 60), '잘린다', 50, RED, 'mm')
        tx(im, (x + w * (1 + limit) / 2, y + 330 + h + 60), '남는다', 50, GREEN, 'mm')
    if j >= 2:
        box(im, (460, 780, 1460, 868), PANEL, 12, GOLD, 4)
        tx(im, (490, 824), '오파시티 마스크 클립 값', 44, ivory)
        tx(im, (1430, 824), '0.3333', 52, GOLD if j == 3 else ivory, 'rm')


# --- three pictures -------------------------------------------------------------------------------

TRIPLE = ((CLAY + 'D', 'T_Brick_Clay_New_D'), (CLAY + 'M', 'T_Brick_Clay_New_M'), (CLAY + 'N', 'T_Brick_Clay_New_N'))


def three_files(im, t, starts, j, dt):
    """Search in the drawer, then three nodes in the graph. No capture shows this search."""
    if j == 0:
        return film(im, '3.4-hook', at_time(dt, 60, 330))
    if j == 1:
        box(im, (610, 190, 1310, 720), '#1B2126', 16, LINE, 3)
        put(im, Image.new('RGB', (330, 330), '#101418'), 795, 230)
        circle(im, 960, 395, 122, '#8E9499', '#5D656B', 4)
        circle(im, 918, 348, 26, '#C9CED2')
        box(im, (660, 600, 1260, 680), '#0F1316', 8, GOLD, 4)
        tx(im, (960, 640), 'MyTextureMaterial3'[:max(0, round(dt * 14))], 46, ivory, 'mm')
        return
    box(im, (60, 60, 980, 850), '#1B2126', 16, LINE, 3)
    tx(im, (100, 116), '콘텐츠 드로어', 42, ivory)
    box(im, (100, 160, 940, 240), '#0F1316', 30, GOLD if j == 2 else LINE, 4)
    text = 'Brick_Clay_New'
    tx(im, (140, 200), text[:round(dt * 12)] if j == 2 else text, 46, ivory)
    q = ramp(dt, 1.3, 1.7) if j == 2 else 1
    for k, (name, label) in enumerate(TRIPLE):
        x = 100 + 285 * k
        if q > 0:
            layer = im.copy()
            put(layer, tex(name, 262), x, 300, j == 3)
            tx(layer, (x + 131, 610), label[:13], 34, ivory, 'mm')
            tx(layer, (x + 131, 660), label[13:], 38, GOLD, 'mm')
            im.paste(Image.blend(im, layer, q))
    if j == 3:
        for k, (name, label) in enumerate(TRIPLE):
            p = ramp(dt, .1 + .4 * k, .6 + .4 * k)
            if p > 0:
                x, y = 1240, 60 + 268 * k
                node(im, x, y, 560, 'Texture Sample', ('UVs',), ('RGB', 'R'), head='#1D4B63', size=40)
                put(im, tex(name, 120), x + 200, y + 72)
                a, b = (100 + 285 * k + 262 if k == 2 else 100 + 285 * k + 131, 300 + 262 if k < 2 else 420), (x, y + 130)
                ln(im, [a, (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)], GOLD, 5)


def letters(im, t, starts, j, dt):
    """The letter at the end, what it holds, and one place in all three."""
    s = 520
    for k, ((name, _), letter, title) in enumerate(zip(TRIPLE, 'DMN', ('색', '표면의 성질', '표면이 향한 방향'))):
        x = 110 + 590 * k
        shown = j >= 1 + (k == 2)
        lit = j == 0 or j == 1 and k < 2 or j == 2 and k == 2
        put(im, tex(name, s, crop=(0, 0, 1024, 1024)), x, 190, lit and j > 0)
        tx(im, (x + s / 2, 110), letter, 110, GOLD if lit else ivory, 'mm')
        if shown:
            tx(im, (x + s / 2, 770), title, 52, GOLD if lit else ivory, 'mm')
        if j == 3:
            path_ = ((.31, .27), (.31, .49), (.64, .49), (.64, .83), (.5, .74))
            f = min(len(path_) - 1.001, dt * 1.1)
            i = int(f)
            q = ramp(f - i, .1, .9)
            u, v = (path_[i][m] + (path_[i + 1][m] - path_[i][m]) * q for m in (0, 1))
            cross(im, x + s * u, 190 + s * v, 30, GOLD)


def slopes(im, t, starts, j, dt):
    """A flat sheet with a direction written at every place; a lamp passes over it."""
    if j == 3:
        return film(im, '3.4-normal', at_time(dt, 40, 179))
    x, w, y, n = 160, 1600, 640, 41
    x0, x1 = 230, 790                                                  # one brick and the two lines beside it
    put(im, tex(CLAY + 'N', w, 150, crop=(x0, 205, x1, 257)), x, 60)
    tx(im, (x, 246), 'N 그림', 40, SUB)
    lamp = x + w * (.5 - .46 * math.cos((t - starts[2]) * 1.6)) if j == 2 else x + w * .04
    high = 330
    if j == 2:
        for r, c in ((60, '#4A3F1E'), (44, '#7C6A2C'), (30, '#FFE9A8')):
            circle(im, lamp, high, r, c)
    values_ = row_of(CLAY + 'N', 0, 256, x0, x1, n)
    box(im, (x, y, x + w, y + 60), '#20272C', 4)
    for k, r in enumerate(values_):
        p = ramp(t, starts[0] + .3 + k * .03, starts[0] + .6 + k * .03)
        nx = max(-.92, min(.92, (r * 2 - 1.004) * 1.6))
        nz = math.sqrt(1 - nx * nx)
        cx = x + w * (k + .5) / n
        if j == 2:
            a, b = lamp - cx, y - high
            light = max(0., (a * nx + b * nz) / math.hypot(a, b)) * min(1., (330 / math.hypot(a, b)) ** 1.3)
            c = tuple(round(255 * min(1., v * (.06 + 1.1 * light)) ** (1 / 2.2)) for v in (.42, .25, .17))
            ImageDraw.Draw(im).rectangle((round(cx - w / n / 2), y, round(cx + w / n / 2), y + 60), fill=c)
        if p > 0:
            tilt = abs(nx) > .12
            c = GOLD if tilt else '#8FA6B2'
            tip = cx + 120 * nx * p, y - 6 - 120 * nz * p
            ln(im, [(cx, y - 6), tip], c, 6 if tilt else 4)
            circle(im, *tip, 8, c)
    tx(im, (960, 780), ('자리마다 적힌 방향', '줄눈 옆에서는 기울어 있다', '불빛을 향하면 밝다')[j], 52, GOLD, 'mm')


# --- further away ---------------------------------------------------------------------------------

def eye_at(im, x, y):
    d = ImageDraw.Draw(im)
    d.polygon([(x - 66, y), (x - 30, y - 34), (x + 14, y - 38), (x + 52, y), (x + 14, y + 38), (x - 30, y + 34)], fill='#F3F5F4', outline=INK)
    circle(im, x + 14, y, 24, '#2E6B8C', INK, 3)
    circle(im, x + 20, y, 10, INK)


def behind(im, t, starts, j, dt):
    """The dot on the screen is counted as a little further away than the wall."""
    if j == 0:
        at = paste_at(im, '3.4-25', 480, 20, 1.62, (0, 330, 700, 860))
        corners(im, at, E_BLUE), corners(im, at, E_DEPTH)
        return
    y = 430
    eye_at(im, 260, y)
    wall = 1180
    box(im, (wall, 120, wall + 26, 760), '#A5705A', 0, '#5E3B2E', 2)
    tx(im, (wall + 13, 806), '벽', 50, ivory, 'mm')
    q = ramp(dt, .2, 1.)
    if j == 1:
        ln(im, [(330, y), (330 + (wall - 330) * q, y)], ivory, 6)
        if q > .97:
            circle(im, wall, y, 20, ivory, INK, 4)
        tx(im, (740, y - 60), '화면의 점 하나', 46, ivory, 'mm')
        return
    ln(im, [(330, y), (wall, y)], ivory, 6)
    a = wall + 250 * q
    circle(im, wall, y, 16, None, SUB, 4)
    ln(im, [(wall + 26, y), (a, y)], GOLD, 7)
    circle(im, a, y, 22, GOLD, INK, 4)
    tx(im, (wall + 180, y - 70), 'M의 B만큼 더 멀리', 48, GOLD)


GROOVES = ((560, 640), (1130, 1210))                                   # gaps between the bricks on the cross-sections


def carved(im, y, deep=90, x0=60, x1=1860, face='#A5705A'):
    """Cross-section of a wall that is really carved; its face is at y."""
    box(im, (x0, y, x1, y + 190), face, 0)
    for a, b in GROOVES:
        box(im, (a, y, b, y + deep), DARK, 0)
        ln(im, [(a, y + deep), (b, y + deep)], '#C9C2B4', 10)
    pts = [(x0, y)]
    for a, b in GROOVES:
        pts += [(a, y), (a, y + deep), (b, y + deep), (b, y)]
    ln(im, [*pts, (x1, y)], '#5E3B2E', 5)


def cover(im, t, starts, j, dt):
    """Seen at a slant the brick in front hides the line behind it."""
    if j in (0, 3):
        return film(im, '3.4-slant', at_time(dt, 160, 329) if j == 0 else at_time(dt, 230, 329))
    y = 560
    carved(im, y)
    eye_at(im, 180, 170)
    end = (1163, y)                                                    # the edge of the brick in front, a slanting ray
    a, b = (240, 190), (1130, y)
    q = ramp(dt, .2, 1.)
    slope = (b[1] - a[1]) / (b[0] - a[0])
    hit = 1210, a[1] + slope * (1210 - a[0])
    ln(im, [a, (a[0] + (hit[0] - a[0]) * (q if j == 1 else 1), a[1] + (hit[1] - a[1]) * (q if j == 1 else 1))], ivory, 6)
    if j == 1:
        tx(im, (960, 830), '정말로 파인 벽', 52, ivory, 'mm')
        return
    circle(im, *hit, 18, GOLD, INK, 4)
    low = hit[1]
    ln(im, [(1210, low), (1210, y + 90)], RED, 14), ln(im, [(1130, y + 90), (1210, y + 90)], RED, 14)
    tx(im, (1260, y + 130), '가려서 보이지 않는 곳', 46, '#FFD2CC')
    tx(im, (960, 830), '앞의 벽돌이 줄눈을 가린다', 52, GOLD, 'mm')


def shift(im, t, starts, j, dt):
    """The picture is read a little beside the place that is hit: high places one way, low places the other."""
    y = 560
    eye_at(im, 180, 130)
    box(im, (60, y, 1860, y + 30), '#A5705A', 0, '#5E3B2E', 2)
    tx(im, (1700, y + 80), '평평한 판', 44, SUB, 'mm')
    spots = ((760, '높은 곳', -110, GOLD), (1250, '낮은 곳', 110, BLUE))
    for k, (x, name, off, c) in enumerate(spots):
        ln(im, [(240, 150), (x, y)], ivory if j < 2 else '#75858E', 5)
        circle(im, x, y, 15, None if j else ivory, ivory, 5)
        q = 0 if j == 0 else ramp(dt, .2 + .8 * k, 1. + .8 * k) if j == 1 else 1
        if j == 0:
            continue
        if q > 0:
            tx(im, (x, y + 150), name, 50, c, 'mm')
            ln(im, [(x, y - 26), (x + off * q, y - 26)], c, 10)
            circle(im, x + off * q, y, 20, c, INK, 4)
            tx(im, (x + off / 2, y - 80), '옮긴 자리', 40, c, 'mm')
    if j == 0:
        tx(im, (1180, 200), '보는 방향', 50, GOLD, 'mm')
    if j == 2:
        tx(im, (1240, 190), '시차 매핑 (Parallax Mapping)', 56, GOLD, 'mm')


def heights(im, t, starts, j, dt, good=False):
    """The brightness along one line of the picture, taken as height."""
    name, channel = (CLAY + 'M', 1) if good else (CLAY + 'D', 0)
    x, w, y, h = 160, 1600, 40, 330
    if not good and j < 2:                                              # the rule first
        q = ramp(dt, .1, .8)
        for k in range(9):
            v = k / 8
            g = round(255 * v)
            a = 300 + 148 * k
            box(im, (a, 660, a + 140, 760), (g, g, g), 0, LINE, 2)
            if j == 1:
                top = 610 - 380 * v * q
                box(im, (a, round(top), a + 140, 620), (g, g, g), 0, '#7F929C', 3)
        tx(im, (300, 830), '어둡다', 48, ivory), tx(im, (1624, 830), '밝다', 48, ivory, 'rm')
        if j == 1:
            tx(im, (240, 590), '낮다', 48, GOLD, 'rm'), tx(im, (1680, 260), '높다', 48, GOLD)
        else:
            put(im, tex(CLAY + 'M', 420, channel=1, crop=(0, 0, 700, 700)), 750, 120, True)
        return
    if good and j >= 3:
        return copy_node(im, t, starts, j, dt)
    crop = (0, 171, 1366, 171 + round(1366 * h / w))
    put(im, tex(name, w, h, channel=channel if good or j == 3 else None, crop=crop), x, y)
    row = row_of(name, channel, 256, 0, 1366, 400)
    line_y = y + (256 - 171) * w / 1366
    q = 1 if (j if not good else j + 1) >= 3 else ramp(dt, .3, 1.6)
    if good:
        q = ramp(dt, .2, 1.4) if j == 0 else 1
    ln(im, [(x, line_y), (x + w * q, line_y)], GOLD, 5)
    low, high = (.32, .52) if not good else (.6, 1.)
    y0, tall = 800, 330
    d = ImageDraw.Draw(im)
    pts = [(x + w * k / 399, y0 - 40 - (tall - 60) * max(0., min(1., (v - low) / (high - low)))) for k, v in enumerate(row[:max(2, round(400 * q))])]
    solid_ = j == 3 or good and j == 2
    if solid_:
        d.polygon([(x, y0), *pts, (pts[-1][0], y0)], fill='#A5705A' if good else '#8A4B42')
    ln(im, pts, GOLD if good else RED if j == 3 else ivory, 5)
    ln(im, [(x, y0), (x + w, y0)], LINE, 3)
    text = ('벽돌은 하얗고 줄눈은 어둡다', '벽돌은 하얗고 줄눈은 어둡다', 'M의 G를 높이로')[min(j, 2)] if good else '줄눈이 벽돌보다 밝다' if j == 2 else '줄눈이 튀어나온 모양이 된다'
    tx(im, (960, 862), text, 50, GOLD if good or j == 2 else RED, 'mm')
    tx(im, (x, 420), 'M의 G' if good else 'D의 밝기', 42, SUB)


def copy_node(im, t, starts, j, dt):
    """The M node, its copy, and the copy's G into the height."""
    a = node(im, 120, 90, 420, 'Texture Sample  M', ('UVs',), ('RGB', ('R', REDS), ('G', GREENS)), head='#1D4B63', edge=GOLD if j == 3 and dt < 1.2 else LINE, size=38)
    put(im, tex(CLAY + 'M', 110), 262, 190)
    q = ramp(dt, 1.2, 1.7) if j == 3 else 1
    if j == 3:
        box(im, (600, 130, 1000, 330), '#22292E', 10, LINE, 3)
        tx(im, (640, 180), '잘라내기', 38, SUB)
        box(im, (612, 218, 988, 278), '#0D6EBF', 6)
        tx(im, (640, 248), '복제 (Duplicate)', 40, ivory)
    if q <= 0:
        return
    layer = im.copy()
    b = node(layer, 420, 480, 420, 'Texture Sample  M', ('UVs',), ('RGB', ('R', REDS), ('G', GREENS)), head='#1D4B63', lit=('G',) if j == 4 else (), edge=GOLD, size=38)
    put(layer, tex(CLAY + 'M', 110), 562, 580)
    im.paste(Image.blend(im, layer, q))
    if j == 4:
        c = node(im, 1270, 420, 440, 'BumpOffset', ('Coordinate', 'Height'), (' ',), head='#3F5A3A', lit=('Height',), edge=GOLD, size=42)
        wire(im, b['G'], c['Height'], ramp(dt, .2, 1.), GREENS, 7)


# --- the finished graph ---------------------------------------------------------------------------

def graph_of(im, lit=(), wires=(), glow=(), title=()):
    """All nodes of the lesson. wires: (name, part drawn, color, dot)."""
    p = {}
    text = dict(title)
    edge = lambda n: GOLD if n in lit else LINE
    p['tc'] = node(im, 40, 300, 270, text.get('tc', 'TexCoord'), (), (' ',), head='#7A1F1B', edge=edge('tc'), size=36)
    p['copy'] = node(im, 380, 520, 330, 'M  복제', ('UVs',), (('G', GREENS),), head='#1D4B63', edge=edge('copy'), size=36)
    p['bump'] = node(im, 790, 250, 340, 'BumpOffset', ('Coordinate', 'Height'), (' ',), head='#3F5A3A', edge=edge('bump'), size=36)
    for k, n in enumerate('DMN'):
        p[n] = node(im, 1230, 110 + 230 * k, 270, n, ('UVs',), ('R' if n == 'M' else 'RGB',), head='#1D4B63', edge=edge(n), size=40)
    p['mat'] = node(im, 1590, 240, 300, '결과', ('Base Color', 'Roughness', 'Normal'), (), head='#6E5A44', edge=edge('mat'), size=36)
    ends = dict(a=(p['tc'][' '], p['bump']['Coordinate']), b=(p['tc'][' '], p['copy']['UVs']), c=(p['copy']['G'], p['bump']['Height']), d=(p['bump'][' '], p['D']['UVs']), e=(p['bump'][' '], p['M']['UVs']), f=(p['bump'][' '], p['N']['UVs']),
                g=(p['D']['RGB'], p['mat']['Base Color']), h=(p['M']['R'], p['mat']['Roughness']), i=(p['N']['RGB'], p['mat']['Normal']), x=(p['bump'][' '], p['copy']['UVs']), y=(p['tc'][' '], p['N']['UVs']))
    for name, q, color, dot in wires:
        wire(im, *ends[name], q, color, 7 if color != '#6C7B84' else 5, dot)
    return p, ends


GREY = '#6C7B84'
REST = [(n, 1, GREY, None) for n in 'ghi']


def two_places(im, t, starts, j, dt):
    """42: the first place goes to the offset and to the copy."""
    qa, qb = (0 if j < 1 else ramp(dt, .2, .9) if j == 1 else 1), (0 if j < 2 else ramp(dt, .2, .9) if j == 2 else 1)
    dot = (t * .5) % 1 if j == 3 else None
    wires = [*REST, ('c', 1, GREEN, None), ('a', qa, GOLD, dot), ('b', qb, GOLD, dot)]
    graph_of(im, ('tc',) if j in (0, 3) else ('tc', 'bump') if j == 1 else ('tc', 'copy'), wires)
    tx(im, (960, 60), 'TextureCoordinate 하나를 두 곳에', 48, GOLD, 'mm')


def moved_places(im, t, starts, j, dt):
    """43: the moved place goes to all three pictures."""
    if j == 2:
        return film(im, '3.4-loose', at_time(dt, 126, 299))
    base_wires = [*REST, ('a', 1, GREY, None), ('b', 1, GREY, None), ('c', 1, GREY, None)]
    wires = [(n, 0 if j == 0 else ramp(dt, .1 + .4 * k, .7 + .4 * k), GOLD, None) for k, n in enumerate('def')]
    graph_of(im, ('bump',) if j == 0 else ('bump', 'D', 'M', 'N'), [*base_wires, *wires])
    tx(im, (960, 60), '옮긴 자리', 48, GOLD, 'mm')


def not_there(im, t, starts, j, dt):
    """44: the copy keeps the first place."""
    base_wires = [*REST, *((n, 1, GREY, None) for n in 'adef')]
    if j == 0:
        p, ends = graph_of(im, ('copy',), [*base_wires, ('b', 1, GOLD, None), ('c', 1, GREY, None), ('x', 1, '#8A3A34', None)])
        a, b = ends['x']
        x, y = along(a, b, .5)
        for i in (-1, 1):
            ln(im, [(x - 38, y - 38 * i), (x + 38, y + 38 * i)], RED, 14)
    elif j == 1:
        q = min(1., dt / 1.4)
        p, ends = graph_of(im, ('copy', 'bump'), [*base_wires, ('b', 1, GOLD, None), ('c', 1, GREEN, q if q < 1 else None)])
        for n, k, name in (('copy', 0, '1  높이'), ('bump', 1, '2  옮길 자리')):
            if dt > .3 + 1.1 * k:
                a, b, c, d = p[n]['box']
                tx(im, ((a + c) / 2, d + 44 if n == 'copy' else b - 40), name, 44, GOLD, 'mm')
    else:
        graph_of(im, ('copy',), [*base_wires, ('c', 1, RED, (t * .7) % 1), ('x', 1, RED, (t * .7 + .5) % 1)])
    tx(im, (960, 60), ('복제한 노드는 원래 자리', '높이가 먼저', '서로를 기다리게 된다')[j], 48, RED if j == 2 else GOLD, 'mm')


def follow(im, t, starts, j, dt):
    """49: look for the picture that reads another place."""
    if j == 0:
        return film(im, '3.4-loose', at_time(dt, 126, 299))
    base_wires = [*REST, *((n, 1, GREY, None) for n in 'abc')]
    k = 3 if j == 2 else min(2, int(dt / .8))
    wires = [('d', 1, GOLD if k == 0 else GREY, None), ('e', 1, GOLD if k == 1 else GREY, None), ('y', 1, RED if j == 2 else GOLD if k == 2 else GREY, None)]
    graph_of(im, ('DMN'[k],) if k < 3 else ('N',), [*base_wires, *wires])
    tx(im, (960, 60), 'UVs로 들어가는 선' if j == 1 else 'N만 원래 자리를 읽고 있다', 48, RED if j == 2 else GOLD, 'mm')


def one_node(im, t, starts, j, dt):
    """48: one number for all pictures."""
    if j != 2:
        return film(im, '3.4-final', at_time(dt, 0, 110) if j == 0 else at_time(dt, 40, 190) if j == 1 else at_time(dt, 190, 419))
    q = (t * .6) % 1
    graph_of(im, ('tc',), [*REST, ('c', 1, GREY, None), *((n, 1, GOLD, q) for n in 'abdef')], (), (('tc', 'TexCoord  2, 1'),))
    tx(im, (960, 60), '여기만 고치면 모두 바뀐다', 48, GOLD, 'mm')


# --- scenes ---------------------------------------------------------------------------------------

FACE_ = (-4, 0, 100)
LEFT_, RIGHT_ = (-4, -108, 208), (-4, 108, 208)
PIN = dict(pic='3.4-28', view=(330, 60, 740, 255))
DNS = dict(pic='3.4-22', view=(500, 30, 1211, 480))


# --- boards of the longer lesson (2026-12-26) ---------------------------------------------------

def fade(im, q, draw):
    if q > 0:
        layer = im.copy()
        draw(layer)
        im.paste(Image.blend(im, layer, min(1., q)))


@functools.lru_cache(2)
def whole(name):
    with Image.open(TEX / (name + '.png')) as im:
        return im.convert('RGB').resize((512, 512), LANCZOS)


def pixels(im, t, starts, j, dt):
    """The grass picture enlarged until its cells can be counted; the same cells as numbers."""
    pic = whole('Ground_Grass_D')
    n, x, y, s = 8, 130, 90, 744
    q = ramp(t, .5, starts[1] + .5)
    side = math.exp(math.log(pic.width) * (1 - q) + math.log(n) * q)
    cx, cy = 340, 156
    ax, ay = (cx - n / 2) * q, (cy - n / 2) * q
    crop = pic.crop((round(ax), round(ay), round(ax) + max(n, round(side)), round(ay) + max(n, round(side))))
    im.paste(crop.resize((s, s), Image.Resampling.NEAREST if side < 260 else LANCZOS), (x, y))
    d = ImageDraw.Draw(im)
    if j >= 1 and q >= 1:
        for k in range(n + 1):
            d.line((x + s * k / n, y, x + s * k / n, y + s), fill=INK, width=3)
            d.line((x, y + s * k / n, x + s, y + s * k / n), fill=INK, width=3)
    d.rectangle((x - 3, y - 3, x + s + 2, y + s + 2), outline=GOLD if j == 1 else LINE, width=5)
    if j < 2:
        tx(im, (1400, 400), '잔디 그림' if j == 0 else '네모난 칸', 64, ivory, 'mm')
        tx(im, (1400, 490), '계속 확대해 보면' if j == 0 else '칸 하나에 색 하나', 42, SUB, 'mm')
        return
    small = crop.resize((n, n), Image.Resampling.NEAREST)
    if j == 2:
        for k in range(min(n, int(dt / .12) + 1)):
            r = (980, 96 + 92 * k, 1070, 96 + 92 * k + 78)
            c = small.getpixel((k, 2))
            box(im, r, c, 8, ivory, 2)
            tx(im, (1110, r[1] + 39), f'R {c[0]:3d}    G {c[1]:3d}    B {c[2]:3d}', 44, ivory)
        d.rectangle((x, y + s * 2 / n, x + s, y + s * 3 / n), outline=GOLD, width=8)
        return
    for k, (name, note) in enumerate((('잔디.png', '파일의 종류는 달라도'), ('사진.jpg', '속에 든 것은 색 표'))):
        r = (980, 110 + 230 * k, 1790, 300 + 230 * k)
        box(im, r, PANEL, 16, GOLD if j == 3 else LINE, 4)
        tx(im, (1020, r[1] + 62), name, 54, ivory)
        tx(im, (1020, r[1] + 134), note, 38, SUB)
    if j == 4:
        ln(im, [(x, y + s + 26), (x + s, y + s + 26)], GOLD, 6)
        ln(im, [(x - 28, y), (x - 28, y + s)], GOLD, 6)
        tx(im, (1385, 640), '가로  ×  세로', 64, GOLD, 'mm')
        tx(im, (1385, 730), '칸마다 색이 적힌 표', 44, ivory, 'mm')


def bring(im, t, starts, j, dt):
    """A photo file goes into the Content Drawer; sizes that are powers of two."""
    if j <= 2:
        r = (860, 90, 1820, 830)
        box(im, r, PANEL, 16, LINE, 3)
        tx(im, (900, 142), '콘텐츠 드로어', 42, ivory)
        box(im, (100, 230, 640, 760), '#EDEFEF', 16, '#B9C2C2', 3)
        tx(im, (140, 282), '내 사진 폴더', 38, '#26302F')
        q = ramp(dt, .2, 1.3) if j == 1 else float(j > 1)
        q = q * q * (3 - 2 * q)
        ax, ay = 220 + (1150 - 220) * q, 350 + (300 - 350) * q
        im.paste(tex('Rock_Basalt_D', 300), (round(ax), round(ay)))
        ImageDraw.Draw(im).rectangle((ax - 3, ay - 3, ax + 302, ay + 302), outline=GOLD if j else LINE, width=5)
        if j == 2:
            tx(im, (1300, 680), 'MyRock', 46, ivory, 'mm')
            tx(im, (1300, 744), '텍스처', 38, GOLD, 'mm')
        else:
            tx(im, (ax + 150, ay + 344), 'MyRock.jpg', 38, '#26302F' if q < .5 else ivory, 'mm')
        if j == 1 and q < 1:
            draw_over(im, [mouse(round(ax + 330), round(ay + 200), 'L', -1)], dt, None)
        return
    tx(im, (960, 96), '가로와 세로의 크기', 50, GOLD, 'mm')
    sizes = (256, 512, 1024, 2048)
    x = 170
    for k, v in enumerate(sizes):
        s = round(560 * v / 2048) if v > 256 else 90
        y = 740 - s
        im.paste(tex('Rock_Basalt_D', s), (x, y))
        ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + s + 2, y + s + 2), outline=GOLD if j == 3 and v >= 1024 or j > 3 else LINE, width=4)
        tx(im, (x + s / 2, 796), str(v), 46, ivory, 'mm')
        if k:
            tx(im, (x - 56, 796), '× 2', 36, GOLD if j >= 4 else SUB, 'mm')
        x += s + 130
    if j == 5:
        box(im, (150, 150, 900, 300), INK, 16, GOLD, 4)
        tx(im, (525, 225), '반씩 줄여서  →  밉맵', 50, ivory, 'mm')


@functools.lru_cache(2)
def lettered(s=640, n=8):
    """A picture with a name in every cell, to see which place of the picture lands where."""
    im = Image.new('RGB', (s, s), INK)
    d = ImageDraw.Draw(im)
    c = s / n
    hues = ('#B5473C', '#B9792F', '#A39A34', '#4E9A4A', '#2F9488', '#3A74B4', '#6A55B0', '#A6488A')
    for r in range(n):
        for k in range(n):
            a = (round(k * c), round(r * c), round((k + 1) * c), round((r + 1) * c))
            base_ = tuple(int(hues[r][i:i + 2], 16) for i in (1, 3, 5))
            d.rectangle(a, fill=tuple(round(v * (1. if (r + k) % 2 else .78)) for v in base_), outline=INK, width=2)
            tx(im, ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), 'ABCDEFGH'[r] + str(k + 1), 34, '#FFFFFF', 'mm')
    return im


def half(im, t, starts, j, dt):
    s, y = 640, 150
    left, right = 180, 1100
    q = 0. if j < 2 else ramp(dt, .3, 1.3) if j == 2 else 1.
    q = q * q * (3 - 2 * q)
    v = 1 - .5 * q
    pic = lettered(s)
    if j == 0:
        tx(im, (960, 330), '2를 넣으면 두 번 들어간다', 60, SUB, 'mm')
        tx(im, (960, 470), '1보다 작은 수를 넣으면?', 76, GOLD, 'mm')
        return
    put(im, pic, left, y)
    put(im, pic.crop((0, 0, s, round(s * v))).resize((s, s), LANCZOS), right, y, j >= 2)
    if j >= 2:
        d = ImageDraw.Draw(im)
        layer = im.copy()
        ImageDraw.Draw(layer).rectangle((left, y + round(s * v), left + s, y + s), fill=INK)
        im.paste(Image.blend(im, layer, .72))
        d.rectangle((left - 3, y - 3, left + s + 2, y + round(s * v)), outline=GOLD, width=7)
    tx(im, (left + s / 2, 96), '그림', 46, ivory, 'mm')
    tx(im, (right + s / 2, 96), '벽에 보이는 모습', 46, ivory, 'mm')
    ln(im, [(870, 470), (1040, 470)], GOLD, 6)
    tx(im, (960, 410), 'V 타일링', 40, SUB, 'mm')
    tx(im, (960, 530), f'{v:.2f}'.rstrip('0').rstrip('.') if q in (0., 1.) else f'{v:.2f}', 60, GOLD if j >= 2 else ivory, 'mm')
    if j >= 3:
        tx(im, (left + s / 2, 850), '위쪽 절반, A부터 D까지', 42, GOLD, 'mm')
    if j >= 4:
        tx(im, (right + s / 2, 850), '위아래로 두 배', 42, GOLD, 'mm')


@functools.lru_cache(1)
def figure():
    """The hole in the board: a person with raised arms, as a mask of 520 x 620."""
    m = Image.new('L', (1040, 1240), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((410, 60, 630, 280), fill=255)
    d.rounded_rectangle((400, 320, 640, 800), 90, fill=255)
    d.line([(430, 400), (230, 190)], fill=255, width=100), d.line([(610, 400), (810, 190)], fill=255, width=100)
    for x, y in ((230, 190), (810, 190)):
        d.ellipse((x - 50, y - 50, x + 50, y + 50), fill=255)
    d.rounded_rectangle((400, 700, 505, 1180), 50, fill=255), d.rounded_rectangle((535, 700, 640, 1180), 50, fill=255)
    return m.resize((520, 620), LANCZOS)


@functools.lru_cache(1)
def drops():
    rng = np.random.default_rng(3)
    return rng.random((620, 520))


def stencil(im, t, starts, j, dt):
    x, y, w, h = 480, 120, 520, 620
    wall = tex(BEV, 1100, 1100).convert('L').convert('RGB').crop((0, 0, 900, 740))
    if j == 4:
        for k, (name, note) in enumerate((('무슨 색을 칠할까', '색 그림'), ('어디에 칠할까', '마스크'))):
            r = (200 + 800 * k, 120, 920 + 800 * k, 800)
            box(im, r, PANEL, 18, GOLD if k else LINE, 4)
            if k == 0:
                box(im, (r[0] + 160, r[1] + 60, r[0] + 560, r[1] + 460), '#E8503A', 16)
            else:
                im.paste(Image.composite(Image.new('RGB', (420, 500), '#FFFFFF'), Image.new('RGB', (420, 500), '#000000'), figure().resize((420, 500))), (r[0] + 150, r[1] + 40))
            tx(im, ((r[0] + r[2]) / 2, 700), name, 50, ivory, 'mm')
            tx(im, ((r[0] + r[2]) / 2, 760), note, 38, GOLD if k else SUB, 'mm')
        return
    im.paste(wall, (290, 60))
    ImageDraw.Draw(im).rectangle((287, 57, 1192, 802), outline=LINE, width=3)
    sprayed = 0. if j < 2 else ramp(dt, .2, 1.5) if j == 2 else 1.
    if sprayed:
        yy = np.linspace(0, 1, h)[:, None]
        cover = np.clip((sprayed * 1.5 - yy) * 3, 0, 1)
        dots = (drops() < cover * .93) * 255
        mask = Image.composite(Image.fromarray(dots.astype('uint8')).resize((w, h)), Image.new('L', (w, h), 0), figure())
        im.paste(Image.new('RGB', (w, h), '#E8503A'), (x, y), mask)
    if j >= 1 and j <= 3 or j == 5:
        lift = 0. if j < 3 else ramp(dt, .1, .9)
        if j == 1:
            lift = 1 - ramp(dt, 0, .5)
        if j != 5 and lift < 1:
            plate = Image.new('RGB', (w + 120, h + 40), '#B98B57')
            hole = Image.new('L', plate.size, 255)
            hole.paste(Image.eval(figure(), lambda v: 255 - v), (60, 20))
            if sprayed:
                rng = Image.fromarray(((np.random.default_rng(5).random((h + 40, w + 120)) < .5 * sprayed) * 255).astype('uint8'))
                plate.paste(Image.new('RGB', plate.size, '#D96B49'), (0, 0), rng)
            at = (round(x - 60 + 900 * lift), y - 20)
            im.paste(plate, at, hole)
            ImageDraw.Draw(im).rectangle((at[0], at[1], at[0] + plate.width, at[1] + plate.height), outline='#6E4F2C', width=4)
    if j == 2:
        cy = y + h * min(1, sprayed * 1.1)
        cx = 1260 + 14 * math.sin(t * 9)
        d = ImageDraw.Draw(im)
        for k in range(26):
            a = (k * 37 % 100) / 100
            d.ellipse((cx - (cx - x - 260) * a - 4, cy + (k * 53 % 100 - 50) * 1.5 * a - 4, cx - (cx - x - 260) * a + 4, cy + (k * 53 % 100 - 50) * 1.5 * a + 4), fill='#E8503A')
        box(im, (cx, cy - 26, cx + 110, cy + 240), '#D9DEDE', 18, '#8D9A9A', 4)
        box(im, (cx + 20, cy + 60, cx + 90, cy + 200), '#E8503A', 8)
        box(im, (cx + 34, cy - 60, cx + 76, cy - 26), '#33403F', 6)
    if j == 5:
        tx(im, (1530, 380), '마스크', 92, GOLD, 'mm')
        tx(im, (1530, 480), 'Mask', 56, ivory, 'mm')
        tx(im, (1530, 570), '어디에 칠할지 정하는 그림', 36, SUB, 'mm')
    else:
        tx(im, (1540, 180), ('그라피티', '구멍 낸 판자', '스프레이', '구멍이 있던 곳만')[j], 56, GOLD, 'mm')


def space(im, t, starts, j, dt):
    """Four times as wide and tall is sixteen times the cells; objects times pictures fill the memory."""
    if j < 2:
        u = 160
        x, y = 260, 880 - 4 * u - 60
        im.paste(tex(BEV, u), (x, y + 3 * u))
        ImageDraw.Draw(im).rectangle((x - 3, y + 3 * u - 3, x + u + 2, y + 4 * u + 2), outline=ivory, width=5)
        tx(im, (x + u / 2, y + 3 * u - 40), '1024', 44, ivory, 'mm')
        if j == 1:
            X = 860
            shown = min(16, int(dt / .11) + 1)
            for k in range(shown):
                c, r = k % 4, 3 - k // 4
                im.paste(tex(BEV, u), (X + c * u, y + r * u))
                ImageDraw.Draw(im).rectangle((X + c * u, y + r * u, X + c * u + u, y + r * u + u), outline=ivory, width=3)
            tx(im, (X + 2 * u, y - 44), '4096', 44, ivory, 'mm')
            tx(im, (1700, 440), f'{shown}배', 110, GOLD, 'mm')
            tx(im, (1700, 540), '칸의 수', 42, SUB, 'mm')
        return
    names = ((CLAY + 'D', '색'), (CLAY + 'N', '노멀'), (CLAY + 'M', '러프니스'), ('Metal_Steel_D', '메탈릭'), ('Tech_Dot_M', '이미시브'))
    for k, (name, note) in enumerate(names):
        q = ramp(t, starts[2] + .16 * k, starts[2] + .16 * k + .2)
        x = 130 + 340 * k
        fade(im, q, lambda layer: (put(layer, tex(name, 260), x, 90), tx(layer, (x + 130, 400), note, 40, ivory, 'mm')))
    if j >= 3:
        n = min(300, int((t - starts[3]) / .006))
        d = ImageDraw.Draw(im)
        for k in range(n):
            c, r = k % 60, k // 60
            d.rectangle((130 + 27.4 * c, 470 + 26 * r, 130 + 27.4 * c + 20, 470 + 26 * r + 19), fill='#5DB2A0' if k % 7 else GOLD)
        tx(im, (960, 640), '이런 물건이 수백 개라면?', 48, ivory, 'mm')
    if j >= 4:
        q = ramp(dt, 0, 1.4)
        box(im, (130, 730, 1790, 830), PANEL, 14, LINE, 3)
        box(im, (136, 736, round(200 + 1584 * q), 824), RED if q > .9 else '#5DB2A0', 12)
        tx(im, (960, 780), '그래픽카드 메모리', 46, ivory, 'mm')


def saving(im, t, starts, j, dt):
    if j < 2:
        tx(im, (960, 96), '멀리 있거나 작은 물건', 50, GOLD, 'mm')
        big, small = (110, 170, 1010, 780), (1280, 380, 1500, 600)
        play(im, big, '3.4-far', 299, (.2, .2, .8, .2 + .6 * 610 / 900 * 1920 / 1080), LINE)
        if j == 1:
            put(im, tex(BEV, 64).resize((220, 220), Image.Resampling.NEAREST), 1280, 380, True)
            tx(im, (1390, 660), '작은 그림이면 충분하다', 44, ivory, 'mm')
        return
    if j < 4:
        tx(im, (960, 96), '되풀이되는 무늬', 50, GOLD, 'mm')
        s = 170
        put(im, tex(BEV, 300), 130, 300, True)
        tx(im, (280, 670), '그림 한 장', 44, ivory, 'mm')
        if j == 3:
            for k in range(min(28, int(dt / .05) + 1)):
                c, r = k % 7, k // 7
                im.paste(tex(BEV, s), (600 + s * c, 160 + s * r))
        return
    tx(im, (960, 96), 'M 한 장에 담긴 세 가지', 50, GOLD, 'mm')
    put(im, tex(CLAY + 'M', 330), 110, 270, j == 4)
    tx(im, (275, 660), 'M', 60, ivory, 'mm')
    if j == 5:
        for k, (name, note, color) in enumerate((('R', '러프니스', REDS), ('G', '높이', GREENS), ('B', '픽셀 뎁스 오프셋', BLUES))):
            q = ramp(dt, .25 * k, .25 * k + .25)
            x = 590 + 430 * k
            fade(im, q, lambda layer: (put(layer, tex(CLAY + 'M', 370, channel=k), x, 230), tx(layer, (x + 185, 660), name, 60, color, 'mm'), tx(layer, (x + 185, 736), note, 40, ivory, 'mm')))


def learned(im, t, starts, j, dt):
    """Several pictures of one material are packed together; while drawing, only the needed cells come back."""
    tx(im, (960, 88), '여러 장을 함께 줄이는 연구', 50, GOLD, 'mm')
    names = ((CLAY + 'D', '색'), (CLAY + 'N', '노멀'), (CLAY + 'M', '러프니스'))
    pack = ramp(dt, .3, 1.3) if j == 1 else float(j > 1)
    pack = pack * pack * (3 - 2 * pack)
    for k, (name, note) in enumerate(names):
        s = round(210 - 130 * pack)
        x, y = 130 + (640 - 130 + 24 * k) * pack, 170 + 235 * k + (400 - 170 - 235 * k + 18 * k) * pack
        if pack < 1:
            put(im, tex(name, s), x, y)
            if pack == 0:
                tx(im, (380, y + 105), note, 44, ivory)
        else:
            tx(im, (380, 275 + 235 * k), note, 44, SUB)
            put(im, tex(name, 210), 130, 170 + 235 * k)
    if j >= 1:
        box(im, (600, 340, 880, 620), None, 18, GOLD, 5)
        tx(im, (740, 680), '작게 줄인 묶음', 40, ivory, 'mm')
        if pack == 1:
            for k, (name, _) in enumerate(names):
                im.paste(tex(name, 80), (650 + 34 * k, 400 + 34 * k))
    if j >= 2:
        q = ramp(dt, 0, .5) if j == 2 else 1.
        ln(im, [(890, 480), (890 + 170 * q, 480)], GOLD, 6)
        box(im, (1070, 400, 1290, 560), PANEL, 18, GREEN, 4)
        tx(im, (1180, 460), 'AI', 56, GREEN, 'mm')
        tx(im, (1180, 520), '되살리기', 36, ivory, 'mm')
        if j > 2 or dt > .6:
            ln(im, [(1300, 480), (1400, 480)], GOLD, 6)
            s, n = 400, 8
            pic = tex(BEV, s)
            dark_ = Image.eval(pic, lambda v: v // 5)
            c = s // n
            k = int(t * 3)
            for r in range(3):
                for m in range(3):
                    a = ((2 + k % 4 + m) % n * c, (2 + r) * c)
                    dark_.paste(pic.crop((a[0], a[1], a[0] + c, a[1] + c)), a)
            put(im, dark_, 1420, 280)
            tx(im, (1620, 740), '화면에 필요한 칸만', 40, ivory, 'mm')
    if j == 3:
        tx(im, (960, 846), '텍스처를 아끼는 일이 그만큼 중요하다', 46, GOLD, 'mm')


def homework(im, t, starts, j, dt):
    tx(im, (960, 84), '오늘의 과제', 54, GOLD, 'mm')
    if j < 5:
        for k, (name, note, step) in enumerate((('T_Wood_Floor_Walnut_D', '베이스 컬러에', 3), ('T_Wood_Floor_Walnut_N', '노멀에', 4))):
            x = 250 + 820 * k
            box(im, (x, 160, x + 600, 850), PANEL, 16, GOLD if j == step or j in (1, 2) else LINE, 4)
            if j >= 1:
                fade(im, ramp(t, starts[1] + .3 * k, starts[1] + .3 * k + .3), lambda layer: (put(layer, tex('Wood_Floor_Walnut_' + 'DN'[k], 440), x + 80, 200), tx(layer, (x + 300, 690), name, 38, ivory, 'mm')))
            if j >= step:
                tx(im, (x + 300, 780), note, 56, GOLD, 'mm')
        return
    f = int(dt * 60) if j == 5 else 90 + int(dt * 60)
    play(im, (330, 150, 1590, 859), '3.4-floor', min(89, f) if j == 5 else min(359, f), (0, 0, 1, 1), LINE)


ORDER = [
('3.4 머티리얼과 텍스처', [dict(take='3.4-hook', track=[(0, 80), (80, 170), (170, 230), (230, 330), (360, 509)], steps=[
        S(0, '벽 두 개에 불빛'), S(1, '오른쪽 벽', over=[on('3.4-hook', 120, RIGHT_, '오른쪽')]), S(2, '벽돌 사이의 그늘이 움직인다', over=[on('3.4-hook', 200, RIGHT_, '오른쪽', at=-1)]),
        S(3, '왼쪽 벽은 그대로', over=[on('3.4-hook', 280, LEFT_, '왼쪽', 'blue')]), S(4, '둘 다 평평한 판')]), [S(0, '3.4 머티리얼과 텍스처', pic=('3.4-final', 0, 110)), S(1, '지난 시간', '숫자로 만든 무늬', pic=('3.3-trio', 0, 200)), S(2, '그림 파일을 입혀서', pic=('3.4-dress', 60, 200)), S(3, '벽돌 벽과 구멍', pic=('3.4-holes', 0, 200)), S(4, '울퉁불퉁해 보이게', pic=('3.4-normal', 0, 179))], dict(board=needs, steps=[S(0, '벽돌마다 다른 색'), S(1, '줄눈', '벽돌 사이를 메운 시멘트'), S(2, '전부 숫자로 만들기는 어렵다'), S(3, '그림 파일')]), dict(board=lookup, steps=[S(0, '텍스처 (Texture)', '머티리얼에 쓰는 그림'), S(1, 'U와 V로 자리를 정하면'), S(2, '그 자리의 색을 꺼내 준다')]),
    dict(board=pixels, steps=[S(0, '그림을 확대하면', ''), S(1, '네모난 칸', '픽셀'), S(2, '칸마다 적힌 색', '빨강, 초록, 파랑'), S(3, 'PNG든 JPG든', ''), S(4, '커다란 색 표', '가로  ×  세로')])]),
('그림 한 장으로 벽돌 벽', [[S(0, 'StarterContent 열기', '콘텐츠 드로어', (60, 104, 186, 126), pic='3.4-02', view=(0, 10, 540, 420)), S(1, 'Textures 폴더', focus=(56, 312, 366, 336), pic='3.4-02', view=(0, 10, 900, 440)), S(2, '벽돌, 나무, 금속 그림', pic='3.4-02', view=(540, 20, 1782, 612)),
        S(3, '폴더가 없다면', pic='3.4-02', view=(540, 20, 1782, 612)), S(4, '1.1에서 한 것처럼 가져오기', pic='1.1-26')],
    dict(board=bring, steps=[S(0, '직접 찍은 사진', ''), S(1, '콘텐츠 드로어로 끌어다 놓기', ''), S(2, '텍스처가 된다', ''), S(3, '1024, 2048', '가로와 세로의 칸 수'), S(4, '2를 거듭 곱한 수', ''), S(5, '밉맵을 만들려면', '')]),
    [S(0, '추가  →  머티리얼', '+ Add  →  Material', (26, 326, 170, 369), pic='3.1-10', view=(0, 250, 700, 583)), S(1, 'MyTextureMaterial1', pic='3.1-10', view=(0, 1000, 966, 1460), over=[dialog(1050, 90, 760, '새 머티리얼', [('MyTextureMaterial1', 'item')], mark=0, at=.1)]),
        S(2, '더블 클릭해서 열기', pic='3.1-11', view=(0, 60, 1280, 670)), S(3, '콘텐츠 드로어도 함께', 'Content Drawer  ·  창의 왼쪽 아래', (14, 1302, 176, 1338), pic='3.1-11', view=(0, 1073, 564, 1342))],
    dict(board=drag_in, steps=[S(0, 'T_Brick_Clay_Beveled_D', '콘텐츠 드로어의 Textures 폴더', kind=REMADE), S(1, '그래프로 끌어다 놓기', over=[mouse(770, 730, 'L', .2)], kind=REMADE), S(2, 'Texture Sample', '끌어다 놓은 자리에', kind=REMADE)]),
    [S(0, 'Texture Sample', '색을 꺼내는 노드', (46, 42, 262, 304), pic='3.4-07', view=(0, 20, 640, 325), over=[MINE(.5)]), S(1, '텍스처에서 색 꺼내기', focus=(46, 42, 262, 304), pic='3.4-07', view=(0, 20, 640, 325), over=[MINE()]),
        S(2, 'RGB  →  베이스 컬러', pic='3.4-07', view=(0, 20, 640, 325), over=[MINE(), frame(A_RGB, 'gold', .1), frame(A_BASE, 'gold', .6)]),
        S(3, '벽돌 무늬가 그대로', 'T_Brick_Clay_Beveled_D를 입힌 벽', pic=('3.4-swap', 0, 89))], dict(board=pins, steps=[S(0, '오른쪽 핀 여섯 개'), S(1, 'RGB', '색 전체'), S(2, 'R, G', '빨강, 초록'), S(3, 'B, A', '파랑, 알파'), S(4, 'RGBA', '네 값을 모두 묶은 것')]), dict(take='3.4-grey', track=[(0, 59), (60, 140), (140, 190), (190, 215), (215, 239), (240, 329)], steps=[
        S(0, 'R만 이으면 어떻게 될까?', over=[PIN_ALL(.1), *WALLS(.5)]), S(1, '흑백이 된다', over=[PIN_RED(.1), *WALLS()]), S(2, '빨강의 양', '숫자 하나만 보냈다', over=[PIN_RED(), *WALLS()]),
        S(3, '벽돌은 차이가 작다', '원래 회색에 가깝다', over=[PIN_RED(), *WALLS(-1, '벽돌  ·  원래 회색에 가깝다')]), S(4, '나무 그림에서는 뚜렷하다', '색이 있던 그림이라 차이가 크다', over=[PIN_RED(), *WALLS(-1, '벽돌  ·  원래 회색에 가깝다', '나무  ·  색이 사라졌다')]),
        S(6, 'RGB로 돌려놓기', over=[PIN_ALL(.1), *WALLS()])]), [S(0, '디테일의 텍스처 칸', 'Texture', (18, 322, 432, 388), pic='3.4-06', view=(0, 200, 457, 418), over=[STEEL(.6)]), S(1, '다른 그림을 고르면', focus=(272, 326, 430, 350), pic='3.4-06', view=(0, 200, 457, 418), over=[STEEL()]), S(2, '선은 그대로, 무늬만 바뀐다', pic=('3.4-swap', 60, 359))], dict(board=sampler, steps=[S(0, '샘플러 타입 (Sampler Type)'), S(1, '색, 방향, 숫자'), S(2, '끌어다 놓으면 정해진다')]), dict(board=mips, steps=[S(0, '멀리 있는 벽', '큰 그림이 필요 없다'), S(1, '반씩 줄인 그림'), S(2, '여러 장 만들어 두기'), S(3, '멀어질수록 작은 그림'), S(4, '밉맵 (Mipmap)')])]),
('벽돌을 촘촘하게', [[S(0, '벽돌을 더 촘촘하게', pic=('3.4-tile', 0, 60)), S(1, 'TextureCoordinate', '이름은 TexCoord', (4, 74, 248, 184), pic='3.4-09', view=(0, 40, 630, 340)), S(2, 'UVs에 잇기', pic='3.4-09', view=(0, 40, 630, 340), over=[frame(B_UVS, 'gold', .1)]), S(3, '아직은 그대로', pic=('3.4-tile', 0, 89)),
         S(4, '읽는 자리가 같다', pic=('3.4-tile', 0, 89))], [S(0, '한 줄에 벽돌 여섯 장', pic=('3.4-tile', 0, 89), over=[TILING]), S(1, 'U 타일링 (UTiling)', '1에서 2로', (22, 72, 436, 96), pic='3.4-10', view=(0, 8, 662, 287)), S(2, '한 줄에 열두 장', pic=('3.4-tile', 80, 239), over=[TILING]), S(3, '가로 길이는 절반', pic=('3.4-tile', 180, 239), over=[TILING])], [S(0, 'V 타일링만 2로', 'VTiling', (22, 106, 436, 130), pic='3.4-10', view=(0, 8, 662, 287), over=[field((286, 74, 430, 94), '1.0'), field((286, 108, 430, 128), '2.0', at=.9)], kind=REMADE), S(1, '가로 길이는 그대로', pic=('3.4-tile', 280, 380), over=[TILING]), S(2, '높이는 절반', pic=('3.4-tile', 350, 449), over=[TILING])], dict(board=strip, steps=[S(0, '2를 넣었는데 왜 작아질까?'), S(1, 'U에 2를 곱하면'), S(2, '벽의 한가운데', '그림은 벌써 끝'), S(3, '나머지 절반'), S(4, '같은 그림이 다시 나온다')]),
    dict(board=half, steps=[S(0, '1보다 작게 하면', ''), S(1, '칸마다 글자가 적힌 그림', ''), S(2, 'V 타일링  0.5', '위쪽 절반만 읽는다'), S(3, 'A부터 D까지', ''), S(4, '위아래로 두 배', '')]),
    dict(take='3.4-stretch', track=[(40, 170), (180, 239), (239, 300), (300, 419)], steps=[S(0, '벽을 두 배로 늘리면'), S(1, '벽돌도 늘어난다'), S(2, 'U 타일링을 2로', over=[TILING]), S(3, '원래 길이로', over=[TILING])])]),
('구멍 뚫기', [
    dict(board=stencil, steps=[S(0, '벽에 그리는 그라피티', ''), S(1, '구멍을 낸 판자', ''), S(2, '스프레이 뿌리기', ''), S(3, '구멍이 있던 곳에만', ''), S(4, '어디에 칠할지 정하는 한 장', ''), S(5, '마스크 (Mask)', '')]),
    [S(0, '구멍 뚫기', pic=('3.4-holes', 0, 90)), S(1, 'MyTextureMaterial2', pic='3.1-10', view=(0, 1000, 966, 1460), over=[dialog(1050, 90, 760, '새 머티리얼', [('MyTextureMaterial2', 'item')], mark=0, at=.1)]), S(2, '그래프의 빈 곳 클릭', pic='3.1-11', view=(0, 60, 1280, 670), over=[mouse(760, 660, 'L', .1)]),
         S(3, '블렌드 모드  Masked', 'Blend Mode', (20, 72, 432, 98), pic='3.4-17', view=(0, 0, 636, 303)), S(4, '오파시티 마스크', 'Opacity Mask', C_MASK, pic='3.4-19', view=(400, 260, 814, 460))], dict(take='3.4-either', track=[(0, 110), (110, 190), (190, 280), (280, 359)], steps=[S(0, 'Translucent', over=[on('3.4-either', 100, (0, -80, 146), 'Translucent', 'blue')]), S(1, '뒤가 반쯤 비친다', over=[on('3.4-either', 150, (0, -80, 146), 'Translucent', 'blue', -1)]),
        S(2, 'Masked는 둘 중 하나', over=[on('3.4-either', 240, (0, 80, 146), 'Masked')]), S(3, '남기거나 잘라낸다', over=[on('3.4-either', 320, (0, 80, 146), 'Masked', at=-1)])]), dict(board=two_files, steps=[S(0, '텍스처 두 장'), S(1, 'T_Ceramic_Tile_M'), S(2, '겉에 보일 그림'), S(3, 'T_Tech_Dot_M', '잘라낼 곳')]), [S(0, '타일 그림  RGB', '베이스 컬러에', pic='3.4-19', view=(40, 40, 700, 354), over=[frame(C_RGB, 'gold', .1), frame(C_BASE, 'gold', .5)]), S(1, '점무늬 그림  B', focus=C_BLUE, pic='3.4-19', view=(40, 320, 700, 634)), S(2, '오파시티 마스크에', pic='3.4-19', view=(40, 320, 700, 634), over=[frame(C_BLUE, 'blue', -1), frame(C_MASK, 'gold', .3)])], dict(board=cut, steps=[S(0, '빨간 곳', '파랑이 0'), S(1, '잘려 나간다'), S(2, '하얀 곳, 자홍색인 곳', '파랑이 1'), S(3, '그대로 남는다')]), dict(board=clip, steps=[S(0, '0과 1 사이의 값이면?'), S(1, '클립 값보다 작으면 잘린다'), S(2, 'Opacity Mask Clip Value', '디테일에 있다'), S(3, '처음 값  0.3333')]), dict(take='3.4-holes', track=[(60, 180), (180, 299), (300, 380), (380, 449)], steps=[S(0, '큐브에 입히면'), S(1, '구멍으로 의자가 보인다'), S(2, '부딪히는 범위는 그대로', '플레이어 콜리전 보기'), S(3, '지나갈 수는 없다')]),
    [S(0, '나뭇잎', '이 방법을 자주 쓰는 곳', pic=('3.4-leaf', 0, 119)), S(1, '잎을 모양대로 만들면', '', pic=('3.4-leaf', 60, 119)), S(2, '삼각형이 너무 많아진다', '', pic=('3.4-leaf', 60, 119)), S(3, '납작한 판에 잎 그림', '와이어프레임', pic=('3.4-leaf', 120, 209)),
     S(4, '나머지는 잘라내기', '', pic=('3.4-leaf', 210, 359)), S(5, '철망이나 창살도', '', pic=('3.4-holes', 60, 240))]]),
('방향이 적힌 그림', [dict(board=three_files, steps=[S(0, '오른쪽 벽 만들기'), S(1, 'MyTextureMaterial3'), S(2, 'Brick_Clay_New 검색'), S(3, '세 장을 모두 그래프에')]), dict(board=letters, steps=[S(0, '이름 끝의 글자'), S(1, 'D는 색, M은 표면의 성질'), S(2, 'N은 표면이 향한 방향'), S(3, '벽돌과 줄눈의 자리가 같다')]), [S(0, 'D의 RGB  →  베이스 컬러', over=[frame(D_RGB, 'gold', .1), frame(D_BASE, 'gold', .5)], **DNS), S(1, 'M의 R  →  러프니스', over=[frame(M_R, 'gold', .1), frame(D_ROUGH, 'gold', .5)], **DNS), S(2, '거칠기도 자리마다 다르다', '러프니스 버퍼', pic=('3.4-rough', 20, 209))], [S(0, 'N의 RGB  →  노멀', pic='3.4-22', view=(500, 320, 1211, 700), over=[frame(N_RGB, 'gold', .1), frame(D_NORMAL, 'gold', .5)]), S(1, '벽이 파래지지는 않는다', pic=('3.4-normal', 0, 120)), S(2, '색이 아니라 방향', pic=('3.4-normal', 120, 179))], dict(take='3.4-flat', track=[(0, 130), (130, 240), (240, 359)], steps=[S(0, '모든 자리가 같은 쪽을 향한다'), S(1, '불빛이 움직여도'), S(2, '가까운 자리는 비슷하게 밝다')]), dict(board=slopes, steps=[S(0, '노멀 맵 (Normal Map)'), S(1, '향한 쪽이 조금씩 다르다'), S(2, '불빛을 향하면 밝다'), S(3, '파인 것처럼 보인다')]), [S(0, '노멀로 가는 선 끊기', '모든 핀 링크 끊기', pic='3.4-22', view=(500, 320, 1211, 700), over=[frame(D_NORMAL, 'gold', .1)]), S(1, '벽이 납작해진다', pic=('3.4-normal', 180, 359)), S(2, '다시 이으면', '벽돌 사이가 파여 보인다', pic=('3.4-normal', 360, 539))], dict(take='3.4-hook', track=[(0, 60), (60, 160), (160, 250), (250, 359)], steps=[S(0, '이제 답할 수 있다'), S(1, '왼쪽 벽에는 색만', over=[on('3.4-hook', 110, LEFT_, '색', 'blue')]), S(2, '오른쪽 벽에는 방향도', over=[on('3.4-hook', 200, LEFT_, '색', 'blue', -1), on('3.4-hook', 200, RIGHT_, '색 + 방향')]),
        S(3, '오른쪽 벽만 그늘이 바뀐다', over=[on('3.4-hook', 300, LEFT_, '색', 'blue', -1), on('3.4-hook', 300, RIGHT_, '색 + 방향', at=-1)])]),
    dict(take='3.4-build', track=[(0, 60), (60, 149), (150, 329), (330, 440), (440, 539)], steps=[S(0, '한 장씩 더해 보기', ''), S(1, '색만', '벽지를 붙인 것 같다', over=[word('색')]), S(2, '색  +  노멀', '사이가 파인 것처럼', over=[word('색  +  노멀')]), S(3, '색  +  노멀  +  러프니스', '', over=[word('색  +  노멀  +  러프니스', 380)]),
        S(4, '반짝이는 정도도 자리마다', '', over=[word('색  +  노멀  +  러프니스', 380)])])]),
('뒤로 미루기', [dict(board=behind, steps=[S(0, 'M의 B  →  픽셀 뎁스 오프셋'), S(1, '화면의 점'), S(2, '조금 더 멀리 있다고 계산')]), dict(take='3.4-deep', track=[(0, 60), (60, 149), (150, 260), (260, 359)], steps=[S(0, '벽에 깊이 묻은 공'), S(1, '맞닿은 선이 매끈하다'), S(2, '선이 들쭉날쭉해진다', '픽셀 뎁스 오프셋'), S(3, '값을 열 배로 키운 모습', over=[word('× 10')])])]),
('깊어 보이게', [dict(board=cover, steps=[S(0, '비스듬히 보면'), S(1, '정말로 파인 벽이라면'), S(2, '앞의 벽돌이 가려야 한다'), S(3, '지금은 줄눈이 다 보인다')]), dict(board=shift, steps=[S(0, '보는 방향에 따라'), S(1, '그림을 읽는 자리를 옮긴다', '높은 곳과 낮은 곳을 다르게'), S(3, '시차 매핑')]), [S(0, 'BumpOffset', focus=(364, 104, 642, 268), pic='3.4-28', view=(360, 85, 637, 290)), S(1, 'Coordinate', '원래 자리', F_COORD, pic='3.4-28', view=(360, 85, 637, 290)), S(2, 'Height', '높이', F_HEIGHT, pic='3.4-28', view=(360, 85, 637, 290)), S(3, '옮겨진 자리', focus=F_OUT, pic='3.4-28', view=(360, 85, 637, 290))], dict(board=heights, steps=[S(0, '높이도 그림에서'), S(1, '어두우면 낮고 밝으면 높다'), S(2, 'D는 줄눈이 더 밝다'), S(3, '거꾸로 된 높이')]), dict(board=functools.partial(heights, good=True), steps=[S(0, 'M의 G'), S(1, '벽돌은 하얗고 줄눈은 어둡다'), S(2, '높이로 쓰기'), S(3, 'M 노드 복제'), S(4, 'G  →  Height')]), [S(0, '얼마나 깊어 보일까', pic=('3.4-slant', 0, 149)), S(1, '높이 비율', 'Height Ratio', pic='3.4-28', view=(360, 85, 637, 290), over=[dialog(1150, 480, 700, '디테일  ·  BumpOffset', [('높이 비율   0.05', 'item')], mark=0, at=.1)], kind=REMADE), S(2, '처음 값  0.05', pic='3.4-28', view=(360, 85, 637, 290), over=[dialog(1150, 480, 700, '디테일  ·  BumpOffset', [('높이 비율   0.05', 'item')], mark=0, at=-1)], kind=REMADE),
         S(3, 'HeightRatioInput', '같은 일을 하는 핀', F_RATIO, pic='3.4-28', view=(360, 85, 637, 290)), S(4, '비워 두기', focus=F_RATIO, pic='3.4-28', view=(360, 85, 637, 290))], dict(board=two_places, steps=[S(0, 'TextureCoordinate 하나'), S(1, '두 곳에 잇기', 'BumpOffset의 Coordinate', late=.6), S(3, '복제한 노드의 UVs'), S(4, '둘 다 원래 자리')]), dict(board=moved_places, steps=[S(0, 'BumpOffset의 출력'), S(1, '세 장의 UVs에 모두'), S(2, '한 장이라도 빠지면')]), dict(board=not_there, steps=[S(0, '복제한 노드에는 잇지 않기'), S(1, '높이를 알아야 자리가 정해진다'), S(2, '옮긴 자리에서는 읽을 수 없다')]), dict(take='3.4-slant', track=[(20, 149), (150, 300), (300, 340), (340, 509)], steps=[S(0, '비스듬히 보면서', over=[RATIO]), S(1, '높이 비율을 0으로', over=[RATIO]), S(2, '0.05로 되돌리면', over=[RATIO]), S(3, '다시 깊어 보인다', over=[RATIO])]), dict(take='3.4-slide', track=[(0, 80), (80, 239), (239, 419)], steps=[S(0, '값을 너무 키우면', over=[RATIO]), S(1, '무늬가 미끄러진다', over=[RATIO]), S(2, '조금씩 낮추기', over=[RATIO])]), dict(take='3.4-edge', track=[(0, 80), (80, 190), (190, 299)], steps=[S(0, '벽의 끝'), S(1, '모서리는 반듯하다'), S(2, '모양은 평평한 판 그대로')])]),
('그림의 크기', [
    dict(board=space, steps=[S(0, '그림은 공짜가 아니다', ''), S(1, '네 배면 열여섯 배', '가로 4  ×  세로 4'), S(2, '물건 하나에 네다섯 장', ''), S(3, '물건이 수백 개라면', ''), S(4, '그래픽카드 메모리', '금세 찬다')]),
    dict(board=saving, steps=[S(0, '멀리 있거나 작은 물건', ''), S(1, '작은 그림', ''), S(2, '되풀이되는 무늬', ''), S(3, '한 장을 여러 번', ''), S(4, '숫자 하나면 되는 것들', ''), S(5, '한 장에 나눠 담기', 'R, G, B')]),
    dict(board=learned, steps=[S(0, 'AI를 쓰는 연구', ''), S(1, '여러 장을 함께 줄이기', ''), S(2, '필요한 칸만 되살리기', ''), S(3, '텍스처를 아끼는 일', '')])]),
('확인과 정리', [dict(board=one_node, steps=[S(0, '확인'), S(1, '가로로 두 배', 'U 타일링'), S(2, 'TextureCoordinate 하나만'), S(3, '색과 그늘이 함께')]), dict(board=follow, steps=[S(0, '줄눈과 그늘이 어긋나면'), S(1, 'UVs로 들어가는 선 따라가기'), S(2, '혼자 다른 자리를 읽는 그림')]),
    dict(board=homework, steps=[S(0, '오늘의 과제', ''), S(1, 'Walnut 검색', 'Textures 폴더'), S(2, '나무 바닥 그림', ''), S(3, 'D는 색에', ''), S(4, 'N은 노멀에', ''), S(5, '넓은 바닥에 입히기', ''), S(6, '타일링 맞추기', '')]),
    [S(0, '색과 거칠기', 'D와 M', pic=('3.4-rough', 210, 329)), S(1, '방향', 'N', pic=('3.4-normal', 0, 120)), S(2, '세 장이 같은 자리를 읽는다', pic=('3.4-slant', 330, 509)), S(3, '벽돌 벽처럼 보였다', pic=('3.4-hook', 360, 509)), S(4, '다음 시간  4.1', '나이아가라로 만드는 분수', pic=('3.4-final', 200, 419))]]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
