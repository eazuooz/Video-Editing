"""GE07 · Flying feels alive next to something to hit, and when there is a height to spend.

Both wingsuit recordings and the Sonic run play at their own speed unless the picture says otherwise. The marks on
them follow positions measured frame by frame in 1920x1080 pixels. The bridge, the space station, the gliding lanes
and the coast course are our own drawings; the two jumps are our own Unity recording.
"""
from functools import lru_cache
from math import cos, hypot, pi, sin
from random import Random

from PIL import Image, ImageDraw, ImageFilter

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, R, WHITE, Y, Frame, airplane, bow, bubble, burst, chip, clamp, cross,
                 dimmed, eased, flag, frame_box, gait, gauge, glider, mix, panel, person, pic, pop, racer, ramp, ring,
                 shade, side, splash, starship, tick, traced, tree, wide)

REFERENCE_SECONDS = {f"{n:02}": v for n, v in enumerate((16.8, 17.7, 21.5, 16.3, 16.8, 20., 22.8, 17.2, 14.5, 19.2,
                                                         18.3, 12.6, 16.5, 16.3, 20.6, 10.), 1)}
CUE_FRAMES = {}
# Only used when no caption clock is bound: each cue's share of its scene by number of characters.
DRAFT = {
    "01": (0., .083, .22, .33, .431, .578, .743, .844), "02": (0., .122, .296, .461, .583, .722, .843),
    "03": (0., .093, .2, .307, .421, .486, .593, .7, .8, .879), "04": (0., .179, .302, .453, .623, .736, .849),
    "05": (0., .101, .239, .376, .55, .633, .798), "06": (0., .169, .277, .385, .485, .585, .662, .777, .923),
    "07": (0., .095, .203, .324, .439, .547, .622, .73, .811, .912), "08": (0., .143, .25, .411, .518, .589, .714, .857),
    "09": (0., .16, .319, .543, .649, .819), "10": (0., .128, .272, .4, .512, .616, .736, .864),
    "11": (0., .143, .277, .437, .555, .697, .84), "12": (0., .183, .354, .512, .659, .841),
    "13": (0., .15, .271, .374, .551, .682, .822), "14": (0., .198, .34, .481, .66, .821),
    "15": (0., .112, .216, .41, .53, .657, .821), "16": (0., .182, .364, .591)}
FLIGHT = "Superflight   ·   Morkala / GrizzlyGames"
RIDGE = "라이더스 리퍼블릭   ·   NCR Gameplay"
COAST = "소닉 더 헤지혹   ·   PlayablePassion / LongplayArchive"
UNITY = "Unity   ·   우리 시연"
LIVE = "실제 플레이   ·   1배속"
STILL = "실제 플레이   ·   정지 화면"
HOOK = "왜 굳이 바위 틈으로 들어갈까?"
S = 1408/1920                         # recording pixels to the picture that side() draws
PASS = 37.05                          # the flyer is between the two rocks

# ---- measured in the recordings ----------------------------------------------------------------------
FLYER = ((34.5, 870, 591), (34.75, 870, 591), (35., 870, 561), (35.25, 891, 534), (35.5, 902, 555), (36., 915, 542),
         (36.5, 941, 525), (37., 936, 563), (37.25, 928, 581), (37.5, 915, 576), (38., 941, 591), (38.5, 966, 604))
GAP = ((35.6, 940, 575, 50), (36., 930, 600, 62), (36.25, 925, 607, 78), (36.5, 922, 590, 98), (36.75, 900, 578, 128),
       (37.05, 885, 562, 168))
ROOF = ((36., 825, 540, 1000, 567), (36.25, 790, 520, 1040, 566), (36.5, 765, 489, 1090, 535), (36.75, 720, 450, 1180, 500),
        (37., 726, 392, 1035, 420), (37.05, 729, 380, 1036, 417), (37.25, 720, 315, 1080, 366), (37.35, 700, 215, 1100, 300))
LEDGE = ((35.75, 905, 630, 1050, 622), (36., 891, 648, 1065, 633), (36.25, 846, 669, 1170, 639), (36.5, 780, 693, 1140, 660),
         (36.75, 690, 726, 1185, 636), (37., 750, 714, 1125, 651), (37.05, 712, 741, 1166, 659), (37.2, 700, 800, 1180, 690))
COUNT = ((36.4, 966, 780), (36.5, 968, 780), (37., 949, 812), (37.5, 949, 818), (38., 978, 825), (38.5, 1003, 814),
         (39., 978, 808), (39.5, 948, 814), (40., 975, 814), (40.25, 1009, 814))
ROCK = ((794.2, 1048, 470), (794.35, 1053, 479), (794.5, 1082, 490), (794.85, 1177, 572), (795., 1262, 620), (795.12, 1350, 680))
SHADOW = ((798.4, 1545, 890), (798.5, 1518, 867), (799., 1307, 739), (799.5, 1205, 699), (800., 1123, 658),
          (800.5, 1208, 692), (801.5, 1328, 748), (802., 1511, 870))
SPEED = tuple((781+.25*n, v) for n, v in enumerate(
    (166, 166, 166, 166, 166, 166, 167, 169, 172, 175, 179, 181, 182, 184, 185, 186, 186, 185, 185, 185, 186, 187, 188, 188,
     189, 190, 192, 193, 194, 195, 196, 196, 196, 195, 194, 193, 192, 189, 184, 179, 176, 176, 177)))+((792., 184), (792.5, 186))
PIER = ((16.6, 930, 470), (16.75, 940, 496), (17.1, 830, 380), (17.5, 688, 252))
PIER2 = ((18.95, 1110, 640), (19.35, 1090, 640))
PIER3 = ((20.3, 790, 800), (20.5, 800, 810), (21.25, 860, 860), (21.7, 900, 850), (22., 960, 760))


