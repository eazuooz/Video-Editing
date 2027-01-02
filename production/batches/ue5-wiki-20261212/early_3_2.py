"""Pictures of lesson 3.2: metal, roughness, own light and glass. Format in early.py, takes in viewport/takes_3_2.py."""
import random

from PIL import ImageChops, ImageEnhance, ImageFilter

from nodes import *

ZONE = [(3, '3.2 머티리얼의 설정'), (11, '메탈릭'), (17, '러프니스'), (24, '하나씩 비교하기'), (27, '이미시브 컬러'), (34, '밝기 조절하기'), (43, '오파시티'), (45, '확인과 정리')]
KIND = {'3.2-37': '5.4 화면'}
FULL = (0, 83 / 1080, 1, 997 / 1080)                              # a take the way a playing take is shown
SQ = (.5 - .2025, .14, .5 + .2025, .86)                          # the sphere in the middle of a take
CAT = Path(__file__).resolve().parents[3] / 'shared/assets/branding/yamyamcoding-cats-original.png'
# pins and boxes in the captures' own pixels
RGBA, BASE, OUT, METALLIC, ROUGH = (221, 92), (474, 83), (251, 335), (474, 113), (474, 182)
ONE_, TENTH = (134, 291, 271, 357), (134, 440, 271, 505)          # the two number nodes in 3.2-11 ... 3.2-20
TIMES_, HUNDRED = (467, 280, 585, 384), (112, 380, 262, 448)      # Multiply and its number in 3.2-27 ... 3.2-35
RESULT = ('베이스 컬러', '메탈릭', '러프니스', '이미시브 컬러', '오파시티')
GREENISH, YELLOWISH, BROWN = '#3F5A3A', '#6A5A22', '#5E5348'


def word(text, x=300, color='gold', at=-1, y=90):
    return chip(x, y, text, color, at, 42, True)


def on(take, index, point, text, color='gold', at=.1, size=38):
    return chip(*spot(take, index, point), text, color, at, size, True)


def panel(name, *rows, x=1330, w=520, title='머티리얼 값', at=-1):
    """Values of an actor's material in the frame on screen; rows: (label, parameter, digits)."""
    return values(x, 90, title, [(label, lambda s, p=p, d=d: f"{s['values'][name][p]:.{d}f}") for label, p, d in rows], w, at)


M_, R_ = ('메탈릭', 'Metallic', 0), ('러프니스', 'Roughness', 2)


# --- boards -------------------------------------------------------------------------------------

def film(im, take, index):
    play(im, (0, 0, 1920, 914), take, index, FULL, None)


def inputs(im, t, starts, j, dt):
    """The four inputs of the lesson, lit as they are named."""
    at = [starts[0], starts[1], starts[1] + 1., starts[1] + 2.2, starts[2]]
    items = [(1, '메탈릭', '금속인가', ('3.2-metal', 200)), (2, '러프니스', '얼마나 거친가', ('3.2-slide', 330)), (3, '이미시브 컬러', '스스로 빛나는가', ('3.2-bright', 200)), (4, '오파시티', '뒤가 비치는가', ('3.2-glass', 440))]
    cards(im, t, at, [(s, a, b, p, (480, 100, 1440, 980)) for s, a, b, p in items], top=200, wait=True)
    tx(im, (960, 104), '결과 노드의 입력 네 개', 52, GOLD, 'mm')


def is_metal(im, t, starts, j, dt):
    at = [starts[0], starts[1], starts[2], starts[2] + 1.2]
    cards(im, t, at, [((0, 1, 2), '0', '금속이 아님', ('3.2-metal', 40), (480, 100, 1440, 980)), ((0, 1, 3), '1', '금속', ('3.2-metal', 200), (480, 100, 1440, 980))], size=(820, 560), top=110)


def number(im, x, y, value, w=400, lit=False, edge=LINE, title='Constant'):
    """A Constant node showing its value; returns its pins."""
    p = node(im, x, y, w, title, (), (' ',), head=GREENISH, lit=(' ',) if lit else (), edge=edge, size=38)
    tx(im, (x + 36, p[' '][1]), value, 42, ivory)
    return p


def one_number(im, t, starts, j, dt):
    names = (('R', '#E8261A'), ('G', '#2FBF4A'), ('B', '#2F6BFF'), ('A', '#8D949B'))
    a = node(im, 140, 90, 480, '색 노드', (), names, head=YELLOWISH, lit=tuple(n for n, _ in names) if j == 0 else (), edge=GOLD if j == 0 else LINE, size=40)
    tx(im, (380, a['box'][3] + 48), '값 네 개', 42, GOLD if j == 0 else SUB, 'mm')
    if j:
        b = node(im, 1240, 150, 520, 'M_YamYami', RESULT[:3], (), head=BROWN, lit=('메탈릭',), edge=GOLD if j == 1 else LINE, size=40)
        tx(im, (1500, b['box'][3] + 48), '메탈릭은 숫자 하나', 42, GOLD if j == 1 else SUB, 'mm')
    if j == 2:
        c = number(im, 140, 600, '1.0', 480, True, GOLD)
        wire(im, c[' '], b['메탈릭'], ramp(dt, .3, 1.2), ivory, 7)
        tx(im, (380, c['box'][3] + 48), '숫자 하나', 42, GOLD, 'mm')


GX, GY, GS = 60, 110, 1.42


def bench(im, stem, take, index, edge=LINE):
    """The graph on the left, the preview sphere on the right."""
    at = paste_at(im, stem, GX, GY, GS)
    play(im, (1250, 110, 1870, 730), take, index, SQ, edge)
    tx(im, (1560, 790), '미리 보기', 40, SUB, 'mm')
    return at


def connect(im, t, starts, j, dt):
    since = t - starts[2]
    q = ramp(since, .2, starts[3] - starts[2] + 1.)
    done = since > starts[3] - starts[2] + 1.05
    at = bench(im, '3.2-06', '3.2-metal', 200 if done else 40, GOLD if j == 0 or done else LINE)
    a, b = at(*OUT), at(474, 115)
    if j == 0:
        tx(im, (1560, 860), '그대로', 46, GOLD, 'mm')
    if j == 1:
        for p in (a, b):
            base.marker(im, (p[0] - 34, p[1] - 28, p[0] + 34, p[1] + 28))
        tx(im, (634, 872), '아직 이어지지 않았다', 44, GOLD, 'mm')
    if j >= 2:
        wire(im, a, b, q, ivory, 6)
        circle(im, *a, 9, ivory)
        circle(im, *along(a, b, q), 13, GOLD, INK, 3)
        tx(im, (634, 872), 'Constant  →  메탈릭 (Metallic)', 44, GOLD, 'mm')


