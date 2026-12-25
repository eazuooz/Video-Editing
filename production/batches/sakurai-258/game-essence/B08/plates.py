"""GE08 · What an enemy does is stand in the way, and other things can do that as well.

Celeste, Breath of the Wild and Slime Rancher 2 play at their own speed unless the picture says otherwise. Marks follow
positions read from the recordings in 1920x1080 pixels. The item test is our own Unity recording. The loop of reasons,
the line of tension, the mine, the lift and the two bridges are our own drawings.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, PURPLE, R, WHITE, Y, Frame, between, blade, bow, bubble, chip, clamp,
                 clock, coin, cross, dashed, dimmed, dog, eased, flag, foe, frame_box, gait, gauge, heart, house, lock, mix, ore,
                 panel, person, pic, pickaxe, plank_bridge, pointer, pop, puff, radio, ramp, ring, shade, side, snowflake,
                 tick, traced, tree, valve, wide)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
REFERENCE_SECONDS["18"] = 11.
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}
HOOK = "아무도 안 쫓아오는데, 왜 조마조마할까?"
CELESTE = "셀레스트   ·   UltraPita"
ZELDA = "젤다의 전설 브레스 오브 더 와일드   ·   Archive 64 / NintendoBlackCrisis"
SLIME = "Slime Rancher 2   ·   Marie Moonflower   ·   비공식 팬 해설   /   © Monomi Park LLC"
UNITY = "직접 만든 Unity 실험"
LIVE = "실제 플레이   ·   1배속"
STILL = "실제 플레이   ·   정지 화면"
S = 1408/1920                         # recording pixels to the picture that side() draws

# ---- measured in the recordings ----------------------------------------------------------------------
LAND = ((54.35, 1745, 776), (54.6, 1628, 772), (54.8, 1536, 775), (55., 1452, 775), (55.2, 1420, 784), (55.4, 1409, 785),
        (55.6, 1401, 783), (69.5, 1401, 783))
LAST = ((55., 1306, 818), (55.2, 1281, 814), (55.4, 1262, 862), (55.6, 1262, 942))
GIRL = (1113, 850)
BIRD = ((57.2, 1632, 167), (57.4, 1599, 284), (57.6, 1578, 392), (57.8, 1549, 492), (58., 1532, 580), (58.2, 1523, 609),
        (58.4, 1511, 684), (58.6, 1503, 690), (58.8, 1503, 730), (60., 1490, 738), (64.4, 1490, 738))
CHEST = ((5., 1252, 272), (5.2, 1232, 348), (5.4, 1200, 396), (5.6, 1156, 416), (5.8, 1108, 456), (6., 1064, 496),
         (6.2, 1016, 544), (6.3, 1040, 580), (6.45, 1028, 600))
ICE = ((37.2, 332, 264, 210), (37.5, 840, 340, 190), (37.8, 958, 360, 200), (38.1, 924, 364, 224), (38.4, 916, 358, 250),
       (38.7, 920, 386, 286), (39., 916, 392, 306), (40., 924, 390, 310), (40.6, 908, 390, 350))
WALK = ((0., -5.), (1., -5.), (3.817, -2.76), (4.7, -2.76), (5.6, -2.053), (6.5, -2.053), (7.017, -1.653), (8.1, -1.653))
FREE = ((12., -5.), (13., -5.), (18.85, -.35), (20.1, -.35))
HITS = (3.817, 5.6, 7.017)
PICKED = 6.283                        # seconds after the start of the lower trial
SPIKES = (((205, 993), (478, 993)), ((622, 906), (868, 906)), ((1045, 757), (1240, 757)), ((1244, 962), (1388, 962)))
LEAPS = (((214, 846), (474, 752)), ((634, 752), (858, 484)), ((1066, 462), (1486, 366)))


def track(table, t):
    if not table[0][0] <= t <= table[-1][0]:
        return None
    for a, b in zip(table, table[1:]):
        if t <= b[0]:
            u = (t-a[0])/(b[0]-a[0])
            return tuple(mix(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(table[-1][1:])


# ---- time ----------------------------------------------------------------------------------------------

def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def starts(s):
    """First frame of every cue, and the end of the scene."""
    n, loc = length(s), CUE_FRAMES.get(s, ())
    given = [loc[k] if len(loc) > k else round(u*n) for k, u in enumerate(DRAFT[s])]
    return [0]+given[1:]+[n]


def part(c, k, u):
    """A frame inside cue k (from 0), at the fraction u of its length."""
    return c[k]+round(u*(c[k+1]-c[k]))


def spans(s):
    """Footage: (media, first frame, end frame, source second at the first frame, last usable second[, speed])."""
    c = starts(s)
    if s == "01":
        return [("bridge", 0, c[4], max(48.4, 55.2-(c[2]+8)/60), 56.9), ("bridge", c[5], c[7], 48.4, 54.2)]
    if s == "03":
        a = c[5]+10-round(PICKED*60)
        late = max(0, -a)/60
        a = max(0, a)
        return [("item", a, c[6], late, 8.), ("item", a, c[6], 12+late, 20.)]
    if s == "04":
        x = max(2.95, HITS[0]-(c[1]+10)/120)
        return [("item", 0, c[3], x, 7.15, .5), ("item", 0, c[3], x+12, 19.15, .5)]
    if s == "05":
        x = 64.38+(c[6]-c[5])/120
        return [("bridge", c[1], c[4], max(51.85, 57.15-(c[3]-c[1])/60), 61.05), ("bridge", c[4], c[5], 61.55, 64.4),
                ("bridge", c[5], c[6], 64.38, 66.2, .5), ("bridge", c[6], c[8], x, 69.4)]
    if s == "07":
        return [("bridge", part(c, 0, .38), c[1], 79.85, 80.66), ("bridge", c[4]-98, c[5], 80.66, 83.92)]
    if s == "08":
        m = part(c, 4, .55)
        return [("enter", c[2], c[4], 0., 3.5), ("cook", c[4], m, 17.95-(m-c[4])/60, 18.05), ("enter", m, c[5], 10.2, 12.9),
                ("enter", c[5], c[6], 12.95, 15.15)]
    if s == "09":
        a = max(c[3], c[5]-371)
        return [("enter", 0, c[1], 15.4, 19.9), ("snow", c[1], c[2], .5, 4.1),
                ("snow", c[2], c[3], max(3.4, 6.42-(c[3]-c[2])/60), 6.44), ("snow", a, c[7], 18.19-(c[5]-a)/60, 23.4)]   # the clock turns to 2 as "three" ends
    if s == "10":
        return [("coat", 0, c[2], max(4.85, 7.85-c[1]/60), 11.2), ("coat", c[2], c[3], 24.3, 27.1), ("snow", c[3], c[5], 21.3, 36.),
                ("snow", c[5], c[6], 37., 40.6)]
    if s == "14":
        return [("slime", c[1], c[6], max(23.45, 24.9-.5*(c[2]-c[1])/60), 27.8)]
    if s == "17":
        return [("bridge", 0, c[4], max(48.45, 55.2-(c[2]+6)/60), 56.9)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end, *speed = table[k]
    speed = speed[0] if speed else 1.
    b = min(b, a+round((end-x)*60/speed))
    return m, x+(max(a, min(b-1, i))-a)/60*speed, a <= i < b


def audio_windows(s):
    """Only the Zelda recordings carry sound; it is used at the same second as the picture."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m in ("enter", "cook", "coat", "snow") and not speed and b > a:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


# ---- pieces that several scenes share ------------------------------------------------------------------

def column(f, rows, y=351, step=74):
    """Words in the free column of side(): (text, colour, size, opacity)."""
    for j, (s, c, size, u) in enumerate(rows):
        if u > 0:
            chip(f, 1664, y+j*step, s, size, c, "c", u, 0.)


def plate(f, src, crop, y, h, edge, u=1.):
    """A small part of the recording, enlarged into the free column of side()."""
    if u <= 0:
        return
    box = (1434, y, 1894, y+h)
    keep = f.im.crop((box[0]-6, box[1]-6, box[2]+6, box[3]+6))
    f.im.paste(src.crop(crop).resize((460, h), Image.Resampling.BICUBIC), box[:2])
    frame_box(f, box, edge, 6, 4)
    if u < 1:
        now = f.im.crop((box[0]-6, box[1]-6, box[2]+6, box[3]+6))
        f.im.paste(Image.blend(keep, now, u), (box[0]-6, box[1]-6))