def track(table, t):
    if not table[0][0] <= t <= table[-1][0]:
        return None
    for a, b in zip(table, table[1:]):
        if t <= b[0]:
            u = (t-a[0])/(b[0]-a[0])
            return tuple(mix(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(table[-1][1:])


def speed_at(t):
    return track(SPEED, max(SPEED[0][0], min(SPEED[-1][0], t)))[0]


# ---- time ----------------------------------------------------------------------------------------------

def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def starts(s):
    """First frame of every cue, and the end of the scene."""
    n, loc = length(s), CUE_FRAMES.get(s, ())
    given = [loc[k] if len(loc) > k else round(u*n) for k, u in enumerate(DRAFT[s])]
    return [0]+given[1:]+[n]


def spans(s):
    """Footage at its own speed: (media, first frame, end frame, source second at the first frame)."""
    c = starts(s)
    if s == "01":
        return [("flight", 0, c[6], max(30., PASS-(c[3]+18)/60), 46.38)]
    if s == "02":
        return [("flight", 0, c[2], 127.6, 133.4), ("flight", c[6], c[7], 132.85, 139.55)]
    if s == "03":
        rows = [("flight", c[k], c[k+1], max(34.6, PASS-.62*(c[k+1]-c[k])/60), 38.6) for k in (1, 2, 3)]
        return rows+[("flight", c[8], c[10], max(36.4, min(36.7, 40.95-(c[10]-c[8])/60)), 41.05)]
    if s == "06":
        return [("ridge", 0, c[4], 790.05-c[4]/60, 790.1)]
    if s == "07":
        return [("ridge", 0, c[6], 794.2-c[2]/60, 809.4), ("ridge", c[6], c[8], 773., 777.3), ("ridge", c[7], c[8], 800., 809.4),
                ("ridge", c[8], c[9], 773., 777.3), ("ridge", c[8], c[9], 800., 809.4)]
    if s == "08":
        return [("ridge", 0, c[3], max(767.45, 772.3-c[2]/60), 778.4)]
    if s == "09":
        return [("ridge", 0, c[5], 788.85-c[3]/60, 794.4)]
    if s == "11":
        a = c[1]+44
        return [("coast", a, c[7], max(8.1, 14.85-(c[3]+44-a)/60), 25.9)]
    if s == "12":
        return [("arc", c[k], c[k+1], max(1., 161/60-.8*(c[k+1]-c[k])/60), 3.5) for k in (1, 2, 4)]
    if s == "14":
        return [("coast", 0, c[1], 15.45, 18.9)]
    if s == "15":
        return [("flight", 0, c[2], max(33.05, PASS-(c[1]+76)/60), 41.), ("flight", c[2], c[3], 127.7, 132.5),
                ("flight", c[3], c[5], max(33.4, 38.7-(c[5]-c[3])/60), 38.9), ("flight", c[5], c[6], 37.75, 41.05),
                ("flight", c[3], c[5], 127.7, 132.5)]
    return []


def at(s, i, k=0):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    m, a, b, x, end = spans(s)[k]
    b = min(b, a+round((end-x)*60))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b


def audio_windows(s):
    n, out = length(s), []
    for m, a, b, x, end in spans(s):
        b = min(b, a+round((end-x)*60))
        if m == "coast" and b > a:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


# ---- pieces that several scenes share ------------------------------------------------------------------

def closer(img, z, cx, cy):
    """Enlarge a recording around a point. Returns the picture and the function that moves marks with it."""
    w, h = 1920/z, 1080/z
    x, y = max(0, min(1920-w, cx-w/2)), max(0, min(1080-h, cy-h/2))
    out = img if z <= 1.0001 else img.resize((1920, 1080), Image.Resampling.BILINEAR, (x, y, x+w, y+h))
    return out, lambda a, b: ((a-x)*z, (b-y)*z)


def column(f, rows, y=351, step=74):
    """Words in the free column of side(): (text, colour, size, opacity)."""
    for j, (s, c, size, u) in enumerate(rows):
        if u > 0:
            chip(f, 1664, y+j*step, s, size, c, "c", u, 0.)


def edge(f, points, u, width=13, color="#ff2f3c"):
    """The rim of a rock: a vivid line with a light border, because the sky in this recording is pink."""
    if u > 0:
        traced(f, points, u, WHITE, width+7)
        traced(f, points, u, color, width)


def clean(src, title, by=RIDGE, sub=LIVE):
    return side(src, title, (), by, sub)


# ---- 01 · the open sky and the gap ---------------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    if i < c[6]:
        m, t, _ = at("01", i)
        f = wide(grab(m, t), HOOK, FLIGHT)
        u = fade(i, 16, 12, c[2]+10)
        if u > 0:
            traced(f, [(800, 520), (560, 470), (300, 450)], ramp(i, 16, 26)*(1 if u > .05 else 0), G, 14, True)
            chip(f, 330, 366, "텅 빈 하늘", 50, G, "c", fade(i, c[1]+4, 10, c[2]+10))
        g = track(GAP, t)
        if g:
            x, y, r = g
            v = fade(i, c[2]+26, 12)
            if v > 0:
                ring(f, x, y, r+14*(1-v), Y, v, 9)
                chip(f, x-r-26, y-r*.4, "좁은 틈", 46, Y, "r", v)
        return f.im
    z = 1+.2*ramp(i, c[6], 50)
    img, p = closer(grab("flight", PASS), z, 930, 565)
    f = wide(img, HOOK, FLIGHT, STILL)
    u = ramp(i, c[6]+4, 22)
    edge(f, [p(729, 380), p(817, 409), p(1036, 419)], u)
    edge(f, [p(712, 741), p(898, 706), p(1166, 659)], u)
    chip(f, p(1100, 0)[0], p(0, 470)[1], "부딪힐 곳", 48, R, "l", fade(i, c[6]+16))
    chip(f, p(1100, 0)[0], p(0, 700)[1]+46, "부딪힐 곳", 48, R, "l", fade(i, c[6]+16))
    if i >= c[7]:
        v = ramp(i, c[7]+4, 34)
        traced(f, [p(880, 590), p(760, 640), p(620, 740), p(560, 838)], v, Y, 13, True)
        chip(f, p(560, 0)[0]-60, p(0, 690)[1], "떨어질 곳", 48, Y, "r", fade(i, c[7]+20))
    return f.im


# ---- 02 · half a second in two places --------------------------------------------------------------------

def s02(grab, i, n):
    c = starts("02")
    if i < c[2]:
        m, t, _ = at("02", i)
        src = grab(m, t)
        f = wide(src, "슈퍼플라이트   ·   Superflight", FLIGHT)
        body = ((127.6, 964, 496), (128.1, 968, 472), (128.6, 832, 432), (129.1, 820, 520), (129.6, 960, 516), (130.1, 1020, 584),
                (130.6, 992, 644), (131.1, 940, 612), (131.6, 960, 548), (132.1, 1028, 580), (132.6, 1016, 640), (133.4, 1010, 650))
        x, y = track(body, max(127.6, min(133.4, t)))
        u = fade(i, c[1]+4, 14)
        if u > 0:
            w = 150 if t > 129.4 else 190
            part = src.crop((round(x-w), round(y-w*.7), round(x+w), round(y+w*.7)))
            box = (1330, 250, 1330+500, 250+350)
            keep = f.im.crop((1322, 242, 1838, 680))
            f.im.paste(part.resize((500, 350), Image.Resampling.BICUBIC), box[:2])
            frame_box(f, box, G, 6, 4)
            chip(f, 1580, 642, "윙수트   ·   Wingsuit", 40, G)
            if u < 1:
                f.im.paste(Image.blend(keep, f.im.crop((1322, 242, 1838, 680)), u), (1322, 242))
            traced(f, [(x+w*.62, y-20), (1322, 425)], u, G, 5)
        return f.im
    if i < c[6]:
        f = Frame("똑같이 0.5초가 지났습니다", "같은 비행   ·   정지 화면")
        rows = (("빈 하늘", 130.35, 176, c[2], G, 7), ("바위 앞", 133.5, 520, c[4], Y, 87))
        for k, (name, t, y, start, color, amount) in enumerate(rows):
            if i < start:
                continue
            u = ramp(i, start, 12)
            second = start+round(.42*(c[2+2*k+1]-start))
            f.text(148, y+140, name, 44, color)
            f.text(148, y+202, "0.5초 사이", 32, M)
            for j, a in enumerate((t, t+.5)):
                x = 290+640*j
                if j and i < second:
                    f.d.rectangle((x, y, x+580, y+326), outline=GRID, width=4)
                    continue
                pic(f, grab("flight", a), x, y, 580, 326)
                frame_box(f, (x, y, x+580, y+326), color if j else GRID, 5, 3)
            if i >= second:
                traced(f, [(876, y+163), (922, y+163)], ramp(i, second, 10), color, 9, True)
            done = c[3] if k == 0 else c[5]
            if i >= done:
                f.text(1716, y+60, "달라진 정도", 34, M)
                v = ramp(i, done+4, 34)
                gauge(f, 1560, y+132, 312, 36, max(.03, amount*v/100), color)
                f.text(1716, y+232, f"{round(amount*v)}", 84, color)
        if i >= c[3]:
            f.text(1716, 852, "밝기 차이 평균 (0~255)", 26, M)
        return f.im
    m, t, _ = at("02", i, 1)
    f = wide(grab(m, t), "옆을 스치는 것이 있어야 보입니다", FLIGHT)
    u = fade(i, c[6]+30, 14)
    if u > 0:
        traced(f, [(690, 560), (470, 640), (190, 760)], ramp(i, c[6]+30, 24), Y, 12, True)
        traced(f, [(1240, 560), (1460, 640), (1730, 760)], ramp(i, c[6]+30, 24), Y, 12, True)
        chip(f, 960, 236, "가까운 바위가 스쳐 간다", 46, Y, "c", u)
    return f.im


# ---- 03 · the same gap three times ------------------------------------------------------------------------

def counter(f, grab, t, u, i):
    """The number in the recording, ringed and enlarged."""
    held = t > 40.2                                                    # the number leaves its place when the run is over
    t = min(t, 40.2)
    x, y = track(COUNT, max(36.4, t))
    if not held:
        ring(f, x, y, 62, Y, u, 7)
    box = (1330, 520, 1330+520, 520+220)
    if u > 0:
        part = grab("flight", t).crop((round(x-65), round(y-27), round(x+65), round(y+28)))
        keep = f.im.crop((1322, 420, 1858, 748))
        f.im.paste(part.resize((520, 220), Image.Resampling.BICUBIC), box[:2])
        frame_box(f, box, Y, 6, 4)
        chip(f, 1590, 474, "바위에 붙은 동안 오르는 점수", 34, Y)
        if u < 1:
            f.im.paste(Image.blend(keep, f.im.crop((1322, 420, 1858, 748)), u), (1322, 420))


def s03(grab, i, n):
    c = starts("03")
    if i < c[1]:                                  # step back to just before the gap
        steps = (38.4, 38., 37.6, 37.2, 36.8, 36.4, 36., 35.6)
        k = min(len(steps)-1, int(i/(c[1]*.86)*len(steps)))
        f = wide(grab("flight", steps[k]), "같은 틈을 세 번 더", FLIGHT, "처음 장면으로 되감기")
        for q in range(3):
            a = 74+84*q
            f.d.polygon([(a, 196), (a+56, 164), (a+56, 228)], fill=Y if (i//8+q) % 3 else WHITE)
        return f.im
    if i < c[4]:
        k = next(k for k in (1, 2, 3) if i < c[k+1])
        m, t, _ = at("03", i, k-1)
        name, color = (("날아가는 사람", G), ("머리 위 바위", R), ("아래쪽 모서리", Y))[k-1]
        f = wide(grab(m, t), "같은 틈을 세 번 더", FLIGHT)
        u = fade(i, c[k], 8)
        chip(f, 64, 170, f"{k} / 3   {name}", 46, color, "l", u)
        if k == 1:
            p = track(FLYER, t)
            if p:
                ring(f, p[0], p[1], 104, G, ramp(i, c[k], 14), 9)
        else:
            q = track(ROOF if k == 2 else LEDGE, t)
            if q:
                a, b, d, e = q
                g = 12 if k == 2 else -10
                (edge if k == 2 else traced)(f, [(a, b+g), (d, e+g)], ramp(i, c[k]+6, 14), *((13,) if k == 2 else (color, 14)))
        return f.im
    if i < c[8]:
        # Slow, then still while the two directions are named, then slowly on.
        if i < c[5]:
            t, sub = mix(36.62, PASS, clamp((i-c[4])/(c[5]-c[4]-4))), "실제 플레이   ·   느리게"
        elif i < c[6]:
            t, sub = PASS, STILL
        else:
            t, sub = PASS+min(3.9, (i-c[6])/60*.5), "실제 플레이   ·   1/2배속"
        z = 1+.32*ramp(i, c[4], 60)-.32*ramp(i, c[6]+20, 60)
        img, p = closer(grab("flight", t), z, 930, 565)
        f = wide(img, "조금만 움직여도 닿습니다", FLIGHT, sub)
        if c[5] <= i < c[6]+16:
            half = c[5]+round(.36*(c[6]-c[5]))
            v = 1-ramp(i, c[6], 16)
            edge(f, [p(729, 380), p(817, 409), p(1036, 419)], ramp(i, c[5], 14)*v)
            edge(f, [p(712, 741), p(898, 706), p(1166, 659)], ramp(i, half, 14)*v)
            traced(f, [p(930, 540), p(930, 440)], ramp(i, c[5]+4, 16)*v, Y, 14, True)
            traced(f, [p(930, 612), p(930, 684)], ramp(i, half+4, 16)*v, Y, 14, True)
            chip(f, *p(690, 470), "위로 가도", 46, WHITE, "r", fade(i, c[5]+6, 8, c[6]+14))
            chip(f, *p(690, 660), "아래로 가도", 46, WHITE, "r", fade(i, half+6, 8, c[6]+14))
        if c[6] <= i:
            q = track(FLYER, t)
            if q and i < c[7]+40:
                x, y = p(*q)
                ring(f, x, y, 118*z, G, ramp(i, c[6]+6, 16), 8)
                chip(f, x+140*z, y-90*z, "내가 조종하는 한 뼘", 42, G, "l", fade(i, c[6]+16, 10, c[7]+40))
        return f.im
    m, t, _ = at("03", i, 3)
    f = wide(grab(m, t), "바위에 붙으면 오르는 숫자", FLIGHT)
    counter(f, grab, t, ramp(i, c[8]+6, 14), i)
    return f.im


# ---- a small camera for the two drawn courses ----------------------------------------------------------------

class World:
    """Drawn at twice the size and reduced once, seen by a camera that looks straight ahead."""

    def __init__(self, back, y, z, hy=430., x=0.):
        self.im = back.copy()
        self.d = ImageDraw.Draw(self.im)
        self.y, self.z, self.x, self.hy = y, z, x, hy

    def near(self, z, least=2.):
        return z-self.z > least

    def p(self, x, y, z):
        q = max(1., z-self.z)
        return 2*(960+1000*(x-self.x)/q), 2*(self.hy-1000*(y-self.y)/q)

    def area(self, points, c):
        self.d.polygon([(max(-9000, min(12000, a)), max(-9000, min(12000, b))) for a, b in (self.p(*q) for q in points)], fill=c)

    def line(self, a, b, c, w):
        self.d.line((*self.p(*a), *self.p(*b)), fill=c, width=max(1, round(2*w)))

    def frame(self, title, tag):
        return wide(self.im.reduce(2), title, "", tag)


def ramp_image(w, h, top, low):
    a, b = Image.new("RGB", (w, h), top), Image.new("RGB", (w, h), low)
    return Image.composite(b, a, Image.linear_gradient("L").resize((w, h)))


@lru_cache(1)
def seascape():
    im = Image.new("RGB", (3840, 2160))
    im.paste(ramp_image(3840, 860, "#12282f", "#3f7480"), (0, 0))
    im.paste(ramp_image(3840, 1300, "#2a6673", "#0b2c37"), (0, 860))
    d = ImageDraw.Draw(im)
    d.ellipse((2560, 640, 2760, 840), fill="#f3dca0")
    for a, w in ((300, 700), (1250, 460), (2900, 640)):
        for k in range(3):
            d.rounded_rectangle((a+90*k, 420+44*k, a+90*k+w-120*k, 446+44*k), radius=13, fill="#3b6b77")
    return im


@lru_cache(1)
def waves():
    r = Random(11)
    return [(n*9., [r.uniform(-150, 150) for _ in range(9)]) for n in range(60)]


def sea(w, shift=0.):
    """Wave crests on a repeating strip of water, so that the speed over it can be seen."""
    span = 60*9.
    for z0, xs in waves():
        z = w.z+4+(z0-w.z-shift) % span
        q = z-w.z
        if q < 5 or q > 420:
            continue
        c = "#4e95a2" if q < 150 else "#3d7f8c"
        for k, x in enumerate(xs):
            a = x*(1+q/90)
            w.line((a, 0, z), (a+3.4+(k % 3), 0, z), c, min(7, 260/q*.8))


def goal(w, z=430., lit=True):
    if not w.near(z):
        return
    w.area([(-120, 0, z), (-86, 16, z), (-40, 26, z), (6, 38, z), (52, 24, z), (104, 14, z), (140, 0, z)], "#2f6b58")
    w.area([(-120, 0, z), (-60, 8, z), (30, 10, z), (140, 0, z)], "#d9c792")


BRIDGE_C, BRIDGE_S = "#cdbf9b", "#8f7f5c"


def bridge(w, down=0., z=0.):
    """A long viaduct across the view. down lowers it, for the moment when it rises out of the water."""
    if not w.near(z-5):
        return
    a, b, X = z-5, z+5, 72.
    top, low, spring = 30-down, 24-down, 13-down
    reach = [k for k in range(-9, 10) if abs((X*k-w.x)/(a-w.z)) < 1.6]
    for k in reach:                                                    # back of the piers and the vaults
        for s in (-1, 1):
            w.area([(X*k+36*s-4, -down, b), (X*k+36*s+4, -down, b), (X*k+36*s+4, low, b), (X*k+36*s-4, low, b)], "#5f5640")
    if w.y < low:
        w.area([(-700, low, a), (700, low, a), (700, low, b), (-700, low, b)], "#4b4433")
    else:
        w.area([(-700, top, a), (700, top, a), (700, top, b), (-700, top, b)], "#8d8f8a")
    for k in reach:
        x0, x1 = X*k-32, X*k+32
        arch = [(mix(x1, x0, n/16), spring+(low-1.2-spring)*sin(pi*n/16)**.62, a) for n in range(17)]
        w.area([(x0-8, top-2.4, a), (x1+8, top-2.4, a), (x1+8, spring, a)]+arch+[(x0-8, spring, a)], BRIDGE_C)
        side_x = x1 if x1 > w.x else x1
        w.area([(x1, -down, a), (x1+8, -down, a), (x1+8, spring+.2, a), (x1, spring+.2, a)], BRIDGE_C)
        if x1 > w.x:                                                    # the inner face of a pier that we can see
            w.area([(x1, -down, a), (x1, -down, b), (x1, spring+.2, b), (x1, spring+.2, a)], BRIDGE_S)
        if x1+8 < w.x:
            w.area([(x1+8, -down, a), (x1+8, -down, b), (x1+8, spring+.2, b), (x1+8, spring+.2, a)], BRIDGE_S)
    w.area([(-700, top-2.4, a), (700, top-2.4, a), (700, top, a), (-700, top, a)], "#e6dcbf")
    q = a-w.z
    w.line((-700, top+2.6, a), (700, top+2.6, a), "#e6dcbf", max(1.5, 380/q))
    for n in range(-90, 91):
        if abs((n*7.2-w.x)/q) < 1.1:
            w.line((n*7.2, top, a), (n*7.2, top+2.6, a), "#e6dcbf", max(1., 300/q))


def height_scale(f, y, u=1.):
    """Where the aeroplane is between the water and the sky."""
    if u <= 0:
        return
    box = (1606, 214, 1876, 838)
    keep = f.im.crop(box)
    shade(f, box, .74)
    at = lambda h: 800-h*9.4
    rows = ((31, 58, GRID, "다리 위", M), (24, 31, R, "다리", R), (2.6, 24, G, "다리 밑", G), (-3, 2.6, "#4e95a2", "바다", BLUE))
    for a, b, c, name, tone in rows:
        f.d.rectangle((1812, at(b)+2, 1840, at(a)-2), fill=c)
        f.text(1786, at((a+b)/2), name, 36, tone, "r")
    v = at(max(0, min(57, y)))
    f.d.polygon([(1846, v), (1870, v-17), (1870, v+17)], fill=WHITE)
    f.d.line((1806, v, 1846, v), fill=WHITE, width=5)
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop(box), u), box[:2])


def over_sea(i, z, y, bridge_down=None, bank=0., title="바다 위 비행 코스", hit=None, wet=None, gap=0., scale=1.):
    """The aeroplane 40 m ahead of the camera, at height y and place z along the course."""
    cam = 4+mix(14, y, .7)
    w = World(seascape(), cam, z-40)
    sea(w)
    goal(w)
    if bridge_down is not None:
        bridge(w, bridge_down)
    f = w.frame(title, "우리가 그린 코스")
    if w.near(430):
        a, b = (v/2 for v in w.p(6, 37, 430))
        flag(f, a, b, min(1.1, .16*1000/(430-w.z)+.12), R, i/9)
    x, v = 960., 430+25*(cam-y)
    s = 430+25*cam
    if s < 1060:
        f.d.ellipse((x-120, s-9, x+120, s+9), fill="#0a2730")
    if gap > 0 and w.near(-5):
        q = 1000/(-5-w.z)
        lim = lambda a, b: (a/2, b/2)
        pts = [lim(*w.p(-32, 1, -5)), lim(*w.p(-32, 13, -5))]+[lim(*w.p(-32+64*n/16, 13+9.8*sin(pi*n/16)**.62, -5)) for n in range(17)] \
            + [lim(*w.p(32, 13, -5)), lim(*w.p(32, 1, -5)), lim(*w.p(-32, 1, -5))]
        traced(f, pts, gap, Y, min(14, 5+q*.6))
    if wet is None or wet < .08:
        airplane(f, x, v, .98, bank, G, i*.9)
    if hit:
        burst(f, x+20, v-30, 1.6*pop(hit, 0, 14), R, .3)
    if wet:
        splash(f, x, s if s < 1000 else v+60, 1.7, wet)
    height_scale(f, y, scale)
    return f


def s04(grab, i, n):
    c = starts("04")
    k = max(j for j in range(7) if i >= c[j])
    a, b = c[k], c[k+1]
    u = clamp((i-a)/(b-a))
    if k == 0:
        f = over_sea(i, mix(-520, -400, u), 18+1.5*sin(i/22), None, .05*sin(i/26), scale=0)
    elif k == 1:
        f = over_sea(i, mix(-280, -205, u), 18+1.2*sin(i/22), 40*(1-ramp(i, a+6, 54)), .04*sin(i/26), scale=0)
        x = fade(i, a+56, 12)
        chip(f, 960, 250, "긴 다리", 50, CREAM, "c", x)
    elif k == 2:
        h = 18+30*eased(u/.5)
        f = over_sea(i, mix(-205, 60, u), h, 0, -.1*sin(pi*clamp(u/.6)), "높이 날아도 갈 수 있습니다", scale=ramp(i, a, 12))
        chip(f, 960, 556, "목적지", 44, R, "c", fade(i, a+round(.55*(b-a)), 10))
    elif k == 3:
        f = over_sea(i, mix(-215, -160, u), 14, 0, 0, "그런데 다리 밑이 보입니다", gap=ramp(i, a+20, 40))
        chip(f, 960, 250, "지나갈 틈", 50, Y, "c", fade(i, a+44, 10))
    elif k == 4:
        v = clamp(u/.68)
        f = over_sea(i, mix(-150, -10, eased(v)*.35+v*.65), mix(14, 26.5, eased(v*1.25)), 0, .05, "너무 높으면",
                     hit=i-a-.68*(b-a)+1 if v >= 1 else None)
        chip(f, 960, 710, "다리에 걸림", 52, R, "c", fade(i, a+round(.7*(b-a)), 8))
    elif k == 5:
        v = clamp(u/.52)
        w = clamp((u-.52)/.48)
        f = over_sea(i, mix(-150, -62, v), mix(14, .4, eased(v)), 0, -.12*v, "너무 낮으면", wet=w if v >= 1 else None)
        chip(f, 960, 300, "바다에 빠짐", 52, BLUE, "c", fade(i, a+round(.58*(b-a)), 8))
    else:
        h = 12.5+3.2*sin(2*pi*u*1.4)*(1-u)
        f = over_sea(i, mix(-170, 46, u), h, 0, .12*cos(2*pi*u*1.4)*(1-u), "딱 가운데", gap=1-ramp(i, a+round(.55*(b-a)), 14))
        chip(f, 960, 236, "통과!", 60, G, "c", fade(i, a+round(.8*(b-a)), 8))
    cut = min(i-a, 9) if k else 9
    if cut < 9:
        shade(f, (0, 0, 1920, 1080), .75*(1-cut/9))
    return f.im


# ---- 05 · two columns in empty space ------------------------------------------------------------------------

@lru_cache(1)
def stars():
    im = ramp_image(3840, 2160, "#070c18", "#141a33")
    d, r = ImageDraw.Draw(im), Random(5)
    for _ in range(520):
        x, y, s = r.uniform(0, 3840), r.uniform(0, 2160), r.choice((2, 2, 3, 3, 4, 6))
        d.ellipse((x-s, y-s, x+s, y+s), fill=r.choice(("#8f9ac0", "#cfd6ee", "#ffffff", "#6d78a0")))
    d.ellipse((2950, 1250, 3650, 1950), fill="#26304f")
    d.ellipse((2990, 1240, 3690, 1940), fill="#1a2140")
    return im


def tower(w, x, z, half=3., glow=1.):
    """A station column: a tall cylinder with lamp rings every 12 m."""
    if not w.near(z, 3.):
        return
    k = 1000/(z-w.z)
    for a, b, c in ((-1, -.45, "#54635f"), (-.45, .35, "#8fa29b"), (.35, .72, "#b9c8c1"), (.72, 1, "#76877f")):
        x0, x1 = w.p(x+a*half, 0, z)[0], w.p(x+b*half, 0, z)[0]
        w.d.rectangle((x0, 0, x1, 2160), fill=c)
    for n in range(-14, 15):
        y = w.p(0, 12*n, z)[1]
        x0, x1, t = w.p(x-half, 0, z)[0], w.p(x+half, 0, z)[0], max(2, .55*k*2)
        if -40 < y < 2200:
            w.d.rectangle((x0, y-t, x1, y+t), fill="#33413c")
            r = max(2, .42*k*2)
            for q in (-.55, 0, .55):
                a = w.p(x+q*half, 0, z)[0]
                w.d.ellipse((a-r, y-r, a+r, y+r), fill=Y)


def reticle(f, x, y, r, c=R, u=1.):
    ring(f, x, y, r, c, u, 6)
    for a in range(4):
        p, q = cos(a*pi/2), sin(a*pi/2)
        traced(f, [(x+p*r*.72, y+q*r*.72), (x+p*r*1.35, y+q*r*1.35)], u, c, 6)


def space(i, z, towers=(), title="바닥이 없는 우주", bank=0., enemy=1., aim=0., focus=0., shots=0.):
    w = World(stars(), 0., z-40, 470.)
    for x, q in sorted(towers, key=lambda t: -t[1]):
        tower(w, x, q)
    ex, ey = 960+120*sin(i/46), 352+26*sin(i/31)
    view = w.im.reduce(2)
    if focus > 0:                                                     # what is far from the target goes dark
        mask = Image.new("L", (240, 135), 0)
        r = mix(150, 34, focus)
        ImageDraw.Draw(mask).ellipse((ex/8-r*1.5, ey/8-r, ex/8+r*1.5, ey/8+r), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(14)).resize((1920, 1080)).point(lambda v: round(v+(255-v)*(1-.8*focus)))
        view = Image.composite(view, Image.new("RGB", (1920, 1080), "#04070f"), mask)
    f = wide(view, title, "", "우리가 그린 장면")
    if enemy > 0:
        starship(f, ex, ey, .26*enemy, .3*cos(i/46), R, i)
    if shots > 0:
        for s in (-1, 1):
            for q in range(3):
                t = (i/20+q/3) % 1
                a, b = (mix(960+s*166, ex, t), mix(640, ey, t)), (mix(960+s*166, ex, min(1, t+.1)), mix(640, ey, min(1, t+.1)))
                f.d.line((*a, *b), fill=G, width=max(2, round(8*(1-t))))
    if aim > 0:
        reticle(f, ex, ey, 62+60*(1-aim), R, 1.)
    starship(f, 960, 640, .98, bank, G, i*.7)
    return f, w, (ex, ey)


def span_mark(f, x0, x1, y, color, name, u, above=False):
    """A measured width with end ticks."""
    if u <= 0:
        return
    m = (x0+x1)/2
    a, b = mix(m, x0, u), mix(m, x1, u)
    f.d.line((a, y, b, y), fill=color, width=8)
    for x in (a, b):
        f.d.line((x, y-22, x, y+22), fill=color, width=8)
    chip(f, m, y+(-52 if above else 52), name, 40, color, "c", u)


def s05(grab, i, n):
    c = starts("05")
    k = max(j for j in range(7) if i >= c[j])
    a, b = c[k], c[k+1]
    u = clamp((i-a)/(b-a))
    z = 4.*i/6
    pass_at = c[6]+round(.34*(c[7]-c[6]))                              # frame in which the ship is between the columns
    here = z+0.
    gate = 4.*pass_at/6
    slow = lambda j: 4.*j/6
    towers = []
    if i >= c[3]:
        towers = [(-13, gate), (13, gate)]
    if i >= c[6]:
        towers += [(s*13, gate+78*q) for q in (1, 2, 3, 4) for s in (-1, 1) if ramp(i, c[6]+8*q, 12) > 0]
    title = ("이게 우주라면?", "사방이 비어 있습니다", "눈은 적만 쫓습니다", "기둥 두 개를 세우면", "적을 보다가도", "내 날개가 지나갈까?",
             "가까운 물체가 거리의 기준")[k]
    aim = ramp(i, c[2], 24)
    focus = ramp(i, c[2]+6, 40)*(1-ramp(i, c[3]-4, 24))
    f, w, (ex, ey) = space(i, slow(i), towers, title, .06*sin(i/40), ramp(i, c[1]-4, 20), aim, focus,
                           1. if c[2]+30 < i < c[3] else 0.)
    if k == 0 and i < 40:                                             # leave the sea behind
        old = over_sea(i, 60+i, 13, None, 0, title, scale=0).im
        f.im.paste(Image.blend(old, f.im, ramp(i, 6, 32)), (0, 0))
    if k == 1:
        chip(f, ex+70, ey-60, "얼마나 멀까?", 42, WHITE, "l", fade(i, a+20))
    if k == 3:
        x0, _ = w.p(-13, 0, gate)
        x1, _ = w.p(13, 0, gate)
        chip(f, x0/2-60, 560, "기둥", 44, CREAM, "r", fade(i, a+14))
        chip(f, x1/2+60, 560, "기둥", 44, CREAM, "l", fade(i, a+26))
        v = 1-ramp(i, a+4, 22)                                          # the columns come in as light
        if v > 0:
            for x in (x0/2, x1/2):
                f.d.rectangle((x-26*v-3, 0, x+26*v+3, 1080), fill=CREAM)
    if k == 4:
        q = ramp(i, a+6, 18)
        for s, x in ((-1, w.p(-13, 0, gate)[0]/2), (1, w.p(13, 0, gate)[0]/2)):
            traced(f, [(ex+s*76, ey+10), (x-s*30, 540)], q, Y, 6, True)
    if k in (5, 6) and i < pass_at-6:
        x0, x1 = w.p(-10, 0, gate)[0]/2, w.p(10, 0, gate)[0]/2
        span_mark(f, 960-172, 960+172, 760, G, "내 날개", ramp(i, c[5]+4, 14))
        span_mark(f, x0, x1, 500, Y, "지나갈 폭", ramp(i, c[5]+22, 14), True)
    if k == 6 and i > pass_at+6:
        v = fade(i, pass_at+8, 12)
        x = w.p(13, 0, gate+78)[0]/2
        chip(f, min(1700, x+150), 770, "크게 보이면 가깝고", 42, Y, "c", v)
        chip(f, 640, 250, "작게 보이면 멀다", 42, BLUE, "c", fade(i, pass_at+24, 12))
        traced(f, [(800, 262), (900, 300)], ramp(i, pass_at+30, 12), BLUE, 8, True)
    return f.im


# ---- 06 · motion parallax ------------------------------------------------------------------------------------

FAR = ((500, 330), (510, 330))
NEAR = ((1229, 805), (1308, 904), (1420, 1034))


def s06(grab, i, n):
    c = starts("06")
    k = max(j for j in range(9) if i >= c[j])
    if i < c[4]:
        m, t, _ = at("06", i)
        f = clean(grab(m, t), "가까운 비탈, 먼 산")
        rows = [("라이더스 리퍼블릭", G, 44, fade(i, 8)), ("윙수트 비행", WHITE, 44, fade(i, c[1]))]
        column(f, rows, 300)
        if k == 2:
            u = ramp(i, c[2], 18)
            for a, b in (((900, 640), (700, 740)), ((1080, 600), (1150, 760)), ((1200, 480), (1380, 560))):
                traced(f, [a, b], u, Y, 10, True)
        if k >= 2:
            column(f, [("가까운 산비탈", Y, 46, fade(i, c[2])), ("휙휙 지나간다", WHITE, 40, fade(i, c[2]+8))], 480, 64)
        if k == 3:
            ring(f, 218, 172, 108, G, ramp(i, c[3], 18), 9)
            column(f, [("먼 산", G, 46, fade(i, c[3])), ("그대로 있다", WHITE, 40, fade(i, c[3]+8))], 650, 64)
        return f.im
    if i < c[7]:
        q = k if k < 7 else 6
        a, b = c[q], c[q+1]
        u = clamp((i-a)/(b-a-16))
    else:
        u = 1.
    t = 790.05+.5*u
    f = clean(grab("ridge", t), "딱 0.5초", sub="실제 플레이   ·   느리게" if i < c[7] else STILL)
    far, near = i >= c[5], i >= c[6]
    path = lambda pts: [(x*S, y*S) for x, y in pts]
    fu = u if k == 5 else 1.
    nu = u if k == 6 else 1.
    if far:
        x, y = FAR[0][0]*S+10*S*fu, FAR[0][1]*S
        ring(f, x, y, 46, G, 1., 7)
        f.d.line((FAR[0][0]*S, y+66, FAR[0][0]*S+max(3, 10*S*fu), y+66), fill=G, width=12)
        chip(f, x, y+108, "10픽셀", 38, G)
    if near:
        end = traced(f, path(NEAR), nu, Y, 12, nu > .15)
        ring(f, *end, 40, Y, 1., 7)
        chip(f, 870, 690, "298픽셀", 46, Y, "r")
    if far:
        f.text(1664, 292, "0.5초 동안 움직인 거리", 34, M)
        f.text(1452, 366, "먼 산비탈", 36, G, "l")
        f.d.rectangle((1452, 398, 1452+max(4, 13*fu), 424), fill=G)
    if near:
        f.text(1452, 484, "가까운 바위", 36, Y, "l")
        f.d.rectangle((1452, 516, 1452+max(4, 400*nu), 542), fill=Y)
    if i >= c[8]:
        u = ramp(i, c[8], 14)
        panel(f, (1432, 592, 1896, 800), DEEP, G, 5)
        f.text(1664, 642, "운동 시차", 52, G)
        f.text(1664, 700, "Motion parallax", 36, WHITE)
        f.text(1664, 758, "가까울수록 크게 움직여 보인다", 28, M)
        if u < 1:
            shade(f, (1428, 588, 1900, 804), 1-u)
    return f.im


# ---- 07 · slower, but it looks faster -----------------------------------------------------------------------------

def s07(grab, i, n):
    c = starts("07")
    k = max(j for j in range(10) if i >= c[j])
    if i < c[6]:
        m, t, _ = at("07", i)
        f = clean(grab(m, t), "땅에 바짝 붙으면")
        p = track(ROCK, t)
        if p:
            r = mix(48, 108, clamp((t-794.2)/.9))
            ring(f, p[0]*S, p[1]*S, r, Y, 1., 9)
        if k == 2:
            column(f, [("바위가 보이자마자", Y, 44, fade(i, c[2])), ("뒤로 사라진다", WHITE, 44, fade(i, c[2]+30))], 330)
        q = track(SHADOW, t)
        if q and k in (3, 4):
            x, y = q[0]*S, q[1]*S
            gap = hypot(q[0]-790, q[1]-500)
            traced(f, [(600, 372), (x, y)], 1., Y, 6)
            ring(f, x, y, 66, Y, 1., 8)
            f.text(1664, 330, "그림자까지", 42, Y)
            f.d.rounded_rectangle((1452, 380, 1876, 412), radius=16, fill=GRID)
            f.d.rounded_rectangle((1452, 380, 1452+max(32, 424*min(1, gap/830)), 412), radius=16, fill=Y)
        elif k in (3, 4):
            column(f, [("오른쪽 그림자", Y, 46, fade(i, c[3]))], 330)
        if k == 4:
            column(f, [("짧을수록", WHITE, 42, fade(i, c[4])), ("땅에 가깝다", G, 46, fade(i, c[4]+8))], 500, 66)
        if k == 5:
            ring(f, 1305, 669, 92, G, ramp(i, c[5], 16), 9)
            column(f, [("화면의 속도계", G, 46, fade(i, c[5]))], 330)
        return f.im
    f = Frame("같은 비행, 다른 높이", LIVE if i < c[9] else STILL)
    j = 1 if i < c[8] else 3
    left, right = at("07", i, j)[1], at("07", i, j+1)[1]
    for x, t, v, name, color, start in ((60, left, 173, "높이 날 때", G, c[6]), (990, right, 166, "땅에 붙었을 때", Y, c[7])):
        if i < start and j == 1:
            f.d.rectangle((x, 176, x+870, 176+489), outline=GRID, width=4)
            continue
        pic(f, grab("ridge", t), x, 176, 870, 489)
        frame_box(f, (x, 176, x+870, 665), color, 5, 3)
        ring(f, x+1780*870/1920, 176+905*489/1080, 46, color, ramp(i, start, 14), 6)
        f.text(x+30, 716, name, 40, WHITE, "l")
        f.text(x+840, 730, f"시속 {v}km", 64, color, "r")
    f.text(960, 846, RIDGE, 34, M)
    if i >= c[9]:
        u = ramp(i, c[9]+4, 24)
        a = (60+870*.42, 176+489*.50)
        traced(f, [a, (a[0]+60, a[1]+215)], u, G, 9, True)
        chip(f, a[0]+20, a[1]+150, "땅까지 멀다", 40, G, "r", fade(i, c[9]+16))
        b = (990+870*.43, 176+489*.50)
        traced(f, [b, (b[0]+118, b[1]+66)], u, Y, 9, True)
        chip(f, b[0]+142, b[1]+88, "바로 옆이 땅", 40, Y, "l", fade(i, c[9]+26))
    return f.im


# ---- 08 · no engine -------------------------------------------------------------------------------------------------

SLOPE = [(0, 352), (150, 306), (300, 344), (480, 442), (700, 520), (900, 606), (1120, 664), (1320, 712), (1560, 738), (1920, 744)]
FALL = [(250, 236), (520, 356), (800, 476), (1080, 580), (1330, 662), (1500, 706)]


def on_path(points, u):
    parts = [hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(points, points[1:])]
    left = clamp(u)*sum(parts)
    for (a, b), q in zip(zip(points, points[1:]), parts):
        if left <= q:
            v = left/q
            return mix(a[0], b[0], v), mix(a[1], b[1], v)
        left -= q
    return points[-1]


def mountain(title, tag):
    f = Frame(title, tag)
    f.d.polygon(SLOPE+[(1920, 880), (0, 880)], fill="#1c2f33")
    f.d.line(SLOPE[:7], fill="#dfe8e4", width=16, joint="curve")
    f.d.line(SLOPE[6:], fill="#2f6b58", width=16, joint="curve")
    for x, y, k in ((1250, 700, .34), (1330, 716, .42), (1620, 744, .5), (1700, 746, .38), (1780, 746, .54), (1860, 746, .42)):
        tree(f, x, y, k)
    return f


def card(f, img, x, y, name, u, color=WHITE, w=330):
    if u <= 0:
        return
    h = round(w*9/16)
    box = (x-6, y-6, x+w+6, y+h+52)
    keep = f.im.crop(box)
    f.d.rectangle(box, fill=BG)
    pic(f, img, x, y, w, h)
    f.d.rectangle((x-4, y-4, x+w+4, y+h+4), outline=color, width=4)
    f.text(x+w/2, y+h+28, name, 32, color)
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop(box), clamp(u)), box[:2])