def apart(im, t, starts, j, dt):
    """Red and the number 1 travel on their own lines."""
    at = bench(im, '3.2-07', '3.2-metal', 200, GOLD if j == 0 else LINE)
    if j == 1:
        corners(im, at, (150, 78, 166, 100))
    if j >= 2:
        a, b = (at(*RGBA), at(*BASE)) if j == 2 else (at(*OUT), at(*METALLIC))
        wire(im, a, b, 1, GOLD, 8, (dt * .6) % 1, '빨강' if j == 2 else '1')
        corners(im, at, (458, 72, 600, 95) if j == 2 else (458, 101, 600, 124))
    tx(im, (634, 872), ('이제 빨간 금속', '색은 그대로', '빨강  →  베이스 컬러', '1  →  메탈릭')[j], 44, GOLD, 'mm')


@functools.lru_cache(4)
def spoon(old):
    """The back of a spoon with the channel's cat mirrored in it; old = scratched, the picture blurred."""
    import numpy as np
    w, h = 460, 780
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    shade = 150 + 70 * np.cos((xx - 150) / 95) - (yy - 260) * .05
    metal = Image.fromarray(np.clip(np.stack([shade, shade + 4, shade + 10], -1), 40, 250).astype(np.uint8))
    with Image.open(CAT) as cat:
        face = cat.convert('RGB').crop((205, 8, 565, 338)).resize((372, 341), LANCZOS)
    mirror = Image.new('RGB', (w, h), '#C9D4DC')
    mirror.paste(Image.new('RGB', (w, 250), '#EAF1F5'), (0, 0))
    soft = Image.new('L', face.size, 0)
    ImageDraw.Draw(soft).ellipse((6, 6, 366, 335), fill=255)
    mirror.paste(face, (44, 92), soft.filter(ImageFilter.GaussianBlur(9)))
    if old:
        mirror = mirror.filter(ImageFilter.GaussianBlur(21))
    bowl = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(bowl)
    d.ellipse((30, 20, 430, 500), fill=255)
    handle = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(handle)
    d.polygon([(196, 470), (264, 470), (252, 560), (262, 740), (198, 740), (208, 560)], fill=255)
    d.ellipse((190, 700, 270, 778), fill=255)
    out = Image.new('RGBA', (w, h))
    out.paste(metal, (0, 0), ImageChops.lighter(bowl, handle))
    inner = bowl.resize((w - 36, h - 36)).filter(ImageFilter.GaussianBlur(6))
    mask = Image.new('L', (w, h), 0)
    mask.paste(inner, (18, 12))
    tint = Image.blend(mirror, metal, .30 if old else .16)
    out.paste(tint, (0, 0), mask)
    d = ImageDraw.Draw(out)
    if old:
        dice = random.Random(5)
        for _ in range(150):
            a, r = dice.uniform(0, 6.283), dice.uniform(0, 1) ** .5
            x, y, turn, long = 230 + 180 * r * math.cos(a), 258 + 220 * r * math.sin(a), dice.uniform(-.7, .7), dice.uniform(12, 46)
            d.line((x, y, x + long * math.cos(turn), y + long * math.sin(turn)), fill=(240, 245, 248, 150) if dice.random() < .5 else (96, 106, 114, 150), width=1)
    d.ellipse((30, 20, 430, 500), outline=(94, 104, 112, 255), width=4)
    if not old:
        d.arc((58, 48, 402, 470), 200, 250, fill=(255, 255, 255, 235), width=9)
    return out


def spoons(im, t, starts, j, dt):
    for k, (x, title, below) in enumerate(((470, '새 숟가락', '또렷하게 비친다'), (940, '흠집이 많은 숟가락', '흐릿하게 비친다'))):
        if j < k + 1 and j != 0:
            continue
        q = 1 if j != 0 else ramp(dt, .2 * k, .5 + .2 * k)
        layer = im.copy()
        s = spoon(bool(k))
        layer.paste(s, (x, 40), s)
        if j >= k + 1:
            now_ = j == 3 or j == k + 1
            tx(layer, (x + 230 + (420 if k else -370), 330), title, 44, GOLD if now_ else ivory, 'mm')
            tx(layer, (x + 230 + (420 if k else -370), 400), below, 34, SUB, 'mm')
        im.paste(Image.blend(im, layer, q))
    if j == 3:
        tx(im, (960, 866), '둘 다 금속', 50, GOLD, 'mm')


