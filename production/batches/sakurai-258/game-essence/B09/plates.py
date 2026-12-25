"""GE09 · A reward is the scene that comes after it is used.

Super Mario Odyssey, Vampire Survivors, Cuphead, Dead Cells and Splatoon 3 play at their own speed unless the picture says
otherwise. Marks follow positions read from the recordings in 1920x1080 pixels. The door that needs a key is our own Unity
recording. The coins on the road, the order of making, the dark cave and the stuffed bag are our own drawings.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, PURPLE, R, WHITE, Y, Frame, backpack, between, blade, bow, bubble, burst, cave,
                 chest, chip, clamp, coin, dashed, dimmed, eased, firefly, foe, frame_box, gait, gauge, glow, hammer, heart, key,
                 lantern, lock, mix, moon, ore, panel, person, pic, pop, potion, puff, ramp, ring, shade, shield, side, smooth, stall,
                 tick, traced, tree, wide)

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
MARIO = "슈퍼 마리오 오디세이   ·   Fox - No Copyright Gameplay   ·   Nintendo"
VAMPIRE = "뱀파이어 서바이버즈   ·   The Game Archivist"
CUP = "컵헤드   ·   LongplayArchive"
CELLS = "데드 셀   ·   Marrevca"
SALMON = "스플래툰 3   ·   Squid, Kid, Salmonid"
UNITY = "직접 만든 Unity 실험"
DRAWN = "우리가 그린 그림"
LIVE = "실제 플레이   ·   1배속"
STILL = "실제 플레이   ·   정지 화면"
S = 1408/1920                         # recording pixels to the picture that side() draws

# ---- measured in the recordings ----------------------------------------------------------------------
COINS = (60, 48, 262, 130)            # the coin counter in Odyssey
SLOTS = (62, 140, 214, 196)           # the row of empty circles under it
MOON = ((1725., 305, 317), (1725.2, 576, 296), (1725.4, 764, 255), (1725.6, 918, 192), (1725.8, 1052, 230), (1726., 1127, 271),
        (1726.2, 1215, 292), (1726.4, 1240, 326), (1726.6, 1210, 376), (1726.8, 1119, 405), (1726.95, 1043, 417))
CLIFF = ((1701.85, 690, 60), (1702., 726, 167), (1702.1, 793, 238), (1702.2, 868, 267), (1702.3, 947, 275), (1702.4, 1027, 271),
         (1702.5, 1048, 263), (1702.6, 1045, 245), (1702.7, 1024, 229), (1702.8, 987, 213), (1702.9, 939, 192), (1703., 880, 171))
SHIP = ((900, 780), (826, 215), (870, 130), (1010, 82), (1200, 72), (1380, 110), (1478, 215), (1412, 780))
CUPCOIN = ((17.8, 1734, 505), (18.4, 1384, 511), (18.95, 1285, 511), (19.08, 1270, 511))
SIGN = (1026, 238, 1526, 386)
GOLD = (1340, 990, 1720, 1066)
PRICE = (940, 866, 1072, 934)
COUNTER = (230, 95, 430, 155)
EGGS = ((0, 9), (60.85, 10), (61.15, 11), (61.8, 12), (62.42, 14), (63.32, 15), (64.5, 16), (64.9, 17), (65.2, 18), (65.62, 19),
        (69.6, 20))
BAR = ((23.5, .762), (28.5, .807), (30.5, .853), (33., .855), (34.5, .9), (35.5, .991), (36.35, .995))
GEMS = (
    ((31.23, 961, 130), (31.43, 961, 178), (31.63, 961, 226), (31.8, 961, 264), (31.9, 962, 286), (32.03, 961, 323)),
    ((31.47, 876, 128), (31.67, 876, 174), (31.87, 876, 220), (32.07, 876, 269), (32.17, 876, 293), (32.27, 866, 312),
     (32.37, 842, 316), (32.47, 814, 318), (32.57, 796, 335), (32.67, 774, 345), (32.77, 748, 347), (32.87, 750, 344),
     (32.97, 750, 358), (33.07, 751, 383), (33.13, 764, 396)),
    ((32.37, 924, 356), (32.47, 889, 314), (32.57, 866, 312), (32.67, 844, 325), (32.77, 835, 351), (32.9, 879, 408),
     (32.97, 906, 462)),
    ((33.5, 795, 470), (33.6, 778, 476), (33.7, 757, 469), (33.8, 749, 448), (33.9, 749, 424), (34., 764, 406), (34.1, 783, 388),
     (34.2, 802, 372), (34.3, 802, 372), (34.4, 820, 372), (34.5, 844, 365), (34.6, 852, 338), (34.7, 853, 325), (34.8, 868, 327),
     (34.9, 895, 328), (35., 922, 327), (35.1, 948, 327), (35.2, 976, 326), (35.3, 994, 342), (35.4, 1014, 353), (35.5, 1041, 356),
     (35.6, 1060, 372), (35.7, 1062, 394), (35.8, 1057, 414)),
    ((34.17, 693, 232), (34.27, 698, 224), (34.37, 709, 224), (34.47, 732, 221), (34.57, 745, 202), (34.67, 745, 178),
     (34.77, 754, 179), (34.87, 780, 178), (35.17, 860, 179), (35.27, 886, 188), (35.37, 904, 204), (35.47, 930, 204),
     (35.57, 947, 216), (35.67, 959, 238), (35.77, 959, 260), (35.87, 940, 277)))
NEAR, FAR = (480, 160, 1440, 700), (0, 0, 1920, 1080)
ROOM = (324, 318, 810, 770)           # the left room in the Unity recording, without the words under it


def track(table, t):
    if not table[0][0] <= t <= table[-1][0]:
        return None
    for a, b in zip(table, table[1:]):
        if t <= b[0]:
            u = (t-a[0])/(b[0]-a[0])
            return tuple(mix(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(table[-1][1:])


def eggs(t):
    return [n for a, n in EGGS if a <= t][-1]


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
        return [("ship", 0, c[6], max(1720.05, 1727.2-(c[2]+54)/60), 1729.9)]
    if s == "03":
        return [("vampire", c[1], c[6], max(23.6, 36.62-(c[4]-c[1])/60), 42.2)]
    if s == "04":
        m = part(c, 3, .5)
        return [("gate", c[1], c[2], .1, 2.5), ("gate", c[2], c[3], max(2.5, 5.4-(c[3]-c[2])/60), 5.4),
                ("gate", c[3], m, 5.5, 6.7), ("gate", m, c[5], 9.95, 13.4), ("gate", c[6], c[7], 19.15, 22.7)]
    if s == "05":
        x = max(1288.1, 1295.2-(c[2]-c[1])/60)
        return [("ship", c[1], c[2], x, 1295.3), ("ship", c[2], c[3], 1303.15, 1305.4),
                ("ship", c[3], c[4], 1306.85, 1310.6), ("ship", c[4], c[5], 1316.86, 1317.42), ("ship", c[6], c[7], 1317.46, 1326.4)]
    if s == "06":
        a, b = part(c, 0, .4), part(c, 1, .36)
        return [("ship", 0, a, max(1619.1, 1621.95-a/60), 1622.2), ("ship", a, c[1], 1644.3, 1650.2),
                ("ship", c[1], b, 1683.75, 1685.), ("ship", b, c[2], 1686.15, 1688.), ("ship", c[2], c[3], 1689.35, 1692.),
                ("ship", c[3], c[4], 1696., 1697.3), ("ship", c[4], c[5], 1701.6, 1703.), ("ship", c[5], c[6], 1726.6, 1730.3)]
    if s == "07":
        return [("ship", 0, c[1], 1740., 1742.4), ("ship", c[1], c[2], 1743.6, 1747.3), ("ship", c[2], c[4], 1756.55, 1763.4),
                ("ship", c[4], c[5], 1841.6, 1848.4), ("ship", c[5], c[6], 1976., 1978.5), ("ship", c[6], c[7], 1978.7, 1981.5)]
    if s == "09":
        return [("cup", 0, c[4], 16.6, 18.95), ("cup", c[4], c[5], 18.95, 21.2)]
    if s == "10":
        m = part(c, 3, .5)
        return [("cells", 0, c[2], max(6.05, 17.-part(c, 1, .5)/60), 18.35), ("cells", c[2], c[3], 34.9, 36.5),
                ("cells", c[3], m, 38.6, 40.1), ("cells", m, c[6], 41.9, 43.2)]
    if s == "11":
        a = min(c[1]-40, 78)
        return [("cells", 0, a, 45.4, 46.75), ("cells", a, c[4], 54.1-(c[1]+84-a)/60, 59.5)]
    if s == "15":
        return [("salmon", 0, c[3], max(48.1, 60.75-c[3]/60), 60.78),
                ("salmon", c[3], c[4], 60.78, 65.75, min(1.9, max(1., 4.9/((c[4]-c[3])/60)))),
                ("salmon", c[4], c[5], 65.75, 69.2), ("salmon", c[5], c[6], 69.05, 71.6)]
    if s == "16":
        m = part(c, 4, .34)
        return [("cells", c[3], m, max(24.35, 27.36-.56*(c[4]-c[3])/60), 27.36), ("cells", m, c[5], 27.4, 31.55)]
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
    """The recordings' own sound, at the same second as the picture. Very short cuts stay silent."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m != "gate" and (not speed or speed[0] == 1.) and b-a >= 108:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