def s08(grab, i, n):
    c = starts("08")
    if i < c[3]:
        m, t, _ = at("08", i)
        f = clean(grab(m, t), "왜 땅에 가까워졌을까?")
        if c[1] <= i:
            u = ramp(i, c[1], 14)
            airplane(f, 1664, 400, .8*pop(i, c[1], 14), 0, M, i*.0)
            cross(f, 1664, 396, 92*u, R, 15)
            chip(f, 1664, 536, "엔진 없음", 50, R, "c", u, 0.)
        if i >= c[2]:
            u = ramp(i, c[2]+4, 24)
            traced(f, [(730, 372), (940, 440)], u, G, 12, True)
            chip(f, 960, 420, "앞으로", 44, G, "l", fade(i, c[2]+12))
            v = ramp(i, c[2]+34, 28)
            traced(f, [(570, 420), (570, 660)], v, R, 14, True)
            chip(f, 596, 620, "계속 아래로", 44, R, "l", fade(i, c[2]+46))
        return f.im
    if i < c[7]:
        again = i >= c[6]
        f = mountain("같은 비행을 옆에서 그리면" if not again else "남은 높이가 곧 남은 시간",
                     "실제 장면   ·   단면은 우리가 그린 그림" if not again else "우리가 그린 단면")
        if again:
            u = eased((i-c[6]-8)/(c[7]-c[6]-22))
        else:
            u = .1*ramp(i, c[3], c[4]-c[3])+.44*ramp(i, c[4], c[5]-c[4])+.46*ramp(i, c[5], round(.7*(c[6]-c[5])))
        f.d.line((60, 742, 1500, 742), fill=GRID, width=4)
        traced(f, FALL, u, G, 8)
        x, y = on_path(FALL, u)
        if again and 742-y > 40:
            f.arrow(x, y+34, x, 738, Y, 7)
            chip(f, x+22, (y+34+742)/2+6, "남은 높이", 38, Y, "l", 1., .82)
        glider(f, x, y, .82, .42 if u < .99 else .1, G)
        if not again:
            card(f, grab("ridge", 758.5), 110, 560, "산꼭대기 근처", fade(i, c[3]+8), WHITE)
            card(f, grab("ridge", 795.), 720, 172, "눈 덮인 비탈", fade(i, c[4]+10), WHITE)
            card(f, grab("ridge", 829.5), 1088, 256, "숲", fade(i, c[5]+12), WHITE)
            card(f, grab("ridge", 831.5), 1450, 340, "낙하산", fade(i, c[5]+round(.55*(c[6]-c[5]))), Y)
        else:
            left = clamp((742-y)/(742-FALL[0][1]))
            for q, (name, color) in enumerate((("남은 높이", Y), ("날 수 있는 시간", G))):
                yy = 250+126*q
                f.text(1090, yy, name, 42, color, "l")
                gauge(f, 1090, yy+38, 700, 32, left, color)
        return f.im
    f = Frame("낮아질수록 갈 수 있는 곳이 줄어듭니다", "우리가 그린 그림")
    base, reach = 772, 1.86
    u = eased((i-c[7]-10)/(n-c[7]-40))
    gx, gy = mix(500, 1440, u), mix(268, 268+(1440-500)/reach, u)
    far = 500+(base-268)*reach
    a, b = gx-(base-gy)*reach, far
    f.d.polygon([(gx, gy), (max(60, a), base) if a > 60 else (60, gy+(gx-60)/reach), (max(60, a), base), (b, base)], fill="#17382f")
    f.d.line((gx, gy, max(60, a), base if a > 60 else gy+(gx-60)/reach), fill=G, width=4)
    f.d.line((gx, gy, b, base), fill=G, width=4)
    f.d.rectangle((60, base, 1860, base+14), fill="#5e6c66")
    f.d.rectangle((min(b, max(60, a)), base, b, base+14), fill=G)
    for q, x in enumerate((180, 430, 690, 950, 1210, 1430)):
        flag(f, x, base, .72, R, i/9+q, a <= x <= b)
    glider(f, gx, gy, .95, .49, G)
    if u < .4:
        chip(f, 960, 212, "높을 때는 깃발 여섯 곳 모두", 40, G, "c", fade(i, c[7]+6), 0.)
    elif u > .7:
        chip(f, 960, 212, "낮아지면 남은 곳은 하나둘", 40, Y, "c", fade(i, 0), 0.)
    return f.im


