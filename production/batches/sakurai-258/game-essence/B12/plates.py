"""GE12 · Why going down can feel like a relief.

Call of Duty: Black Ops 7 and Mario Kart 8 Deluxe play at their own speed unless the picture says otherwise; Battlefield 1 is
used without its sound. Marks follow positions read from the recordings in 1920x1080 pixels, and the stopwatches run on the
recordings' own seconds. The face, the wires, hide-and-seek, the yut board, the loads on a back and the line of tension are our
own drawings; the line and the lengths of the two waiting lanes are not measurements.
"""
import json
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, POSES, PURPLE, R, WHITE, Y, Big, Frame, between, bow, bricks, bubble, bulb, burst,
                 chip, clamp, clock, cross, dimmed, drop, eased, face, flag, frame_box, gait, gauge, glow, hand, heart, joints, mix,
                 panel, person, pic, pointer, pop, puff, ramp, ring, shade, side, smooth, soldier, tick, traced, tree, trooper)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
REFERENCE_SECONDS["18"] = max(11., REFERENCE_SECONDS["18"])
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}
COD = "콜 오브 듀티: 블랙 옵스 7   ·   Fox - No Copyright Gameplay   ·   Activision"
FRONT = "배틀필드 1   ·   Gameplay Only   ·   Electronic Arts"
KART = "마리오 카트 8 디럭스   ·   Spazbo4 / LongplayArchive   ·   Nintendo"
DRAWN = "우리가 그린 그림"
LIVE = "실제 플레이   ·   1배속"
STILL = "실제 플레이   ·   정지 화면"
S = 1408/1920                          # recording pixels to the picture that side() draws

# ---- measured in the recordings ----------------------------------------------------------------------
WIN, LEVEL, DOWN, BACK = 27.68, 29.5, 32.48, 34.78     # our takedown, the score becomes level, we go down, we are back
WON, FELL = 28.9, 33.7                                 # two moments to stop at
SHELL, SECOND, FIRST = 81.62, 83.63, 95.58             # the green shell hits, "2nd" appears, "1st" appears again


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
        return [("cod", 0, c[5], max(25.65, min(26.4, WIN-(c[1]+14)/60)), 36.55)]
    if s == "05":
        return [("cod", 0, c[2], 27.85, WON)]
    if s == "08":
        return [("front", c[1], c[3], max(.02, 2.42-(c[2]-c[1])/60), 4.72), ("front", c[4], c[5], 6.95, 10.7)]
    if s == "10":
        return [("cod", c[1], c[4], max(29.25, DOWN-(c[2]+10-c[1])/60), 36.5), ("cod", c[5], c[6], 24.3, 27.6)]
    if s == "11":
        return [("kart", 0, c[5], max(76.65, SHELL-part(c, 1, .56)/60), 91.75),
                ("kart", c[5], c[6], max(93.05, FIRST-(part(c, 5, .5)-c[5])/60), 97.55)]
    if s == "13":
        a = part(c, 3, .5)
        return [("cod", c[3], a, 14.72, 16.45), ("cod", a, c[4], 19.45, 20.02), ("cod", c[4], c[4]+54, 20.05, 20.95),
                ("cod", c[4]+54+PEEK, c[5], 20.95, 22.62)]
    if s == "14":
        return [("cod", 0, c[3], max(24.27, WIN-(c[1]-46)/60), 34.7)]
    if s == "16":
        return [("cod", 0, c[2], 32.23, 34.72)]
    if s == "18":
        a = min(c[1], 96)
        return [("cod", 0, c[3], max(31.05, DOWN-a/60), 34.72), ("cod", c[3], c[5], 34.82, 36.55), ("cod", c[5], c[6], 24.3, 27.6)]
    return []


PEEK = 66                              # frames for which the two enemies at the end of the passage stand still


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end, *speed = table[k]
    speed = speed[0] if speed else 1.
    b = min(b, a+max(1, round((end-x)*60/speed)))
    return m, x+(max(a, min(b-1, i))-a)/60*speed, a <= i < b


def when(s, second, k=0):
    """The frame of the scene at which span k shows this source second."""
    _, a, _, x, *_ = spans(s)[k]
    return a+round((second-x)*60)


def audio_windows(s):
    """The recordings' own sound, at the same second as the picture. Very short cuts stay silent."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m != "front" and (not speed or speed[0] == 1.) and b-a >= 108:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


def beat(i, start, period=46):
    return max(0., sin(2*pi*((i-start) % period)/period))**2


# ---- pieces for recordings -----------------------------------------------------------------------------------

def full(src, by, sub="", crop=None, u=1., spot=(1908, 25, "r")):
    """A recording that fills the picture without a title band, so that its own bars stay readable. crop zooms in as u grows."""
    f = Frame("", "")
    if crop is not None and u > 0:
        box = tuple(mix(a, b, eased(u)) for a, b in zip((0, 0, 1920, 1080), crop))
        src = src.resize((1920, 1080), Image.Resampling.BICUBIC, box)
    f.im.paste(src if src.size == (1920, 1080) else src.resize((1920, 1080), Image.Resampling.BILINEAR), (0, 0))
    chip(f, *spot[:2], by+("   ·   "+sub if sub else ""), 25, WHITE, spot[2], 1., .62)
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


def veil(f, u, color=BG):
    """Darken what is already there."""
    if u > 0:
        f.im.paste(Image.blend(f.im, Image.new("RGB", f.im.size, color), clamp(u)), (0, 0))


# ---- our own figures -------------------------------------------------------------------------------------------

AIM = (22, -4, -18, -26, 72, 96, 80, 92, 6)
FLAT = (4, -4, -6, -2, 160, 172, -150, -168, 0)
SIT = (88, 2, 80, -4, 52, 98, 46, 94, 2)
LADEN = (20, -8, -16, -30, 60, 120, 50, 110, 24)
REST = (96, 78, 88, 82, 24, 20, -58, -40, -34)
RIVAL = "#6b3f2a"
HURT = "#8f3a32"


def march(q, reach=30, lean=6, arms=(38, 72, 60, 96)):
    """A walking or running pose that keeps both hands on something. q is in turns."""
    return gait(q, reach, lean)[:4]+(*arms, lean)


def pulse(f, x0, x1, y, i, period, high, color, width=6, speed=4.):
    """A line with one heartbeat after another that moves to the left. Not a recorded heartbeat."""
    shape = ((0., 0.), (.34, 0.), (.4, .16), (.46, -.1), (.52, 1.), (.6, -.44), (.67, .1), (.74, 0.), (1., 0.))
    pts, x = [], x0
    while x <= x1:
        q = ((x+speed*i)/period) % 1
        for (a, p), (b, r) in zip(shape, shape[1:]):
            if a <= q <= b:
                pts.append((x, y-high*mix(p, r, (q-a)/(b-a))))
                break
        x += 5
    traced(f, pts, 1., color, width)


def pumping(f, x, y, r, i, period, c=R):
    """A beating heart."""
    q = (i % period)/period
    heart(f, x, y, r*(1+.17*max(0., sin(2*pi*min(1., q*2.6)))), c)


def crate(f, x, y, s, w=300, h=86, c=Y, k=1., size=42):
    """A box with a worry on it; (x, y) is its centre."""
    if k <= .05:
        return
    w, h = w*k, h*k
    f.d.rounded_rectangle((x-w/2, y-h/2, x+w/2, y+h/2), radius=12, fill="#3b3222", outline=c, width=5)
    f.text(x, y, s, max(8, round(size*k)), WHITE)


def heading(f, no, words, u=1.):
    """The number and the name of one of the three conditions, at the top left of a recording."""
    chip(f, 60, 96, f"{no}  {words}", 60, Y, "l", u, .8)


@smooth(-1.1, -1.1, 1.1, 1.1)
def digits_ring(f, x, y, r, u, c=Y):
    """The rim of a stopwatch; u is the fraction of one round."""
    d = f.d
    d.ellipse((x-r, y-r, x+r, y+r), fill=DEEP, outline=GRID, width=max(4, round(r*.12)))
    if u > 0:
        d.arc((x-r, y-r, x+r, y+r), -90, -90+360*min(1., u), fill=c, width=max(4, round(r*.12)))


def stopwatch(f, x, y, r, seconds, whole, c=Y, size=None):
    """A stopwatch that shows the recording's own seconds. whole is the length of one round."""
    f.d.rounded_rectangle((x-r*.13, y-r*1.24, x+r*.13, y-r*.94), radius=6, fill=M)
    digits_ring(f, x, y, r, seconds/whole, c)
    f.text(x, y-r*.05, f"{seconds:.1f}", size or round(r*.66), WHITE)
    f.text(x, y+r*.48, "초", round(r*.3), M)


# ---- 01 · won and restless, down and relieved ---------------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    if i < c[5]:
        m, t, on = at("01", i)
        f = full(grab(m, t), COD, LIVE if on else STILL)
        won, lost, back = (when("01", q) for q in (WIN, DOWN, BACK))
        chip(f, 60, 520, "한 명을 쓰러뜨림", 54, G, "l", fade(i, won+8, 12, min(lost, c[3])+4), .8)
        chip(f, 60, 520, "내가 쓰러짐", 60, R, "l", fade(i, max(lost, c[3])+6, 12, c[4]+8), .8)
        if i >= c[4]+8:
            chip(f, 60, 520, "다시 시작", 54, G, "l", fade(i, max(back+10, c[4]+14), 12), .8)
        return f.im
    f = Frame("같은 판, 두 순간", "정지 화면 + 그림")
    left, right, ask = c[5], c[6], c[7]
    for x, second, name, col, t0, fast in ((60, WON, "이겼을 때", G, left, True), (990, FELL, "쓰러졌을 때", R, right, False)):
        u = ramp(i, t0-6, 12)
        img = grab("cod", second)
        cell(f, img if u > .5 else dimmed(img, .3+.7*u), None, (x, 176, x+870, 176+489), col if u > .5 else GRID, 1.)
        chip(f, x+22, 222, name, 46, col if u > .5 else M, "l", 1., .84)
        if u > 0:
            y = 766
            pumping(f, x+62, y-8, 24, i-t0, 26 if fast else 84, col)
            pulse(f, x+130, x+868, y+6, i, 118 if fast else 420, 62 if fast else 30, col, 6, 7. if fast else 2.4)
    if i >= ask:
        chip(f, 960, 420, "왜?", 108, Y, "c", ramp(i, ask, 12), .92, Y)
    f.text(1860, 852, COD, 26, M, "r")
    return f.im