def beat(i, start, period=46):
    return max(0., sin(2*pi*((i-start) % period)/period))**2


# ---- pieces that several scenes share ------------------------------------------------------------------

def full(src, by, sub=""):
    """A recording that fills the picture without a title band, so that its own counters stay readable."""
    f = Frame("", "")
    f.im.paste(src if src.size == (1920, 1080) else src.resize((1920, 1080), Image.Resampling.BILINEAR), (0, 0))
    words = by+("   ·   "+sub if sub else "")
    chip(f, 1908, 28, words, 25, WHITE, "r", 1., .62)
    return f


def cell(f, img, crop, box, edge=GRID, u=1.):
    """A part of a recording in a frame."""
    if u <= 0:
        return
    x, y, a, b = (round(q) for q in box)
    keep = f.im.crop((x-4, y-4, a+4, b+4))
    pic(f, img, x, y, a-x, b-y, crop)
    frame_box(f, (x, y, a, b), edge, 6, 4)
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop((x-4, y-4, a+4, b+4)), u), (x-4, y-4))


def inset(f, img, crop, cx, y, w, edge=Y, u=1.):
    """A small part of the recording, enlarged; its height follows from its width."""
    h = w*(crop[3]-crop[1])/(crop[2]-crop[0])
    cell(f, img, crop, (cx-w/2, y, cx+w/2, y+h), edge, u)
    return y+h


def column(f, rows, y=351, step=74):
    """Words in the free column of side(): (text, colour, size, opacity)."""
    for j, (s, c, size, u) in enumerate(rows):
        if u > 0:
            chip(f, 1664, y+j*step, s, size, c, "c", u, 0.)


def slots(f, x, y, have, r=30, gap=90, blink=0., u=1.):
    """The five places for a moon. have may be a fraction while one is being filled."""
    if u <= .02:
        return
    for k in range(5):
        a = x+(k-2)*gap
        on = clamp(have-k)
        for q in range(12):
            if on < 1:
                b = q*pi/6
                f.dot(a+(r+7)*cos(b), y+(r+7)*sin(b), Y if blink and k == int(have) else M, 3+3*(blink if k == int(have) else 0))
        if on > .02:
            moon(f, a, y, r*on, Y)


@smooth(-1.05, -1.25, 1.05, 1.25)
def gem(f, x, y, r):
    """A blue crystal, drawn by us."""
    p = lambda *v: [(x+a*r, y+b*r) for a, b in v]
    f.d.polygon(p((-.6, -.9), (.6, -.9), (.92, -.35), (.92, .4), (.5, 1.1), (-.5, 1.1), (-.92, .4), (-.92, -.35)), fill="#2f86c9")
    f.d.polygon(p((-.6, -.9), (0, -.3), (0, 1.1), (-.5, 1.1), (-.92, .4), (-.92, -.35)), fill="#5cc4ee")
    f.d.polygon(p((-.6, -.9), (.6, -.9), (0, -.3)), fill="#bfeaff")


def road(f, y=560, low=800):
    for a, k in ((150, 1.), (420, .78), (760, 1.12), (1130, .86), (1480, 1.06), (1790, .9)):
        tree(f, a, y+4, k, "#1f4a3d", "#4a3728")
    f.d.rectangle((60, y, 1860, low), fill="#1c2d27")
    f.d.rectangle((60, y, 1860, y+8), fill="#3b5a50")
    f.d.rectangle((60, low-8, 1860, low), fill="#3b5a50")


CROWD = ((G, None, 0, 9.), (BLUE, "#6b3f2a", 46, 9.6), (Y, "#c9a15a", 104, 8.8))


def passers(f, i, start, y=790, k=1.12, every=0):
    """Three people who walk by without looking."""
    for j, (tone, hair, late, speed) in enumerate(CROWD):
        q = i-start-late
        if every:
            q = q % every if q >= 0 else q
        x = -150+speed*q
        if -150 < x < 2080:
            person(f, x, y, k, gait(q/32+j*.3), 1, tone, **({"hair": hair} if hair else {}))


# ---- 01 · one moon beats all those coins -----------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    m, t, on = at("01", i)
    src = grab(m, t)
    f = full(src, MARIO, "" if on else "정지 화면")
    u = fade(i, 8, 12, c[1]+24)
    if u > 0:
        y = inset(f, src, COINS, 392, 40, 640, Y, u)
        if t >= 1722.8:
            chip(f, 392, y+62, "동전 272개", 62, Y, "c", u)
    q = track(MOON, t)
    if q and i < c[4]:
        a = spans("01")[0]
        v = ramp(i, (1725.05-a[3])*60, 10)
        ring(f, q[0], q[1], 84, Y, v, 10)
        w = ramp(i, c[2]-6, 8)
        chip(f, q[0], q[1]-140, "달 하나", 60, Y, "c", w)
    if i >= c[4]:
        u = ramp(i, c[4], 12)
        inset(f, grab("ship", 1726.4), COINS, 392, 40, 640, Y, u)
        chip(f, 392, 362, "동전 272개", 62, WHITE, "c", u)
        v = ramp(i, c[5], 10)
        if v > 0:
            ring(f, 960, 292, 158+8*beat(i, c[5]), Y, v, 11)
            chip(f, 1150, 292, "달 1개", 62, Y, "l", v)
            chip(f, 1600, 300, "?", 230*max(.1, min(1.08, pop(i, c[5]+14, 14))), Y, "c", 1., .5)
    return f.im


# ---- 02 · twice the coins ----------------------------------------------------------------------------------

def coin_road(f, i, twice, shown=0):
    """Coins on the far side of a road; a second row appears at the frame twice."""
    road(f)
    for k in range(9):
        r = 40*pop(i, shown+7*k, 12)
        if r > 1:
            coin(f, 176+196*k, 612, r, i/130+k*.21)
        r = 40*pop(i, twice+5*k, 12) if twice is not None else 0
        if r > 1:
            coin(f, 176+196*k, 512, r, i/130+k*.21+.1)