# ---- 09 · height into speed ----------------------------------------------------------------------------------------------

def s09(grab, i, n):
    c = starts("09")
    k = max(j for j in range(6) if i >= c[j])
    if i < c[5]:
        m, t, _ = at("09", i)
        f = clean(grab(m, t), "화면 속도계를 따라 그리면")
        x0, x1 = 1452, 1872
        t0 = SPEED[0][0]
        px = lambda q: x0+(q-t0)*(x1-x0)/(SPEED[-1][0]-t0)
        py = lambda v: 720-(v-160)*8.6
        f.text(1452, 292, "속도 (km/h)", 32, M, "l")
        f.line(x0, 726, x1, 726, GRID, 4)
        for v in (166, 196):
            f.d.line((x0, py(v), x1, py(v)), fill=GRID, width=2)
        t = min(t, SPEED[-1][0])
        pts = [(px(q), py(v)) for q, v in SPEED if q <= t]+([(px(t), py(speed_at(t)))] if t > t0 else [])
        if len(pts) > 1:
            traced(f, pts, 1., G if t < 789.05 else Y, 8)
            up = [p for p in pts if p[0] <= px(789.05)]
            if len(up) > 1:
                traced(f, up, 1., G, 8)
        if t >= t0:
            f.dot(px(t), py(speed_at(t)), WHITE, 11)
        if k >= 2:
            chip(f, x0+4, py(166)+38, "166", 40, WHITE, "l", fade(i, c[2]), 0.)
            if t >= 788.4:
                chip(f, px(788.75), py(196)-34, "196", 46, G, "c", 1., 0.)
        if t >= 790.95:
            chip(f, px(791.1), py(176)+44, "176", 46, Y, "c", 1., 0.)
        ring(f, 1305, 669, 88, G if t < 789.05 else Y, ramp(i, c[2] if k >= 2 else 10**6, 14), 8)
        if k == 1:
            u = ramp(i, c[1], 20)
            traced(f, [(700, 330), (800, 400), (840, 540)], u, G, 12, True)
            chip(f, 866, 500, "머리를 숙인다", 44, G, "l", fade(i, c[1]+10))
        if k in (3, 4):
            traced(f, [(560, 480), (500, 400), (520, 290)], ramp(i, c[3], 20), Y, 12, True)
            chip(f, 470, 330, "몸을 세운다", 44, Y, "r", fade(i, c[3]+8))
        return f.im
    f = Frame("자세 하나로 바뀌는 속도", STILL)
    for x, t, box, name, word, color, up in ((60, 787.5, (480, 260, 1120, 620), "숙이면", "빨라진다", G, 1),
                                             (990, 790.45, (440, 300, 1080, 660), "세우면", "느려진다", Y, 0)):
        u = fade(i, c[5]+(0 if up else round(.45*(n-c[5]))), 10)
        if u <= 0:
            continue
        pic(f, grab("ridge", t), x, 176, 870, 489, box)
        frame_box(f, (x, 176, x+870, 665), color, 6, 3)
        f.text(x+30, 742, name, 60, WHITE, "l")
        f.text(x+840, 742, word, 60, color, "r")
        if up:
            traced(f, [(x+430, 772), (x+520, 712)], u, color, 12, True)
        else:
            traced(f, [(x+430, 712), (x+520, 772)], u, color, 12, True)
    f.text(960, 846, RIDGE, 34, M)
    return f.im