def rays(im, t, starts, j, dt):
    """Light on a smooth surface leaves in one direction, on a rough one in all directions."""
    dice = random.Random(8)
    for side, (x0, title) in enumerate(((90, '매끄러운 표면'), (1010, '거친 표면'))):
        first = side * 2
        if j < first:
            continue
        fresh = j == first
        box(im, (x0, 120, x0 + 820, 760), PANEL, 16, GOLD if j // 2 == side else LINE, 4 if j // 2 == side else 2)
        ground_ = 610
        n = 12
        step = 820 / n
        tops = [(x0 + step * i, ground_ + (0 if not side else dice.choice((-26, -14, 0, 10, 22)))) for i in range(n + 1)]
        ImageDraw.Draw(im).polygon([*tops, (x0 + 820, 757), (x0, 757)], fill='#59656E')
        ln(im, tops, '#C9D4DC', 6)
        q_in = ramp(t, starts[first] + .2, starts[first] + 1.3)
        q_out = ramp(t, starts[first + 1], starts[first + 1] + 1.) if len(starts) > first + 1 and j > first else 0
        for i in range(2, 9):
            (ax, ay), (bx, by) = tops[i], tops[i + 1]
            hx, hy = (ax + bx) / 2, (ay + by) / 2
            d = (.6, .8)                                          # coming down to the right
            length = min(400., (hx - x0 - 14) / d[0])
            sx, sy = hx - d[0] * length, hy - d[1] * length
            ln(im, [(sx, sy), (sx + (hx - sx) * q_in, sy + (hy - sy) * q_in)], '#FFE27A', 5)
            nx, ny = (by - ay), -(bx - ax)
            m = math.hypot(nx, ny)
            nx, ny = nx / m, ny / m
            dot = d[0] * nx + d[1] * ny
            rx, ry = d[0] - 2 * dot * nx, d[1] - 2 * dot * ny
            if q_out > 0:
                far = 330
                ex, ey = hx + rx * far * q_out, hy + ry * far * q_out
                keep = min(1., ((x0 + 806) - hx) / max(1e-3, ex - hx)) if ex > x0 + 806 else min(1., (hx - (x0 + 14)) / max(1e-3, hx - ex)) if ex < x0 + 14 else 1.
                keep = min(keep, (hy - 134) / max(1e-3, hy - ey)) if ey < 134 else keep
                ex, ey = hx + (ex - hx) * keep, hy + (ey - hy) * keep
                ln(im, [(hx, hy), (ex, ey)], '#80CBFE', 5)
                circle(im, ex, ey, 9, '#80CBFE')
        tx(im, (x0 + 410, 822), title, 46, GOLD if j // 2 == side else ivory, 'mm')
        if j > first:
            tx(im, (x0 + 410, 878), '한 방향으로 튕긴다' if not side else '사방으로 흩어진다', 36, SUB, 'mm')


def two_words(im, t, starts, j, dt):
    if j == 2:
        film(im, '3.2-trio', min(419, round(dt * 60)))
        return
    cards(im, t, starts, [(0, '메탈릭 (Metallic)', '무엇으로 만들었나', ('3.2-metal', 200), (480, 100, 1440, 980)), (1, '러프니스 (Roughness)', '얼마나 매끈하게 다듬었나', ('3.2-slide', 330), (480, 100, 1440, 980))], size=(820, 560), top=110)


def shared(im, t, starts, j, dt):
    """One number into two inputs, then a number for each."""
    index = 0 if j == 0 else min(359, 60 + round((t - starts[1]) * 60))
    b = node(im, 760, 200, 440, 'M_YamYami', RESULT[:3], (), head=BROWN, lit=('메탈릭', '러프니스') if j < 3 else (), size=38)
    if j < 3:
        v = states_of('3.2-both')[index]['values']['Ball']['Metallic'] if (CLIPS / '3.2-both.json').exists() else .5
        a = number(im, 120, 290, f'{v:.1f}', 400, True, GOLD)
        q = ramp(dt, 0, 1.) if j == 0 else 1
        for name in ('메탈릭', '러프니스'):
            wire(im, a[' '], b[name], q, ivory, 7)
        play(im, (1300, 150, 1870, 720), '3.2-both', index, SQ, GOLD if j else LINE)
        tx(im, (650, 640), ('하나를 두 곳에', '숫자를 고치면', '둘이 같이 바뀐다')[j], 48, GOLD, 'mm')
    else:
        for name, y, v in (('메탈릭', 150, '1.0'), ('러프니스', 450, '0.1')):
            a = number(im, 120, y, v, 400, True, GOLD)
            wire(im, a[' '], b[name], ramp(dt, .2, 1.), ivory, 7)
        play(im, (1300, 150, 1870, 720), '3.2-ornament', 150, SQ, LINE)
        tx(im, (650, 720), '따로 바꾸려면 두 개', 48, GOLD, 'mm')


SEGMENTS = {'0': 'abcdef', '1': 'bc', '2': 'abged', '4': 'fgbc', '7': 'abc', '8': 'abcdefg'}


def digits(im, x, y, text, size, color):
    """Seven-segment figures; size = height of one figure."""
    w, b = size * .52, size * .09
    d = ImageDraw.Draw(im)
    for c in text:
        if c == ':':
            for yy in (.32, .68):
                d.ellipse((x + 2, y + size * yy - b, x + 2 + 2 * b, y + size * yy + b), fill=color)
            x += w * .52
            continue
        h, m = size, size / 2
        bars = dict(a=((b, 0), (w - b, 0)), d=((b, h), (w - b, h)), g=((b, m), (w - b, m)), f=((0, b), (0, m - b)), e=((0, m + b), (0, h - b)), b=((w, b), (w, m - b)), c=((w, m + b), (w, h - b)))
        for s in SEGMENTS[c]:
            (x1, y1), (x2, y2) = bars[s]
            d.line((x + x1, y + y1, x + x2, y + y2), fill=color, width=round(b * 1.7))
        x += w + size * .24


@functools.lru_cache(64)
def bedside(light):
    """A digital clock on a shelf; light 0..1 falls on everything except its figures."""
    im = Image.new('RGB', (1920, 914), (168, 160, 146))
    d = ImageDraw.Draw(im)
    for i in range(12):
        d.rectangle((i * 160, 0, i * 160 + 78, 640), fill=(160, 152, 138))
    d.rectangle((0, 640, 1920, 914), fill=(134, 92, 58))
    d.rectangle((0, 640, 1920, 664), fill=(172, 124, 82))
    d.ellipse((560, 688, 1400, 760), fill=(100, 66, 40))
    d.rounded_rectangle((560, 330, 1360, 716), 54, fill=(58, 62, 68))
    d.rounded_rectangle((596, 366, 1324, 680), 34, fill=(16, 16, 18))
    d.rounded_rectangle((640, 706, 740, 730), 10, fill=(40, 43, 47))
    d.rounded_rectangle((1180, 706, 1280, 730), 10, fill=(40, 43, 47))
    d.rounded_rectangle((1500, 470, 1690, 716), 26, fill=(214, 220, 224))       # a mug
    d.arc((1650, 510, 1770, 650), 270, 90, fill=(214, 220, 224), width=26)
    d.ellipse((1500, 452, 1690, 492), fill=(236, 240, 242))
    d.ellipse((1518, 460, 1672, 486), fill=(84, 54, 36))
    for i, (c, h) in enumerate((((150, 60, 52), 330), ((62, 98, 120), 360), ((198, 160, 84), 300), ((90, 118, 84), 345))):          # books
        d.rectangle((150 + i * 78, 640 + 40 - h, 222 + i * 78, 680), fill=c)
        d.rectangle((160 + i * 78, 640 + 90 - h, 212 + i * 78, 640 + 98 - h), fill=(232, 226, 210))
    im = ImageEnhance.Brightness(im).enhance(light)
    halo = Image.new('RGB', im.size)
    digits(halo, 690, 430, '10:24', 190, (255, 40, 20))
    glow = ImageEnhance.Brightness(halo.filter(ImageFilter.GaussianBlur(26))).enhance(1.5 - light * .9)
    im = ImageChops.add(im, glow)
    digits(im, 690, 430, '10:24', 190, (255, 74, 48))
    return im


def own_light(im, t, starts, j, dt):
    if j == 0:
        film(im, '3.2-ornament', 200)
        base.fit_text(im, 960, 84, '밖에서 온 빛을 튕겨 낸다', 48, 1200, ivory, 'mm')
    elif j == 1:
        film(im, '3.2-bright', 200)
        base.fit_text(im, 960, 84, '스스로 빛난다', 48, 1200, GOLD, 'mm')
    else:
        im.paste(bedside(round(1 - .9 * ramp(dt, .2, 2.), 2) if j == 2 else .1), (0, 0))
        if j == 3:
            box(im, (560, 60, 1360, 210), INK, 14, GOLD, 4)
            tx(im, (960, 112), '이미시브 컬러', 50, GOLD, 'mm')
            tx(im, (960, 174), 'Emissive Color', 34, SUB, 'mm')


@functools.lru_cache(32)
def lamp(power, size=360):
    """A red disc that gets brighter: the color stays, the glow around it grows."""
    im = Image.new('RGB', (size, size), (12, 16, 20))
    d = ImageDraw.Draw(im)
    r = size * .25
    d.ellipse((size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r), fill=(round(120 + 135 * min(1, power)), 12, 8))
    if power > 0:
        soft = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(size * .085))).enhance(1.9 * power)
        im = ImageChops.add(im, soft)
    return im