def s02(grab, i, n):
    c = starts("02")
    if i < c[3]:
        f = Frame("동전을 두 배로 놓으면?", DRAWN)
        coin_road(f, i, c[2]+8, 6)
        passers(f, i, c[1]-26)
        if i >= c[1]:
            u = fade(i, c[1]+20, 12, c[2]+4)
            chip(f, 960, 232, "그냥 지나간다", 66, R, "c", u, 0.)
        if i >= c[2]:
            chip(f, 960, 232, "× 2", 110, Y, "c", ramp(i, c[2]+8, 12), 0.)
        return f.im
    if i < c[5]:
        f = Frame("커진 것과 그대로인 것", DRAWN)
        u = ramp(i, c[4], 14)
        v = ramp(i, c[3]+8, 46)
        for j, (name, x, many) in enumerate((("처음", 490, 80), ("두 배로 놓은 뒤", 1430, 160))):
            panel(f, (x-390, 196, x+390, 846), DEEP, GRID)
            f.text(x, 250, name, 48, M)
            for k in range(8 if j else 4):
                grown = 1. if k < 4 else pop(i, c[3]+8+6*(k-4), 12)
                if grown > 0:
                    coin(f, x-270+(k % 4)*66, 372+72*(k//4)-(0 if j else -36), 32*grown, i/140+k*.17)
            f.text(x+170, 408, str(round(mix(80, many, v))), 124, Y)
            if u > 0:
                f.d.line((x-330, 516, x+330, 516), fill=GRID, width=4)
                chip(f, x-360, 566, "할 수 있는 일", 48, WHITE, "l", u, 0.)
                person(f, x-150, 790, .62, gait(i/30, 46, 12), 1, G)
                hop = abs(sin(i*.09))
                person(f, x+130, 790-54*hop, .62, between("ready", "cheer", hop), 1, G)
                chip(f, x-150, 820, "달리기", 38, M, "c", u, 0.)
                chip(f, x+130, 820, "뛰기", 38, M, "c", u, 0.)
        w = ramp(i, part(c, 4, .45), 14)
        if w > 0:
            chip(f, 960, 690, "=", 130, R, "c", w, 0.)
            chip(f, 960, 600, "똑같다", 50, R, "c", w, 0.)
        return f.im
    f = Frame("보상   ·   Reward", DRAWN)
    half = part(c, 5, .46)
    u, v = ramp(i, c[5], 12), ramp(i, half, 14)
    panel(f, (100, 230, 900, 800), DEEP, GRID)
    for k in range(10):
        coin(f, 260+120*(k % 5), 390+130*(k//5), 48*pop(i, c[5]+3*k, 12), i/140+k*.13)
    chip(f, 500, 700, "얼마나 주느냐", 62, M if v > .5 else WHITE, "c", u, 0.)
    if v > .02:
        shade(f, (108, 238, 892, 640), .55*v, DEEP)
    panel(f, (1020, 230, 1820, 800), DEEP, G if v > .5 else GRID, 9 if v > .5 else 5)
    lock(f, 1240, 440, 1.7, M, 0.)
    traced(f, [(1370, 460), (1470, 460)], v, WHITE, 13, True)
    if v > .3:
        glow(f, 1610, 440, 210, Y, .5*v)
        lock(f, 1610, 440, 1.7, G, ramp(i, half+10, 20))
    chip(f, 1420, 700, "받고 나서 달라지는 것", 62, G, "c", v, 0.)
    return f.im


# ---- 03 · gem, bar, new power --------------------------------------------------------------------------------

STEPS = ("적을 쓰러뜨린다", "파란 보석", "막대가 찬다", "새 능력 하나")


def s03(grab, i, n):
    c = starts("03")
    if i < c[1]:
        f = Frame("다른 게임은 무엇을 줄까?", DRAWN)
        for k, name in enumerate(("보석", "열쇠", "달")):
            x, u = 420+540*k, pop(i, 8+20*k, 14)
            panel(f, (x-220, 270, x+220, 710), DEEP, (BLUE, Y, Y)[k] if u > 0 else GRID)
            if u <= 0:
                f.text(x, 490, "?", 150, GRID)
            elif k == 0:
                gem(f, x, 480, 112*u)
            elif k == 1:
                key(f, x-6, 480, 1.9*u, Y)
            else:
                moon(f, x+14, 490, 116*u, Y)
            chip(f, x, 780, name, 58, WHITE, "c", ramp(i, 14+20*k, 12), 0.)
        return f.im
    m, t, on = at("03", i)
    src = grab(m, t)
    u = 1-ramp(i, c[3]-26, 26)
    crop = tuple(mix(b, a, u) for a, b in zip(NEAR, FAR))
    f = side(src, "뱀파이어 서바이버즈", (), VAMPIRE, LIVE if on else STILL, crop)
    place = lambda x, y: ((x-crop[0])/(crop[2]-crop[0])*1408, (y-crop[1])/(crop[3]-crop[1])*792)
    if i >= c[2]-4 and i < c[4]:
        v = ramp(i, c[2]-4, 10)
        for table in GEMS:
            q = track(table, t)
            if q:
                x, y = place(*q)
                if 30 < x < 1378 and 30 < y < 760:
                    ring(f, x, y, mix(28, 38, u), Y, v*ramp(t, table[0][0], .16), 6)
    if c[3] <= i < c[4]:
        v = ramp(i, c[3], 12)
        frame_box(f, (3, 1, 1405, 25), Y, 6, 4)
        chip(f, 704, 78, "경험치   ·   Experience", 50, Y, "c", v, .94)
    if c[4] <= i:
        frame_box(f, (605*S, 113*S, 1315*S, 968*S), Y, 8, 6)
    if i < c[5]:
        now = 0 if i < c[2] else 1 if i < c[3] else 2 if i < c[4] else 3
        for k, name in enumerate(STEPS):
            y = 300+136*k
            if k <= now:
                w = ramp(i, c[k+1], 10)
                chip(f, 1664, y, name, 52 if k == now else 46, Y if k == now else WHITE, "c", w, 0.)
                if k:
                    traced(f, [(1664, y-98), (1664, y-56)], w, M, 9, True)
            if k == 2 and now >= 2:
                fill = track(BAR, min(36.3, t)) if now == 2 else None
                gauge(f, 1444, y+36, 440, 22, fill[0] if fill else 1., BLUE)
        return f.im
    half = part(c, 5, .42)
    u, v = ramp(i, c[5], 12), ramp(i, half, 12)
    chip(f, 1664, 300, "점수   ·   Score", 48, WHITE, "c", u, 0.)
    chip(f, 1664, 390, f"{round(mix(0, 12800, ramp(i, c[5], 60))):,}", 84, Y, "c", u, 0.)
    if v > 0:
        chip(f, 1664, 560, "돈   ·   Money", 48, WHITE, "c", v, 0.)
        for k in range(4):
            coin(f, 1514+100*k, 660, 42*pop(i, half+6*k, 12), i/130+k*.2)
    return f.im


# ---- 04 · empty hands, open door ----------------------------------------------------------------------------------

def hand(f, x, y, has, name=True):
    """A slot for what we carry. has fades the key."""
    dashed(f, (x-150, y-100, x+150, y+100), Y if has > .5 else GRID, 6)
    if has > .02:
        key(f, x-4, y-6, 1.45*has, Y)
    else:
        f.text(x, y, "빈손", 54, M)
    if name:
        f.text(x, y-150, "손에 든 것", 44, WHITE)


def s04(grab, i, n):
    c = starts("04")
    if i < c[1]:
        f = Frame("쓰고 나면 없어지는 보상", DRAWN)
        u = ramp(i, 24, 40)
        x = mix(560, 1030, u)
        gone = ramp(i, 84, 24)
        lock(f, 1270, 470, 2.9, G if gone > .5 else M, gone)
        if gone < 1:
            key(f, x, 528, 2.6*(1-gone), Y)
        else:
            dashed(f, (400, 420, 780, 640), GRID, 6)
        return f.im
    if i < c[5]:
        m, t, on = at("04", i)
        f = Frame("열쇠와 문", UNITY+("   ·   1배속" if on else "   ·   정지 화면"))
        cell(f, grab(m, t), ROOM, (110, 176, 874, 886), GRID)
        got = i >= c[3] and t >= 6.02
        used = t >= 9.95
        has = 0. if not got else 1.-ramp(i, c[4]-30, 34) if used else 1.
        hand(f, 1390, 420, has)
        wide_open = t >= 10.4
        f.text(1390, 620, "문", 44, WHITE)
        chip(f, 1390, 710, "열림" if wide_open else "닫힘", 82, G if wide_open else R, "c", 1., 0.)
        if c[3] <= i and not used and t < 6.02:
            if ramp(i, c[3], 10) > .5:
                frame_box(f, (198, 742, 790, 880), Y, 9, 14)
        if i >= c[4]-30:
            u = (i-c[4]+30)/44
            for j in range(4):
                if u < 1:
                    puff(f, 1390+(-96+64*j)*(1+.5*u), 414-34*u*(1+j % 2), .5*(1-u)+.05, M)
        return f.im
    f = Frame("무엇이 달라졌을까?", UNITY)
    walk = i >= c[6]
    m, t, on = at("04", i) if walk else ("gate", 12.6, False)
    for x, sec, name, col in ((96, 1.2, "처음", R), (1184, t, "나중", G)):
        cell(f, grab("gate", sec), ROOM, (x, 226, x+640, 821), col)
        chip(f, x+320, 190, name, 46, WHITE, "c", 1., 0.)
        chip(f, x+320, 860, "빈손   ·   닫힌 문" if col == R else "빈손   ·   열린 문", 50, col, "c", 1., 0.)
    v = ramp(i, c[5]+6, 14)
    traced(f, [(800, 470), (1110, 470)], v, WHITE, 16, True)
    if walk:
        w = ramp(i, c[6], 12)
        chip(f, 960, 350, "앞으로", 60, G, "c", w, 0.)
        chip(f, 960, 580, "갈 수 있다", 60, G, "c", w, 0.)
    return f.im


# ---- 05 to 07 · the ship and the five moons --------------------------------------------------------------------------

def deck(src, title, on=True):
    return side(src, title, (), MARIO, LIVE if on else STILL)


def s05(grab, i, n):
    c = starts("05")
    if i < c[1]:
        f = full(grab("ship", 1728.9), MARIO, "정지 화면")
        ring(f, 960, 292, 164+8*beat(i, 0), Y, ramp(i, 4, 14), 11)
        chip(f, 1160, 292, "처음에 본 달", 62, Y, "l", ramp(i, 8, 12))
        return f.im
    k = [j for j, r in enumerate(spans("05")) if r[1] <= i][-1]
    m, t, on = at("05", i, k)
    src = grab(m, t)
    f = deck(src, "낡은 배와 첫 번째 달", on)
    if i < c[2]:
        u = ramp(i, c[1]+20, 44)
        traced(f, [(a*S, b*S) for a, b in SHIP], u, Y, 9)
        v = ramp(i, c[1]+30, 14)
        column(f, [("낡은 배", Y, 72, v), ("오디세이호", WHITE, 48, v), ("Odyssey", M, 42, v)], 380, 86)
        return f.im
    have = 0 if i < c[3] else ramp(i, c[3]+20, 30)
    if i < c[3]:
        column(f, [("달 하나를 넣는다", Y, 54, ramp(i, c[2], 12))], 400)
        slots(f, 1664, 560, 0)
        return f.im
    if i < c[4]:
        ring(f, 668, 358, 74, Y, fade(i, c[3]+26, 14, c[4]), 8)
        inset(f, src, (780, 150, 945, 320), 1664, 250, 250, Y, ramp(i, c[3], 10))
        v = ramp(i, part(c, 3, .55), 12)
        column(f, [("달 1개를 넣었다", WHITE, 48, ramp(i, c[3]+20, 12))], 570)
        slots(f, 1664, 670, have)
        column(f, [("여기서 멈췄다", R, 48, v)], 772)
        return f.im
    slots(f, 1664, 670, 1, blink=.5+.5*sin(i*.16) if i >= c[5] else 0.)
    if i < c[5]:
        u = ramp(i, c[4]+16, 12)
        inset(f, grab("ship", 1317.4), (684, 303, 1170, 393), 704, 520, 1180, Y, u)
        column(f, [("배에 필요한 달", WHITE, 50, u), ("4개 더", Y, 92, u)], 350, 112)
    elif i < c[6]:
        frame_box(f, (62*S, 138*S, 218*S, 198*S), Y, 6, 5)
        inset(f, grab("ship", 1316.95), SLOTS, 1664, 270, 460, Y, ramp(i, c[5], 12))
        column(f, [("빈 동그라미 4개", Y, 52, ramp(i, c[5]+8, 12))], 540)
    else:
        u, v = ramp(i, c[6], 12), ramp(i, part(c, 6, .5), 12)
        column(f, [("쓸 곳이 보인다", Y, 54, u), ("그래서 찾아 나선다", G, 50, v)], 370, 110)
    return f.im


def s06(grab, i, n):
    c = starts("06")
    k = [j for j, r in enumerate(spans("06")) if r[1] <= i][-1]
    m, t, on = at("06", i, k)
    src = grab(m, t)
    if k == 7:
        f = full(src, MARIO)
        chip(f, 1160, 292, "빈칸을 채울 마지막 달", 58, Y, "l", ramp(i, c[5]+4, 12))
        if t > 1728.4:
            ring(f, 960, 292, 158, Y, ramp(i, c[5]+(1728.4-1726.6)*60, 12), 11)
        return f.im
    f = deck(src, "세 개짜리 달", on)
    have = 1. if i < c[1] else 4.
    if k == 0:
        column(f, [("보스", R, 84, ramp(i, 6, 12))], 400)
    elif k == 1:
        u = ramp(i, part(c, 0, .4), 12)
        column(f, [("달 세 개를 한 번에", Y, 52, u)], 360)
        for j in range(3):
            moon(f, 1544+122*j, 486, 48*pop(i, part(c, 0, .5)+8*j, 14), Y)
    elif k in (2, 3):
        b = spans("06")[3][1]
        have = 1+3*ramp(i, b+10, 60)
        column(f, [("+ 3", Y, 110, ramp(i, c[1]+6, 12))], 400)
    elif k == 4:
        inset(f, src, (825, 240, 985, 402), 1664, 260, 250, Y, ramp(i, c[2], 10))
        ring(f, 906*S, 321*S, 60, Y, ramp(i, c[2], 12), 7)
    elif k == 5:
        frame_box(f, (62*S, 138*S, 112*S, 200*S), Y, 6, 5)
        inset(f, grab("ship", 1696.), (60, 142, 122, 202), 1664, 250, 256, Y, ramp(i, c[3], 12))
        column(f, [("딱 하나", R, 76, ramp(i, part(c, 3, .3), 12))], 576)
    elif k == 6:
        q = track(CLIFF, min(1703., t))
        if q:
            ring(f, q[0]*S, q[1]*S, 62, Y, ramp(i, c[4]+16, 10), 8)
        column(f, [("절벽 위에", WHITE, 54, ramp(i, c[4]+20, 12)), ("달 하나!", Y, 80, ramp(i, c[4]+20, 12))], 370, 110)
    slots(f, 1664, 670, have, blink=.5+.5*sin(i*.16) if k in (5, 6) else 0.)
    return f.im


def s07(grab, i, n):
    c = starts("07")
    if i >= c[7]:
        f = Frame("쓰기 전과 쓰고 난 다음", MARIO+"   ·   정지 화면")
        u = ramp(i, c[7]+16, 14)
        cell(f, grab("ship", 1311.5), (240, 135, 1680, 945), (90, 250, 730, 610), GRID)
        chip(f, 410, 690, "달을 쓰기 전", 54, M, "c", 1., 0.)
        traced(f, [(764, 430), (876, 430)], u, WHITE, 15, True)
        if u > 0:
            glow(f, 1364, 460, 620, Y, .28*u)
            cell(f, grab("ship", 1979.), (0, 0, 1920, 1080), (920, 190, 1840, 708), G, u)
            chip(f, 1380, 782, "쓰고 난 다음 장면", 64, G, "c", u, 0.)
        return f.im
    k = [j for j, r in enumerate(spans("07")) if r[1] <= i][-1]
    m, t, on = at("07", i, k)
    src = grab(m, t)
    f = full(src, MARIO, "" if on else "정지 화면")
    if i < c[2]:
        have = 4 if i < c[1] else 4+ramp(i, c[1]+6, 40)
        shade(f, (1290, 60, 1890, 200), .7)
        slots(f, 1590, 130, have, 38, 112, .5+.5*sin(i*.16) if i < c[1]+6 else 0.)
        if i >= c[1] and t >= 1745.3:
            ring(f, 907, 327, 92, Y, ramp(i, c[1]+(1745.3-1743.6)*60, 10), 9)
    elif c[3] <= i < c[4]:
        shade(f, (60, 60, 760, 330), .74)
        u = clamp((i-c[3]-4)/max(40, .62*(c[4]-c[3])))
        for j in range(5):
            left = 1-clamp(u*5-j)
            x = 190+110*j
            if left > .03:
                moon(f, x, 146, 40*left, Y)
            else:
                f.d.line((x-22, 146, x+22, 146), fill=M, width=6)
        f.text(410, 262, f"남은 달   {5-min(5, int(u*5+.02))}", 62, WHITE)
    elif c[4] <= i < c[5]:
        chip(f, 420, 130, "다른 왕국으로!", 72, G, "c", ramp(i, c[4]+16, 14))
    elif c[5] <= i < c[6]:
        u, v = ramp(i, c[5], 10), ramp(i, c[5]+20, 12)
        inset(f, grab("ship", 1726.4), COINS, 1190, 90, 480, GRID, u)
        inset(f, src, COINS, 1190, 330, 480, Y, v)
        chip(f, 1460, 186, "처음", 54, WHITE, "l", u)
        chip(f, 1460, 426, "지금", 54, Y, "l", v)
    elif c[6] <= i:
        u = ramp(i, c[6], 12)
        frame_box(f, (690, 330, 1560, 690), G, 9, 14)
        chip(f, 1125, 274, "새로 갈 수 있는 곳", 62, G, "c", u)
    return f.im


# ---- 08 · when to decide ------------------------------------------------------------------------------------------------

WORK = ("달리고 뛰기", "길 만들기", "그림 입히기", "소리 넣기")
TALK = "그래서, 이거 왜 하는 거야?"


def work_row(f, i, c):
    """The order of making. The reward starts at the far end and moves up behind the first block."""
    u = ramp(i, part(c, 2, .5), 40)
    for k, name in enumerate(WORK):
        x = 270+345*(k+(u if k else 0))
        panel(f, (x-158, 250, x+158, 370), DEEP, G if k == 0 else GRID, 6)
        f.text(x, 310, name, 44, WHITE)
    drop = ramp(i, c[1]+4, 22)
    if drop <= 0:
        x, y = 960+150*sin(i*.045), 456+6*sin(i*.1)
        f.text(x+190, y, "?", 90, Y)
    else:
        x, y = mix(960+150*sin((c[1]+4)*.045), 1650, drop), mix(456, 310, drop)
    if u > 0:
        x, y = mix(1650, 615, u), 310+150*sin(pi*u)
    f.d.rounded_rectangle((x-150, y-60, x+150, y+60), radius=22, fill=Y)
    f.text(x, y, "보상", 56, BG)
    return u


def s08(grab, i, n):
    c = starts("08")
    f = Frame("보상은 언제 정할까?", DRAWN)
    u = work_row(f, i, c)
    if c[1]+26 <= i < c[2]:
        v = ramp(i, c[1]+26, 12)
        chip(f, 1650, 430, "맨 나중?", 52, R, "c", v, 0.)
    if u >= 1:
        chip(f, 615, 430, "바로 다음!", 52, G, "c", ramp(i, part(c, 2, .5)+42, 12)*(1-ramp(i, c[4], 10)), 0.)
    f.d.rectangle((60, 836, 1860, 850), fill="#3b5a50")
    if i < c[2]:
        person(f, 960, 836, 1.12, "think", 1, G)
        return f.im
    slow = ramp(i, c[4]-10, 60)
    begin = c[2]
    run = min(i, c[4]+20)-begin
    x = 260+(run*8.2) % 1500 if i < c[4]+20 else 260+((c[4]+20-begin)*8.2) % 1500
    if i < c[4]+20:
        p = (run % 96)/96
        hop = 0. if p < .45 else sin(pi*(p-.45)/.55)
        person(f, x, 836-110*hop, 1.12, "strike" if hop > .15 else gait(i/22, 46, 12), 1, G)
        if i >= c[3]:
            for k in range(3):
                heart(f, x-110-58*k, 640-((i*1.3+k*30) % 80), 15, R)
        return f.im
    x = min(1500., max(420., x))
    person(f, x, 836, 1.12, "think" if i >= c[5] else "stand", 1, G)
    if i >= c[5]:
        w = min(1., pop(i, c[5], 14))
        mid = min(1330, max(590, x))
        if w > .9:
            bubble(f, (mid-470, 404, mid+470, 514), (x+16, 556), [TALK], 64, Y)
    elif slow > .4:
        f.text(x+130, 600, "…", 90, M)
    return f.im


# ---- 09 · the sign above the first coin -----------------------------------------------------------------------------------

def s09(grab, i, n):
    c = starts("09")
    m, t, on = at("09", i)
    f = wide(grab(m, t), "컵헤드에서 처음 만나는 동전", CUP, LIVE if on else STILL)
    q = track(CUPCOIN, t)
    if q:
        ring(f, q[0], q[1], 92, Y, ramp(i, 75, 12), 9)
    if c[1] <= i < c[4]:
        u = ramp(i, c[1], 12)
        shade(f, (62, 196, 1000, 880), .5*u)
        frame_box(f, SIGN, Y, 7, 6)
        inset(f, grab("cup", 18.95), SIGN, 520, 210, 860, Y, u)
        if i >= c[2]:
            v, w = ramp(i, c[2], 12), ramp(i, part(c, 2, .45), 12)
            shade(f, (90, 470, 950, 742), .8*v)
            for k in range(3):
                coin(f, 190+78*k, 560, 40*pop(i, c[2]+6*k, 12), i/130+k*.2)
            chip(f, 268, 676, "동전을 모아서", 46, WHITE, "c", v, 0.)
            traced(f, [(434, 560), (540, 560)], w, WHITE, 13, True)
            if w > 0:
                stall(f, 740, 640, .74*max(.05, w), R)
                potion(f, 700, 566, .34*w, PURPLE)
                shield(f, 772, 552, .3*w, G)
                chip(f, 740, 676, "가게에서 산다", 46, Y, "c", w, 0.)
        if i >= c[3]:
            v = ramp(i, c[3], 12)
            chip(f, 520, 806, "줍기 전에 쓸 곳부터", 60, G, "c", v)
    if i >= c[4] and t >= 19.1:
        a = c[4]+(19.1-18.95)*60
        v = fade(i, a, 8, a+80)
        chip(f, 1270, 400-60*ramp(i, a, 60), "+1", 96, Y, "c", v, 0.)
    return f.im


# ---- 10 and 11 · 367 gold short ------------------------------------------------------------------------------------------------

def compare(f, have, u, v, ok):
    """Gold we have and what the shield costs, as two bars on the same scale."""
    top = 3543
    chip(f, 1664, 296, "가진 금화", 42, WHITE, "c", u, 0.)
    chip(f, 1664, 372, f"{have:,}", 80, G, "c", u, 0.)
    if u > 0:
        gauge(f, 1444, 420, 440*3543/top, 28, have/3543*u, G)
    chip(f, 1664, 512, "방패 값", 42, WHITE, "c", v, 0.)
    chip(f, 1664, 588, "3,450", 80, R if not ok else Y, "c", v, 0.)
    if v > 0:
        gauge(f, 1444, 636, 440, 28, 3450/3543*v, R if not ok else Y)


def s10(grab, i, n):
    c = starts("10")
    m, t, on = at("10", i)
    src = grab(m, t)
    f = side(src, "데드 셀", (), CELLS, LIVE if on else STILL)
    mark = lambda col: frame_box(f, (1396*S, 1006*S, 1532*S, 1062*S), col, 5, 5)
    if i < c[2]:
        u = ramp(i, c[0]+20, 14)
        mark(Y)
        y = inset(f, src, GOLD, 1664, 300, 460, Y, u)
        if t >= 17.:
            chip(f, 1664, y+110, "3,083", 110, Y, "c", ramp(i, (17-at("10", 0)[1])*60, 10), 0.)
            chip(f, 1664, y+200, "금화", 48, WHITE, "c", ramp(i, (17-at("10", 0)[1])*60, 10), 0.)
    elif i < c[3]:
        column(f, [("가게", Y, 80, ramp(i, c[2], 12))], 420)
    elif i < c[5]:
        u = ramp(i, c[3]+6, 12)
        y = inset(f, src, (900, 700, 1110, 842), 1664, 236, 460, G, u)
        price = i >= c[4]
        if not price:
            chip(f, 1664, y+66, "방패", 66, G, "c", u, 0.)
        else:
            v = ramp(i, c[4], 12)
            ring(f, 1006*S, 900*S, 62, R, v, 7)
            inset(f, src, PRICE, 1664, y+20, 340, R, v)
            mark(GRID)
    else:
        ring(f, 1006*S, 900*S, 62, R, 1., 7)
        mark(G)
        compare(f, 3083, ramp(i, c[5], 12), ramp(i, c[5]+12, 12), False)
        chip(f, 1664, 734, "367개 모자라다", 54, R, "c", ramp(i, c[5]+26, 12), 0.)
    return f.im


def s11(grab, i, n):
    c = starts("11")
    if i < c[4]:
        m, t, on = at("11", i)
        src = grab(m, t)
        f = side(src, "모자란 만큼 채우기", (), CELLS, LIVE if on else STILL)
        if i < c[1]:
            column(f, [("가게를 나와서", WHITE, 54, ramp(i, 4, 12)), ("왔던 길로", Y, 60, ramp(i, spans("11")[0][2], 12))], 370, 104)
            return f.im
        if t < 54.05:
            column(f, [("안 쓸 덫", Y, 70, ramp(i, c[1]+6, 12)), ("금화로 바꾸면", WHITE, 46, ramp(i, c[1]+20, 12)), ("460", G, 96, ramp(i, c[1]+20, 12))],
                   330, 118)
            return f.im
        frame_box(f, (1396*S, 1006*S, 1532*S, 1062*S), G, 5, 5)
        if i < c[3]:
            a = c[1]+84
            y = inset(f, src, GOLD, 1664, 280, 460, G, ramp(i, a-3, 10))
            chip(f, 1664, y+110, "+ 460", 104, G, "c", ramp(i, a, 10), 0.)
            return f.im
        compare(f, 3543, 1., ramp(i, c[3], 12), True)
        tick(f, 1664, 744, 44, G, 15, ramp(i, c[3]+20, 14))
        return f.im
    f = Frame("똑같은 금화, 다른 마음", DRAWN)
    v = ramp(i, c[5], 16)
    for j, x in enumerate((490, 1430)):
        on = j == 1 and v > .5
        panel(f, (x-390, 200, x+390, 840), DEEP, (G if on else GRID), 8 if on else 5)
        f.d.rectangle((x-350, 740, x+350, 752), fill="#3b5a50")
        for k in range(6):
            coin(f, x-300+34*(k % 3)+17*(k//3), 716-46*(k//3), 25, .08*k)
        f.text(x-250, 792, "3,083", 50, Y)
        if j == 0:
            person(f, x-30, 740, 1.1, "stand", 1, G)
            dashed(f, (x+120, 430, x+340, 700), GRID, 5)
            chip(f, x, 262, "살 것이 안 보인다", 50, M, "c", ramp(i, c[4]+20, 12), 0.)
        else:
            person(f, x-60, 740, 1.1, "stand" if v < .4 else between("point", "ready", beat(i, c[5], 60)), 1, G)
            if v > .02:
                stall(f, x+222, 740, .98*v, R)
                shield(f, x+222, 636, .5*v, G)
                chip(f, x+222, 792, "3,450", 50, R, "c", v, 0.)
            else:
                dashed(f, (x+120, 430, x+340, 700), GRID, 5)
            chip(f, x, 262, "살 것이 보인다", 54, G, "c", v, 0.)
    chip(f, 960, 470, "=", 100, Y, "c", fade(i, c[4]+8, 12, c[5]), 0.)
    return f.im


# ---- 12 to 14 · a dark cave and a light ---------------------------------------------------------------------------------------

def bright_cave(f, x, y, k, lit):
    """The cave; its inside shows when it is lit."""
    if lit > .02:
        glow(f, x, y-80*k, 260*k, Y, .5*lit)
    cave(f, x, y, k)
    if lit > .02:
        inside = Image.new("L", (1920, 1080), 0)
        ImageDraw.Draw(inside).pieslice((x-72*k, y-122*k, x+72*k, y+122*k), 180, 360, fill=round(255*lit))
        f.im.paste(Image.new("RGB", (1920, 1080), "#7a5a2c"), (0, 0), inside)
        for a, b, r in ((-40, -26, .34), (34, -20, .28)):
            ore(f, x+a*k, y+b*k+4*k, r*k*lit, "#7fd6c4")
        chest(f, x, y-24*k, .34*k*lit, .8)


def river(f, x0, x1, y, i):
    f.d.rectangle((x0, y, x1, y+70), fill="#17495a")
    f.d.rectangle((x0, y, x1, y+8), fill="#5fb3d6")
    for k in range(5):
        a = x0+((i*1.6+k*(x1-x0)/5) % (x1-x0-60))
        f.d.line((a, y+26+12*(k % 3), a+46, y+26+12*(k % 3)), fill="#5fb3d6", width=6)


PLAN = ((1580, "1  가고 싶은 곳"), (1130, "2  필요한 것"), (700, "3  만드는 재료"), (270, "4  숨겨 둔 곳"))
GAPS = ((1376, 1276), (992, 880), (552, 468))


def s12(grab, i, n):
    c = starts("12")
    f = Frame("끝에서부터 거꾸로", DRAWN)
    y = 700
    f.d.rectangle((60, y, 1860, y+12), fill="#3b5a50")
    if i < c[2]:
        out = ramp(i, part(c, 1, .32), 22)
        f.d.rectangle((60, 540, 1860, 700), fill="#13211c")
        person(f, 210, 690, 1.3, between("ready", "point", beat(i, 0, 22)) if out < .3 else "think", 1, G)
        for k in sorted(range(14), key=lambda q: (q*83) % 5):
            a, b, u = 470+(k*397) % 850, 560+28*((k*83) % 5), clamp((i-12-7*k)/22)
            if u > 0 and out < .97:
                ore(f, mix(300, a, u), mix(500, b, u)-150*sin(pi*u), .56*(1-out), "#8a968f")
        if out > .5:
            chip(f, 800, 610, "돌부터 뿌리지 말고", 60, M, "c", fade(i, part(c, 1, .32)+12, 12), 0.)
        u = ramp(i, part(c, 1, .55), 16)
        if u > 0:
            dashed(f, (1390, 400, 1770, 700), Y, 7)
            f.text(1580, 550, "?", 150*max(.1, u), Y)
            chip(f, 1580, 780, "가고 싶은 곳", 54, Y, "c", u, 0.)
        return f.im
    shown = (c[2], c[3], c[4], c[5])
    glowing = i >= c[6]
    lit = ramp(i, c[6]+80, 30)
    u = pop(i, shown[0], 16)
    bright_cave(f, 1580, y, 1.32*min(1.05, u), lit)
    if lit < .5:
        chip(f, 1580, 380, "깜깜하다", 56, R, "c", fade(i, c[2]+10, 12, c[6]+90), 0.)
    v = pop(i, shown[1], 16)
    if v > 0:
        dashed(f, (1010, 420, 1250, 690), Y if lit < .5 else G, 6)
        if lit > .1:
            glow(f, 1130, 560, 220, Y, .5*lit)
        lantern(f, 1130, 590, 1.35*min(1.05, v), 0. if i < c[4] else lit)
    v = [pop(i, shown[2]+16*k, 14) for k in range(3)]
    for k, (a, b) in enumerate(((620, 640), (780, 640), (700, 530))):
        if v[k] > 0:
            glow(f, a, b, 90, Y, .5)
            ore(f, a, b+12, .84*min(1.05, v[k]), Y)
    v = ramp(i, shown[3], 16)
    if v > 0:
        river(f, 90, 450, y-34, i)
        for k in range(3):
            ore(f, 170+96*k, y-20+6*(k % 2), .5*v, Y)
        tree(f, 118, y-34, .9*v)
    for k, (x, name) in enumerate(PLAN):
        w = ramp(i, shown[k], 14)
        chip(f, x, 776, name, 46, Y if not glowing else WHITE, "c", w, 0.)
        if k and w > 0:
            a, b = GAPS[k-1]
            traced(f, [(a, 590), (b, 590)], w, WHITE, 15, True)
    if i >= c[3]:
        chip(f, 960, 250, "끝에서 앞으로, 거꾸로 정한다", 56, WHITE, "c", ramp(i, c[3]+10, 12)*(1-ramp(i, c[6], 10)), 0.)
    if glowing:
        w = ramp(i, c[6]+4, 70)
        traced(f, [(130, 848), (1720, 848)], w, G, 13, True)
        chip(f, 960, 848, "노는 사람은 이 순서로", 46, G, "c", ramp(i, c[6]+10, 12))
        x = mix(200, 1440, w)
        person(f, x, y, .82, gait(i/26, 40, 8) if w < 1 else "cheer", 1, G)
    return f.im


WAYS = (("만들기", 300), ("가게에서 사기", 510), ("친구 사귀기", 720))


def s13(grab, i, n):
    c = starts("13")
    f = Frame("빛을 얻는 세 가지 길", DRAWN)
    lit = ramp(i, c[5], 26)
    f.d.rectangle((1250, 740, 1860, 752), fill="#3b5a50")
    bright_cave(f, 1580, 740, 1.7, lit)
    chip(f, 1580, 806, "깜깜한 동굴" if lit < .5 else "환한 동굴", 52, M if lit < .5 else Y, "c", 1., 0.)
    for k, (name, y) in enumerate(WAYS):
        u = ramp(i, c[k+1], 14)
        on = u > .5
        panel(f, (90, y-92, 1000, y+92), DEEP, (G if i < c[4] and i < c[k+2] and on else GRID if not on else M), 6)
        if not on:
            f.text(545, y, str(k+1), 90, GRID)
            continue
        f.text(330, y, name, 52, WHITE, "c")
        if k == 0:
            for j in range(3):
                glow(f, 600+72*j, y+6, 56, Y, .4)
                ore(f, 600+72*j, y+10, .46, Y)
            hammer(f, 836, y+16, .74, -.5-.5*beat(i, c[1], 30))
            lantern(f, 930, y+22, .72, 1.)
        elif k == 1:
            for j in range(3):
                coin(f, 606+56*j, y+8, 28, i/130+j*.2)
            stall(f, 870, y+78, .66, R)
            lantern(f, 870, y+4, .34, 1.)
        else:
            person(f, 690, y+82, .58, "cheer" if (i//30) % 2 else "stand", 1, G)
            glow(f, 860, y, 88, Y, .5)
            firefly(f, 860, y+4+5*sin(i*.12), .76, i/14, 1.)
        w = ramp(i, c[4]+6*k, 24)
        traced(f, [(1010, y), (1150, y), (1290, mix(y, 640, .8))], w, Y, 12, True)
    if i >= c[4] and lit < .5:
        chip(f, 1580, 300, "끝은 같다", 60, Y, "c", ramp(i, c[4]+20, 12), 0.)
    if lit > .1:
        for k in range(6):
            a, far = -pi+.8+k*(pi-1.6)/5, 1+.03*sin(i*.12+k)
            traced(f, [(1580+300*far*cos(a), 560+262*far*sin(a)), (1580+345*far*cos(a), 560+300*far*sin(a))], lit, Y, 7)
    return f.im


def s14(grab, i, n):
    c = starts("14")
    if i < c[3]:
        f = Frame("동굴마다 또 돌 세 개", DRAWN)
        dim = ramp(i, c[1], 24)
        f.d.rectangle((60, 640, 1860, 652), fill="#3b5a50")
        for k in range(3):
            x = 340+620*k
            u = pop(i, 8+34*k, 14)
            if u <= 0:
                continue
            cave(f, x+90, 640, 1.18*min(1.05, u))
            for j in range(3):
                ore(f, x-190+64*j, 612, .42*min(1., u), Y)
        if dim > 0:
            shade(f, (0, 150, 1920, 660), .8*dim)
        step = max(1, (c[3]-c[2])/6)
        for k in range(3):
            x = 340+620*k
            for j in range(3):
                q = k*3+j
                now = i >= c[2] and int((i-c[2])/step) == q and q < 6
                past = i >= c[2] and (i-c[2])/step > q and q < 6
                u = ramp(i, c[1]+4*q, 14)
                if u > 0:
                    big = 150 if now else 110
                    chip(f, x-150+150*j, 430, str(j+1), big, Y if now else WHITE if past else M, "c", u, 0.)
            chip(f, x, 736, "돌 세 개", 52, WHITE if dim < .5 else M, "c", ramp(i, 20+34*k, 12), 0.)
        if i >= c[1]:
            chip(f, 960, 264, "숫자만 남는다", 60, R, "c", ramp(i, part(c, 1, .4), 12), 0.)
        return f.im
    f = Frame("돌은 같아도 상황은 다르게", DRAWN)
    step = (c[4]-c[3])/3.4
    for k, (name, col) in enumerate((("물살을 거슬러서", BLUE), ("쫓기면서", R), ("친구들과 함께", G))):
        x, u = 340+620*k, ramp(i, c[3]+step*k*.8, 14)
        panel(f, (x-280, 220, x+280, 720), DEEP, col if u > .5 else GRID, 7)
        if u <= .5:
            f.text(x, 470, "?", 130, GRID)
            continue
        if k == 0:
            river(f, x-270, x+270, 600, i)
            for j in range(3):
                ore(f, x+230-((i*2.2+j*180) % 480), 590+8*sin(i*.1+j), .42, Y)
            person(f, x-120, 646, .92, gait(i/40, 24, 14), 1, G)
        elif k == 1:
            f.d.rectangle((x-250, 660, x+250, 670), fill="#3b5a50")
            person(f, x+70, 660, .92, gait(i/20, 48, 14), 1, G)
            for j in range(3):
                ore(f, x+230-((i*3+j*170) % 330), 656, .42, Y)
            foe(f, x-160, 660-84*.86, .86, R, i*.3)
        else:
            f.d.rectangle((x-250, 660, x+250, 670), fill="#3b5a50")
            for j, tone in enumerate((G, BLUE, Y)):
                person(f, x-160+160*j, 660, .8, "cheer" if (i//24+j) % 3 == 0 else "stand", 1 if j < 2 else -1, tone)
                ore(f, x-160+160*j, 392, .34, Y)
        chip(f, x, 790, name, 52, col, "c", u, 0.)
    return f.im


# ---- 15 · twenty eggs together -----------------------------------------------------------------------------------------------------

@smooth(-1.05, -1.3, 1.05, 1.3)
def egg(f, x, y, r, lit=True):
    if lit:
        f.d.ellipse((x-r*.86, y-r*1.14, x+r*.86, y+r*1.14), fill="#f2b632")
        f.d.ellipse((x-r*.5, y-r*.86, x+r*.06, y-r*.1), fill="#ffe08a")
    else:
        f.d.ellipse((x-r*.86, y-r*1.14, x+r*.86, y+r*1.14), outline=M, width=max(2, round(r*.12)))


def basket(f, x, y, have, r=25, gx=84, gy=72, blink=0.):
    """Twenty places, five in a row."""
    for k in range(20):
        a, b = x+(k % 5-2)*gx, y+(k//5)*gy
        last = k == have
        egg(f, a, b, r*(1+.18*blink if last else 1), k < have)
        if last and blink:
            ring(f, a, b, r*1.6+6*blink, Y, 1., 6)


def s15(grab, i, n):
    c = starts("15")
    if i < c[6]:
        k = [j for j, r in enumerate(spans("15")) if r[1] <= i][-1]
        m, t, on = at("15", i, k)
        src = grab(m, t)
        speed = spans("15")[1][5]
        sub = LIVE if on and k != 1 else f"실제 플레이   ·   {speed:.1f}배속" if on else STILL
        f = side(src, "스플래툰 3   새먼 런", (), SALMON, sub)
        if i < c[1]:
            u = ramp(i, part(c, 0, .42), 14)
            for q in range(4):
                ring(f, (86+72.7*q)*S, 208*S, 33, G, ramp(i, part(c, 0, .42)+7*q, 12), 6)
                person(f, 1514+100*q, 520, .66, "stand" if i < part(c, 0, .42)+7*q else "cheer", 1, (G, BLUE, Y, PURPLE)[q])
            chip(f, 1664, 590, "넷이서", 56, G, "c", u, 0.)
            v = ramp(i, part(c, 0, .62), 12)
            if v > 0:
                egg(f, 1664, 700, 56*v)
                chip(f, 1664, 796, "황금 연어알", 44, Y, "c", v, 0.)
            return f.im
        frame_box(f, (226*S, 92*S, 436*S, 158*S), Y, 6, 5)
        inset(f, src, COUNTER, 1664, 262, 460, Y, ramp(i, c[1], 12))
        have = eggs(t)
        if i < c[2]:
            basket(f, 1664, 484, 0)
            chip(f, 1664, 780, "목표는 20개", 52, Y, "c", ramp(i, c[1]+10, 12), 0.)
        else:
            basket(f, 1664, 484, have, blink=.5+.5*sin(i*.2) if c[4] <= i < c[5] else 0.)
            if c[4] <= i < c[5]:
                chip(f, 1664, 790, "딱 한 개", 56, R, "c", ramp(i, c[4], 12), 0.)
            elif have >= 20:
                chip(f, 1664, 790, "다 같이 해냈다!", 54, G, "c", ramp(i, c[5]+34, 12), 0.)
        return f.im
    f = Frame("똑같은 알 하나", DRAWN)
    half = part(c, 6, .4)
    for j, (x, name, have) in enumerate(((490, "처음 한 개", 1), (1430, "마지막 한 개", 20))):
        on = j == 0 or i >= half-60
        v = ramp(i, c[6]+(24 if j else 0), 14)
        panel(f, (x-390, 200, x+390, 840), DEEP, (GRID, Y)[j], 5+3*j)
        chip(f, x, 262, name, 58, (WHITE, Y)[j], "c", 1. if on else 0., 0.)
        basket(f, x, 370, have if j == 0 else 19 if v < 1 else 20, 28, 96, 78)
        if j:
            u = pop(i, c[6]+44, 16)
            if u > 0:
                glow(f, x+192, 604, 120, Y, .6)
                egg(f, x+192, 604, 28*min(1.3, 1+.25*beat(i, c[6]+44)))
        for q in range(4):
            glad = j == 1 and i >= c[6]+50
            person(f, x-240+160*q, 826, .54, "cheer" if glad and (i//14+q) % 2 else "stand", 1, (G, BLUE, Y, PURPLE)[q])
    return f.im


# ---- 16 · everything at once --------------------------------------------------------------------------------------------------------

THINGS = ("blade", "shield", "potion", "hammer", "key", "lantern", "blade", "potion")


def thing(f, name, x, y, k):
    if k <= .02:
        return
    if name == "blade":
        blade(f, x, y, k, .5)
    elif name == "shield":
        shield(f, x, y, k, G)
    elif name == "potion":
        potion(f, x, y, k, PURPLE)
    elif name == "hammer":
        hammer(f, x, y, k, .4)
    elif name == "key":
        key(f, x, y, k, Y)
    else:
        lantern(f, x, y, .8*k, 1.)


def s16(grab, i, n):
    c = starts("16")
    if i < c[3]:
        f = Frame("처음부터 다 주면?", DRAWN)
        f.d.rectangle((60, 790, 1860, 802), fill="#3b5a50")
        full_ = ramp(i, 20, max(60, c[1]-20))
        for k, name in enumerate(THINGS):
            a = 14+(c[1]-20)/9*k
            u = clamp((i-a)/34)
            x0, y0 = 1560-30*(k % 3), 420+60*(k % 2)
            side_x, top = 890+44*(k-3.5), 452-26*(k % 3)
            x, y = mix(x0, side_x, eased(u)), mix(y0, top, eased(u))-190*sin(pi*u)
            if u > 0:
                thing(f, name, x, y, .72)
        backpack(f, 900, 790, 2.05)
        person(f, 520, 790, 1.4, "cheer" if i < c[1] else "stand" if i < c[2] else "think", 1, G)
        chest(f, 1570, 668, 1.5, 1. if i < c[2] else .6)
        if i >= c[1]:
            u = ramp(i, c[1]+6, 12)
            chip(f, 900, 250, "무기, 방패, 약, 등불…", 54, WHITE, "c", u*(1-ramp(i, c[2], 10)), 0.)
        if i >= c[2]:
            for k, (a, b) in enumerate(((640, 330), (560, 260), (740, 250))):
                f.text(a, b, "?", 84*max(.1, min(1.05, pop(i, c[2]+8*k, 12))), R)
            v = ramp(i, part(c, 2, .5), 12)
            chip(f, 1400, 270, "더 기다릴 것", 54, WHITE, "c", v, 0.)
            chip(f, 1400, 370, "0", 120, R, "c", v, 0.)
        return f.im
    if i < c[5]:
        m, t, on = at("16", i)
        src = grab(m, t)
        f = side(src, "하나만 고르기", (), CELLS, LIVE if on else STILL)
        if i < c[4]:
            u = ramp(i, c[3]+10, 12)
            if t < 27.2:
                column(f, [("두루마리", Y, 66, u)], 400)
            else:
                v = ramp(i, part(c, 3, .6), 12)
                frame_box(f, (392*S, 38*S, 1524*S, 822*S), Y, 8, 6)
                column(f, [("둘 중에", WHITE, 54, v), ("하나만", Y, 90, v)], 370, 110)
        elif i < part(c, 4, .34):
            frame_box(f, (400*S, 114*S, 956*S, 812*S), R, 10, 6)
            column(f, [("빨간 쪽을", R, 66, 1.), ("고른다", WHITE, 60, 1.)], 380, 104)
        else:
            u = ramp(i, part(c, 4, .34), 10)
            frame_box(f, (66*S, 1000*S, 226*S, 1064*S), R, 6, 5)
            inset(f, src, (66, 1000, 226, 1062), 1664, 300, 460, R, u)
            if t >= 27.6:
                v = ramp(i, part(c, 4, .34)+14, 10)
                chip(f, 1540, 590, "1", 100, M, "c", v, 0.)
                traced(f, [(1610, 590), (1700, 590)], v, WHITE, 13, True)
                chip(f, 1790, 590, "2", 130, R, "c", v, 0.)
        return f.im
    f = Frame("하나씩 얻을 때 생기는 일", DRAWN)
    spot = ((380, "얻는다", c[5], Y), (960, "바로 써 본다", part(c, 5, .5), G), (1540, "그다음은?", c[6], WHITE))
    for k, (x, name, begin, col) in enumerate(spot):
        u = ramp(i, begin, 12)
        panel(f, (x-240, 240, x+240, 700), DEEP, col if u > .5 else GRID, 7)
        if u > .3:
            if k == 0:
                glow(f, x, 480, 190, Y, .45*u)
                blade(f, x, 500, 1.7*u, .5)
            elif k == 1:
                q = beat(i, begin, 40)
                foe(f, x+130+14*q, 640-84*1., 1., R, i*.2)
                person(f, x-90, 640, 1.15, between("ready", "strike", q), 1, G, "sword")
            else:
                chest(f, x, 560, 1.5, .1+.08*sin(i*.2), Y)
                f.text(x, 330, "?", 120, Y)
            chip(f, x, 772, name, 58, col, "c", u, 0.)
        if k:
            traced(f, [(spot[k-1][0]+256, 470), (x-264, 470)], ramp(i, begin-6, 12), WHITE, 13, True)
    w = ramp(i, c[6]+40, 40)
    if w > 0:
        traced(f, [(1540, 822), (1540, 856), (380, 856), (380, 830)], w, M, 9, True)
    return f.im


# ---- 17 · the ship, read from the end -------------------------------------------------------------------------------------------------

CARDS = (("지금 뛰어오르기", ("ship", 1726.55), (840, 150, 1370, 789)), ("절벽과 보스", None, None),
         ("달 다섯 개", ("ship", 1745.7), (690, 10, 1170, 588)), ("고친 배", ("ship", 1758.6), (560, 56, 1360, 1020)),
         ("다른 왕국", ("ship", 1979.), (640, 180, 1340, 1023)))
HALVES = ((("ship", 1702.45), (770, 130, 1270, 429)), (("ship", 1617.), (560, 150, 1310, 598)))


def s17(grab, i, n):
    c = starts("17")
    f = Frame("끝에서부터 이어 보기", MARIO+"   ·   정지 화면")
    begins = (c[6], c[5], c[4], c[3], c[2])
    for k, (name, shot, crop) in enumerate(CARDS):
        x0 = 78+358*k
        box = (x0, 232, x0+332, 632)
        u = ramp(i, begins[k], 14)
        now = u > .5 and (k == 0 or i < begins[k-1])
        dark = mix(.62, .3, ramp(i, c[1], 14))
        shown = ramp(i, 8+14*k, 14)
        edge = Y if now else WHITE if u > .5 else GRID
        if shot:
            cell(f, dimmed(grab(*shot), mix(dark, 1., u)), crop, box, edge, shown)
        else:
            for j, (at_, part_) in enumerate(HALVES):
                w = u if j == 0 else ramp(i, part(c, 5, .5), 12)
                cell(f, dimmed(grab(*at_), mix(dark, 1., w)), part_, (x0, 232+204*j, x0+332, 428+204*j), edge, shown)
        if c[1] <= i < c[2] and k == 4:
            frame_box(f, (x0-8, 224, x0+340, 640), Y, 9, 8)
            chip(f, x0+166, 432, "끝", 96, Y, "c", ramp(i, c[1], 12), .55)
        chip(f, x0+166, 696, name, 46, Y if now else WHITE, "c", u, 0.)
        if k < 4:
            w = ramp(i, begins[k]-8, 12)
            traced(f, [(x0+366, 190), (x0+186, 190)], w, WHITE, 11, True)
    if i >= c[6]:
        w = ramp(i, part(c, 6, .3), 60)
        traced(f, [(110, 780), (1810, 780)], w, G, 16, True)
        chip(f, 960, 844, "뛰어오를 이유", 60, G, "c", ramp(i, part(c, 6, .4), 12), 0.)
    return f.im


# ---- 18 · before we decide on a reward -------------------------------------------------------------------------------------------------------

RECAP = (("쓰고 난 다음", "장면부터 그리기", ("ship", 1758.6), (400, 380, 1520, 1010), G),
         ("어디에 쓰는지", "먼저 보여 주기", ("cup", 18.95), (930, 200, 1620, 588), Y),
         ("얻으면 바로", "써 보게 하기", ("cells", 28.6), (560, 330, 1360, 780), BLUE))


def s18(grab, i, n):
    c = starts("18")
    if i < c[2]:
        f = Frame("동전을 두 배로 줘도 지나치는 이유", DRAWN)
        coin_road(f, i+200, 0, 0)
        passers(f, i+140, 0, every=330)
        u = ramp(i, c[1], 14)
        if u > 0:
            dashed(f, (1360, 172, 1760, 312), R, 8)
            chip(f, 1560, 242, "쓸 곳   ?", 72, R, "c", u, 0.)
            chip(f, 640, 242, "쓸 곳이 안 보인다", 72, WHITE, "c", u, 0.)
        return f.im
    f = Frame("보상을 정하기 전에", "오늘 본 장면   ·   정지 화면")
    for k, (one, two, shot, crop, col) in enumerate(RECAP):
        x = 334+626*k
        u = ramp(i, c[k+2], 12)
        box = (x-290, 210, x+290, 536)
        if u <= 0:
            dashed(f, box, GRID, 5)
            f.text(x, 373, str(k+1), 110, GRID)
        else:
            cell(f, grab(*shot), crop, box, col, u)
            chip(f, x, 616, one, 56, col, "c", u, 0.)
            chip(f, x, 692, two, 52, WHITE, "c", u, 0.)
        if k < 2:
            traced(f, [(x+294, 373), (x+330, 373)], ramp(i, c[k+3]-6, 10), WHITE, 10, True)
    late = c[4]+130
    if i >= late:
        k = ((i-late)//46) % 3
        x = 334+626*k
        f.d.rounded_rectangle((x-302, 196, x+302, 744), radius=18, outline=RECAP[k][4], width=8)
    return f.im


SCENES = {f"{n:02}": fn for n, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                s16, s17, s18), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