# ---- 10 · a flight that never falls ------------------------------------------------------------------------------------------

def button(f, x, y, down):
    f.d.rounded_rectangle((x-62, y-24, x+62, y+44), radius=18, fill="#2b3d37")
    q = 14 if down else 0
    f.d.rounded_rectangle((x-62, y-40+q, x+62, y+22+q), radius=18, fill=G if down else M)
    f.text(x, y-9+q, "버튼", 34, BG)


def glide_height(u):
    """Height of the falling flight: down, then up again to less than where it began."""
    return mix(1., .2, eased(u/.5)) if u < .5 else mix(.2, .76, eased((u-.5)/.5))


def glide_speed(u):
    return max(.2, (1.22-.18*u-glide_height(u))**.5)


def s10(grab, i, n):
    c = starts("10")
    f = Frame("떨어지지 않는 비행과 떨어지는 비행", "우리가 그린 비교")
    lanes = ((168, 470, "떠 있는 비행", M), (492, 880, "떨어지는 비행", G))
    calm = ramp(i, c[7], 20)
    for q, (y0, y1, name, color) in enumerate(lanes):
        f.d.rounded_rectangle((60, y0, 1860, y1), radius=22, fill="#0f2028", outline=(G if q and calm > .5 else GRID), width=5)
        for s in range(5):                                             # clouds drift past both lanes alike
            x = 1480-((i*3+s*330) % 1500)
            y = y0+44+(s*61) % (y1-y0-150)
            if 340 < x < 1330:
                f.d.rounded_rectangle((x, y, x+120, y+16), radius=8, fill="#1f3a42")
                f.d.rounded_rectangle((x+30, y-14, x+90, y+4), radius=9, fill="#1f3a42")
    f.text(92, 206, "떠 있는 비행", 38, M, "l")
    f.text(92, 530, "떨어지는 비행", 38, G, "l")
    # the lane above
    if i >= 10:
        u = clamp((i-c[1])/(c[4]-c[1]))
        x = 300+960*u
        y = 318
        f.d.line((300, y, x, y), fill=M, width=6)
        press = i < c[3] and ((i-c[1]) % 60) < 44
        button(f, 170, 408, i >= c[1] and (press or i >= c[3]))
        if i >= c[2]:
            for q in range(4):
                a = 420+220*q
                if a < x-60:
                    f.dot(a, y, Y, 10)
                    f.text(a, y+52, "같은 높이", 30, Y)
        glider(f, x, y, .8, .04, M)
        for q, name in enumerate(("높이", "속도")):
            f.text(1500, 268+96*q, name, 36, M, "l")
            gauge(f, 1590, 254+96*q, 236, 28, .62, M)
    # the lane below
    if i >= 40:
        if i < c[3]:
            u = 0.
        elif i < c[4]:
            u = .5*clamp((i-c[3])/(c[4]-c[3]))
        else:
            u = .5+.5*clamp((i-c[4])/(c[5]-c[4]-6))
        px = lambda v: 380+640*v
        py = lambda v: 846-256*glide_height(v)
        for a in range(380, 1420, 30):
            f.d.line((a, py(0), a+15, py(0)), fill=GRID, width=4)
        pts = [(px(q/60), py(q/60)) for q in range(int(u*60)+1)]+[(px(u), py(u))]
        if u > 0:
            traced(f, pts, 1., G, 8)
        tilt = (py(min(1, u+.02))-py(max(0, u-.02)))/(px(min(1, u+.02))-px(max(0, u-.02)))
        x, y = px(u), py(u)
        h, v = glide_height(u), glide_speed(u)
        if i >= c[5]:
            w = ramp(i, c[5], 18)
            traced(f, [(x+96, y-4), (x+96, py(0)+6)], w, R, 7)
            chip(f, x+120, (y+py(0))/2, "모자란 높이", 38, R, "l", fade(i, c[5]+10, 10, c[6]+8), 0.)
        if i >= c[6]:
            w = ramp(i, c[6]+4, 30)
            traced(f, [(x+30, y+30), (x+100, y+110), (x+160, y+136), (x+230, y+96)], w, Y, 7, True)
            traced(f, [(x+76, y+4), (x+170, y+14), (x+262, y+30)], w, BLUE, 7, True)
            chip(f, x+246, y+112, "지금 쓸까", 36, Y, "l", fade(i, c[6]+18), 0.)
            chip(f, x+278, y+24, "아껴 둘까", 36, BLUE, "l", fade(i, c[6]+30), 0.)
        glider(f, x, y, .86, 1.*tilt, G)
        for q, (name, value, color) in enumerate((("높이", h, Y), ("속도", v/1.02*.92, G))):
            yy = 560+96*q
            f.text(1500, yy+14, name, 36, color, "l")
            gauge(f, 1590, yy, 236, 28, value, color)
    if calm > 0:
        shade(f, (64, 172, 1856, 466), .66*calm)
        chip(f, 960, 318, "고를 것이 없다", 46, WHITE, "c", calm, .95)
    return f.im