def times_(im, t, starts, j, dt):
    """Weak light, then: color times number."""
    if j == 0:
        film(im, '3.2-bright', min(89, round(dt * 60)))
        return
    if j < 3:
        y = 300
        im.paste(lamp(0.), (190, y - 60))
        tx(im, (370, y + 350), '색', 48, ivory, 'mm')
        tx(im, (690, y + 120), '×', 110, GOLD, 'mm')
        q = ramp(dt, .1, .5) if j == 1 else 1
        box(im, (830, y - 10, 1110, y + 250), PANEL, 16, GOLD if j == 1 else LINE, 5 if j == 1 else 2)
        tx(im, (970, y + 120), '숫자', 64, ivory, 'mm')
        tx(im, (970, y + 350), '밝기', 48, GOLD if j == 1 else ivory, 'mm')
        if j == 2:
            tx(im, (1250, y + 120), '=', 110, GOLD, 'mm')
            im.paste(lamp(round(ramp(dt, .2, 1.4), 2)), (1390, y - 60))
            tx(im, (1570, y + 350), '더 밝은 빛', 48, GOLD, 'mm')
        tx(im, (960, 130), '색은 그대로 두고, 밝기만', 52, GOLD, 'mm')
        return
    a = node(im, 160, 130, 440, '색 노드', (), (' ',), head=YELLOWISH, swatch='#E8261A', size=40)
    c = number(im, 160, 540, '숫자', 440)
    m = node(im, 830, 260, 420, 'Multiply', ('A', 'B'), (' ',), head=GREENISH, lit=('A', 'B', ' '), edge=GOLD, size=42)
    wire(im, a[' '], m['A'], ramp(dt, 0, .6), ivory, 7)
    wire(im, c[' '], m['B'], ramp(dt, .2, .8), ivory, 7)
    im.paste(lamp(1.), (1480, 160))
    wire(im, m[' '], (1500, 340), ramp(dt, .6, 1.2), ivory, 7)
    tx(im, (1040, 560), '곱하기', 48, GOLD, 'mm')


def thirty(im, t, starts, j, dt):
    """Where the 30 goes: the Constant on B and its Value in Details. After that the bars."""
    if j >= 2:
        return bars(im, t, starts[1:], j - 1, dt)
    pic = pic_of('3.2-35')
    cam = camera(pic, (40, 60, 960, 498), None)                   # the view scene 30 ends with
    im.paste(paint(pic, cam))
    typed = j == 1 and dt > 1.
    draw_over(im, THIRTY if typed else ZERO, 9., cam)
    base.marker(im, onto(HUNDRED, cam))
    if j == 1:
        draw_values(im, dict(x=1010, y=704, w=540, title='디테일 (Details)', rows=[('Value', '30.0' if typed else '0.0')]), None)
        base.marker(im, (1380, 786, 1540, 838))


def bars(im, t, starts, j, dt):
    """Only the part that is not zero grows."""
    q = ramp(t, starts[2], starts[2] + 1.3) if j >= 2 else 0
    tx(im, (960, 84), '빨간색  ×  30', 54, GOLD, 'mm')
    floor = 730
    for k, (name, c, v) in enumerate((('빨강', '#E8261A', 1), ('초록', '#2FBF4A', 0), ('파랑', '#2F6BFF', 0))):
        x = 200 + 330 * k
        h = 60 + 460 * q if v else 0
        active = j == 1 and not v or j == 2 and v
        box(im, (x, 170, x + 270, floor), PANEL, 12, GOLD if active else LINE, 4 if active else 2)
        if h:
            box(im, (x + 40, round(floor - 8 - h), x + 230, floor - 8), c, 8)
        else:
            ln(im, [(x + 40, floor - 12), (x + 230, floor - 12)], c, 8)
        tx(im, (x + 135, floor + 52), name, 42, GOLD if active else ivory, 'mm')
        tx(im, (x + 135, floor + 116), ('30' if q >= 1 else '1') if v else '0', 46, GOLD if active else ivory, 'mm')
    im.paste(lamp(round(q, 2), 460), (1300, 230))
    ImageDraw.Draw(im).rectangle((1297, 227, 1762, 692), outline=GOLD if j == 3 else LINE, width=4)
    tx(im, (1530, 760), '같은 빨강, 더 밝게' if j == 3 else '빛', 44, GOLD if j == 3 else SUB, 'mm')


STRONG = ((1, 60), (10, 150), (30, 240), (100, 360))


def edges(im, t, starts, j, dt):
    """The same part of the picture at four brightness values."""
    if j == 0:
        film(im, '3.2-bright', min(389, round(dt * 100)))
        return
    for k, (v, index) in enumerate(STRONG):
        x = 60 + 456 * k
        play(im, (x, 96, x + 432, 686), '3.2-bright', index, ((959.5 - 254) / 1920, (539.5 - 347) / 1080, (959.5 + 254) / 1920, (539.5 + 347) / 1080), GOLD if j == 3 else LINE)
        tx(im, (x + 216, 738), f'× {v}', 52, GOLD, 'mm')
        tx(im, (x + 216, 796), f'빨강 {v}  ·  초록 0  ·  파랑 0', 30, ivory if j == 1 else SUB, 'mm')          # the value sent to Emissive Color
        cx, cy = x + 216, 391
        if j == 2:
            circle(im, cx, cy, 74, None, ivory, 5)
        elif j == 3:
            q = ramp(dt, .15 * k, .15 * k + .5)
            ImageDraw.Draw(im).arc((cx - 196, cy - 196, cx + 196, cy + 196), -90, -90 + 360 * q, fill=GOLD, width=6)
    tx(im, (960, 866), ('값은 빨강뿐인데, 아주 밝은 빛은 화면에서 노랗고 하얗게 보인다', '× 10부터 가운데는 이미 밝아서 비슷하다', '가장자리로 번지는 빛이 넓어진다')[j - 1], 44, GOLD if j != 2 else ivory, 'mm')