def cell(f, img, crop, box, edge=GRID, u=1.):
    """A part of a recording in a frame."""
    if u <= 0:
        return
    x, y, a, b = box
    keep = f.im.crop((x-4, y-4, a+4, b+4))
    pic(f, img, x, y, a-x, b-y, crop)
    frame_box(f, box, edge, 6, 4)
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop((x-4, y-4, a+4, b+4)), u), (x-4, y-4))


def rewind(f, i):
    for q in range(3):
        a = 74+84*q
        f.d.polygon([(a, 226), (a+56, 194), (a+56, 258)], fill=Y if (i//8+q) % 3 else WHITE)


def tint(f, points, color, u):
    """Fill an area with a see-through colour."""
    if u > 0:
        mask = Image.new("L", (1920, 1080), 0)
        ImageDraw.Draw(mask).polygon(points, fill=round(255*u))
        f.im.paste(Image.new("RGB", (1920, 1080), color), (0, 0), mask)


def way(f, y=700, gap=0., fall=0.):
    """The ground from where we are to where we want to be. gap opens a hole in the middle."""
    if gap <= 0:
        f.d.rectangle((110, y, 1810, y+20), fill="#3b5a50")
    else:
        for a, b in ((110, 780), (1140, 1810)):
            f.d.rectangle((a, y, b, y+20), fill="#3b5a50")
            f.d.polygon([(a, y+20), (b, y+20), (b-40 if a < 900 else b, y+110), (a if a < 900 else a+40, y+110)], fill="#22352f")
        plank_bridge(f, 782, 1140, y, (700, 1240), fall, posts=False)


def beat(i, start, period=46):
    return max(0., sin(2*pi*((i-start) % period)/period))**2


# ---- 01 · nobody is chasing us -----------------------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    if i < c[4]:
        m, t, _ = at("01", i, 0)
        f = wide(grab(m, t), HOOK, CELESTE)
        u, q = fade(i, c[1]+2, 10, c[3]), track(LAND, t)
        if q and u > 0:
            x, y = q
            traced(f, [(x+6, y-12), (min(1912, x+330), y-12)], u, G, 12)
            chip(f, min(1730, x+170), y-88, "저기가 땅", 48, G, "c", u)
        q = track(LAST, t)
        if q and i >= c[2]-8:
            ring(f, q[0], q[1]-4, 92, R, ramp(i, c[2]-8, 10), 10)
        if i >= c[3]:
            u, b = ramp(i, c[3], 10), beat(i, c[3])
            ring(f, *GIRL, 96+10*b, Y, u, 8)
            heart(f, GIRL[0]+150, GIRL[1]-170, 32*u*(1+.24*b))
            chip(f, GIRL[0]+204, GIRL[1]-154, "두근두근", 48, R, "l", u)
        return f.im
    if i < c[5]:
        steps = (55.6, 55.2, 54.6, 54., 53.4, 52.8, 52., 51.2, 50.4, 49.6, 49., 48.4)
        k = min(len(steps)-1, int((i-c[4])/((c[5]-c[4])*.9)*len(steps)))
        f = wide(grab("bridge", steps[k]), HOOK, CELESTE, "다리 앞으로 되감기")
        rewind(f, i)
        return f.im
    m, t, _ = at("01", i, 1)
    f = wide(grab(m, t), HOOK, CELESTE)
    u = ramp(i, c[5], 12)
    x = 430+10*sin(i*.2)
    if u > 0:
        shade(f, (x-125, 520, x+125, 800), .55*u)
        dashed(f, (x-125, 520, x+125, 800), R, 7)
        f.text(x, 660, "?", 150*u, R) if u > .3 else None
        chip(f, x, 462, "쫓아오는 적", 46, WHITE, "c", u)
    v = pop(i, c[6]+20, 14)
    if v > .1:
        chip(f, x, 660, "0명", 92*v, R, "c", 1., 1.)
    return f.im


# ---- 02 · why do we fight -----------------------------------------------------------------------------------

def s02(grab, i, n):
    c = starts("02")
    if i < c[1]:
        f = Frame("게임에는 왜 이렇게 싸울 일이 많을까?", "우리가 그린 그림")
        for j, (tone, col) in enumerate(((G, R), (Y, BLUE), (CREAM, PURPLE))):
            if i < 8+16*j:
                continue
            x, q = 340+620*j, .5-.5*cos(i*.13+j*1.7)
            panel(f, (x-280, 250, x+280, 740))
            f.d.line((x-230, 670, x+230, 670), fill=GRID, width=6)
            foe(f, x+140+16*q, 670-84*1.05, 1.05, col, i*.2+j)
            person(f, x-130, 670, 1.05, between("ready", "strike", q), 1, tone, "sword")
        return f.im
    f = Frame("왜 싸워?", "말로 풀어 본 그림")
    f.d.line((50, 850, 770, 850), fill=GRID, width=6)
    person(f, 225, 850, 1.2, "point" if i < c[4] else "think", 1, BLUE, hair="#6b3f2a")
    person(f, 585, 850, 1.2, "stand" if i < c[3] else "think", -1, G)
    turns = part(c, 2, .4), part(c, 3, .42)
    if c[1]+20 <= i < c[2]:
        bubble(f, (60, 230, 400, 370), (225, 500), ["뭐 해?"], 46)
    elif c[2] <= i < c[3]:
        bubble(f, (60, 230, 400, 370), (225, 500), ["왜 싸워?"], 46)
        if i >= turns[0]:
            bubble(f, (420, 230, 770, 370), (585, 500), ["더 좋은 무기!"], 44, Y)
    elif c[3] <= i < c[4]:
        bubble(f, (60, 230, 400, 370), (225, 500), ["그 무기는", "어디에 써?"], 42)
        if i >= turns[1]:
            bubble(f, (420, 230, 770, 370), (585, 500), ["더 센 적!"], 46, R)
    spot = ((1080, 320), (1650, 320), (1650, 690), (1080, 690))
    shown = (c[2]+2, turns[0]+8, turns[1]+8, c[4]+4)
    asked = ramp(i, c[5], 16)
    lines = ((spot[0][0]+120, 320, spot[1][0]-150, 320), (1650, 470, 1650, 555), (spot[2][0]-160, 690, spot[3][0]+150, 690),
             (1080, 545, 1080, 440))
    for k, (a, b, p, q) in enumerate(lines):
        begin = (turns[0], turns[1], c[4], c[4]+14)[k]
        traced(f, [(a, b), (p, q)], ramp(i, begin, 12), M, 11, True)
    size = [pop(i, s, 14) for s in shown]
    foe(f, *spot[0], .95*size[0], R, i*.2)
    blade(f, *spot[1], .8*size[1], .5)
    foe(f, *spot[2], 1.4*size[2], R, i*.2)
    blade(f, *spot[3], 1.2*size[3], .5)
    if c[4]+34 <= i:
        u = ((i-c[4]-34)/110) % 1*4
        k = min(3, int(u))
        a, b = spot[k], spot[(k+1) % 4]
        f.dot(mix(a[0], b[0], u-k), mix(a[1], b[1], u-k), Y, 17)
    if asked > 0:
        shade(f, (850, 160, 1900, 880), .72*asked)
        chip(f, 1365, 400, "?", 160, Y, "c", asked, 0.)
        chip(f, 1365, 528, "적이 실제로", 60, WHITE, "c", asked, 0.)
        chip(f, 1365, 604, "하는 일", 60, WHITE, "c", asked, 0.)
    elif i >= c[4]+30:
        f.text(1365, 505, "빙빙", 62, Y)
    return f.im


# ---- 03 and 04 · one order, two results ---------------------------------------------------------------------

TOPS = (168, 518)


def px(m):
    """Metres in the Unity test to a column of the enlarged rows."""
    return 40+(630+99*m)*1296/1100


def two_rows(f, grab, ta, tb):
    for y, t, c in zip(TOPS, (ta, tb), (R, G)):
        pic(f, grab("item", t), 40, y, 1296, 330, (330, 380, 1430, 660))
        frame_box(f, (40, y, 1336, y+330), c, 5, 4)


def s03(grab, i, n):
    c = starts("03")
    f = Frame("누가 물건을 집을까?", UNITY+"   ·   1배속")
    (_, ta, on), (_, tb, _) = at("03", i, 0), at("03", i, 1)
    two_rows(f, grab, ta, tb)
    first = spans("03")[0][1]
    u = fade(i, c[1]+4, 12, max(c[1]+60, first+50))
    for y in TOPS:
        if u > 0:
            ring(f, px(0), y+242, 48, Y, u, 7)
            traced(f, bow((px(-5)+30, y+74), (px(0)-14, y+186), 46), u, Y, 9, True)
        v = fade(i, c[2]+4, 10, c[3])
        chip(f, px(-5)-20, y+36, "앞으로 가!", 40, WHITE, "l", v, .85, M)
    chip(f, 1628, 508, "같은 명령", 50, WHITE, "c", fade(i, c[2]+16, 10, c[3]), 0.)
    v = ramp(i, c[3], 12)
    half = part(c, 3, .5)
    chip(f, 1628, 240, "적이 계속 쏜다", 46, R, "c", v, 0.)
    chip(f, 1628, 590, "적이 쏘지 않는다", 46, G, "c", ramp(i, half, 12), 0.)
    if i >= c[3]:
        ring(f, px(3), TOPS[0]+150, 128, R, ramp(i, c[3], 14)*(1 if i < half else 0), 7)
        ring(f, px(3), TOPS[1]+150, 128, G, ramp(i, half, 14)*(1 if i < c[4] else 0), 7)
        gone = clamp((ta-0)/8)*8
        chip(f, 1628, 508, f"출발하고 {gone:.1f}초", 40, M, "c", v, 0.)
    if c[4] <= i < c[5]+10:
        for y in TOPS:
            f.text(1628, y+190, "?", 130*max(.1, min(1., pop(i, c[4], 12))), Y)
    if i >= c[5]+10:
        w = ramp(i, c[5]+10, 10)
        cross(f, 1500, TOPS[0]+190, 34*w, R, 14)
        chip(f, 1565, TOPS[0]+190, "못 집었다", 50, R, "l", w, 0.)
        tick(f, 1500, TOPS[1]+190, 36, G, 14, w)
        chip(f, 1565, TOPS[1]+190, "집었다!", 54, G, "l", w, 0.)
        ring(f, px(-.4), TOPS[1]+170, 120, G, w, 8)
    return f.im


def s04(grab, i, n):
    c = starts("04")
    if i < c[5]:
        f = Frame("무엇이 달랐을까?", UNITY+"   ·   1/2배속" if i < c[3] else UNITY+"   ·   정지 화면")
        (_, ta, _), (_, tb, _) = at("04", i, 0), at("04", i, 1)
        two_rows(f, grab, ta, tb)
        x, z = track(WALK, ta)[0], track(FREE, tb)[0]
        hits = [h for h in HITS if ta >= h]
        if i < c[4]:
            for y, m, col in ((TOPS[0]+308, x, R), (TOPS[1]+308, z, G)):
                traced(f, [(px(-5), y), (px(m), y)], 1, col, 10, True)
        for h in hits:
            m = track(WALK, h)[0]
            if i < c[4]:
                f.dot(px(m), TOPS[0]+308, WHITE, 13)
            if ta < h+.75:
                chip(f, px(m), TOPS[0]+34, "멈춤!", 44, R, "c", 1., .9)
        chip(f, 1628, 240, "적이 계속 쏜다", 46, R, "c", 1., 0.)
        chip(f, 1628, 590, "적이 쏘지 않는다", 46, G, "c", 1., 0.)
        if i < c[4]:
            f.text(1628, 330, f"멈춘 횟수  {len(hits)}", 50, WHITE)
            if i >= c[2]:
                f.text(1628, 680, "멈춘 횟수  0", 50, WHITE)
                if tb-12 >= PICKED:
                    f.text(1628, 760, "집었다!", 54, G)
        if i >= c[3]:
            u = ramp(i, c[3]+4, 22)*(1-ramp(i, c[4], 10))
            if u > 0:
                traced(f, [(px(3), 176), (px(3), 842)], u, Y, 9)
                chip(f, px(3), 508, "같은 자리", 46, Y, "c", u, .95)
        if i >= c[4]:
            u = ramp(i, c[4]+4, 18)
            traced(f, [(px(3)-90, TOPS[0]+120), (px(x)+70, TOPS[0]+120)], u, R, 16, True)
            chip(f, 1628, 345, "길을 막았다", 58, R, "c", u, 0.)
            v = ramp(i, c[4]+30, 18)
            traced(f, [(px(-5)+30, TOPS[1]+60), (px(-.9), TOPS[1]+60)], v, G, 16, True)
            chip(f, 1628, 695, "길이 열렸다", 58, G, "c", v, 0.)
        return f.im
    f = Frame("적이 하는 일", "우리가 그린 그림")
    way(f)
    flag(f, 1600, 700, 1.7, G, i*.09)
    f.text(1650, 780, "가고 싶은 곳", 46, G)
    u = ramp(i, c[5], 46)
    x = mix(260, 640, u)
    person(f, x, 700, 1.35, gait(i/34) if u < 1 else "ready", 1, G)
    k = pop(i, c[5]+16, 16)
    foe(f, 960, 700-84*2.1*max(.01, k), 2.1*k, R, i*.12)
    if i >= c[6]:
        v = ramp(i, c[6]+2, 20)
        traced(f, bow((x+40, 380), (900, 330), 60), v, Y, 13, True)
        cross(f, 960, 300, 44*ramp(i, c[6]+20, 10), R, 18)
        chip(f, 960, 212, "막는다", 64, R, "c", ramp(i, c[6]+20, 10), 0.)
        for a in range(1130, 1500, 60):
            f.d.line((a, 480, a+30, 480), fill=GRID, width=8)
    return f.im


# ---- 05 · a bridge can do the same job ----------------------------------------------------------------------

def s05(grab, i, n):
    c = starts("05")
    if i < c[1]:
        f = Frame("꼭 적이어야 할까?", "우리가 그린 그림")
        swap = part(c, 0, .34)
        way(f, 700, ramp(i, swap, 1), ramp(i, swap, 46))
        flag(f, 1600, 700, 1.7, G, i*.09)
        f.text(1650, 780, "가고 싶은 곳", 46, G)
        person(f, 640, 700, 1.35, "ready" if i < swap+10 else between("ready", "back", ramp(i, swap+10, 20)), 1, G)
        k = 1-ramp(i, 6, max(10, swap-10))
        foe(f, 960, 700-84*2.1*max(.01, k), 2.1*k, R, i*.12)
        if i >= swap+34:
            v = ramp(i, swap+34, 12)
            chip(f, 960, 300, "그래도 못 간다", 60, R, "c", v, 0.)
            traced(f, bow((700, 400), (930, 380), 50), v, Y, 12, True)
        return f.im
    m, t, _ = at("05", i)
    slow = c[5] <= i < c[6]
    title = "다리도 똑같이 길을 막았습니다" if i < c[3] else "새가 알려 준 방법" if i < c[6] else "막혔던 길을 넘은 순간"
    f = wide(grab(m, t), title, CELESTE, "실제 플레이   ·   1/2배속" if slow else LIVE)
    if c[2] <= i < c[3]+6:
        end = c[3]+6
        x, y = track(LAND, max(54.35, t))
        u = fade(i, c[2]+2, 10, end)
        traced(f, [(x+6, y-12), (min(1912, x+330), y-12)], u, G, 12)
        chip(f, min(1720, x+180), y-88, "건너편", 50, G, "c", u)
        half = part(c, 2, .5)
        if i >= half:
            v = fade(i, half, 10, end)
            for a in range(780, 1390, 62):
                f.d.line((a, 792, a+34, 792), fill=R, width=round(12*v)) if v > .1 else None
            chip(f, 1085, 690, "발판 없음", 50, R, "c", v)
    if c[3] <= i < c[4]:
        q = track(BIRD, max(57.2, t))
        if q and t >= 57.2:
            ring(f, q[0], q[1], 74, Y, ramp(i, c[3], 10), 8)
            if t > 58.7:
                chip(f, 1500, 610, "새", 52, Y, "c", ramp(i, c[3]+94, 10))
    if c[4] <= i < c[5]:
        u = ramp(i, c[4], 10)
        frame_box(f, (1340, 466, 1648, 660), Y, 8, 6)
        traced(f, [(GIRL[0]+60, GIRL[1]-60), (GIRL[0]+190, GIRL[1]-190)], ramp(i, c[4]+6, 16), Y, 16, True)
        chip(f, 1494, 402, "대시   ·   Dash", 52, Y, "c", u)
    if i >= c[6]:
        u = fade(i, c[6]+10, 10)
        q = track(LAND, min(69., t))
        if t < 68.9:
            traced(f, [(q[0]+6, q[1]-6), (q[0]+300, q[1]-6)], u, G, 12)
        if i < c[7]:
            chip(f, 1540, 560, "도착!", 60, G, "c", u)
        else:
            v = ramp(i, c[7]+6, 12)
            chip(f, 1250, 640, "후우…", 62, G, "c", v)
            for k in range(3):
                a = ((i-c[7])/70+k/3) % 1
                puff(f, 1440-90*a-30*k, 690-60*a, (.22+.2*a)*v, "#cfe8e0")
    return f.im


# ---- 06 · the line of tension --------------------------------------------------------------------------------

RISE = [(170, 566), (330, 552), (360, 486), (500, 476), (530, 400), (670, 390), (700, 304), (840, 292), (960, 222)]
PEAK = [(960, 222), (1080, 210), (1255, 214)]
DROP = [(1255, 214), (1345, 536), (1430, 562), (1770, 566)]
FALLING, HANGING, LANDED = (300, 350, 1580, 1070), (640, 420, 1740, 1039), (980, 480, 1920, 1009)


def s06(grab, i, n):
    c = starts("06")
    f = Frame("마음을 선으로 그리면", "우리가 그린 선   ·   셀레스트 정지 화면")
    f.d.line((150, 580, 1800, 580), fill=GRID, width=5)
    v = ramp(i, c[4]+4, 16)
    tint(f, [(170, 578)]+RISE+PEAK+[(1255, 578)], R, .3*v)
    w = ramp(i, part(c, 4, .5), 16)
    tint(f, [(1255, 578)]+DROP+[(1770, 578)], G, .34*w)
    for k, (t, crop, x, name, begin) in enumerate(((54.35, FALLING, 190, "발판이 사라진다", c[1]), (56.4, HANGING, 870, "공중에 떴다", c[2]),
                                                  (65.15, LANDED, 1400, "땅에 닿았다", c[3]))):
        on = i >= begin
        u = ramp(i, 6+12*k, 14)
        img = grab("bridge", t)
        cell(f, img if on else dimmed(img, .42), crop, (x, 626, x+440, 873), (R, Y, G)[k] if on else GRID, u)
        chip(f, x+220, 846, name, 36, (R, Y, G)[k] if on else M, "c", u, .85)
    traced(f, RISE, ramp(i, c[1]+4, max(30, c[2]-c[1]-14)), R, 13)
    traced(f, PEAK, ramp(i, c[2]+2, max(24, part(c, 2, .7)-c[2])), Y, 13)
    traced(f, DROP, ramp(i, c[3]+8, 34), G, 13)
    for k, x in enumerate((345, 515, 685)):
        u = (i-c[1]-(c[2]-c[1])*(.2+.27*k))/26
        if 0 < u < 1:
            f.d.rounded_rectangle((x-30, 596+0*u, x+30, 612), radius=6, fill="#8a6a4a")
            chip(f, x, 250+80*(2-k), "앗", 40, WHITE, "c", 1-u, 0.)
    if i >= c[4]:
        chip(f, 420, 268, "긴장", 72, R, "c", v, 0.)
        chip(f, 420, 340, "Tension", 40, R, "c", v, 0.)
        chip(f, 1590, 330, "해소", 72, G, "c", w, 0.)
        chip(f, 1590, 402, "Release", 40, G, "c", w, 0.)
    if i >= c[5]:
        u = ramp(i, c[5]+2, 20)
        traced(f, [(1010, 570), (1010, 236)], u, WHITE, 11, True)
        traced(f, [(1205, 236), (1205, 570)], ramp(i, part(c, 5, .45), 14), WHITE, 11, True)
        chip(f, 1108, 400, "=", 90, WHITE, "c", ramp(i, part(c, 5, .45), 14), 0.)
    return f.im


# ---- 07 · now we know how to dash -----------------------------------------------------------------------------

def s07(grab, i, n):
    c = starts("07")
    if i < c[5]:
        first = part(c, 0, .38)
        if i < first:
            f = side(grab("bridge", 66.4), "땅에 닿은 다음", (), CELESTE, STILL)
            column(f, [("여기서 끝?", WHITE, 56, ramp(i, 10, 14))], 430)
            return f.im
        m, t, on = at("07", i, 0 if i < c[4]-98 else 1)
        f = side(grab(m, t), "이어지는 길", (), CELESTE, LIVE if on else STILL)
        u = fade(i, c[1]+2, 12, c[4]-98)
        for k, (a, b) in enumerate(SPIKES):
            v = min(u, ramp(i, c[1]+2+7*k, 14))
            traced(f, [(a[0]*S, a[1]*S-10), (b[0]*S, b[1]*S-10)], v, R, 11)
        w = fade(i, c[2], 12, c[4]-98)
        for k, (a, b) in enumerate(LEAPS):
            q = min(w, ramp(i, c[2]+9*k, 12))
            traced(f, [(a[0]*S, a[1]*S), (b[0]*S, b[1]*S)], q, Y, 10, True)
        column(f, [("가시", R, 58, ramp(i, c[1]+2, 12)*(1-ramp(i, c[3], 8))), ("먼 발판", Y, 58, ramp(i, c[2], 12)*(1-ramp(i, c[3], 8)))], 380, 110)
        v = ramp(i, c[3], 14)
        cell(f, grab("bridge", 64.62), (900, 560, 1700, 1000), (1434, 330, 1894, 583), G, v)
        chip(f, 1664, 640, "방금 배운 대시", 48, G, "c", v, 0.)
        if i >= c[4] and t > 82.68:
            chip(f, 1664, 730, "대시!", 74, Y, "c", ramp(i, c[4]+24, 8), 0.)
        return f.im
    f = Frame("배운 것이 늘고, 가는 곳이 넓어진다", CELESTE+"   ·   정지 화면")
    v = ramp(i, c[6], 14)
    cell(f, grab("bridge", 64.62), (900, 560, 1700, 1010), (90, 210, 890, 660), G)
    chip(f, 490, 730, "성장   ·   Growth", 62, G, "c", 1., 0.)
    chip(f, 490, 808, "할 줄 아는 게 는다", 44, WHITE, "c", ramp(i, c[5]+16, 12), 0.)
    if v > 0:
        traced(f, [(916, 435), (1000, 435)], v, WHITE, 13, True)
        cell(f, grab("bridge", 82.95), (1090, 30, 1890, 480), (1030, 210, 1830, 660), Y, v)
        chip(f, 1430, 730, "진행   ·   Progress", 62, Y, "c", v, 0.)
        chip(f, 1430, 808, "못 가던 곳까지 간다", 44, WHITE, "c", ramp(i, c[6]+16, 12), 0.)
    return f.im


# ---- 08 to 10 · the cold, the clock and the coat ------------------------------------------------------------------

TIMER, HEARTS = (328, 80, 443, 118), (78, 42, 183, 75)


def zelda(src, title, sub=LIVE):
    return side(src, title, (), ZELDA, sub)


def s08(grab, i, n):
    c = starts("08")
    if i < c[1]:
        f = Frame("적이 없는 긴장, 다른 게임에도 있을까?", "")
        cell(f, grab("bridge", 56.4), HANGING, (110, 240, 910, 690), G)
        chip(f, 510, 760, "무너지는 다리", 50, G, "c", 1., 0.)
        u = ramp(i, part(c, 0, .4), 12)
        dashed(f, (1010, 240, 1810, 690), Y if u > .5 else GRID, 7)
        f.text(1410, 465, "?", 190*max(.05, u), Y)
        chip(f, 1410, 760, "적 없이도 떨리는 곳", 50, Y, "c", u, 0.)
        return f.im
    if i < c[4]:
        m, t, on = at("08", i, 0)
        if i < c[2]:
            f = wide(grab("enter", 0.), "젤다의 전설   브레스 오브 더 와일드", "Archive 64 / NintendoBlackCrisis", STILL)
            return f.im
        f = zelda(grab(m, t), "눈 덮인 산", LIVE if on else STILL)
        u = fade(i, c[2]+20, 12, c[3])
        if u > 0:
            snowflake(f, 1664, 430, 104*u, turn=i*.012)
            chip(f, 1664, 600, "추위", 66, "#d7ecff", "c", u, 0.)
        if i >= c[3]:
            v = ramp(i, c[3], 10)
            frame_box(f, (1436*S, 140*S, 1866*S, 284*S), Y, 7, 6)
            late = ramp(i, part(c, 3, .35), 12)
            column(f, [("게임이 띄운 경고", Y, 46, v), ("기온이 위험할", WHITE, 42, v), ("만큼 낮다", WHITE, 42, v)], 300, 76)
            column(f, [("몸을 녹이지 않으면", WHITE, 42, late), ("곧 피해를 입는다", R, 46, late)], 556, 70)
        return f.im
    m, t, on = at("08", i)
    if i < c[5]:
        eating = m == "enter"
        f = zelda(grab(m, t), "먹고 버티기" if eating else "매운 고추 요리")
        if eating:
            column(f, [("먹는다", G, 60, 1.)], 430)
        else:
            snowflake(f, 1560, 430, 62, turn=.2)
            cross(f, 1560, 430, 56, R, 14)
            chip(f, 1640, 430, "추위", 54, WHITE, "l", 1., 0.)
        return f.im
    f = zelda(grab(m, t), "버틸 수 있는 시간")
    if t >= 13.1:
        u = ramp(i, c[5]+12, 10)
        frame_box(f, (326*S, 78*S, 446*S, 120*S), Y, 5, 4)
        plate(f, grab(m, t), TIMER, 330, 152, Y, u)
        chip(f, 1664, 560, "5분", 100, Y, "c", u, 0.)
    return f.im


def s09(grab, i, n):
    c = starts("09")
    m, t, on = at("09", i)
    src = grab(m, t)
    f = zelda(src, "남은 시간", LIVE if on else STILL)
    if m == "enter" or t < 20.85:
        hot = m == "snow" and t > 12
        frame_box(f, (326*S, 78*S, 446*S, 120*S), R if hot else Y, 5, 4)
        plate(f, src, TIMER, 290, 152, R if hot else Y, ramp(i, 4, 12))
    if c[2] <= i < c[3]:
        u = ramp(i, part(c, 2, .45), 10)
        chest = track(CHEST, max(5., min(6.45, t)))
        if t >= 5.:
            ring(f, chest[0]*S, chest[1]*S, 74, Y, u, 8)
        chip(f, 1664, 560, "보물 상자!", 62, Y, "c", u, 0.)
    elif c[3] <= i < c[4]:
        chip(f, 1664, 560, "10초부터 깜빡", 52, R, "c", ramp(i, c[3]+4, 10), 0.)
    elif c[4] <= i < c[5]:
        u = ramp(i, c[4]+4, 10)
        chip(f, 1664, 540, "쫓아오는 적", 46, WHITE, "c", u, 0.)
        chip(f, 1664, 640, "0", 110, R, "c", u, 0.)
    elif i >= c[6]:
        u = ramp(i, c[6]+4, 10)
        frame_box(f, (80*S, 42*S, 184*S, 76*S), G, 5, 4)
        plate(f, src, HEARTS, 500, 145, G, u)
        chip(f, 1664, 715, "체력은 그대로", 54, G, "c", ramp(i, part(c, 6, .4), 10), 0.)
        if t >= 20.85:
            dashed(f, (1434, 290, 1894, 442), GRID, 5)
            f.text(1664, 366, "0:00", 70, M)
    return f.im


def s10(grab, i, n):
    c = starts("10")
    m, t, on = at("10", i)
    src = grab(m, t)
    if i < c[2]:
        f = zelda(src, "상으로 받은 옷")
        if i < c[1]:
            column(f, [("노인의 말", M, 40, 1.), ("“포기하지 않은 상으로", WHITE, 42, 1.), ("이 옷을 받게”", WHITE, 42, 1.)], 370, 72)
        else:
            u = ramp(i, c[1]+4, 12)
            plate(f, src, (548, 342, 1372, 520), 330, 100, G, 0.)
            column(f, [("따뜻한 옷", G, 60, u), ("Warm Doublet", M, 38, u), ("추위를 막아 준다", WHITE, 46, ramp(i, c[1]+30, 12))], 390, 86)
        return f.im
    if i < c[3]:
        f = zelda(src, "갈아입기")
        column(f, [("시간 제한 없이", G, 50, ramp(i, c[2]+20, 12)), ("추위를 막는다", G, 50, ramp(i, c[2]+20, 12))], 410, 80)
        return f.im
    f = zelda(src, "시계가 없는 눈밭", LIVE if on else STILL)
    dashed(f, (1434, 290, 1894, 442), GRID, 5)
    f.text(1664, 366, "시간 제한 없음", 48, M)
    plate(f, src, HEARTS, 480, 145, G, 1.)
    if i >= c[5]:
        ice = track(ICE, max(37.2, min(40.6, t)))
        ring(f, ice[0]*S, ice[1]*S, ice[2]*S*1.12, Y, ramp(i, part(c, 5, .4), 16), 9)
        chip(f, 1664, 715, "얼음 발견", 56, Y, "c", ramp(i, part(c, 5, .5), 12), 0.)
    elif i >= c[4]:
        chip(f, 1664, 715, "마음 놓고 탐험", 52, G, "c", ramp(i, c[4]+6, 12), 0.)
    return f.im


# ---- 11 · the same four boxes ------------------------------------------------------------------------------------

BOXES = (("긴장", "Tension", R), ("해소", "Release", G), ("성장", "Growth", BLUE), ("진행", "Progress", Y))


def s11(grab, i, n):
    c = starts("11")
    f = Frame("두 게임, 같은 네 칸", "셀레스트   ·   브레스 오브 더 와일드   ·   정지 화면")
    top = (("bridge", 54.35, FALLING), ("bridge", 65.15, LANDED), ("bridge", 64.62, (840, 560, 1640, 1010)), ("bridge", 82.95, (1090, 30, 1890, 480)))
    low = (("snow", 18.1, (60, 30, 700, 390)), ("snow", 22.4, (60, 30, 700, 390)), ("coat", 9.4, (540, 330, 1380, 803)), ("snow", 39.5, (520, 50, 1480, 590)))
    f.text(118, 372, "셀레스트", 38, WHITE)
    f.text(118, 640, "젤다", 42, WHITE)
    begin = (c[1], c[2], c[3], c[4])
    for j, (name, en, col) in enumerate(BOXES):
        x = 232+418*j
        u = ramp(i, begin[j], 12)
        f.text(x+200, 184, name, 48, col if u > .5 else GRID)
        second = begin[j]+round(.45*((c+[n])[j+2]-begin[j]))
        for (m, t, crop), y, start in ((top[j], 256, begin[j]), (low[j], 524, second)):
            v = ramp(i, start, 12)
            if v < 1:
                dashed(f, (x, y, x+400, y+225), GRID, 4)
            cell(f, grab(m, t), crop, (x, y, x+400, y+225), col, v)
        chip(f, x+200, 224, en, 28, col, "c", u, 0.)
    if i >= c[5]:
        u = ramp(i, c[5]+6, 12)
        foe(f, 800, 826, .5*u, R, 0)
        chip(f, 868, 828, "나온 적", 50, WHITE, "l", u, 0.)
        chip(f, 1090, 828, "0", 78, R, "l", ramp(i, part(c, 5, .5), 10), 0.)
    return f.im


# ---- 12 · a foe we do not fight ------------------------------------------------------------------------------------

def stroking(i):
    q = 7*sin(i*.17)
    return 4, 0, -4, -2, 48+q, 54+q, -8, 4, 9


def bullets(f, i, box, k=1.):
    x0, y0, x1, y1 = box
    for j in range(9):
        t = ((i*1.15+j*37) % 190)/190
        y = y0+26+(j*61 % (y1-y0-52))
        x = x1-24-(x1-x0-48)*t if j % 2 else x0+24+(x1-x0-48)*t
        f.dot(x, y, WHITE, round(9*k))


def dodge(i, box):
    cx, cy = (box[0]+box[2])/2, (box[1]+box[3])/2
    return cx+.24*(box[2]-box[0])*sin(i*.061), cy+.22*(box[3]-box[1])*sin(i*.093+1)


def s12(grab, i, n):
    c = starts("12")
    if i < c[1]:
        f = Frame("적이 있는데 안 싸워도 된다면?", "우리가 그린 그림")
        f.d.line((260, 740, 1660, 740), fill=GRID, width=6)
        person(f, 560, 740, 1.55, "stand", 1, G)
        foe(f, 1360, 740-84*1.9, 1.9, R, i*.1)
        u = ramp(i, part(c, 0, .45), 14)
        blade(f, 960, 470, 1.5, .7)
        if u > 0:
            cross(f, 960, 470, 130*u, R, 22)
        return f.im
    if i < c[2]:
        f = Frame("언더테일   ·   Undertale", "공식 소개를 바탕으로 그린 그림")
        f.d.line((120, 700, 1800, 700), fill=GRID, width=6)
        flag(f, 1660, 700, 1.7, G, i*.09)
        f.text(1712, 776, "끝", 52, G)
        u = ramp(i, c[1]+4, c[2]-c[1]-10)
        x = mix(180, 1560, u)
        for k, a in enumerate((470, 790, 1110, 1400)):
            calm = x > a-70
            foe(f, a, 700-84*.95-(6*abs(sin(i*.12+k)) if calm else 0), .95, M if calm else R, i*.1)
            if calm:
                heart(f, a, 500-10*sin(i*.1+k), 17, G)
        person(f, x, 700, 1.15, gait(i/30), 1, G)
        f.text(560, 250, "쓰러뜨린 상대", 50, WHITE)
        f.text(860, 250, "0", 84, G)
        return f.im
    f = Frame("싸우지 않고 넘는 방법", "우리가 그린 그림")
    if i < c[3]:
        f.d.line((760, 770, 1840, 770), fill=GRID, width=6)
        u = ramp(i, c[2]+26, 14)
        dog(f, 1190, 770, 1.75, sin(i*.4)*u, 1, happy=u)
        person(f, 1190+1.75*78+1.85*66, 770, 1.85, stroking(i) if u > .4 else "stand", -1, G)
        for j, (name, on) in enumerate((("때리기", False), ("쓰다듬기", True), ("살려 주기", False))):
            y = 300+150*j
            lit = on and i >= c[2]+18
            panel(f, (120, y-54, 590, y+54), G if lit else DEEP, G if lit else GRID)
            f.text(355, y, name, 54, BG if lit else M)
        pointer(f, 520, mix(330, 470, ramp(i, c[2]+4, 14)), 1., clamp((i-c[2]-20)/14) if i < c[2]+36 else 0.)
        for k in range(3):
            if u > .9:
                heart(f, 1120+66*k, 480-((i*1.1+k*30) % 90), 17, R)
        return f.im
    box = (560, 250, 1360, 700)
    f.d.rounded_rectangle(box, radius=10, outline=WHITE, width=8)
    bullets(f, i, box, 1.25)
    x, y = dodge(i, box)
    late = i >= c[4]
    hurt = late and (i-c[4]) % 70 < 22
    heart(f, x, y, 24*(1+(.3*beat(i, c[5]) if i >= c[5] else 0)), "#ffd2ca" if hurt else R)
    dog(f, 290, 640, 1.1, sin(i*.3), 1, happy=1. if not late else 0.)
    f.text(290, 710, "공격하지 않는다", 40, G)
    f.text(1640, 300, "내 체력", 46, WHITE)
    left = 1. if not late else max(.18, 1-.28*(1+(i-c[4])//70))
    gauge(f, 1460, 340, 360, 40, left, R if left < .5 else G)
    if i < c[4]:
        chip(f, 960, 775, "나는 피하기만 한다", 52, WHITE, "c", ramp(i, c[3]+10, 12), 0.)
    elif i < c[5]:
        chip(f, 960, 775, "먼저 쓰러질 수도 있다", 52, R, "c", ramp(i, c[4]+10, 12), 0.)
    else:
        u, b = ramp(i, c[5], 12), beat(i, c[5])
        heart(f, 1640, 520, 62*u*(1+.2*b))
        chip(f, 1640, 730, "더 떨린다", 60, R, "c", u, 0.)
    return f.im


# ---- 13 · a voice on the radio -----------------------------------------------------------------------------------

def mine(f, level, turn, flash):
    d = f.d
    d.rectangle((0, 150, 1920, 900), fill="#1b2723")
    d.rectangle((0, 214, 1160, 500), fill="#0d1613")
    d.rectangle((1010, 214, 1160, 830), fill="#0d1613")
    d.rectangle((1010, 540, 1920, 830), fill="#0d1613")
    for a in range(60, 1000, 235):
        d.rectangle((a, 214, a+20, 500), fill="#6b4f39")
        d.rectangle((a-26, 214, a+46, 234), fill="#7f5c40")
    for a in range(1240, 1900, 235):
        d.rectangle((a, 540, a+20, 830), fill="#6b4f39")
        d.rectangle((a-26, 540, a+46, 560), fill="#7f5c40")
    for a in range(520, 830, 44):
        d.line((1040, a, 1100, a), fill="#a7774c", width=8)
    d.line((1040, 500, 1040, 830), fill="#a7774c", width=9)
    d.line((1100, 500, 1100, 830), fill="#a7774c", width=9)
    d.rectangle((0, 500, 1010, 516), fill="#3b5a50")
    d.rectangle((1160, 830, 1920, 846), fill="#3b5a50")
    if level > 0:
        top = round(830-level)
        tint(f, [(1010, top), (1920, top), (1920, 830), (1010, 830)], "#5fb3d6", .62)
        d.line((1010, top, 1920, top), fill="#c9edf5", width=6)
    d.rectangle((192, 300, 208, 420), fill="#5b6a64")
    valve(f, 200, 350, 52, turn, Y if flash else R)


def waves(f, x, y, i, face, c=Y):
    for k in range(3):
        u = ((i/44+k/3) % 1)
        r = 34+70*u
        a = (-40, 40) if face > 0 else (140, 220)
        f.d.arc((x-r, y-r, x+r, y+r), *a, fill=c, width=max(2, round(9*(1-u))))


def s13(grab, i, n):
    c = starts("13")
    f = Frame("이야기가 만드는 긴장", "상상으로 만든 예")
    spin = part(c, 4, .45)
    level = 66*ramp(i, c[1]-40, 70)
    if i >= spin:
        level = 66*(1-ramp(i, spin+16, 70))
    flash = c[3] <= i < c[4] and (i-c[3]) % 26 < 14
    mine(f, level, .9*ramp(i, spin, 60), flash)
    # we stand in the upper tunnel
    if i < c[1]:
        x, pose, face = mix(60, 640, ramp(i, 0, c[1]-4)), gait(i/34), 1
    elif i < c[4]:
        x, pose, face = 640, "think", 1 if i < c[3] else -1
    elif i < spin:
        u = ramp(i, c[4], spin-c[4])
        x, pose, face = mix(640, 292, u), gait(i/22, 46, 12), -1
    else:
        x, pose, face = 292, (4, 0, -4, -2, 84+16*sin(i*.35), 92+16*sin(i*.35), 70, 90, 6) if i < spin+66 else "stand", -1 if i < c[5] else 1
    person(f, x, 500, .92, pose, face, G)
    # the friend is below
    out = ramp(i, c[5], c[6]-c[5]-6)
    a = mix(1560, 1800, out)
    person(f, a, 830, .92, gait(i/30) if 0 < out < 1 else "think" if i < c[4] else "cheer" if c[4]+40 < i < c[5] else "stand",
           -1 if i < c[5] else 1, BLUE, hair="#6b3f2a")
    if c[1] <= i < c[3]:
        radio(f, x+74, 330, .56)
        radio(f, a-78, 650, .56)
        waves(f, a-78, 610, i, -1)
        waves(f, x+90, 300, i, 1)
        traced(f, bow((a-120, 600), (x+130, 300), 70), ramp(i, c[1]+4, 34), Y, 6)
    if c[2] <= i < c[3]:
        bubble(f, (1240, 246, 1800, 396), (a, 590), ["여기 물이", "무릎까지 찼어!"], 48)
        ring(f, a, 772, 74, R, ramp(i, c[2]+20, 14), 8)
    if c[3] <= i < c[4]:
        ring(f, 200, 350, 92, Y, ramp(i, c[3], 12), 9)
        bubble(f, (700, 246, 1080, 380), (680, 300), ["아까 그 손잡이!"], 42, Y)
    if spin+20 <= i < c[5]:
        traced(f, [(1420, 700), (1420, 800)], ramp(i, spin+20, 20), "#c9edf5", 11, True)
        chip(f, 1420, 650, "물이 빠진다", 46, "#c9edf5", "c", ramp(i, spin+20, 12), .8)
    if c[5] <= i < c[6]:
        chip(f, 1500, 606, "살았다!", 52, G, "c", ramp(i, c[5]+10, 12), .8)
    if i >= c[6]:
        u, v = ramp(i, c[6]+2, 12), ramp(i, part(c, 6, .5), 12)
        chip(f, 1450, 690, "길을 막은 것   물", 52, "#8fd0ea", "c", u, .85)
        chip(f, 610, 300, "발을 움직인 것   걱정", 52, Y, "c", v, .85)
    return f.im


# ---- 14 · two hundred short -----------------------------------------------------------------------------------------

def s14(grab, i, n):
    c = starts("14")
    if i < c[1]:
        f = Frame("모자란 돈도 길을 막는다", "우리가 그린 그림")
        way(f)
        flag(f, 1600, 700, 1.7, G, i*.09)
        f.text(1650, 780, "갖고 싶은 것", 46, G)
        x = mix(260, 620, ramp(i, 0, 46))
        person(f, x, 700, 1.35, gait(i/34) if i < 46 else "think", 1, G)
        lock(f, 960, 560, 1.9*pop(i, 12, 14), Y)
        for k in range(2):
            coin(f, 900+120*k, 330, 46*pop(i, 34+8*k, 12), i/90+k*.3)
        return f.im
    m, t, on = at("14", i)
    src = grab(m, t)
    f = side(src, "슬라임 랜처 2", (), SLIME, LIVE if on else STILL)
    if i >= c[2]:
        half = part(c, 2, .5)
        u, v = ramp(i, c[2]+2, 10), ramp(i, half, 10)
        if i < c[3] and u > 0:
            frame_box(f, (862*S, 574*S, 1362*S, 619*S), Y, 6, 5)
        ring(f, 1768*S, 126*S, 48, G, v*(1 if i < c[4] else 0), 6)
        if i < c[3]:
            column(f, [("값", M, 40, u), ("450", Y, 104, u), ("가진 돈", M, 40, v), ("250", G, 104, v)], 300, 112)
    if c[3] <= i < c[4]:
        u, v = ramp(i, c[3]+2, 10), ramp(i, part(c, 3, .5), 10)
        frame_box(f, (862*S, 529*S, 1362*S, 574*S), R, 6, 5)
        column(f, [("필요한 재료", M, 40, u), ("10개", Y, 92, u), ("가진 재료", M, 40, v), ("0개", R, 92, v)], 300, 112)
    if c[4] <= i < c[5]:
        k = 0 if i < part(c, 4, .5) else 1
        for j, name in enumerate(("돈 벌기", "재료 찾기")):
            y = 360+170*j
            panel(f, (1450, y-60, 1878, y+60), G if j == k else DEEP, G if j == k else GRID)
            f.text(1664, y, name, 54, BG if j == k else M)
        pointer(f, 1800, mix(380, 550, ramp(i, part(c, 4, .5), 12)), .9)
    if i >= c[5]:
        ring(f, 1580*S, 490*S, 165, Y, ramp(i, c[5], 14), 8)
        u = ramp(i, part(c, 5, .4), 12)
        column(f, [("그래서 할 일", G, 50, u), ("돈 200 더", WHITE, 54, u), ("재료 10개", WHITE, 54, ramp(i, part(c, 5, .6), 12))], 360, 100)
    return f.im


# ---- 15 · ore with nothing to buy --------------------------------------------------------------------------------------

def digging(i, period=44):
    u = (i % period)/period
    q = eased(u/.55) if u < .55 else eased((1-u)/.45)
    return between((10, 2, -12, -6, 150, 165, 120, 140, -8), (26, -6, -18, -24, 74, 66, 60, 60, 14), q), q


def lift(f, x, y, fixed, glow=0.):
    """A mine lift; fixed is the number of parts put back."""
    d = f.d
    for a in (x-150, x+150):
        d.rectangle((a-9, 190, a+9, 890), fill="#4c5a54")
    d.line((x, 190, x, y-250), fill=M, width=8)
    d.rectangle((x-132, y-250, x+132, y), fill="#13201c", outline=G if fixed >= 3 else R, width=9)
    d.rectangle((x-132, y-250, x+132, y-214), fill=G if fixed >= 3 else "#6d3a35")
    if glow > 0:
        shade(f, (x-122, y-204, x+122, y-10), .4*glow, Y)


def s15(grab, i, n):
    c = starts("15")
    f = Frame("쓸 데 없는 광석, 쓸 데 있는 광석", "상상으로 만든 예")
    d = f.d
    d.rectangle((0, 760, 1230, 890), fill="#26342f")
    d.polygon([(0, 190), (250, 190), (210, 330), (262, 470), (206, 600), (246, 760), (0, 760)], fill="#33453e")
    for a, b in ((90, 300), (150, 470), (70, 610)):
        ore(f, a, b, .62)
    goal = i >= c[3]
    have = 0
    if goal:
        have = 1 if i < part(c, 3, .5) else 2
        if i >= part(c, 4, .75):
            have = 3
    pose, q = digging(i)
    working = i < c[2] or goal and have < 3
    face = -1 if working or i < c[3] else 1
    person(f, 420, 760, 1.35, pose if working else "stand" if i < c[3] else "point", face, G)
    if working:
        pickaxe(f, 420-(40+58*q)*1.35, 760-(206-74*q)*1.35, 1.0, -.35-1.15*q)
    if not goal:
        count = min(24, 2+max(0, i-10)//9)
        for k in range(count):
            row = 0 if k < 8 else 1 if k < 15 else 2 if k < 21 else 3
            place = k-(0, 8, 15, 21)[row]
            ore(f, 660+82*place+41*row, 726-62*row, .56)
        if i >= c[1]:
            u = ramp(i, part(c, 1, .5), 12)
            dashed(f, (1400, 330, 1800, 640), Y if u > .5 else GRID, 7)
            chip(f, 1600, 400, "쓸 곳", 54, WHITE, "c", u, 0.)
            chip(f, 1600, 520, "없음", 90, R, "c", u, 0.)
        if i >= c[2]:
            bubble(f, (470, 250, 760, 370), (440, 420), ["하암…"], 52)
        return f.im
    ready = have >= 3
    x = 1540
    d.rectangle((1230, 760, 1390, 890), fill="#26342f")
    d.rectangle((1690, 760, 1920, 890), fill="#26342f")
    lift(f, x, 760, have, ramp(i, part(c, 4, .75), 14))
    for k in range(3):
        a, b = 800+170*k, 520
        dashed(f, (a-66, b-62, a+66, b+62), G if k < have else Y, 6)
        if k < have:
            ore(f, a, b+4, .8)
    f.text(970, 408, f"승강기 고치기   {have} / 3", 52, G if ready else WHITE)
    if not ready:
        chip(f, x, 600, "고장", 56, R, "c", 1., 0.)
        if i >= c[4]:
            ring(f, 1140, 520, 98, Y, ramp(i, c[4], 14), 8)
    else:
        chip(f, x, 600, "OK", 66, G, "c", 1., 0.)
    if i >= c[5]:
        u = ramp(i, c[5]+4, 16)
        shade(f, (1400, 772, 1680, 890), .5*u, "#f8d57e")
        chip(f, x, 830, "아래층 ?", 60, Y, "c", u, .75)
        traced(f, [(1760, 560), (1760, 800)], u, Y, 13, True)
    return f.im


# ---- 16 · whole or cut -------------------------------------------------------------------------------------------------

def valley(f, low):
    d = f.d
    d.rectangle((0, 150, 1920, 890), fill="#0e1a20")
    d.ellipse((1470, 200, 1610, 340), fill="#f3dca0")
    for a, b, w, c in ((160, 330, 520, "#1c2f35"), (640, 270, 640, "#21363d"), (1260, 380, 560, "#1c2f35"), (1700, 310, 480, "#21363d")):
        d.polygon([(a-w//2, low+130), (a, b), (a+w//2, low+130)], fill=c)
        d.polygon([(a-46, b+58), (a, b), (a+46, b+58), (a+16, b+44), (a-12, b+66)], fill="#d7e6ea")
    d.rectangle((0, low+118, 1920, 890), fill="#143844")
    for k in range(7):
        d.line((90+270*k, low+150+14*(k % 3), 210+270*k, low+150+14*(k % 3)), fill="#2b6474", width=6)


def s16(grab, i, n):
    c = starts("16")
    low = 700
    if i < c[4]:
        whole = i < c[2]
        f = Frame("이어진 다리" if whole else "딱 대시만큼 끊긴 다리", "우리가 그린 그림")
        valley(f, low)
        d = f.d
        gap = None if whole else (890, 1210)
        plank_bridge(f, 190, 1740, low, gap, ramp(i, c[2]+4, 40))
        for a, b in ((0, 190), (1740, 1920)):
            d.rectangle((a, low, b, 890), fill="#2f4a40")
            d.rectangle((a, low, b, low+18), fill="#58806f")
        tree(f, 80, low, 1.05)
        tree(f, 1850, low, 1.2)
        if whole:
            u = ramp(i, 0, c[2])
            x = mix(230, 1300, u)
            person(f, x, low, 1.02, gait(i/42, 26, 2), 1, G)
            if i >= c[1]:
                v = ramp(i, c[1]+6, 14)
                ring(f, 1540, 270, 104, Y, v, 7)
                chip(f, 1540, 416, "경치 구경", 52, Y, "c", v, .7)
            return f.im
        jump = part(c, 3, .3)
        if i < jump:
            x, y, pose = mix(620, 838, ramp(i, c[2]+10, 60)), low, gait(i/34) if i < c[2]+66 else "ready"
        else:
            u = clamp((i-jump)/34)
            x, y = mix(838, 1262, eased(u)), low-150*sin(pi*min(1., u))
            pose = "strike" if 0 < u < 1 else "cheer"
            if 0 < u < 1:
                for k in range(1, 6):
                    b = max(0., u-.07*k)
                    ring(f, mix(838, 1262, eased(b)), low-150*sin(pi*b)-130, 34-4*k, "#5fb3f0", 1., 6)
        person(f, x, y, 1.02, pose, 1, G)
        if i >= c[3]:
            v = ramp(i, c[3], 14)
            traced(f, [(1050, low+70), (900, low+70)], v, Y, 11, True)
            traced(f, [(1050, low+70), (1204, low+70)], v, Y, 11, True)
            chip(f, 1050, low+128, "대시 한 번", 50, Y, "c", v, .8)
        return f.im
    f = Frame("순서는 이렇게", "정하는 차례")
    for k, (head, lines, begin, col) in enumerate((("1", ("무엇을", "느끼게 할까?"), c[4], Y), ("2", ("무엇으로", "막을까?"), c[5], G))):
        u = ramp(i, begin, 12)
        x = 480+960*k
        on = u > .5
        panel(f, (x-370, 240, x+370, 760), DEEP, col if on else GRID, 8)
        f.text(x-300, 306, head, 72, col if on else GRID)
        for j, line in enumerate(lines):
            f.text(x, 380+84*j, line, 66, WHITE if on else GRID)
        if on and k == 0:
            heart(f, x-165, 584, 29*(1+.16*beat(i, c[4])))
            f.text(x-165, 706, "떨림", 44, R)
            tree(f, x+165, 662, .72)
            f.text(x+165, 706, "느긋함", 44, G)
        elif on:
            foe(f, x-230, 606, .7, R, i*.1)
            snowflake(f, x, 600, 58, turn=i*.01)
            plank_bridge(f, x+108, x+352, 600, (x+186, x+274), 1., posts=False)
            for a, name in ((-230, "적"), (0, "추위"), (230, "끊긴 길")):
                f.text(x+a, 706, name, 42, WHITE)
    traced(f, [(870, 500), (1050, 500)], ramp(i, c[5]-10, 14), WHITE, 14, True)
    return f.im


# ---- 17 · the answer ------------------------------------------------------------------------------------------------------

def s17(grab, i, n):
    c = starts("17")
    m, t, on = at("17", i, 0)
    f = wide(grab(m, t), HOOK, CELESTE, LIVE if on else STILL)
    u, q = fade(i, c[1]+2, 10, None if i < c[3] else c[3]+8), track(LAND, max(54.35, t))
    if i < c[3]+8 and t >= 54.35 and u > 0:
        traced(f, [(q[0]+6, q[1]-12), (min(1912, q[0]+330), q[1]-12)], u, G, 12)
        chip(f, min(1700, q[0]+190), q[1]-88, "가고 싶은 곳", 48, G, "c", u)
    if i >= c[2]+26:
        v = fade(i, c[2]+26, 12, None if i < c[3] else c[3]+8)
        if v > .1:
            for a in range(780, 1390, 62):
                f.d.line((a, 792, a+34, 792), fill=R, width=round(12*v))
            chip(f, 1085, 690, "끊어진 길", 50, R, "c", v)
    if i >= c[3]:
        shade(f, (0, 190, 1920, 620), .8*ramp(i, c[3], 12))
        chip(f, 960, 262, "길을 막는 여러 방법", 54, Y, "c", ramp(i, c[3], 12), 0.)
        for k, name in enumerate(("적", "끊어진 다리", "추위와 시계", "물", "모자란 돈")):
            v = pop(i, c[3]+10+11*k, 14)
            if v <= 0:
                continue
            x, y = 250+355*k, 430
            panel(f, (x-155, y-108, x+155, y+168), DEEP, R if k == 0 else G)
            if k == 0:
                foe(f, x, y, .9*v, R, i*.1)
            elif k == 1:
                plank_bridge(f, x-140, x+146, y, (x-50, x+50), .4+.1*sin(i*.05), posts=False)
            elif k == 2:
                snowflake(f, x-58, y, 54*v, turn=i*.01)
                clock(f, x+66, y, 50*v, .8)
            elif k == 3:
                f.d.rounded_rectangle((x-120, y+4+8*sin(i*.08), x+120, y+62), radius=8, fill="#5fb3d6")
                valve(f, x, y-34, 42*v, i/240, Y)
            else:
                lock(f, x-52, y+8, .72*v, Y)
                coin(f, x+66, y+12, 46*v, i/90)
            f.text(x, y+126, name, 42, R if k == 0 else WHITE)
    return f.im


# ---- 18 · three questions ------------------------------------------------------------------------------------------------------

def s18(grab, i, n):
    c = starts("18")
    f = Frame("적을 넣기 전에", "처음에 본 다리와 눈 덮인 산")
    rows = ((("어디로", "가고 싶게 할까?"), G), (("무엇이", "그 길을 막을까?"), R), (("넘고 나면 무엇이", "달라질까?"), Y))
    shots = ((("bridge", 56.4, (1270, 430, 1910, 790)),), (("bridge", 56.4, (780, 560, 1420, 920)), ("enter", 3.4, (1290, 60, 1900, 403))),
             (("bridge", 82.95, (1130, 20, 1890, 447)),))
    late = c[3]+110
    for k, ((lines, col), pics) in enumerate(zip(rows, shots)):
        x = 334+626*k
        u = ramp(i, c[k+1], 12)
        box = (x-290, 200, x+290, 526)
        if u <= 0:
            dashed(f, box, GRID, 5)
            f.text(x, 363, str(k+1), 110, GRID)
        else:
            shot = pics[(max(0, i-c[k+1])//130) % len(pics)]
            cell(f, grab(shot[0], shot[1]), shot[2], box, col, u)
            for j, line in enumerate(lines):
                chip(f, x, 604+72*j, line, 54, col if j == 0 else WHITE, "c", u, 0.)
        if k < 2:
            traced(f, [(x+294, 363), (x+330, 363)], ramp(i, c[k+2]-6, 10), WHITE, 10, True)
    if i >= late:
        k = ((i-late)//46) % 3
        x = 334+626*k
        f.d.rounded_rectangle((x-300, 190, x+300, 730), radius=18, outline=rows[k][1], width=8)
    return f.im


SCENES = {f"{n:02}": fn for n, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                s16, s17, s18), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