# ---- 11 · where to take off, where to land ----------------------------------------------------------------------------------------

def spikes(f, x, y, count, c, k=1.):
    for q in range(count):
        a = x+44*k*q
        f.d.polygon([(a, y), (a+22*k, y-62*k), (a+44*k, y)], fill=c)


def spring(f, x, y, k=1., press=0.):
    """A round launch pad with stars, drawn after no particular game."""
    d = 16*k*press
    f.d.rounded_rectangle((x-86*k, y-26*k, x+86*k, y), radius=round(12*k), fill="#5b6a64")
    f.d.rounded_rectangle((x-96*k, y-62*k+d, x+96*k, y-22*k+d), radius=round(20*k), fill=R)
    for s in (-1, 0, 1):
        p = [(x+s*52*k+cos(-pi/2+q*pi/5)*(14 if q % 2 == 0 else 6)*k, y-42*k+d+sin(-pi/2+q*pi/5)*(14 if q % 2 == 0 else 6)*k) for q in range(10)]
        f.d.polygon(p, fill=Y)


def s11(grab, i, n):
    c = starts("11")
    a = c[1]+44
    if i < a:
        f = Frame("위험 대신 떠오를 곳을 정해도 됩니다", "우리가 그린 그림")
        floor, pit = 690, 850
        gone = ramp(i, c[1]-40, 24)
        f.d.rectangle((60, floor, 640, 880), fill="#3a5a4c")
        f.d.rectangle((1280, floor, 1860, 880), fill="#3a5a4c")
        spikes(f, 676, pit, 9, R if gone < .5 else GRID, 1.42)
        f.d.rectangle((640, round(mix(pit, floor, gone)), 1280, 880), fill="#3a5a4c")
        f.d.rectangle((60, floor, 640, floor+12), fill="#76a58d")
        f.d.rectangle((1280, floor, 1860, floor+12), fill="#76a58d")
        if gone <= 0:
            cross(f, 960, 520, 96*ramp(i, 40, 18), R, 19)
            chip(f, 960, 350, "매번 떨어질 위험?", 60, R, "c", fade(i, 12), 0.)
        lit = ramp(i, c[1]-6, 14)
        if lit > 0:
            spring(f, 620, floor, 1.9*pop(i, c[1]-6, 14))
            traced(f, [(620, floor-150), (620, floor-300)], lit, Y, 14, True)
            chip(f, 620, floor-360, "떠오를 곳", 60, G, "c", lit, 0.)
        person(f, 260, floor, 1.2, "stand" if i < c[1] else "point", 1, G)
        return f.im
    m, t, _ = at("11", i)
    f = clean(grab(m, t), "떠오를 곳, 내릴 곳", COAST)
    spot = track(((14.58, 916, 1028), (14.7, 916, 688), (14.8, 912, 488), (14.9, 940, 516), (15., 960, 692), (15.04, 960, 700)), t)
    if spot:
        ring(f, spot[0]*S, min(740, spot[1]*S), 96, Y, 1., 9)
    if t < 13.6:
        column(f, [("동굴을 지나", G, 46, fade(i, c[2]))], 300)
    if t > 15.05:
        u = fade(i, a+round((15.05-spans("11")[0][3])*60), 10)
        img = grab(m, 15.).crop((560, 520, 1400, 992))
        card(f, img, 1444, 250, "별이 그려진 발판", u, Y, 440)
    if i >= c[4]:
        for table in (PIER, PIER2, PIER3):
            p = track(table, t)
            if p:
                ring(f, p[0]*S, p[1]*S, 74, G, 1., 9)
        if i < c[5]:
            column(f, [("바다가 열리고", WHITE, 42, fade(i, c[4]))], 610)
        else:
            column(f, [("눈은 벌써", WHITE, 42, fade(i, c[5])), ("다음 부두로", G, 46, fade(i, c[5]+8))], 610, 66)
    if i >= c[6] and t < 23.4:
        chip(f, 704, 720, "착지할 곳", 48, G, "c", fade(i, c[6]))
    return f.im