def alpha(im, t, starts, j, dt):
    """Alpha stays with the color: the 1 we typed or 0.5, the cube hides what is behind it. Opacity takes its own number.

    Steps: the alpha, it is 1, lowered to 0.5, the line goes to Base Color only, the same 0.5, into Opacity.
    """
    names = (('R', '#E8261A'), ('G', '#2FBF4A'), ('B', '#2F6BFF'), ('A', '#C9D0D6'))
    a = node(im, 100, 80, 420, '색 노드', (), ((' ', ivory), *names), head=YELLOWISH, lit=('A',) if j < 3 else (' ',) if j == 3 else (), size=38)
    b = node(im, 800, 130, 440, 'M_YamYami', RESULT, (), head=BROWN, lit=('베이스 컬러',) if j == 3 else ('오파시티',) if j > 3 else (), size=38)
    tx(im, (270, a['A'][1]), ('알파', '알파  1', '알파 1 → 0.5')[j] if j < 3 else '알파  0.5', 40, GOLD if j < 3 else SUB, 'mm')
    wire(im, a[' '], b['베이스 컬러'], 1, ivory if j < 4 else LINE, 7, (dt * .6) % 1 if j == 3 else None)
    if j >= 4:
        c = number(im, 100, 620, '0.5', 420, True, GOLD)
        wire(im, c[' '], b['오파시티'], ramp(dt, 0, .9) if j == 4 else 1, ivory, 7)
    see = j == 5 or j == 4 and dt > .9
    play(im, (1310, 130, 1870, 690), '3.2-glass', 450 if see else 100, (.5 - .25, .05, .5 + .25, .05 + .8889), GOLD if j >= 2 else LINE)
    tx(im, (1590, 750), '뒤가 비친다' if see else '비치지 않는다', 44, GOLD if see or j == 2 else SUB, 'mm')
    if j == 3:
        tx(im, (960, 866), '색 노드의 선은 베이스 컬러에만 이어져 있다', 44, GOLD, 'mm')
    if j == 5:
        tx(im, (960, 866), '같은 0.5라도, 오파시티에 넣어야 뒤가 비친다', 44, GOLD, 'mm')


def recap(im, t, starts, j, dt):
    if j == 0:
        film(im, '3.2-hook', 240)
        for y, a, b in ((-78, '메탈릭 0', '러프니스 0.85'), (78, '메탈릭 1', '러프니스 0.08')):
            x = spot('3.2-hook', 240, (0, y, 142))[0]
            for k, s in enumerate((a, b)):
                w = font(36).getlength(s) + 44
                box(im, (round(x - w / 2), 752 + 74 * k, round(x + w / 2), 816 + 74 * k), INK, 10, GOLD, 3)          # under the balls, both lines in the picture
                tx(im, (x, 784 + 74 * k), s, 36, ivory, 'mm')
    elif j == 1:
        film(im, '3.2-bright', 240)
        box(im, (560, 40, 1360, 128), INK, 12, GOLD, 3)
        base.fit_text(im, 960, 84, '이미시브 컬러  =  스스로 내는 빛', 50, 1400, GOLD, 'mm')
    elif j == 2:
        film(im, '3.2-glass', 450)
        box(im, (400, 40, 1520, 128), INK, 12, GOLD, 3)
        base.fit_text(im, 960, 84, '오파시티  =  비치는 정도  ·  0이면 다 비친다', 50, 1060, GOLD, 'mm')
    else:
        import numpy as np
        x = np.linspace(0, 1, 1500)[None, :, None]
        a, b = np.array([30., 60., 230.]), np.array([90., 240., 250.])
        strip = np.repeat(np.clip(a + (b - a) * x, 0, 255), 420, 0).astype(np.uint8)
        q = ramp(dt if j == 3 else 2, 0, 1.1)
        w = max(2, round(1500 * q))
        im.paste(Image.fromarray(strip).crop((0, 0, w, 420)), (210, 220))
        ImageDraw.Draw(im).rectangle((207, 217, 1712, 642), outline=LINE, width=3)
        tx(im, (960, 120), '다음 시간   3.3', 50, GOLD, 'mm')
        tx(im, (960, 740), '자리마다 달라지는 색', 48, ivory, 'mm')


# --- scenes -------------------------------------------------------------------------------------

RED_GRAPH = dict(pic='3.1-23', view=(40, 0, 640, 286))
NUMBER = dict(pic='3.2-04', view=(40, 58, 700, 372))
FOUND = [('Constant', 'text'), ('Constant2Vector', 'text'), ('Constant3Vector', 'text'), ('Constant4Vector', 'text')]
PINMENU = [('선택한 핀 링크 끊기', 'text'), ('모든 핀 링크 끊기', 'text')]
NODEMENU = [('잘라내기', 'text'), ('복사', 'text'), ('복제', 'text'), ('삭제', 'text')]
GRAPH2 = (40, 30, 760, 520)
OPAQUE = field((176, 160, 300, 180), 'Opaque', '#0F0F0F', '#C0C0C0', -1, 6)
THIRTY = [field((128, 380, 153, 400), '30', '#3C5A20', '#E0E0E0', -1, 1, 23), field((180, 408, 222, 433), '30.0', '#0F120F', '#C9C9C9', -1, 3, 26)]          # over the 100 of 3.2-34 and 3.2-35, inside the title bar and the value box
ZERO = [field((128, 380, 153, 400), '0', '#3C5A20', '#E0E0E0', -1, 1, 23), field((180, 408, 222, 433), '0.0', '#0F120F', '#C9C9C9', -1, 3, 26)]              # a Constant as it is when new
SAME = '화면 속 이름은 장면마다 달라도, 고치는 것은 M_YamYami 하나'          # the captures come from materials with other names
BARE = '화면의 구  =  메탈릭 · 러프니스를 잇지 않은 구'                    # the take 3.2-glow is not the learner's metal sphere


def high(take, index, point, text, color='gold', at=.1, size=38):
    """on(), kept below the upper edge of the picture."""
    x, y = spot(take, index, point)
    return chip(x, max(62, y), text, color, at, size, True)