# ---- 02 · how to measure a feeling -----------------------------------------------------------------------------------

@lru_cache(maxsize=40)
def crowd(n):
    """The first n of 36 people, in four rows of nine."""
    f = Frame("", "")
    tones = (G, "#8fc7a8", BLUE, "#c9b37a", PURPLE)
    for j in range(n):
        person(f, 1010+100*(j % 9), 356+148*(j//9), .46, "stand", 1, tones[(j*3+j//9) % 5], hair=("#4a3428", "#6b3f2a", "#2d2622")[j % 3])
    return f.im.crop((930, 200, 1900, 830))


def shooter(f, box, i, hit=0.):
    """A drawn first-person picture on a monitor: a passage, one opponent and the aiming cross."""
    x0, y0, x1, y1 = (round(q) for q in box)
    d, cx, cy = f.d, (x0+x1)/2, (y0+y1)/2
    f.d.rounded_rectangle((x0-16, y0-16, x1+16, y1+16), radius=16, fill="#3a4a44")
    d.rectangle((x0, y0, x1, y1), fill="#1b2c26")
    w, h = (x1-x0)*.17, (y1-y0)*.2
    d.polygon([(x0, y1), (x1, y1), (cx+w, cy+h), (cx-w, cy+h)], fill="#2d3f37")
    d.polygon([(x0, y0), (x1, y0), (cx+w, cy-h), (cx-w, cy-h)], fill="#16231e")
    d.rectangle((cx-w, cy-h, cx+w, cy+h), fill="#40564c")
    for a, b, p, q in ((x0, y0, cx-w, cy-h), (x1, y0, cx+w, cy-h), (x0, y1, cx-w, cy+h), (x1, y1, cx+w, cy+h)):
        d.line((a, b, p, q), fill="#40564c", width=4)
    sway = 26*sin(i*.045)
    trooper(f, cx+sway, cy+h+26, (y1-y0)/760, AIM, -1, R)
    a, b = cx+sway*.86+3*sin(i*.21), cy-6+3*sin(i*.17)
    for p, q in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        d.line((a+p*13, b+q*13, a+p*36, b+q*36), fill=WHITE, width=5)
    d.polygon([(cx+w*.6, y1), (cx+w*1.6, y1), (cx+w*.62, cy+h*1.55), (cx+w*.4, cy+h*1.62)], fill="#5b6a64")


PADS = (("미간", (0, -52)), ("눈가", (74, 12)), ("볼", (66, 46)))


def pads(f, x, y, k, i, start, active=None, names=True, reach=300):
    """Sensor pads on a face() with the same place and size, each with a wire and a name on its right."""
    for j, (name, (a, b)) in enumerate(PADS):
        u = ramp(i, start+12*j, 14)
        if u <= 0:
            continue
        px, py, ty = x+a*k, y+b*k, y+(-104+92*j)*k
        lit = active is None or name == active
        col = Y if lit else "#7f958c"
        traced(f, [(px, py), (x+158*k, ty), (x+158*k+60, ty)], u, col, 5)
        r = 11*k*(1+(.25*beat(i, start, 34) if active and lit else 0))
        f.d.ellipse((px-r, py-r, px+r, py+r), fill=WHITE, outline=col, width=5)
        if names and u > .8:
            f.text(x+158*k+76, ty, name, 50, col, "l")


def fingers(x, y, k):
    """Where the pads on the two middle fingers of hand(..., "paper") sit."""
    return (x-13*k, y-68*k), (x+13*k, y-66*k)


def s02(grab, i, n):
    c = starts("02")
    f = Frame("기분을 재는 방법", DRAWN)
    if i < c[2]:
        shooter(f, (110, 260, 810, 660), i)
        f.d.rectangle((430, 676, 490, 716), fill="#3a4a44")
        f.d.rounded_rectangle((330, 712, 590, 732), radius=8, fill="#3a4a44")
        f.text(460, 790, "총싸움 게임", 46, M)
        if i < c[1]:
            u = ramp(i, 10, 16)
            pumping(f, 1390, 410, 74*u, i, 44)
            chip(f, 1390, 700, "이 기분을 어떻게 잴까?", 60, Y, "c", ramp(i, 26, 14), 0.)
        else:
            k = max(1, min(36, round(36*ramp(i, c[1], min(80, .7*(c[2]-c[1]))))))
            f.im.paste(crowd(k), (930, 170))
            chip(f, 1410, 828, f"젊은 어른 {k}명", 52, WHITE, "c", ramp(i, c[1]+4, 10), 0.)
        return f.im
    if i < c[3]:
        t = c[2]
        face(f, 420, 464, 1.64, .12)
        pads(f, 420, 464, 1.64, i, t+6)
        hand(f, 1390, 560, 2.5, "paper")
        for j, (a, b) in enumerate(fingers(1390, 560, 2.5)):
            u = ramp(i, t+44+8*j, 12)
            if u > 0:
                traced(f, [(a, b), (a+(34 if j else -34), b-150), (1700, 330)], u, Y, 5)
                f.d.rounded_rectangle((a-24, b-20, a+24, b+20), radius=10, fill=WHITE, outline=Y, width=5)
        for name, x, q in (("얼굴 근육", 420, t+10), ("손의 땀", 1390, t+44)):
            chip(f, x, 846, name, 50, WHITE, "c", ramp(i, q, 12), 0.)
        panel(f, (1640, 270, 1840, 400), DEEP, Y)
        pulse(f, 1662, 1818, 342, i, 86, 34, Y, 5, 3.)
        return f.im
    if i < c[5]:
        t = c[3]
        wet = ramp(i, t+10, max(40, .5*(c[4]-t)))
        hx, hy, k = 470, 560, 2.9
        hand(f, hx, hy, k, "paper")
        for j, (a, b, r) in enumerate(((-24, 12, 15), (6, 34, 19), (22, 2, 14), (-10, -8, 12), (30, 48, 15), (-30, 44, 13))):
            q = clamp(wet*6-j)
            if q > .1:
                drop(f, hx+a*k, hy+b*k+10*q, r*q*1.25)
        p, q = fingers(hx, hy, k)
        bx, by = 1130, 420
        ways = ([p, (p[0], 236), (bx, 236), (bx, by-96)], [q, (q[0]+60, 300), (880, 300), (880, 640), (bx, 640), (bx, by+92)])
        for w in ways:
            traced(f, w, ramp(i, t, 16), GRID if wet < .1 else tint_y(wet), 8)
        for a, b in (p, q):
            f.d.rounded_rectangle((a-26, b-22, a+26, b+22), radius=10, fill=WHITE, outline=Y, width=5)
        if wet > .15:                      # small charges run along the wire, faster when it is wet
            for w in ways:
                for z in range(5):
                    a, b = along(w, ((i*(.0022+.0044*wet)+z/5) % 1))
                    f.d.ellipse((a-9, b-9, a+9, b+9), fill=Y)
        glow(f, bx, by-30, 210, Y, .75*wet)
        bulb(f, bx, by, 1.15, wet)
        if i < c[4]:
            for j, (s, col) in enumerate((("긴장한다", R), ("땀이 난다", BLUE), ("전기가 더 잘 통한다", Y))):
                q = t+[0, .24, .56][j]*(c[4]-t)
                y = 330+150*j
                chip(f, 1330, y, s, 56, col, "l", ramp(i, q, 12), 0.)
                if j:
                    traced(f, [(1386, y-104), (1386, y-48)], ramp(i, q-6, 10), M, 7, True)
        else:
            u = ramp(i, c[4], 12)
            panel(f, (1300, 300, 1860, 640), DEEP, Y, 6)
            chip(f, 1580, 392, "피부 전도도", 76, Y, "c", u, 0.)
            chip(f, 1580, 482, "Skin Conductance", 50, WHITE, "c", u, 0.)
            f.text(1580, 572, "피부에 전기가 통하는 정도", 38, M)
        return f.im
    t = c[5]
    u = ramp(i, t+8, 34)
    face(f, 560, 490, 1.85, .05+.95*u)
    pads(f, 560, 490, 1.85, i, t-60, "볼", True)
    chip(f, 1500, 380, "볼 근육", 76, Y, "c", ramp(i, t+4, 12), 0.)
    chip(f, 1500, 480, "웃을 때 올라간다", 54, WHITE, "c", ramp(i, t+22, 12), 0.)
    if i >= t+40:
        f.text(1500, 610, "근전도 · EMG", 44, M)
        f.text(1500, 672, "근육이 움직일 때 나오는 약한 전기", 36, M)
    return f.im


def tint_y(u):
    a, b = (0x2c, 0x41, 0x3a), (0xf8, 0xd6, 0x82)
    return "#"+"".join(f"{round(mix(p, q, clamp(u))):02x}" for p, q in zip(a, b))


def along(points, u):
    """The point at the fraction u of a polyline."""
    parts = [((b[0]-a[0])**2+(b[1]-a[1])**2)**.5 for a, b in zip(points, points[1:])]
    left = clamp(u)*sum(parts)
    for (a, b), n in zip(zip(points, points[1:]), parts):
        if left <= n:
            return mix(a[0], b[0], left/n), mix(a[1], b[1], left/n)
        left -= n
    return points[-1]


# ---- 03 · the wrong way round --------------------------------------------------------------------------------------------

def signal(f, x, y, name, up, u, c):
    """The name of a signal and an arrow for its direction. The arrow has one size: only the direction is known here."""
    if u <= 0:
        return
    chip(f, x, y, name, 50, WHITE, "l", u, 0.)
    block_arrow(f, x+350, y, 58, up, u, c)


def block_arrow(f, x, y, h, up, u, c):
    """A thick arrow of the half height h that grows out of its tail."""
    s = -1 if up else 1
    tail = y-s*h
    at_ = lambda a, q: (x+a, tail+s*2*h*q*u)
    big = Big(f, x-44, y-h-4, x+44, y+h+4)
    big.d.polygon([big.at(*at_(a, q)) for a, q in ((-17, 0), (17, 0), (17, .5), (42, .5), (0, 1), (-42, .5), (-17, .5))], fill=c)
    big.back(f)


def s03(grab, i, n):
    c = starts("03")
    f = Frame("얼굴과 땀이 알려 준 것", DRAWN)
    turn = ramp(i, c[1]+4, 22)                             # the smile we expect fades into what was found
    for side_, x0, name, col, t0 in (("won", 60, "상대를 쓰러뜨렸을 때", G, 0), ("lost", 990, "내 캐릭터가 쓰러졌을 때", R, c[4])):
        u = ramp(i, t0, 14)
        if u <= .02:
            panel(f, (x0, 176, x0+870, 840), "#101b17", GRID)
            f.text(x0+435, 510, "?", 150, GRID)
            continue
        panel(f, (x0, 176, x0+870, 840), DEEP, col, 6)
        f.text(x0+435, 226, name, 50, col)
        ground = 440
        f.d.line((x0+40, ground, x0+830, ground), fill="#3a5149", width=5)
        q = ramp(i, t0+12, 16)
        mine, foe_ = (0., -88*q) if side_ == "won" else (-88*q, 0.)
        trooper(f, x0+(300 if side_ == "won" else 330), ground-(16*q if mine else 0), .62, FLAT if mine < -60 else AIM, 1, G, mine > -60, mine)
        trooper(f, x0+(590 if side_ == "won" else 610), ground-(16*q if foe_ else 0), .62, FLAT if foe_ < -60 else AIM, -1, R,
                foe_ > -60, foe_)
        if side_ == "won":
            smile, worry, sweat = .8*(1-turn), .8*turn, ramp(i, c[2]+4, 20)
        else:
            q = ramp(i, c[5], 18)
            smile, worry, sweat = .92*q, .3*(1-q), ramp(i, c[4]+20, 20)
        face(f, x0+210, 640, .98, smile, worry, sweat)
        if side_ == "won":
            if i < c[1]+4:
                bubble(f, (x0+430, 540, x0+800, 690), (x0+340, 640), ["기쁘겠지?"], 58, Y, M)
            else:
                signal(f, x0+430, 560, "피부 전도도", True, ramp(i, c[2]+2, 14), Y)
                signal(f, x0+430, 690, "웃는 근육", False, ramp(i, part(c, 2, .5), 14), BLUE)
                chip(f, x0+600, 800, "기쁨보다 불안", 52, Y, "c", ramp(i, c[3]+4, 12), 0.)
        else:
            signal(f, x0+430, 560, "피부 전도도", True, ramp(i, c[4]+34, 14), Y)
            signal(f, x0+430, 690, "웃는 근육", True, ramp(i, c[5]+4, 14), Y)
            chip(f, x0+600, 800, "오히려 웃는 쪽", 52, Y, "c", ramp(i, c[5]+28, 12), 0.)
    if c[1] <= i < c[2]+10:
        chip(f, 960, 500, "거꾸로!", 92, Y, "c", fade(i, c[1]+4, 10, c[2]+10), .94, Y)
    f.text(960, 866, "화살표는 방향만 뜻해요   ·   Ravaja 외, 2008", 30, M)
    return f.im


# ---- 04 · hide-and-seek ------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=1)
def yard():
    """An evening yard with a tree, seen from the side."""
    f = Frame("", "")
    sky = Image.linear_gradient("L").resize((1920, 620)).point(lambda v: round(v*.5))
    f.im.paste(Image.new("RGB", (1920, 620), "#2f5a63"), (0, 150), sky)
    f.d.rectangle((0, 770, 1920, 890), fill="#24382f")
    f.d.rectangle((0, 770, 1920, 782), fill="#4c7a66")
    tree(f, 330, 776, 1.9)
    tree(f, 1800, 776, 2.2)
    for x in range(40, 1900, 86):
        f.d.polygon([(x, 782), (x+7, 760), (x+13, 782)], fill="#4c7a66")
    return f.im


HIDE = (74, -40, 46, -66, 60, 138, 40, 128, 16)
LAUGH = (8, 4, -10, -4, 40, 118, 26, 104, -12)


def s04(grab, i, n):
    c = starts("04")
    f = Frame("", "")
    f.im.paste(yard(), (0, 0))
    f.text(86, 80, "숨바꼭질", 55, Y, "l")
    f.text(1834, 83, DRAWN, 32, M, "r")
    f.d.line((86, 145, 1834, 145), fill=GRID, width=3)
    ground, wall = 776, 1080
    found = c[3]
    near = clamp((i-c[1])/max(1, found-8-c[1]))            # how close the footsteps are
    x = mix(180, 960, eased(near))
    loose = ramp(i, c[4], 16)
    # the one who hides, behind the wall
    if i < found:
        hx, pose, tilt = wall+150, HIDE, 0.
        shake = near*3*sin(i*1.1)
    else:
        hop = 34*abs(sin(pi*min(1., (i-found)/20)))
        hx, shake = wall+150+30*ramp(i, found, 16), 0.
        rest = ramp(i, c[5]+6, 26)
        pose = between(between(HIDE, "cheer", ramp(i, found, 10)), LAUGH, loose)
        pose = between(pose, REST, rest) if rest > 0 else pose
        if loose > 0 and rest < .5:
            pose = (*pose[:8], pose[8]+5*sin(i*.55))
        ground_h = hop*(1-loose)
    person(f, hx+shake, ground-(ground_h if i >= found else 0), 1.24, pose, -1, Y, hair=RIVAL)
    bricks(f, (wall, 452, wall+66, ground), "#a5674c", "#6d4232", 34, 46)
    # the seeker
    if i < found:
        walking = 0 < near < .98
        p = march(i/44., 28, 4, (18, 40, -14, 10)) if walking else POSES["stand"]
        person(f, x, ground, 1.3, p, 1, G)
        if walking:
            for z in range(3):
                a = x-70-90*z
                if a > 60:
                    f.d.ellipse((a-20, ground+12, a+20, ground+24), fill="#16241e")
    else:
        lean = ramp(i, found, 10)
        p = between("stand", (10, 4, -12, -6, 96, 104, -20, 10, 14), lean)
        p = between(p, LAUGH, loose) if loose > 0 else p
        if loose > 0:
            p = (*p[:8], p[8]+5*sin(i*.5+1))
        person(f, 980, ground, 1.3, p, 1, G)
        bubble(f, (520, 300, 880, 430), (962, 470), ["찾았다!" if i < c[4] else "하하하!"], 68, Y if i < c[4] else WHITE, M)
    if loose > 0:
        bubble(f, (1330, 300, 1690, 430), (hx+40, 520 if i < c[5] else 600), ["하하하!" if i < c[5] else "휴…"], 68, WHITE, M)
    # the heart of the one who hides
    if c[1] <= i < found+6 or i >= c[4]:
        period = 52-34*near if i < found+6 else 84
        turn = beats(i, c[1], found, 52, 18) if i < found+6 else (i-c[4])/84
        q = (turn % 1)
        size = (34+26*near if i < found+6 else 30)*(1+.2*max(0., sin(2*pi*min(1., q*2.2))))
        heart(f, wall+150, 390 if i < found+6 else 250, size, R)
        if i < found+6:
            chip(f, wall+296, 390, "쿵쿵" if near < .5 else "쿵쿵쿵쿵!", 52+10*near, R, "l", ramp(i, c[1]+4, 10), 0.)
    if c[2] <= i < found:
        chip(f, x+20, 372, "저벅저벅", 50, WHITE, "c", ramp(i, c[2], 10), 0.)
    for j, s in enumerate(("숨 참기", "웅크리기", "조용히 하기")):
        t0 = c[1]+20+26*j
        late = max(0, i-c[5]-12-10*j)
        y = 520+76*j+.42*late**2
        if i >= t0 and y < 830:
            chip(f, wall+330, y, s, 44, WHITE if not late else M, "l", ramp(i, t0, 10)*(1-clamp((y-740)/90)), .82, Y if not late else GRID)
    return f.im


def beats(i, start, end, slow, fast):
    """How many heartbeats have passed when the time for one beat goes from slow to fast frames."""
    u = clamp((i-start)/max(1, end-start))
    a, b = 1/slow, 1/fast
    return max(0, i-start)*a+.5*(b-a)*u*max(0, min(i, end)-start)


# ---- 05 · what the winner carries ------------------------------------------------------------------------------------------------

LOADS = (("체력 48%", R), ("총알 17발", Y), ("다음 상대", BLUE))


def carrier(f, x, y, k, i, u=1., moving=True, tone=G, face_=1):
    """Someone who walks under a pile of worries. u is how many of them are already on the back."""
    q = i/62. if moving else 0.
    p = march(q, 20, 26, (64, 118, 52, 108)) if moving else LADEN
    trooper(f, x, y, k, p, face_, tone, False)
    j = joints(x, y, k, p, face_)
    bx, by = j["chest"][0]-face_*138*k, j["chest"][1]+4*k
    wood = round(11*k)
    f.d.line((j["hip"][0]-20*face_*k, j["hip"][1]-8*k, bx-98*face_*k, by+46*k), fill="#8e7243", width=wood)      # a carrying frame
    f.d.line((j["chest"][0], j["chest"][1]-4*k, bx+88*face_*k, by+42*k), fill="#b08d55", width=round(8*k))
    for z, (s, col) in enumerate(LOADS):
        v = pop(i, u+18*z, 14) if u is not None else 1.
        crate(f, bx-8*face_*z, by-z*82*k, s, 268, 88, col, k*.86*min(1.06, v), 46)


def s05(grab, i, n):
    c = starts("05")
    if i < c[3]:
        m, t, on = at("05", i)
        f = full(grab(m, t), COD, LIVE if on else STILL)
        a, b = ramp(i, c[2]+6, 12), ramp(i, part(c, 2, .55), 12)
        if a > 0:
            veil(f, .45*a)
            y = inset(f, grab("cod", WON), (36, 946, 336, 1014), 500, 430, 800, R, a)
            chip(f, 500, y+58, "체력 48%", 66, R, "c", a, .8)
        if b > 0:
            y = inset(f, grab("cod", WON), (1440, 904, 1560, 990), 1420, 372, 420, Y, b)
            chip(f, 1420, y+58, "총알 30발 가운데 17발", 60, Y, "c", b, .8)
        return f.im
    f = Frame("이긴 사람이 지고 가는 것", DRAWN)
    ground = 800
    f.d.rectangle((60, ground, 1860, ground+10), fill="#3a5149")
    t = c[4]
    lost = 1-.68*ramp(i, t, 20) if i < c[5] else .32+.68*ramp(i, c[5]+70, 24)
    x = mix(520, 640, clamp((i-c[3])/max(1, n-c[3])))
    keep = f.im.copy()
    carrier(f, x, ground, 1.32, i, c[3]+6)
    chip(f, 420, 230, "이긴 사람", 58, G, "c", ramp(i, c[3]+4, 10), 0.)
    for z in range(3):                                     # sweat of the one who carries
        q = ((i+22*z) % 66)/66
        if i > c[3]+70:
            drop(f, x+120+40*q, 372+110*q+20*z, 11*(1-.4*q))
    if lost < 1:
        f.im.paste(Image.blend(keep, f.im, max(.32, lost)), (0, 0))
    if i >= t:
        # the one who falls lets everything drop at once
        q = ramp(i, t+22, 18)
        fx = 1300
        tilt = -88*q
        trooper(f, fx, ground-26*q, 1.32, between(LADEN, FLAT, q), 1, R, False, tilt)
        for z, (s, col) in enumerate(LOADS):
            sx, sy = fx-146-10*z, 548-108*z
            ex, ey = (1480, 1738, 1612)[z], (ground-44, ground-44, ground-132)[z]
            v = clamp((i-t-20-4*z)/26)
            arc = -150*4*v*(1-v)
            crate(f, mix(sx, ex, v), mix(sy, ey, v*v)+arc, s, 250, 86, col, 1., 44)
        chip(f, 1330, 230, "쓰러진 사람", 58, R, "c", ramp(i, t+2, 10), 0.)
        if i >= c[5]:
            a, b = ramp(i, c[5]+4, 12), ramp(i, part(c, 5, .5), 12)
            chip(f, 1330, 390, "아쉽다", 62, M, "c", a, 0.)
            chip(f, 1330, 490, "그런데 홀가분하다", 66, Y, "c", b, 0.)
            if b > 0:
                z = ((i-part(c, 5, .5)) % 70)/70
                puff(f, 940-70*z, 680-60*z, .6+.7*z, tint_m(1-z))
    return f.im


def tint_m(u):
    a, b = (0x09, 0x12, 0x0f), (0xab, 0xc0, 0xb7)
    return "#"+"".join(f"{round(mix(p, q, clamp(u))):02x}" for p, q in zip(a, b))


# ---- 06 · not every loss feels light -----------------------------------------------------------------------------------------------

CONDITIONS = ("너무 슬프지 않게", "금방 다시 뛰게", "승부가 남아 있게")


def board_icon(f, j, x, y, k, i):
    """The picture on one of the three condition cards."""
    if j == 0:                                             # a playing piece that goes back to its start
        f.d.ellipse((x-96*k, y+34*k, x+96*k, y+86*k), fill="#1a2a24")
        piece(f, x, y+20*k, 58*k, G)
        pts = [(x+120*k*cos(pi*q/12), y+10*k-108*k*sin(pi*q/12)) for q in range(1, 12)]
        traced(f, pts, 1., Y, 10*k, True)
    elif j == 1:
        person(f, x-10*k, y+92*k, .74*k, gait(i/30., 46, 12), 1, G)
        for z in range(3):
            f.d.line((x-150*k, y-40*k+44*z*k, x-(92+14*z)*k, y-40*k+44*z*k), fill=Y, width=max(3, round(8*k)))
    else:
        panel(f, (x-140*k, y-70*k, x+140*k, y+80*k), "#16241e", M, 6, 18)
        f.text(x-74*k, y+6*k, "1", 92*k, G)
        f.text(x, y, ":", 76*k, WHITE)
        f.text(x+74*k, y+6*k, "1", 92*k, R)


def condition_cards(f, i, start, focus=None, y0=230, step=14):
    for j, words in enumerate(CONDITIONS):
        u = pop(i, start+step*j, 16)
        if u <= .05:
            continue
        x = 340+620*j
        hot = focus == j
        w, h = 560*min(1.02, u), 520*min(1.02, u)
        cy = y0+260
        panel(f, (x-w/2, cy-h/2, x+w/2, cy+h/2), DEEP, Y if hot else GRID if focus is not None else M, 8 if hot else 5, 26)
        if u > .8:
            f.d.ellipse((x-34, y0+26, x+34, y0+94), outline=Y, width=6)
            f.text(x, y0+60, str(j+1), 44, Y)
            board_icon(f, j, x, y0+240, 1., i)
            f.text(x, y0+444, words, 56, WHITE if focus in (None, j) else "#7f958c")


def s06(grab, i, n):
    c = starts("06")
    if i >= c[2]:
        f = Frame("홀가분하게 지는 세 조건", DRAWN)
        condition_cards(f, i, c[2]+2, 0 if i >= c[3] else None)
        return f.im
    f = Frame("모든 패배가 홀가분할까?", DRAWN)
    ground, off = 806, c[1]+22
    f.d.rectangle((60, ground, 1860, ground+10), fill="#3a5149")
    # the television
    box = (1010, 270, 1610, 610)
    f.d.rectangle((1290, 616, 1330, 720), fill="#3a4a44")
    f.d.rounded_rectangle((1130, 716, 1490, ground), radius=12, fill="#2f3f38")
    f.d.rounded_rectangle((box[0]-16, box[1]-16, box[2]+16, box[3]+16), radius=16, fill="#3a4a44")
    f.d.rectangle(box, fill="#0c1512")
    if i < off:
        f.d.rectangle(box, fill="#3a1f1c")
        f.text(1310, 400, "졌습니다", 92, R)
        f.text(1310, 520, f"{3+min(4, i//24)}번째", 54, "#e9b8ad")
    else:
        q = clamp((i-off)/12)
        if q < 1:
            h = 170*(1-q)**2+4
            f.d.rectangle((mix(box[0], 1310, max(0., q-.5)*2), 440-h, mix(box[2], 1310, max(0., q-.5)*2), 440+h), fill="#e9d9d4")
    leave = ramp(i, off+16, 40)
    face_ = 1 if i < off+16 else -1
    if i < off+16:
        u = ramp(i, c[1], 12)
        p = between("ready", "point", u)
        x = 660
        f_shake = 3*sin(i*.9)*(1-u)
    else:
        x, p, f_shake = 660-330*clamp((i-off-16)/70), march(i/34., 34, 10, (10, 40, -14, 20)), 0
    person(f, x+f_shake, ground, 1.42, p, face_, G)
    if i < off+16:
        j = joints(x, ground, 1.42, p, 1)
        a, b = j["hand"]
        f.d.rounded_rectangle((a-8, b-14, a+42, b+8), radius=6, fill="#8b9a93")
    hx = x+8*face_
    if i >= 8:
        for z in range(3):                                 # anger above the head
            q = ((i+20*z) % 54)/54
            puff(f, hx+(z-1)*60, 400-70*q, .42+.3*q, tint_r(1-q))
    if i >= off+10:
        chip(f, 1310, 440, "꺼 버렸다", 60, M, "c", ramp(i, off+14, 12), 0.)
    return f.im


def tint_r(u):
    a, b = (0x09, 0x12, 0x0f), (0xff, 0x90, 0x7e)
    return "#"+"".join(f"{round(mix(p, q, clamp(u))):02x}" for p, q in zip(a, b))


# ---- 07 · a piece on the yut board --------------------------------------------------------------------------------------------------

YX0, YY0, YX1, YY1 = 180, 278, 720, 818
YS = (YX1-YX0)/5


def spot(n):
    """The place number n on the way round: 0 is the start in the corner at the bottom right, 5 the corner at the top right."""
    n = n % 20
    if n <= 5:
        return YX1, YY1-YS*n
    if n <= 10:
        return YX1-YS*(n-5), YY0
    if n <= 15:
        return YX0, YY0+YS*(n-10)
    return YX0+YS*(n-15), YY1


@lru_cache(maxsize=1)
def yut_board():
    """A yut board: twenty places round the edge, nine on the two diagonals."""
    k = 2
    im = Image.new("RGB", (1920*k//2, 1080*k), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((k*(YX0-70), k*(YY0-46), k*(YX1+70), k*(YY1+52)), radius=30*k, fill="#4a3a26", outline="#7a6242", width=6*k)
    line = lambda a, b: d.line((k*a[0], k*a[1], k*b[0], k*b[1]), fill="#8f7550", width=5*k)
    for a, b in ((0, 5), (5, 10), (10, 15), (15, 20), (0, 10), (5, 15)):
        line(spot(a), spot(b))
    dots = [(spot(n), n % 5 == 0) for n in range(20)]
    for a, b in ((0, 10), (5, 15)):
        for q in (1, 2, 3, 4, 5):
            dots.append((tuple(mix(p, r, q/6) for p, r in zip(spot(a), spot(b))), q == 3))
    for (x, y), big in dots:
        r = 31 if big else 21
        d.ellipse((k*(x-r), k*(y-r), k*(x+r), k*(y+r)), fill="#d9c493", outline="#6b5436", width=4*k)
        if big:
            d.ellipse((k*(x-19), k*(y-19), k*(x+19), k*(y+19)), outline="#6b5436", width=4*k)
    return im.resize((960, 1080), Image.Resampling.LANCZOS)


@smooth(-1.3, -1.9, 1.3, .9)
def piece(f, x, y, r, c=G):
    """A round playing piece with a small horse's head: the pieces of this game are called horses."""
    d = f.d
    d.ellipse((x-r, y-.36*r, x+r, y+.64*r), fill="#12201a")
    d.ellipse((x-r, y-.52*r, x+r, y+.48*r), fill=c, outline="#12201a", width=max(1, round(.06*r)))
    p = [(-.42, .1), (-.4, -.75), (-.2, -1.35), (-.02, -1.75), (.1, -1.4), (.44, -1.12), (.78, -.72), (.66, -.5), (.24, -.62), (.3, .1)]
    d.polygon([(x+a*r, y+b*r) for a, b in p], fill=c, outline="#12201a", width=max(1, round(.05*r)))
    d.ellipse((x+.14*r, y-1.1*r, x+.28*r, y-.96*r), fill="#12201a")


def hopped(i, start, first, last, frames=13):
    """The place of a piece that goes from place first to place last, one hop after another."""
    n = last-first
    q = clamp((i-start)/(frames*n))*n
    j = min(n-1, int(q)) if n else 0
    a, b = spot(first+j), spot(first+j+1)
    u = q-j
    return mix(a[0], b[0], eased(u)), mix(a[1], b[1], eased(u))-52*4*u*(1-u), q >= n


def s07(grab, i, n):
    c = starts("07")
    f = Frame("첫째, 너무 슬프지 않게", DRAWN)
    f.im.paste(yut_board().crop((0, 160, 960, 880)), (0, 160))
    hit = c[1]+12+13*4                                     # the red piece lands on ours
    again = c[3]+8
    if i < hit:
        x, y, _ = hopped(i, 14, 3, 8, 15)
    elif i < again:
        u = eased((i-hit-2)/34)
        (ax, ay), (bx, by) = spot(8), (spot(0)[0]+8, spot(0)[1]+4)
        x, y = mix(ax, bx, u), mix(ay, by, u)-170*4*u*(1-u)
    else:
        x, y, _ = hopped(i, again, 0, 7, 18)
    rx, ry, _ = hopped(i, c[1]+12, 4, 8, 13)
    if i < c[1]+12:
        rx, ry = spot(4)
    first, second = ((rx, ry, R), (x, y, G)) if y > ry else ((x, y, G), (rx, ry, R))
    for a, b, col in (first, second):
        piece(f, a, b, 38, col)
    q = i-hit
    if 0 <= q < 18:
        burst(f, spot(8)[0], spot(8)[1]-20, .95*(.5+.5*min(1., q/4)), R, q*.03)
    if i < hit:
        chip(f, x, y-108 if y > 420 else y+76, "내 말", 40, G, "c", ramp(i, 4, 10), .82)
    # the right half: how it feels, then the character that stands on the same kind of piece
    if i < c[4]:
        if i >= hit:
            u = ramp(i, hit+4, 14)
            calm = ramp(i, again, 24)
            face(f, 1400, 450, 1.35*max(.02, u), .55*calm, .7*(1-calm))
            chip(f, 1400, 780, "아깝다!" if i < c[2] else "눈물이 날 정도는 아니다" if i < c[3] else "다시 달리면 된다", 62,
                 Y if i >= c[3] else WHITE, "c", 1., 0.)
            if c[2] <= i < c[3]:
                u = ramp(i, c[2]+8, 12)
                drop(f, 1712, 430, 40*u, BLUE)
                cross(f, 1712, 410, 58*max(.02, u), R, 12)
        elif i >= c[1]:
            chip(f, 1400, 500, "상대 말이 온다", 60, R, "c", fade(i, c[1]+6, 10, hit+4), 0.)
        else:
            chip(f, 1400, 500, "말을 옮기는 놀이, 윷놀이", 56, WHITE, "c", ramp(i, 16, 12), 0.)
        return f.im
    if i < c[5]:
        t = c[4]
        f.d.ellipse((1240, 700, 1560, 800), fill="#12201a")
        f.d.ellipse((1240, 676, 1560, 776), fill=G, outline="#12201a", width=5)
        q = pop(i, t+4, 14)
        trooper(f, 1400, 730, 1.5*min(1.03, q), between(AIM, "ready", .5+.5*sin(i*.05)), 1, G)
        u = ramp(i, t+22, 26)
        traced(f, bow((x+54, y-30), (1236, 700), 90), u, Y, 7, True)
        chip(f, 1400, 236, "내가 움직이는 말", 62, Y, "c", ramp(i, t+34, 12), 0.)
        return f.im
    t = c[5]
    f.text(1400, 226, "쓰러질 때마다 슬펐다면?", 56, M)
    span = max(60, n-t)
    k = clamp((i-t-10)/(.62*span))
    fill = min(1., .12+.9*k)
    face(f, 1400, 470, 1.2, 0., 1., 0., (i*.028) % 1+.001 if k > .06 else 0.)
    for j in range(5):
        on = k*5 > j+.35
        x0 = 1080+160*j
        tr = -88*eased(clamp((k*5-j-.05)*2.2))
        trooper(f, x0, 838-(9 if tr < -60 else 0), .4, FLAT if tr < -60 else AIM, 1, G if not on else "#5d7369", tr > -60, tr)
    f.text(1080, 712, "슬픔", 40, BLUE, "l")
    f.d.rounded_rectangle((1190, 692, 1720, 732), radius=16, fill=GRID)
    f.d.rounded_rectangle((1190, 692, 1190+max(34, 530*fill), 732), radius=16, fill=R if fill > .97 else BLUE)
    if fill > .97:
        bubble(f, (1572, 292, 1872, 404), (1530, 540), ["그만할래!"], 56, R, R)
    return f.im


# ---- 08 · a name and two years -------------------------------------------------------------------------------------------------------

def s08(grab, i, n):
    c = starts("08")
    if i < c[1]:
        f = full(dimmed(grab("front", .02), .5), FRONT, STILL)
        chip(f, 960, 470, "쓰러지는 순간을", 76, WHITE, "c", ramp(i, 6, 12), 0.)
        chip(f, 960, 590, "일부러 무겁게", 96, Y, "c", ramp(i, 26, 14), 0.)
        return f.im
    if i < c[4]:
        m, t, on = at("08", i, 0)
        f = full(grab(m, t), FRONT, LIVE if on else STILL)
        if i >= c[3]:
            a, b = ramp(i, c[3]+6, 12), ramp(i, part(c, 3, .42), 12)
            if a > 0:
                traced(f, [(1470, 438), (1372, 438)], a, Y, 7, True)
                chip(f, 1474, 436, "이름", 52, Y, "l", a, 0.)
            if b > 0:
                traced(f, [(688, 540), (688, 562), (1232, 562), (1232, 540)], b, Y, 6)
                chip(f, 960, 616, "태어난 해 – 세상을 떠난 해", 52, Y, "c", b, 0.)
        return f.im
    if i < c[5]:
        m, t, on = at("08", i, 1)
        f = full(grab(m, t), FRONT, LIVE if on else STILL)
        chip(f, 960, 250, "다른 병사의 눈", 66, WHITE, "c", fade(i, c[4]+42, 14), .7)
        return f.im
    f = full(grab("front", 4.7), FRONT, STILL)
    u = ramp(i, c[5]+4, 26)
    sink = 26*u+5*sin(i*.05)
    x, y = 960, 690
    pumping(f, x, y+sink, 44, i, 88, "#c96a5c")
    f.d.line((x, y+sink+100, x, y+sink+118), fill=M, width=8)
    f.d.polygon([(x-54, y+sink+118), (x+54, y+sink+118), (x+78, y+sink+176), (x-78, y+sink+176)], fill="#6f7f78")
    chip(f, x+150, y+30, "무거워진 마음", 58, WHITE, "l", ramp(i, c[5]+16, 14), 0.)
    return f.im


# ---- 09 · heavy or light -------------------------------------------------------------------------------------------------------------

def monitor(f, box, fill="#1b2c26"):
    x0, y0, x1, y1 = box
    cx = (x0+x1)/2
    f.d.rectangle((cx-22, y1+14, cx+22, y1+44), fill="#3a4a44")
    f.d.rounded_rectangle((cx-120, y1+40, cx+120, y1+58), radius=8, fill="#3a4a44")
    f.d.rounded_rectangle((x0-16, y0-16, x1+16, y1+16), radius=16, fill="#3a4a44")
    f.d.rectangle(box, fill=fill)


def s09(grab, i, n):
    c = starts("09")
    f = Frame("쓰러진 뒤에 어떤 기분을 남길까?", DRAWN)
    boxes = ((110, 214, 910, 654), (1010, 214, 1810, 654))
    for j, box in enumerate(boxes):
        x0, y0, x1, y1 = box
        cx, ground, t = (x0+x1)/2, y1-52, c[1+j]
        monitor(f, box)
        around = f.im.copy()
        f.d.rectangle((x0, ground, x1, y1), fill="#2d3f37")
        idle = between("ready", AIM, .5+.5*sin(i*.06+j))
        if j == 0:
            q = ramp(i, t+8, 18)
            tr = -88*q
            trooper(f, cx+90*q, ground-24*q, 1.24, between(idle, FLAT, q), 1, G, q < .6, tr)
            dark = ramp(i, t+34, 34)
            if dark > 0:
                part_ = f.im.crop((x0, y0, x1+1, y1+1))
                f.im.paste(Image.blend(part_, Image.new("RGB", part_.size, "#050907"), .94*dark), (x0, y0))
                u = ramp(i, t+62, 22)
                if u > 0:
                    chip(f, cx, 392, "이름", 84, WHITE, "c", u, 0.)
                    chip(f, cx, 488, "태어난 해 – 세상을 떠난 해", 44, M, "c", u, 0.)
        else:
            k = (i-t) % 132 if i >= t else -1              # falls, gets up, runs out on the right and in again on the left
            down, up = ramp(k, 6, 9) if k >= 0 else 0., ramp(k, 28, 10) if k >= 0 else 0.
            q = down*(1-up)
            home = cx-40
            x = home if k < 40 else mix(home, x1+190, (k-40)/46) if k < 86 else mix(x0-190, home, (k-86)/46)
            pose = march(k/30., 44, 10) if k >= 40 else between(idle, FLAT, q)
            hop = 46*4*up*(1-up)
            trooper(f, x+90*q, ground-24*q-hop, 1.24, pose, 1, G, q < .6, -88*q)
            if 8 <= k < 24:
                burst(f, x-70, ground-140, .7*min(1., (k-6)/6), Y, .1*k)
        seen = f.im.crop((x0, y0, x1+1, y1+1))
        f.im.paste(around, (0, 0))
        f.im.paste(seen, (x0, y0))
        u = ramp(i, t+4, 12)
        hot = i >= t
        f.text(cx, 762, ("이름을 보여 준다", "가볍게 쓰러뜨린다")[j], 56, (R, G)[j] if hot else "#7f958c")
        if i >= c[3]:
            v = ramp(i, c[3]+6+16*j, 14)
            chip(f, cx, 844, ("→  마음이 무겁다", "→  한 번 더!")[j], 54, WHITE, "c", v, 0.)
        if i >= c[4]:
            s = (i-c[4])//34 % 2
            if s == j or i > n-24:
                frame_box(f, (x0-30, y0-30, x1+30, y1+30), Y, 8, 22)
    if i >= c[4]:
        chip(f, 960, 800, "먼저 정하기", 72, Y, "c", ramp(i, c[4], 12), .94, Y)
    return f.im


# ---- 10 · back on our feet -----------------------------------------------------------------------------------------------------------------

def s10(grab, i, n):
    c = starts("10")
    if i < c[1]:
        f = Frame("둘째, 금방 다시 뛰게", DRAWN)
        ground = 760
        f.d.rectangle((60, ground, 1860, ground+10), fill="#3a5149")
        q = ramp(i, 16, 12)*(1-ramp(i, 58, 12))
        x = 700 if i < 70 else 700+(i-70)*9.5
        pose = march((i-70)/28., 46, 12) if i >= 70 else between("ready", FLAT, q)
        if x < 1980:
            trooper(f, x+110*q, ground-28*q, 1.6, pose, 1, G, q < .6, -88*q)
        if 18 <= i < 40:
            burst(f, 620, ground-190, .95*min(1., (i-16)/6), R, .06*i)
        chip(f, 960, 236, "속상해할 틈이 없게", 66, WHITE, "c", ramp(i, 60, 14), 0.)
        return f.im
    k = 1 if i >= c[5] else 0
    m, t, on = at("10", i, k)
    if k:
        f = full(grab(m, t), COD, LIVE if on else STILL)
        chip(f, 60, 520, "경기는 계속된다", 58, WHITE, "l", ramp(i, c[5]+4, 12), .8)
        return f.im
    f = full(grab(m, t), COD, LIVE if on else STILL)
    lost, back = when("10", DOWN), when("10", BACK)
    if i < c[4]:
        chip(f, 60, 520, "쓰러짐", 60, R, "l", fade(i, lost+2, 8, back+4), .8)
        chip(f, 60, 520, "다시 움직인다", 60, G, "l", fade(i, back+4, 10), .8)
        gone = max(0., min(BACK, t)-DOWN)
        stopwatch(f, 1500, 560, 150, gone, 5., Y if t >= BACK else R)
        return f.im
    veil(f, .66*ramp(i, c[4], 14))
    u = ramp(i, c[4]+4, 14)
    chip(f, 960, 380, "리스폰 · Respawn", 112, Y, "c", u, 0.)
    chip(f, 960, 530, "쓰러진 캐릭터가 다시 나타나기", 62, WHITE, "c", ramp(i, c[4]+22, 14), 0.)
    chip(f, 960, 640, "이 녹화에서는 2.3초", 50, M, "c", ramp(i, c[4]+44, 14), 0.)
    return f.im


# ---- 11 · hit by a shell, first again --------------------------------------------------------------------------------------------------------

def s11(grab, i, n):
    c = starts("11")
    k = 1 if i >= c[5] else 0
    m, t, on = at("11", i, k)
    f = full(grab(m, t), KART, LIVE if on else STILL, spot=(1908, 25, "r"))
    f_ = lambda second: when("11", second, k)
    if k == 0:
        chip(f, 1727, 806, "1위", 60, Y, "c", fade(i, 22, 12, f_(SHELL)), .8)
        ring(f, 1727, 946, 112, Y, fade(i, 22, 20, f_(SHELL)), 8)
        chip(f, 960, 330, "등껍질에 맞았다!", 72, R, "c", fade(i, f_(SHELL)+2, 8, f_(SHELL)+78), .84)
        u = fade(i, max(c[2], f_(SHELL))+6, 12, c[3]+20)
        if u > 0:
            frame_box(f, (62, 972, 222, 1042), R, 6, 10)
            chip(f, 62, 916, "코인 10 → 7", 54, R, "l", u, .84)
        u = fade(i, f_(SECOND)+2, 12, c[3]+20)
        chip(f, 1727, 806, "2위", 60, R, "c", u, .8)
        ring(f, 1727, 946, 112, R, u, 8)
        chip(f, 960, 300, "다시 속도가 붙는다", 64, G, "c", fade(i, c[3]+8, 12, c[4]+30), .84)
    else:
        chip(f, 960, 300, "가운데 몇 초는 건너뜀", 44, WHITE, "c", fade(i, c[5], 6, c[5]+62), .8)
        u = fade(i, f_(FIRST)+2, 12)
        chip(f, 1727, 806, "다시 1위", 60, Y, "c", u, .8)
        ring(f, 1727, 946, 112, Y, u, 8)
    if t >= SHELL:
        stopwatch(f, 232, 520, 130, min(t, FIRST)-SHELL, 20., Y if t >= FIRST else R)
    return f.im


# ---- 12 · one more, right away ------------------------------------------------------------------------------------------------------------------

LONG = ("결과", "보상", "대기실", "상대 찾기", "새 판")


def stop_box(f, x, y, s, col, u=1., w=250):
    if u <= .05:
        return
    f.d.rounded_rectangle((x-w/2*u, y-48*u, x+w/2*u, y+48*u), radius=16, fill=DEEP, outline=col, width=5)
    if u > .7:
        f.text(x, y, s, 46, col if col != GRID else "#7f958c")


def s12(grab, i, n):
    c = starts("12")
    f = Frame("한 판이 끝난 뒤", DRAWN)
    if i < c[2]:
        # a finished match and, one line later, the button
        box = (560, 220, 1360, 640)
        monitor(f, box)
        f.d.rectangle((560, 590, 1360, 640), fill="#2d3f37")
        q = ramp(i, 6, 16)
        trooper(f, 800+80*q, 594-20*q, .92, between(AIM, FLAT, q), 1, G, q < .6, -88*q)
        trooper(f, 1140, 594, .92, between(AIM, "cheer", ramp(i, 18, 16)), -1, R, i < 20)
        chip(f, 960, 296, "경기 끝", 78, Y, "c", ramp(i, 16, 12), 0.)
        if i >= c[1]:
            u = pop(i, c[1]+8, 14)
            down = 8 if (i-c[1]) % 70 > 56 else 0
            w, h = 250*min(1.04, u), 56*min(1.04, u)
            f.d.rounded_rectangle((960-w, 786-h+10, 960+w, 786+h+10), radius=26, fill="#2f6b58")
            f.d.rounded_rectangle((960-w, 786-h+down, 960+w, 786+h+down), radius=26, fill=G)
            if u > .7:
                f.text(960, 786+down, "바로 다시 붙기", 58, BG)
        return f.im
    t, end = c[2], c[4]-10
    # the long way: four stops before the next match
    u = clamp((i-t-10)/max(1, end-t))
    y = 372
    xs = [215+347*j for j in range(5)]
    f.text(90, 208, "기다리게 하면", 48, R, "l")
    f.d.line((xs[0], y, xs[-1], y), fill=GRID, width=8)
    x = mix(xs[0], xs[-1], .99*u)
    f.d.line((xs[0], y, x, y), fill=R, width=8)
    for j, s in enumerate(LONG):
        stop_box(f, xs[j], y, s, (G if j == 4 else R) if x >= xs[j]-100 else GRID)
    grow = .5+1.1*u
    walking = u < 1
    person(f, x, 576, .52, march(i/40., 22, 8, (10, 30, -10, 14)) if walking else "stand", 1, G)
    if i >= t+20:
        puff(f, x+150+10*sin(i*.07), 520, grow, "#7a4a44")
        f.text(x+150, 520, "속상함", round(26+18*u), WHITE)
    # the short way: one button
    y = 700
    f.text(90, 640, "곧바로 붙이면", 48, G, "l")
    a = 215
    f.d.line((a, y+50, 1830, y+50), fill=GRID, width=8)
    stop_box(f, a, y+50, "결과", G)
    press = t+34
    hot = i >= press
    stop_box(f, 500, y+50, "다시!", Y, 1.08 if press <= i < press+10 else 1., 220)
    if i >= press-16:
        pointer(f, mix(620, 556, ramp(i, press-16, 14)), mix(y+120, y+62, ramp(i, press-16, 14)), .8, clamp((i-press)/14) if press <= i < press+15 else 0.)
    if hot:
        v = clamp((i-press-6)/max(1, n-press))
        b = mix(640, 1500, v)
        f.d.line((640, y+50, b, y+50), fill=G, width=8)
        chip(f, 790, y+108, "벌써 새 판", 46, G, "c", ramp(i, press+8, 10), 0.)
        if i >= c[4]:
            glow(f, b, y-40, 130, Y, .6)
        person(f, b, y+44, .62, gait(i/26., 46, 12), 1, G)
        if i >= c[4]:
            q = ramp(i, c[4]+10, 12)
            for z in range(3):
                f.d.line((b-150-20*z, y-70+44*z, b-78-14*z, y-70+44*z), fill=Y, width=8)
            chip(f, 1340, 846, "분한 마음  →  다시 덤빌 힘", 52, Y, "c", q, 0.)
    if i < c[4]:
        f.text(1500, 850, "걸리는 시간은 우리가 정한 예", 32, M)
    return f.im


# ---- 13 · the match is still open -------------------------------------------------------------------------------------------------------------------

def device(f, x, y, r, c=Y):
    """The thing that has to be carried."""
    p = [(x+r*cos(pi/6+q*pi/3), y+r*sin(pi/6+q*pi/3)) for q in range(6)]
    big = Big(f, x-r-4, y-r-4, x+r+4, y+r+4)
    if not big.empty:
        big.d.polygon([big.at(*v) for v in p], fill=c)
        big.d.polygon([big.at(x+.5*(a-x), y+.5*(b-y)) for a, b in p], fill=DEEP)
        big.back(f)


def field(f):
    panel(f, (60, 176, 1860, 860), "#17251f", GRID, 5, 26)
    for box in ((600, 176, 660, 420), (600, 640, 660, 860), (980, 330, 1040, 700), (1330, 176, 1390, 400), (1330, 620, 1390, 860)):
        f.d.rectangle(box, fill="#3a5149")
    for s, y in (("A", 340), ("B", 700)):
        f.d.rounded_rectangle((1620, y-74, 1780, y+74), radius=18, fill="#3b2320", outline=R, width=6)
        f.text(1700, y, s, 76, R)
    f.text(1700, 222, "상대 목표", 40, R)


ROUTE = ((230, 520), (420, 520), (700, 520), (840, 250), (1180, 250), (1290, 510), (1480, 510), (1600, 360))


def s13(grab, i, n):
    c = starts("13")
    if i < c[3]:
        f = Frame("셋째, 승부가 남아 있게", DRAWN)
        field(f)
        run = clamp((i-c[1]-6)/max(1, .84*(c[2]-c[1])))
        if i < c[2]:
            x, y = along(ROUTE, .0+run) if i >= c[1] else ROUTE[0]
            a, b = along(ROUTE, min(1., run+.012)) if i >= c[1] else (ROUTE[0][0]+1, ROUTE[0][1])
            from_ = 0. if (a, b) == (x, y) else atan2_(b-y, a-x)
            if i >= c[1]:
                traced(f, list(ROUTE), 1., "#33463f", 8)
                traced(f, list(ROUTE), run, Y, 8)
            has = x >= 410
            soldier(f, x, y, 1.05, from_, G)
            device(f, x+4, y-66 if has else 520, 34, Y) if has else device(f, 420, 520, 42, Y)
            if not has:
                chip(f, 420, 604, "장치", 46, Y, "c", ramp(i, 8, 12), 0.)
            scored = run >= 1
            chip(f, 330, 236, "점수  1" if scored else "점수  0", 60, Y if scored else WHITE, "c", 1., .5, Y if scored else GRID)
            if scored:
                burst(f, 1610, 350, .8*pop(i, c[1]+6+round(.84*(c[2]-c[1])), 12), Y, 0)
            return f.im
        # taking one opponent out only opens the way
        t = c[2]
        shot = t+26
        x, y = 830, 250
        soldier(f, x, y, 1.05, .02, G)
        device(f, x+4, y-60, 30, Y)
        fallen = ramp(i, shot, 14)
        ex, ey = 1180, 250
        come = pop(i, t+2, 12)
        if i < shot:
            soldier(f, ex, ey, 1.05*min(1.05, come), pi, R)
        else:
            soldier(f, ex+24*fallen, ey, 1.05, pi+.9*fallen, "#6d3b34")
            cross(f, ex+24*fallen, ey, 46*max(.05, fallen), R, 12)
        if shot-10 <= i < shot+4:
            f.d.line((x+80, y+12, ex-30, y+8), fill=Y, width=6)
        soldier(f, 1180, 760, 1.05*min(1.05, come), pi, R)
        u = ramp(i, shot+14, 30)
        traced(f, [(910, 250), (1180, 330), (1290, 510), (1480, 510), (1600, 380)], u, G, 9, True)
        chip(f, 1190, 604, "길이 열렸다", 52, G, "c", ramp(i, shot+22, 12), .8)
        chip(f, 330, 236, "점수  0", 60, WHITE, "c", 1., .5, R if i > shot+40 else GRID)
        return f.im
    k = 3 if i >= c[4]+54+PEEK else 2 if i >= c[4] else 1 if i >= part(c, 3, .5) else 0
    m, t, on = at("13", i, k)
    f = full(grab(m, t), COD, LIVE if on else STILL)
    if k == 0:
        chip(f, 960, 330, "장치를 들었다", 64, Y, "c", fade(i, c[3]+12, 10), .8)
    elif k == 1:
        u = ramp(i, when("13", 19.97, 1), 12)
        if u > 0:
            ring(f, 581, 334, 74, Y, u, 8)
            traced(f, [(656, 334), (880, 400)], u, Y, 6)
            y = inset(f, grab("cod", 20.), (516, 270, 646, 386), 1110, 250, 460, Y, u)
            chip(f, 1110, y+54, "목표까지 70m", 64, Y, "c", u, .84)
    elif k == 2:
        if i >= c[4]+54:
            v = ramp(i, c[4]+54, 10)
            box = (960, 340, 1290, 526)
            if v > 0:
                inset(f, grab("cod", 20.95), box, 960, 356, 330*mix(1., 2.9, v), R, 1.)
                kx = mix(1., 2.9, v)
                for px, py in ((1107, 440), (1148, 440)):
                    ring(f, 960+(px-1125)*kx, 356+(py-340)*kx, 26*kx, R, ramp(i, c[4]+62, 14), 7)
                chip(f, 960, 296, "두 명!", 72, R, "c", v, .84)
    else:
        chip(f, 60, 520, "2대 1로 쓰러짐", 58, R, "l", fade(i, c[4]+54+PEEK+40, 12), .8)
    return f.im


def atan2_(b, a):
    from math import atan2
    return atan2(b, a)


# ---- 14 · why the winner trembles --------------------------------------------------------------------------------------------------------------------------

def s14(grab, i, n):
    c = starts("14")
    if i < c[3]:
        m, t, on = at("14", i, 0)
        f = full(grab(m, t), COD, LIVE if on else STILL)
        won, even, lost = (when("14", q) for q in (WIN, LEVEL, DOWN))
        chip(f, 1500, 330, "이긴 뒤", 50, G, "c", fade(i, won+4, 10), .8)
        if i >= won:
            stopwatch(f, 1500, 560, 150, max(0., min(t, DOWN)-WIN), 6., R if t >= DOWN else Y)
        u = fade(i, won+34, 12, lost-22)
        if u > 0:
            level = t >= LEVEL
            src = grab("cod", t)
            y = inset(f, src, (36, 284, 300, 384), 480, 470, 690, R if level else G, u)
            chip(f, 480, y+58, "1 : 1  동점" if level else "1 : 0  이기는 중", 58, R if level else G, "c", u, .84)
        chip(f, 60, 520, "내가 쓰러짐", 60, R, "l", fade(i, lost+6, 10), .8)
        return f.im
    f = Frame("이긴 쪽이 더 떨리는 까닭", DRAWN)
    ground, t = 780, c[3]
    f.d.rectangle((60, ground, 1860, ground+10), fill="#3a5149")
    turn = ramp(i, t+34, 26)*(1-ramp(i, c[4]-4, 16))
    shaking = 4.5*sin(i*1.25)*(1 if i >= c[4] else .5)*(1-turn)
    q = turn
    # the winner, and for a moment what may come next
    trooper(f, 600+shaking+110*q, ground-26*q, 1.5, between(AIM, FLAT, q), 1, tint_g(q), q < .6, -88*q)
    trooper(f, 1250, ground-26, 1.5, FLAT, 1, R, False, -88)
    chip(f, 620, 226, "이긴 사람" if q < .5 else "조금 뒤의 나?", 58, G if q < .5 else R, "c", 1., 0.)
    chip(f, 1290, 226, "쓰러진 사람", 58, R, "c", ramp(i, t+4, 10), 0.)
    if t+20 <= i < c[4]:
        u = ramp(i, t+24, 26)
        traced(f, bow((1160, 640), (760, 640), 210), u, Y, 9, True)
    if i >= c[4]:
        u = ramp(i, c[4]+4, 12)
        pumping(f, 430, 330, 26*u, i, 24)
        pulse(f, 490, 850, 340, i, 104, 52*u, R, 6, 7.)
        pumping(f, 1110, 330, 26*u, i, 86, "#c96a5c")
        pulse(f, 1170, 1530, 340, i, 400, 26*u, M, 6, 2.2)
        chip(f, 660, 846, "아직 잃을 것이 있다", 52, Y, "c", ramp(i, c[4]+16, 12), 0.)
        chip(f, 1330, 846, "더 잃을 것이 없다", 52, M, "c", ramp(i, c[4]+34, 12), 0.)
    return f.im


def tint_g(u):
    a, b = (0x76, 0xdf, 0xcc), (0x5d, 0x9c, 0x90)
    return "#"+"".join(f"{round(mix(p, q, clamp(u))):02x}" for p, q in zip(a, b))


# ---- 15 · up and down ------------------------------------------------------------------------------------------------------------------------------------------

MOMENTS = (("싸운다", 27.3), ("이긴다", WON), ("쓰러진다", FELL), ("다시 뛴다", 25.4))


@lru_cache(maxsize=1)
def tension():
    """The line of tension as points. Drawn by eye to explain the idea."""
    keys = ((120, 800), (230, 770), (380, 610), (520, 556), (640, 566), (760, 548), (880, 566), (985, 540), (1030, 600), (1085, 762),
            (1140, 806), (1290, 812), (1420, 770), (1540, 610), (1660, 556), (1800, 540))
    pts = []
    for (a, b), (p, q) in zip(keys, keys[1:]):
        m = max(2, round((p-a)/8))
        pts += [(mix(a, p, z/m), mix(b, q, z/m)) for z in range(m)]
    pts.append(keys[-1])
    for _ in range(6):                                    # round the corners
        pts = [pts[0]]+[(b[0], (a[1]+2*b[1]+d[1])/4) for a, b, d in zip(pts, pts[1:], pts[2:])]+[pts[-1]]
    return pts


def drawn(f, pts, color, width):
    """A curve in one stroke, without a dot at every point."""
    big = Big(f, min(p[0] for p in pts)-width, min(p[1] for p in pts)-width, max(p[0] for p in pts)+width, max(p[1] for p in pts)+width)
    big.d.line([big.at(*p) for p in pts], fill=color, width=width*big.ss, joint="curve")
    for p in (pts[0], pts[-1]):
        x, y = big.at(*p)
        big.d.ellipse((x-width*big.ss/2, y-width*big.ss/2, x+width*big.ss/2, y+width*big.ss/2), fill=color)
    big.back(f)


def height(x):
    pts = tension()
    for (a, b), (p, q) in zip(pts, pts[1:]):
        if a <= x <= p:
            return mix(b, q, (x-a)/(p-a))
    return pts[0][1] if x < pts[0][0] else pts[-1][1]


def s15(grab, i, n):
    c = starts("15")
    f = Frame("오르고 내리는 긴장", "정지 화면 + 그림")
    f.d.line((96, 480, 96, 838), fill=GRID, width=5)
    f.d.line((96, 838, 1850, 838), fill=GRID, width=5)
    f.text(116, 474, "긴장", 40, M, "l")
    f.text(1846, 868, "재 본 값이 아니라 이해를 돕는 선   ·   콜 오브 듀티: 블랙 옵스 7", 28, M, "r")
    stops = ((0, 120), (c[1], 200), (part(c, 1, .5), 560), (c[2], 985), (c[2]+34, 1140), (c[3], 1290), (c[4], 1690), (c[4]+40, 1800))
    x = stops[-1][1]
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if a <= i < b:
            x = mix(p, q, (i-a)/max(1, b-a))
            break
    pts = [p for p in tension() if p[0] <= x]+[(x, height(x))]
    shown = (c[1], part(c, 1, .5), c[2], c[3])
    for j, (name, second) in enumerate(MOMENTS):
        u = ramp(i, shown[j]+2, 12) if j else 1.
        x0 = 110+440*j
        col = (G, G, R, G)[j]
        if u > 0:
            cell(f, grab("cod", second), None, (x0, 176, x0+400, 401), col, u)
            chip(f, x0+200, 432, name, 44, col, "c", u, 0.)
        else:
            f.d.rounded_rectangle((x0, 176, x0+400, 401), radius=12, outline=GRID, width=5)
    if i < c[4]+40:
        if len(pts) > 1:
            drawn(f, pts, Y, 11)
        f.d.ellipse((x-17, height(x)-17, x+17, height(x)+17), fill=WHITE, outline=Y, width=6)
    else:
        drawn(f, tension(), Y, 11)
        q = ((i-c[4]-40)/150) % 1
        rx = mix(140, 1780, q)
        ry = height(rx)
        slope = (height(rx+14)-height(rx-14))/28
        person(f, rx, ry-8, .46, "cheer" if slope > .5 else gait(i/22., 40, 10), 1, G)
    if i >= c[4]:
        chip(f, 684, 706, "이겨도 져도 재미있다", 56, WHITE, "c", ramp(i, c[4]+8, 12), .8)
    return f.im


# ---- 16 · show why --------------------------------------------------------------------------------------------------------------------------------------------------

def s16(grab, i, n):
    c = starts("16")
    if i < c[2]:
        m, t, on = at("16", i)
        f = full(grab(m, t), COD, LIVE if on else STILL)
        if i >= c[1]:
            u = ramp(i, c[1]+2, 10)
            bubble(f, (430, 300, 1090, 520), (900, 640), ["아, 아깝다!", "다음엔 꼭 이긴다."], 62, WHITE, Y) if u > .5 else None
        return f.im
    if i < c[4]:
        f = full(grab("cod", FELL), COD, STILL)
        t = c[3]
        if i < t:
            veil(f, .5*ramp(i, c[2], 12))
            chip(f, 960, 420, "왜 졌을까?", 120, Y, "c", ramp(i, c[2]+6, 14), 0.)
            chip(f, 960, 580, "화면이 답해 줘야 한다", 62, WHITE, "c", ramp(i, part(c, 2, .5), 12), 0.)
            return f.im
        veil(f, .5)
        w, box = 1140, (1276, 428, 1664, 500)
        k = w/(box[2]-box[0])
        x0, y0 = 960-w/2, 372
        inset(f, grab("cod", FELL), box, 960, y0, w, M, 1.)
        name = (x0+6*k, y0+35*k, x0+206*k, y0+63*k)        # another player's name stays covered
        f.d.rounded_rectangle(name, radius=8, fill="#5a2420")
        f.text((name[0]+name[2])/2, (name[1]+name[3])/2, "쏜 사람", 50, WHITE)
        u, v = ramp(i, t+6, 12), ramp(i, part(c, 3, .5), 12)
        hx = x0+(1638-box[0])*k
        chip(f, (name[0]+name[2])/2, 700, "누가 쐈나", 66, Y, "c", u, .8)
        if u > .5:
            frame_box(f, (name[0]-8, name[1]-8, name[2]+8, name[3]+8), Y, 7, 12)
        chip(f, hx-20, 700, "5번 맞았다", 66, Y, "c", v, .8)
        ring(f, hx, y0+49*k, 60, Y, v, 8)
        return f.im
    f = Frame("다음에 해 볼 일이 떠오른다", DRAWN)
    t = c[4]
    f.d.rectangle((60, 806, 1860, 816), fill="#3a5149")
    person(f, 520, 806, 1.7, between("stand", "think", ramp(i, t, 16)), 1, G)
    for j, (s, y) in enumerate((("체력부터 채우고 가자", 250), ("왼쪽을 먼저 살피자", 440))):
        u = ramp(i, t+14+34*j, 12)
        if u > .4:
            bubble(f, (800, y, 1640, y+130), (690, 420 if j == 0 else 470), [s], 60, WHITE, (Y, G)[j])
    if i >= t+80:
        chip(f, 1220, 690, "한 판 더!", 78, Y, "c", ramp(i, t+80, 12), 0.)
    return f.im


# ---- 17 · the first words ------------------------------------------------------------------------------------------------------------------------------------------------

WORDS = (("어, 왜 죽었지?", "까닭이 안 보인다", R), ("언제 다시 시작해?", "너무 오래 기다린다", Y), ("한 번만 더!", "잘되고 있다", G))


def s17(grab, i, n):
    c = starts("17")
    f = Frame("쓰러진 친구의 첫마디", DRAWN)
    ground = 830
    f.d.rectangle((60, ground, 860, ground+10), fill="#3a5149")
    # the friend who plays and the one who listens
    f.d.rounded_rectangle((80, 470, 330, 640), radius=12, fill="#3a4a44")
    f.d.rectangle((94, 484, 316, 626), fill="#20352d")
    f.d.rectangle((194, 640, 216, ground), fill="#3a4a44")
    lost = i >= c[1]
    q = ramp(i, c[1]+4, 14)
    trooper(f, 200+20*q, 620-7*q, .42, between(AIM, FLAT, q), 1, G, q < .6, -88*q)
    f.d.rounded_rectangle((452, 716, 572, ground), radius=10, fill="#6b4f39")
    row = 0 if i < c[2] else 1 if i < c[3] else 2 if i < c[4] else 3
    sit = SIT if row < 3 else (*SIT[:4], 158, 170, -150, -168, -2)
    person(f, 512, ground+(0 if row < 3 else -8*abs(sin(i*.16))), 1.26, sit, -1, Y, hair=RIVAL)
    person(f, 760, ground, 1.3, (6, 2, -6, -2, 44, 112, 30, 100, 4), -1, G)
    f.d.polygon([(640, 604), (712, 590), (720, 634), (650, 648)], fill=CREAM)
    if row:
        words = WORDS[row-1][0]
        t = c[row+1]
        if i >= t:
            bubble(f, (110, 214, 720, 344), (530, 470), [words], 58, WHITE, WORDS[row-1][2])
    # the page
    f.d.rounded_rectangle((920, 180, 1850, 860), radius=22, fill="#f3efdf")
    for z in range(9):
        f.d.ellipse((944, 222+72*z, 968, 246+72*z), fill=BG)
    f.text(1410, 236, "쓰러졌을 때 첫마디", 52, "#1d3a32")
    f.d.line((1000, 284, 1820, 284), fill="#9aa79f", width=4)
    for j, (s, why, col) in enumerate(WORDS):
        y = 368+176*j
        t = c[j+2]
        f.d.line((1000, y+104, 1820, y+104), fill="#cfd3c4", width=3)
        if i >= t:
            whole = "“"+s+"”"
            shown = whole[:max(1, round(len(whole)*clamp((i-t-4)/26)))]
            f.text(1010, y, shown, 54, "#1f2d28", "l")
            u = ramp(i, t+34, 12)
            if u > 0:
                dark = {R: "#b5402f", Y: "#8a6414", G: "#1d7a66"}[col]
                chip_paper(f, 1080, y+62, "→  "+why, 46, dark, u)
                if j == 2:
                    tick(f, 1760, y+30, 40*u, "#1d7a66", 14)
        elif i >= c[1]:
            f.text(1010, y+10, str(j+1), 50, "#b9beb0", "l")
    return f.im


def chip_paper(f, x, y, s, size, color, u):
    """Words on the note paper, faded in."""
    keep = f.im.crop((x, y-40, x+720, y+40))
    f.text(x, y, s, size, color, "l")
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop((x, y-40, x+720, y+40)), u), (x, y-40))


# ---- 18 · answer ----------------------------------------------------------------------------------------------------------------------------------------------------------

def s18(grab, i, n):
    c = starts("18")
    m, t, on = at("18", i)
    f = side(grab(m, t), "쓰러져도 후련하게", [], COD, LIVE if on else STILL)
    if i < c[2]:
        lost = when("18", DOWN)
        chip(f, 60, 390, "내가 쓰러짐", 54, R, "l", fade(i, lost+6, 10, c[1]+6), .8)
        u = ramp(i, c[1]+6, 14)
        if u > 0:
            q = clamp((i-c[1]-16)/30)
            for z, (s, col) in enumerate(LOADS):
                v = clamp((i-c[1]-20-5*z)/24)
                crate(f, 1664, mix(330+100*z, 560+100*z, v*v), s, 300, 84, col if v < 1 else "#5b6a64", min(1.02, pop(i, c[1]+4+4*z, 12)), 44)
            chip(f, 1664, 262, "긴장을 내려놓았다", 48, Y, "c", ramp(i, c[1]+44, 12), 0.)
        return f.im
    for j, words in enumerate(CONDITIONS):
        t0 = c[2+j]
        u = ramp(i, t0+2, 12)
        y = 300+150*j
        f.d.ellipse((1438, y-36, 1510, y+36), outline=Y if u > .5 else GRID, width=6)
        if u > .1:
            f.text(1474, y, str(j+1), 44, Y)
            chip(f, 1516, y, words, 42, WHITE, "l", u, 0.)
        else:
            f.text(1474, y, str(j+1), 44, "#7f958c")
    if c[4] <= i < c[5]:
        u = ramp(i, c[4]+6, 12)
        y = inset(f, grab("cod", 35.6), (36, 284, 300, 384), 420, 330, 620, Y, u)
        chip(f, 420, y+52, "1 : 1", 60, Y, "c", u, .84)
    if i >= c[5]:
        chip(f, 1664, 740, "지는 맛도 좋게!", 54, G, "c", ramp(i, c[5]+6, 14), 0.)
    return f.im


SCENES = {f"{n:02}": fn for n, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                s16, s17, s18), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