# ---- 12, 13 · two jumps ---------------------------------------------------------------------------------------------------------------

JX, JY, JW, JH = (100, 1014), 275, 822, 476                    # the two jumpers in the Unity recording
JK, LEFT, STEP, TOP, LAND = 1.1, 40, 936, 176, 161/60
FOOT, TRAVEL = (392, 1306), (162, 324)                          # take-off and distance in recording pixels; 162 is 1.56 m


def jumps(grab, t, title, tag):
    f = Frame(title, tag)
    src = grab("arc", t)
    for q, x in enumerate(JX):
        f.im.paste(src.resize((round(JW*JK), round(JH*JK)), Image.Resampling.BICUBIC, (x, JY, x+JW, JY+JH)), (LEFT+q*STEP, TOP))
        f.text(LEFT+q*STEP+26, TOP+42, ("앞으로 천천히", "앞으로 빠르게")[q], 40, (G, Y)[q], "l")
    return f


def jx(q, x):
    """Recording x to frame x in one of the two panels."""
    return LEFT+q*STEP+(x-JX[q])*JK


def floor_y():
    return TOP+(755-JY)*JK


def rise(t):
    """Height of both feet above the floor in recording pixels, from the recorded take-off, peak and landing."""
    u = clamp((t-1.5)/(LAND-1.5))
    return 218*4*u*(1-u)


def feet(q, t):
    u = clamp((t-1.5)/(LAND-1.5))
    return jx(q, FOOT[q]+TRAVEL[q]*u), floor_y()-rise(t)*JK


def s12(grab, i, n):
    c = starts("12")
    k = max(j for j in range(6) if i >= c[j])
    if k == 0:
        f = jumps(grab, 1., "착지할 곳은 무엇이 정할까?", UNITY)
        for q in (0, 1):
            x0 = jx(q, FOOT[q])
            u = ramp(i, 14, 30)
            traced(f, bow((x0+30, floor_y()-60), (x0+330, floor_y()-60), 190), u, M, 6, True)
            chip(f, x0+390, floor_y()-96, "?", 72, Y, "c", fade(i, 36), 0.)
        return f.im
    if k in (1, 2, 4):
        m, t, _ = at("12", i, {1: 0, 2: 1, 4: 2}[k])
        f = jumps(grab, t, ("동시에 뛰어오르면", "누가 먼저 닿을까?", "", "이번엔 거리를 봅니다")[k-1], UNITY+"   ·   1배속")
        if k == 2 and t > 2.2:
            for q in (0, 1):
                x, y = feet(q, LAND)
                ring(f, x, floor_y(), 46, WHITE, ramp(t, 2.2, .25), 7)
        if k == 4:
            for q in (0, 1):
                x0 = jx(q, FOOT[q])
                x, _ = feet(q, t)
                f.d.line((x0, floor_y()+42, max(x0+2, x), floor_y()+42), fill=(G, Y)[q], width=12)
        return f.im
    if k == 3:
        f = jumps(grab, LAND+.02, "둘 다 같은 순간", UNITY+"   ·   정지 화면")
        u = ramp(i, c[3], 16)
        for q in (0, 1):
            x, _ = feet(q, LAND)
            ring(f, x, floor_y(), 52, WHITE, u, 8)
        f.d.line((feet(0, LAND)[0]+52, floor_y(), mix(feet(0, LAND)[0]+52, feet(1, LAND)[0]-52, u), floor_y()), fill=WHITE, width=5)
        chip(f, 960, 790, "동시에 착지", 54, WHITE, "c", fade(i, c[3]+10), 0.)
        return f.im
    f = jumps(grab, LAND+.08, "두 배 멀리", UNITY+"   ·   정지 화면")
    for q, (d, color) in enumerate((("1.56m", G), ("3.12m", Y))):
        x0, x1 = jx(q, FOOT[q]), feet(q, LAND)[0]
        span_mark(f, x0, x1, floor_y()+42, color, d, ramp(i, c[5]+16*q, 18))
    return f.im


def s13(grab, i, n):
    c = starts("13")
    k = max(j for j in range(7) if i >= c[j])
    if i < c[3]:
        t = min(LAND+.02, 1.5+(LAND-1.5)*clamp((i-6)/(c[3]-14)))
        f = jumps(grab, t, "높이는 같고, 속도가 다릅니다" if k else "높이는 똑같이 바뀝니다", UNITY+"   ·   느리게")
        (a, b), (d, e) = feet(0, t), feet(1, t)
        f.d.line((60, b, 1860, b), fill=WHITE, width=4)
        y = b
        if k:
            for q, (x, w, name, color) in enumerate(((a, 90, "초속 1.3m", G), (d, 180, "초속 2.6m", Y))):
                u = ramp(i, c[1]+4, 18)
                f.arrow(x+74, y-112, x+74+max(30, w*u), y-112, color, 12)
                chip(f, x+84, y-172, name, 36, color, "l", fade(i, c[1]+10))
            if k == 2:
                chip(f, 960, 806, "앞으로 가는 속도가 두 배", 50, Y, "c", fade(i, c[2]+6), 0.)
        return f.im
    if i < c[5]:
        f = jumps(grab, LAND+.08, "두 착지점 사이에 선을 그으면", UNITY+"   ·   정지 화면")
        u = ramp(i, c[3]+8, 24)
        for q in (0, 1):
            x = jx(q, FOOT[q]+243)
            f.d.line((x, 270, x, mix(270, floor_y()+44, u)), fill=R, width=9)
            if i >= c[4]:
                f.d.rectangle((x, floor_y()+14, jx(q, (922, 1836)[q]), floor_y()+44), fill="#76a58d")
                f.text((x+jx(q, (922, 1836)[q]))/2, floor_y()+82, "다음 길", 40, "#a9d6bf")
        if i < c[4]:
            chip(f, 960, 806, "두 사람 사이에 그은 선", 50, R, "c", fade(i, c[3]+26), 0.)
        else:
            cross(f, feet(0, LAND)[0]-150, 330, 44*ramp(i, c[4]+16, 12), R, 14)
            tick(f, feet(1, LAND)[0]+110, 330, 50, G, 15, ramp(i, c[4]+30, 14))
        return f.im
    # Drawn: the run-up decides whether the next path is reached.
    f = Frame("뛰기 전부터 속도를 챙긴다", "우리가 그린 코스")
    ground = 700
    f.d.rectangle((0, ground, 800, 860), fill="#3a5a4c")
    f.d.rectangle((0, ground, 800, ground+12), fill="#76a58d")
    f.d.rectangle((1240, ground, 1920, 860), fill="#3a5a4c")
    f.d.rectangle((1240, ground, 1920, ground+12), fill="#76a58d")
    f.d.rectangle((800, 830, 1240, 860), fill="#12323c")
    flag(f, 1640, ground, 1., R, i/9)
    f.text(1580, 790, "다음 길", 42, WHITE)
    run, leap = c[5]+6, c[5]+round(.62*(c[6]-c[5]))
    land = leap+46
    if i < leap:
        u = clamp((i-run)/(leap-run))
        x, y, pose = mix(130, 770, u*u*.5+u*.5), ground, gait(3.4*u*(1+.5*u), mix(26, 48, u), mix(4, 14, u))
        v = u
    elif i < land:
        q = (i-leap)/(land-leap)
        x, y, pose, v = mix(770, 1320, q), ground-190*4*q*(1-q), "cheer", 1.
    else:
        q = clamp((i-land)/40)
        x, y, pose, v = mix(1320, 1500, eased(q)), ground, "stand" if q > .8 else gait(q*1.6, 34*(1-q)+6, 6), 1-.7*q
    if i >= c[6]:
        # Go back to the instant of take-off.
        w = i-c[6]
        x, y, pose, v = 770, ground, gait(.18, 44, 14), 1.
        a = ramp(w, 4, 30)
        traced(f, bow((785, ground-120), (1010, ground+110), 60), a, R, 8, True)
        traced(f, bow((785, ground-120), (1330, ground-120), 190), a, G, 9, True)
        chip(f, 1000, ground-40, "느리면", 42, R, "c", fade(i, c[6]+20))
        chip(f, 1080, ground-360, "빠르면", 42, G, "c", fade(i, c[6]+20))
        ring(f, 785, ground-90, 150, Y, ramp(i, c[6]+30, 16), 9)
        chip(f, 640, ground-300, "떠오르는 순간", 48, Y, "c", fade(i, c[6]+36))
    f.text(120, 262, "속도", 44, Y, "l")
    gauge(f, 232, 246, 460, 34, max(.05, v), Y)
    person(f, x, y, .92, pose, 1, G)
    return f.im