SCENES = {
    1: dict(take='3.2-hook', track=[(0, 100), (100, 230), (230, 360), (360, 479)], steps=[
        S(0, '빨간 구 두 개'), S(1, '색은 똑같다', '왼쪽은 고무공', over=[on('3.2-hook', 165, (0, -78, 140), '고무공', 'blue', 1.2, 42)]),
        S(2, '오른쪽은 크리스마스 장식', over=[on('3.2-hook', 295, (0, -78, 140), '고무공', 'blue', -1, 42), on('3.2-hook', 295, (0, 78, 140), '크리스마스 장식', 'gold', .1, 42)]), S(3, '색 말고 무엇이 다를까?')]),
    2: [S(0, '3.2 머티리얼의 설정', pic=('3.2-hook', 240, 479)), S(1, '지난 시간', '빨간 머티리얼', pic=('3.1-slot', 60, 149)),
        S(2, '시작하기 전에', '색은 다시 빨강으로', pic=('3.1-shared', 0, 89), over=[word('색은 다시 빨강으로', 960, at=.2)]),
        S(3, '구와 큐브에 M_YamYami', pic=('3.1-shared', 89, 89), over=[word('색은 다시 빨강으로  ·  구와 큐브에 M_YamYami', 960)]),
        S(4, '설정을 하나씩 더하기', '금속', pic=('3.2-ornament', 60, 209)), S(5, '불빛', pic=('3.2-bright', 180, 269)), S(5, '유리', late=1.3, pic=('3.2-glass', 390, 479))],
    3: dict(board=inputs, steps=[S(0, '결과 노드의 입력 네 개'), S(1, '금속, 거칠기, 빛'), S(2, '뒤가 비치는 정도')]),
    4: dict(board=is_metal, steps=[S(0, '메탈릭 (Metallic)'), S(1, '표면이 금속인지'), S(2, '금속이 아니면 0, 금속이면 1')]),
    5: dict(board=one_number, steps=[S(0, '색에는 값이 여러 개'), S(1, '메탈릭은 숫자 하나'), S(2, 'Constant', '숫자 하나를 내보내는 노드')]),
    6: [S(0, '빈 곳을 오른쪽 클릭', **RED_GRAPH, over=[mouse(1000, 620, 'R'), frame((466, 37, 654, 61), 'gold', .3), chip(540, 62, SAME, 'gold', .3, 34, True)]),
        S(1, 'Constant 검색', **RED_GRAPH, over=[chip(540, 62, SAME, 'gold', -1, 34, True), dialog(1120, 70, 720, '검색     constant', FOUND, at=.1)], kind=REMADE),
        S(2, '이름 뒤에 숫자가 없는 것', 'Constant', **RED_GRAPH, over=[chip(540, 62, SAME, 'gold', -1, 34, True), dialog(1120, 70, 720, '검색     constant', FOUND, mark=0, at=-1)], kind=REMADE), S(3, '색 노드 아래에 놓기', focus=ONE_, **NUMBER)],
    7: [S(0, '처음 값은 0', focus=ONE_, **NUMBER), S(1, '노드를 고르고 디테일에서', 'Value', (234, 31, 358, 53), pic='3.2-05', view=(0, 0, 420, 200)),
        S(1, 'Value  1', 'Enter', (234, 31, 358, 53), pic='3.2-05', view=(0, 0, 420, 200), over=[field((236, 33, 356, 51), '1.0', at=-1, size=40)], late=1.9, kind=REMADE)],
    8: dict(board=connect, steps=[S(0, '값을 바꿔도 구는 그대로'), S(1, '아직 잇지 않았다'), S(2, '출력 핀을 끌어서'), S(3, '메탈릭 (Metallic)에 잇기')]),
    9: dict(board=apart, steps=[S(0, '빨간 금속'), S(1, '색은 건드리지 않았다'), S(2, '빨강은 베이스 컬러로'), S(3, '숫자 1은 메탈릭으로')]),
    10: dict(take='3.2-level', track=[(0, 60), (60, 119), (120, 270), (270, 449)], steps=[S(0, '적용하고 저장한 다음 레벨로', '적용 (Apply)  ·  저장 (Save)'), S(1, '한쪽에서만 보면 차이가 작다'), S(2, '카메라를 돌리면서'), S(3, '밝은 부분을 따라가기')]),
    11: dict(take='3.2-dark', track=[(0, 149), (150, 329), (330, 449)], steps=[S(0, '금속은 주변을 비춘다'), S(1, '비칠 하늘이 없으면', '어두워진다', over=[word('하늘 없음', 220, 'blue')]), S(2, '하늘과 바닥이 보이는 곳에서', over=[word('하늘 있음', 220)])]),
    12: dict(board=spoons, steps=[S(0, '금속이면 다 거울 같을까?'), S(1, '새 숟가락'), S(2, '흠집이 많은 숟가락'), S(3, '둘 다 금속')]),
    13: dict(board=rays, steps=[S(0, '매끄러운 표면'), S(1, '한 방향으로 튕긴다'), S(2, '거친 표면', '작은 면들이 제각각 기울어 있다'), S(3, '사방으로 흩어진다')]),
    14: dict(take='3.2-slide', track=[(0, 60), (60, 130), (130, 419)], steps=[S(0, '러프니스 (Roughness)', '거친 정도', over=[panel('Ball', M_, R_)]), S(1, '0에 가까우면 거울처럼', over=[panel('Ball', M_, R_)]), S(2, '1에 가까우면 비치는 모습이 사라진다', over=[panel('Ball', M_, R_)])]),
    15: dict(board=two_words, steps=[S(0, '메탈릭  =  재료'), S(1, '러프니스  =  다듬은 정도'), S(2, '둘을 섞으면?')]),
    16: dict(take='3.2-trio', track=[(0, 130), (130, 210), (210, 300), (300, 419)], steps=[
        S(0, '반짝이는 금속', '메탈릭 1  ·  러프니스 0', over=[on('3.2-trio', 100, (0, -140, 140), '러프니스 0', at=1.4)]), S(1, '광택 없는 금속', '메탈릭 1  ·  러프니스 0.8', over=[on('3.2-trio', 170, (0, 0, 140), '러프니스 0.8')]),
        S(2, '금속이 아니고', '메탈릭 0  ·  러프니스 0.5', over=[on('3.2-trio', 255, (0, 140, 140), '메탈릭 0, 러프니스 0.5', 'blue')]), S(3, '플라스틱처럼', over=[on('3.2-trio', 360, (0, 140, 140), '플라스틱', 'blue')])]),
    17: dict(board=shared, steps=[S(0, '하나를 두 곳에 이으면'), S(1, '숫자를 고칠 때마다'), S(2, '둘이 같이 바뀐다'), S(3, '따로 바꾸려면 두 개')]),
    18: [S(0, '러프니스만 따로 보기', pic='3.2-07', view=(40, 58, 700, 372)), S(1, '메탈릭 선 끊기', pic='3.2-07', view=(40, 58, 700, 372), over=[frame((440, 100, 560, 126), 'gold', .1)]),
         S(2, '메탈릭 핀을 오른쪽 클릭', focus=(462, 100, 560, 126), pic='3.2-07', view=(290, 66, 690, 256), over=[mouse(1700, 640, 'R')]),
         S(3, '모든 핀 링크 끊기', 'Break All Pin Links', pic='3.2-07', view=(290, 66, 690, 256), over=[dialog(1130, 330, 660, '메탈릭 (Metallic)', PINMENU, mark=1, at=.1)], kind=REMADE), S(4, '숫자 노드는 그대로', focus=ONE_, pic='3.2-06', view=(40, 58, 700, 372))],
    19: [S(0, '남은 Constant', focus=ONE_, pic='3.2-06', view=(40, 58, 700, 372)), S(0, '오른쪽 클릭  →  복제', 'Duplicate', pic='3.2-06', view=(40, 150, 700, 464), over=[dialog(1130, 90, 600, 'Constant', NODEMENU, mark=2, at=.1)], late=1.2, kind=REMADE),
         S(1, '값이 따로 있는 두 노드', pic='3.2-11', view=(40, 250, 640, 536), over=[frame(ONE_, 'blue', .1), frame(TENTH, 'gold', .5)]), S(2, '새 노드에 0.1', focus=TENTH, pic='3.2-12', view=(40, 250, 640, 536)),
         S(2, '러프니스 (Roughness)에 잇기', '', (458, 170, 560, 195), pic='3.2-16', view=GRAPH2, late=1.5)],
    20: dict(take='3.2-rough', track=[(60, 149), (150, 280), (280, 389)], steps=[S(0, '금속이 아니어도 비친다', '러프니스 0.1', over=[panel('Ball', M_, R_)]), S(1, '0.8로 올리면', over=[panel('Ball', M_, R_)]), S(2, '창문이 번지다가 사라진다', over=[panel('Ball', M_, R_)])]),
    21: [S(0, '러프니스는 0.1로', focus=TENTH, pic='3.2-16', view=GRAPH2), S(1, '1을 메탈릭에 다시 잇기', pic='3.2-20', view=GRAPH2, over=[frame(ONE_, 'gold', .1), frame((458, 101, 560, 124), 'gold', .7)]),
         S(2, '크리스마스트리 구슬', '메탈릭 1  ·  러프니스 0.1', pic=('3.2-ornament', 60, 209))],
    22: dict(take='3.2-ornament', track=[(150, 209), (210, 330), (330, 449)], steps=[S(0, '메탈릭은 1로 두고', over=[panel('Ball', M_, R_)]), S(1, '러프니스만 0.8로', over=[panel('Ball', M_, R_)]), S(2, '여전히 금속', '비치는 모습만 흐려졌다', over=[panel('Ball', M_, R_)])]),
    23: dict(take='3.2-gold', track=[(0, 89), (90, 210), (210, 330), (330, 419)], steps=[
        S(n, a, b, over=[panel('Left', R_, x=60, w=430, title='왼쪽', at=.1 if n == 0 else -1), panel('Right', R_, x=1430, w=430, title='오른쪽', at=.1 if n == 0 else -1)])
        for n, a, b in ((0, '같은 조명, 금색 구 두 개', ''), (1, '오른쪽만 거칠게', ''), (2, '작은 빛이 넓게 퍼진다', ''), (3, '색 값은 그대로', ''))]),
    24: dict(take='3.2-chair', track=[(0, 110), (110, 179), (180, 330), (330, 479)], steps=[S(0, '두 재료가 섞인 의자'), S(1, '메탈릭 값만 보면', '보기 모드  Buffer Visualization  ·  Metallic'), S(2, '테두리는 하얗다', '메탈릭 1  =  금속'), S(3, '방석은 까맣다', '메탈릭 0  =  금속이 아님')]),
    25: dict(board=own_light, steps=[S(0, '밖에서 온 빛'), S(1, '스스로 내는 빛'), S(2, '어두워져도 보이는 숫자'), S(3, '이미시브 컬러 (Emissive Color)')]),
    26: [S(0, '맨 위 핀을 한 번 더', focus=(206, 81, 236, 103), pic='3.2-20', view=(40, 30, 700, 344), over=[mouse(800, 470, 'L')]), S(1, '이미시브 컬러에 잇기', focus=(450, 220, 566, 243), pic='3.2-25', view=(40, 20, 690, 330)),
         S(2, '핀 하나에서 선 여러 개', focus=(196, 74, 226, 97), pic='3.2-25', view=(40, 20, 690, 330))],
    27: dict(take='3.2-glow', track=[(0, 119), (120, 239), (240, 389), (389, 389)], steps=[
        S(0, '밝은 쪽만 보면', '차이가 작다', over=[word(BARE, 470, 'blue', .3, 66)]), S(1, '그늘진 쪽을 보자', over=[word(BARE, 470, 'blue', -1, 66)]), S(2, '어둡던 곳까지 빨갛다', '이미시브 컬러를 이은 뒤', over=[word(BARE, 470, 'blue', -1, 66)]),
        S(3, '화면의 구는 선을 잇지 않고 찍었다', '금속 구슬과 달라 보여도 괜찮다', over=[word(BARE, 470, 'gold', -1, 66), panel('Ball', M_, R_, at=.2)])]),
    28: dict(board=times_, steps=[S(0, '아직 약한 불빛'), S(1, '밝기만 올리려면'), S(2, '색에 숫자를 곱한다'), S(3, 'Multiply', '곱하기')]),
    29: [S(0, '이미시브 컬러 선 끊기', focus=(450, 220, 566, 243), pic='3.2-25', view=(40, 20, 690, 330)), S(1, '숫자 노드 두 개', '이제 쓰지 않는다', pic='3.2-25', view=(40, 90, 760, 520), over=[frame((126, 286, 262, 349), 'gold', .1), frame((126, 434, 262, 497), 'gold', .5)]),
         S(2, '골라서 Delete', '노드 지우기', pic='3.2-25', view=(40, 90, 760, 520), over=[key(960, 780, 'Delete', .1), frame((126, 286, 262, 349), 'red', -1), frame((126, 434, 262, 497), 'red', -1)]), S(2, '색만 남았다', late=1., **RED_GRAPH)],
    30: [S(0, 'Multiply 놓기', '가운데', TIMES_, pic='3.2-27', view=(40, 30, 960, 468)), S(1, 'A에는 빨간색', '', (470, 312, 512, 338), pic='3.2-29', view=(40, 30, 960, 468)),
         S(2, 'B에는 새 Constant', pic='3.2-34', view=(40, 60, 960, 498), over=[*ZERO, frame(HUNDRED, 'gold', .1), frame((470, 344, 512, 370), 'gold', .7)], kind=REMADE), S(3, '결과는 이미시브 컬러로', focus=(806, 240, 912, 266), pic='3.2-35', view=(40, 60, 960, 498), over=ZERO, kind=REMADE)],
    31: dict(board=thirty, steps=[S(0, 'B에 이은 Constant 고르기', kind=REMADE), S(1, '디테일의 Value', '30', kind=REMADE), S(2, '초록과 파랑은 그대로 0'), S(3, '빨강만 커진다'), S(4, '색은 그대로, 밝기만')]),
    32: dict(board=edges, steps=[S(0, '1  →  10  →  30  →  100'), S(1, '값은 여전히 빨강뿐', '아주 밝은 빛은 노랗고 하얗게 보인다'), S(3, '가운데는 10부터 이미 밝다'), S(5, '가장자리로 번지는 빛')]),
    33: dict(take='3.2-bright', track=[(270, 330), (330, 389), (390, 479)], steps=[S(0, '100을 곱했다고', '100배로 보이지는 않는다', over=[panel('Ball', ('B', 'Glow', 0), title='Multiply', w=420, x=1430)]), S(1, '화면의 밝기에는 끝이 있다', over=[panel('Ball', ('B', 'Glow', 0), title='Multiply', w=420, x=1430)]),
                                                                                           S(2, '모양이 뭉개지면 낮추기', over=[panel('Ball', ('B', 'Glow', 0), title='Multiply', w=420, x=1430)])]),
    34: [S(0, '밝기가 그대로라면', focus=(806, 240, 912, 266), pic='3.2-35', view=(40, 60, 960, 498)), S(1, '선을 거꾸로 따라가기', pic='3.2-35', view=(420, 160, 960, 417), over=[arrow((800, 262), (596, 322), 'gold', .1)]),
         S(2, '색 노드가 아니라', pic='3.2-35', view=(40, 60, 960, 498), over=[frame((60, 62, 222, 266), 'red', .1)]), S(3, 'Multiply의 출력', focus=(546, 312, 580, 340), pic='3.2-35', view=(420, 160, 960, 417))],
    35: dict(take='3.2-glass', track=[(0, 60), (60, 100), (100, 149), (150, 329)], steps=[
        S(0, '유리'), S(1, '오파시티 (Opacity)', '뒤가 비치는 정도', over=[panel('Box', ('오파시티', 'Opacity', 2))]), S(2, '1이면 뒤를 가린다', over=[panel('Box', ('오파시티', 'Opacity', 2))]), S(3, '0이면 앞이 보이지 않는다', over=[panel('Box', ('오파시티', 'Opacity', 2))])]),
    36: [S(0, '오파시티가 회색', '선을 이을 수 없다', (462, 270, 560, 294), pic='3.2-04', view=(330, 150, 806, 377)), S(1, '뒤를 가리도록 정해져 있다', focus=(462, 270, 560, 294), pic='3.2-04', view=(330, 150, 806, 377)), S(2, '지금은 쓰지 않는 값', focus=(462, 270, 560, 294), pic='3.2-04', view=(330, 150, 806, 377))],
    37: [S(0, 'Multiply와 숫자 노드 지우기', pic='3.2-35', view=(40, 60, 960, 498), over=[frame(TIMES_, 'red', .1), frame(HUNDRED, 'red', .4), key(960, 800, 'Delete', .9)]), S(1, '너무 밝으면', pic=('3.2-bright', 300, 389)), S(2, '뒤가 비치는지 알기 어렵다', pic=('3.2-bright', 380, 389))],
    38: [S(0, '그래프의 빈 곳 클릭', **RED_GRAPH, over=[mouse(1000, 620, 'L')]), S(1, '디테일에 나오는 전체 설정', '', (6, 92, 366, 260), pic='3.2-37', view=(0, 60, 401, 251), over=[OPAQUE], kind=REMADE), S(2, '블렌드 모드 (Blend Mode)', 'Opaque', (28, 158, 330, 183), pic='3.2-37', view=(0, 90, 401, 281), over=[OPAQUE], kind=REMADE),
         S(3, 'Translucent', '반투명', (168, 229, 401, 253), pic='3.2-37', view=(0, 90, 401, 281), over=[OPAQUE], kind=REMADE), S(4, '오파시티를 쓸 수 있다', focus=(428, 250, 532, 276), pic='3.2-39', view=(40, 30, 700, 344))],
    39: [S(0, '메탈릭과 러프니스가 회색', pic='3.2-39', view=(300, 64, 739, 273), over=[frame((428, 97, 530, 118), 'gold', .1), frame((428, 157, 530, 178), 'gold', .6)]), S(1, '고장이 아니다', pic='3.2-39', view=(300, 64, 739, 273)),
         S(2, '반투명으로 그릴 때는', focus=(28, 158, 330, 183), pic='3.2-37', view=(0, 90, 401, 281)), S(3, '기본 설정에서 쓰지 않는 값', pic='3.2-39', view=(300, 64, 739, 273), over=[frame((428, 97, 530, 118), 'gold', -1), frame((428, 157, 530, 178), 'gold', -1)])],
    40: [S(0, '새 Constant에 0.5', pic='3.2-40', view=(40, 60, 700, 480)), S(1, '오파시티에 잇기', focus=(428, 249, 512, 273), pic='3.2-42', view=(40, 60, 700, 480)), S(2, '오파시티 마스크가 아니다', pic='3.2-42', view=(300, 170, 739, 379), over=[frame((428, 280, 532, 303), 'red', .1)]),
         S(3, '바로 위의 오파시티', focus=(428, 249, 512, 273), pic='3.2-42', view=(300, 170, 739, 379)), S(4, '적용 (Apply)', '', (108, 61, 182, 94), pic='3.1-13', view=(0, 20, 560, 287))],
    41: dict(take='3.2-behind', track=[(0, 60), (60, 130), (130, 239), (240, 359)], steps=[S(0, '레벨에서 확인하기'), S(1, '큐브와 의자가'), S(2, '화면에서 겹치도록'), S(3, '붉은 표면 너머의 의자', '오파시티 0.5')]),
    42: dict(board=alpha, steps=[S(0, '색 노드의 알파'), S(1, '우리가 둔 값', '알파 1'), S(2, '0.5로 낮춰도', '투명해지지 않는다'), S(3, '베이스 컬러에만 이어져 있다'), S(4, '같은 0.5라도'), S(5, '오파시티에 넣어야 비친다')]),
    43: dict(take='3.2-gone', track=[(0, 89), (90, 130), (130, 179), (180, 240), (240, 329), (329, 329)], steps=[
        S(0, '오파시티 0', over=[panel('Box', ('오파시티', 'Opacity', 2))]), S(1, '사라진 것 같지만'), S(2, '지워진 것은 아니다'),
        S(3, '아웃라이너에서 이름 클릭', over=[dialog(1290, 90, 560, '아웃라이너', [('Chair_far', 'item'), ('Cube', 'item')], mark=1, at=-1)]), S(4, '그 자리에 그대로', over=[dialog(1290, 90, 560, '아웃라이너', [('Chair_far', 'item'), ('Cube', 'item')], mark=1, at=-1)]),
        S(5, '확인했으면 값을 다시 0.5로', '오파시티  0  →  0.5', over=[word('오파시티를 다시 0.5로', 420, at=.2)])]),
    44: dict(take='3.2-two', track=[(0, 60), (60, 130), (130, 210), (210, 290), (290, 359)], steps=[
        S(0, '새 머티리얼 두 개 만들기', over=[word('새 머티리얼 두 개', 640, at=.2)]), S(1, '새 머티리얼은 다시 불투명', '메탈릭과 러프니스를 쓸 수 있다', over=[word('새 머티리얼  =  불투명 (Opaque)', 640, at=.1)]),
        S(3, '구에 입힐 것', '메탈릭 1  ·  러프니스 0.1', over=[high('3.2-two', 170, (0, -85, 128), '메탈릭 1, 러프니스 0.1')]),
        S(4, '큐브에 입힐 것', '메탈릭 0  ·  러프니스 0.8', over=[high('3.2-two', 250, (0, -85, 128), '메탈릭 1, 러프니스 0.1', at=-1), high('3.2-two', 250, (0, 85, 132), '메탈릭 0, 러프니스 0.8', 'blue')]), S(5, '둘 다 빨간색으로 비교')]),
    45: dict(board=recap, steps=[S(0, '메탈릭과 러프니스'), S(1, '이미시브 컬러', '스스로 내는 빛'), S(2, '오파시티', '비치는 정도'), S(3, '다음 시간  3.3', '그라데이션'), S(4, '자리마다 달라지는 색')]),
}