# ---- 14 · one ledge, two answers -------------------------------------------------------------------------------------------------------------

HIGH = [(60, 440), (560, 440), (640, 416)]
AIR = [(640, 416), (760, 372), (880, 372), (1010, 408), (1150, 470), (1300, 560)]
LOW = [(60, 440), (260, 440), (400, 540), (560, 664), (720, 726), (1080, 726), (1200, 664), (1320, 560)]
HOME = [(1300, 560), (1700, 560)]


def coast_course(title, tag="우리가 그린 코스"):
    f = Frame(title, tag)
    f.d.rectangle((0, 160, 1920, 880), fill="#12303a")
    f.d.rectangle((0, 748, 1920, 880), fill="#1b5563")
    for q in range(26):
        x = (q*173) % 1920
        f.d.line((x, 778+(q*37) % 88, x+46, 778+(q*37) % 88), fill="#3d8391", width=4)
    f.d.polygon([(0, 448), (560, 448), (652, 424), (668, 470), (640, 760), (600, 880), (0, 880)], fill="#5d5647")
    f.d.polygon([(0, 440), (560, 440), (648, 414), (656, 432), (560, 462), (0, 462)], fill="#6fa27c")
    f.d.polygon([(1290, 566), (1920, 566), (1920, 880), (1330, 880), (1300, 700)], fill="#5d5647")
    f.d.rectangle((1284, 556, 1920, 578), fill="#6fa27c")
    for x in range(560, 1220, 74):                                   # the low road is a pier across the bay
        f.d.rectangle((x-7, 730, x+7, 850), fill="#6b4f39")
    f.d.line(LOW[1:], fill="#a7825a", width=30, joint="curve")
    f.d.line(LOW[1:], fill="#c9a579", width=8, joint="curve")
    flag(f, 1730, 556, 1., R, 0)
    return f


def s14(grab, i, n):
    c = starts("14")
    if i < c[1]:
        m, t, _ = at("14", i)
        f = clean(grab(m, t), "이 바닷가에 코스를", COAST)
        column(f, [("출발", WHITE, 46, fade(i, c[0]+30)), ("바다를 건너", BLUE, 46, fade(i, c[0]+50)), ("결승점", R, 46, fade(i, c[0]+70))], 350, 90)
        return f.im
    k = max(j for j in range(6) if i >= c[j])
    f = coast_course(("", "날개를 펴는 탈것", "땅에서 빠른 탈것", "뛰어오를 턱을 찾는다", "속도를 잃지 않을 길을 찾는다", "작은 턱 하나가 갈림길")[k])
    a, b = c[k], c[k+1]
    u = clamp((i-a)/(b-a-10))
    fly, road = HIGH+AIR[1:]+HOME[1:], LOW+HOME[1:]

    def winged(v):
        x, y = on_path(fly, v)
        q = on_path(fly, min(1, v+.012))
        w = ramp(x, 600, 90)*(1-ramp(x, 1290, 70))
        racer(f, x, y, .82, w, G, .7*(q[1]-y)/max(6, q[0]-x) if q[0] > x else 0, False, x/22)

    def wheels(v):
        x, y = on_path(road, v)
        q = on_path(road, min(1, v+.012))
        racer(f, x, y, .82, 0, Y, .9*(q[1]-y)/max(6, q[0]-x) if q[0] > x else 0, True, x/30)

    if k == 1:
        winged(eased(u)*.86+.02)
    elif k == 2:
        v = .02+.93*u
        x, y = on_path(road, v)
        for q in range(4):
            f.d.line((x-150-46*q, y-26-18*(q % 2), x-110-46*q, y-26-18*(q % 2)), fill=Y, width=6)
        wheels(v)
    elif k == 3:
        traced(f, fly, u, G, 10, True)
        ring(f, 640, 396, 74, G, ramp(i, a+10, 16), 9)
        chip(f, 640, 270, "뛰어오를 턱", 46, G, "c", fade(i, a+16))
        winged(.04)
    elif k == 4:
        traced(f, road, u, Y, 10, True)
        chip(f, 900, 640, "속도를 지킬 길", 46, Y, "c", fade(i, a+16))
        wheels(.04)
    else:
        w = ramp(i, a+4, 26)
        traced(f, [(600, 400), (760, 330), (930, 320)], w, G, 13, True)
        traced(f, [(270, 460), (420, 580), (560, 690)], w, Y, 13, True)
        chip(f, 960, 300, "날아서", 46, G, "l", fade(i, a+18))
        chip(f, 330, 640, "달려서", 46, Y, "r", fade(i, a+26))
        v = eased((i-a-20)/(b-a-34))
        wheels(.02+.96*v)
        winged(.02+.82*v)
    return f.im


# ---- 15 · the answer ------------------------------------------------------------------------------------------------------------------------------------

def s15(grab, i, n):
    c = starts("15")
    if i < c[2]:
        m, t, _ = at("15", i)
        f = wide(grab(m, t), HOOK, FLIGHT)
        g = track(GAP, t)
        if g and i > c[1]:
            ring(f, g[0], g[1], g[2], Y, 1., 9)
        return f.im
    if i < c[5]:
        f = Frame("빈 하늘과 바위 사이", LIVE)
        blind, seen = at("15", i, 1 if i < c[3] else 4)[1], at("15", i, 2)[1]
        for x, t, name, color, start in ((60, blind, "빈 하늘", M, c[2]), (990, seen, "바위 사이", G, c[3])):
            if i < start:
                f.d.rectangle((x, 176, x+870, 665), outline=GRID, width=4)
                continue
            pic(f, grab("flight", t), x, 176, 870, 489)
            frame_box(f, (x, 176, x+870, 665), color, 5, 3)
            f.text(x+435, 706, name, 44, color)
            for q, word in enumerate(("얼마나 빠를까", "얼마나 낮을까")):
                u = fade(i, start+26+30*q, 10)
                xx = x+60+420*q
                if u > 0:
                    f.text(xx, 778, word, 36, WHITE, "l")
                    if color == M:
                        f.text(xx+296, 778, "?", 58, R)
                    else:
                        tick(f, xx+300, 778, 24, G, 9, u)
        f.text(960, 846, FLIGHT, 34, M)
        if i >= c[4]:
            left = 1-ramp(i, c[4]+6, c[5]-c[4]-16)
            p = track(FLYER, max(34.5, min(38.5, seen)))
            x, y = 990+p[0]*870/1920, 176+p[1]*489/1080
            traced(f, [(x-6, y+36), (x-6, y+150)], ramp(i, c[4], 14), R, 9, True)
            chip(f, 1840, 214, "망설일 시간", 36, Y, "r", fade(i, c[4]))
            gauge(f, 1520, 250, 316, 26, left, Y)
        return f.im
    if i < c[6]:
        m, t, _ = at("15", i, 3)
        return wide(grab(m, t), "한 번 움직일 때마다 날고 있다", FLIGHT).im
    z = 1+.16*ramp(i, c[6], 90)
    img, p = closer(grab("flight", PASS), z, 930, 565)
    f = wide(img, "날게 하는 힘, 막아서는 것", FLIGHT, STILL)
    u = ramp(i, c[6]+6, 24)
    ring(f, *p(938, 566), 128, G, u, 11)
    traced(f, [p(520, 520), p(670, 545), p(800, 560)], ramp(i, c[6]+20, 18), G, 13, True)
    chip(f, p(440, 0)[0], p(0, 470)[1], "날게 하는 힘", 52, G, "c", fade(i, c[6]+14))
    half = c[6]+round(.4*(n-c[6]))
    v = ramp(i, half, 24)
    edge(f, [p(729, 380), p(817, 409), p(1036, 419)], v)
    edge(f, [p(712, 741), p(898, 706), p(1166, 659)], v)
    chip(f, p(1110, 0)[0], p(0, 540)[1], "막아서는 것", 52, R, "l", fade(i, half+10))
    return f.im


# ---- 16 · three questions -----------------------------------------------------------------------------------------------------------------------------------

def s16(grab, i, n):
    c = starts("16")
    f = Frame("비행 구간을 만들 때 세 가지", "한 번 더 정리")
    items = (("coast", 15., (360, 300, 1560, 975), "떠오를 곳", "어디서 떠오를까?", Y),
             ("flight", PASS, (360, 200, 1560, 875), "스쳐 갈 것", "무엇을 스쳐 갈까?", R),
             ("arc", LAND+.05, (1014, 275, 1836, 737), "내려올 곳", "어디로 내려올까?", G))
    every = i >= c[3]
    for q, (m, t, box, name, ask, color) in enumerate(items):
        x, on = 70+610*q, i >= c[q]
        img = grab(m, t)
        if not on:
            f.d.rounded_rectangle((x, 250, x+560, 565), radius=8, outline=GRID, width=5)
            f.text(x+280, 408, str(q+1), 90, GRID)
            continue
        u = ramp(i, c[q], 12)
        pic(f, img if u >= 1 else dimmed(img, .3+.7*u), x, 250, 560, 315, box)
        frame_box(f, (x, 250, x+560, 565), color, 8 if every or i < c[min(3, q+1)] else 4, 8)
        f.text(x+280, 636, ask, 46, color)
    if every:
        path = [(150, 760)]+bow((330, 760), (1590, 760), 74, 30)+[(1770, 760)]
        u = eased((i-c[3]-8)/min(200, max(60, n-c[3]-70)))
        f.d.line((90, 802, 1830, 802), fill=GRID, width=6)
        traced(f, path, u, G, 7)
        x, y = on_path(path, u)
        q = on_path(path, min(1, u+.02))
        glider(f, x, y, .8, .9*(q[1]-y)/max(4, q[0]-x) if q[0] > x else 0, G)
    f.text(960, 862, "소닉 더 헤지혹   ·   Superflight   ·   우리 Unity 시연", 28, M)
    return f.im


SCENES = {f"{n:02}": fn for n, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
