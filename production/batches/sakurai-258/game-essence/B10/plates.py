"""GE10 · A versus game does not have to be complex.

Street Fighter 6, Super Street Fighter II Turbo, Mario Tennis Aces and Super Smash Bros. Ultimate play at their own speed
unless the picture says otherwise. Marks follow positions read from the recordings in 1920x1080 pixels. The walk towards a
long and a short attack is our own Unity recording. The small versus game that grows by one rule at a time, the arcade and
the tennis court are our own drawings; they show no numbers of a real game.
"""
import json
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, POSES, PURPLE, R, WHITE, Y, Frame, between, bow, bricks, bubble, burst, cabinet,
                 chip, clamp, clock, cross, dashed, dimmed, eased, frame_box, gait, gauge, glow, hand, heart, lever, lock, mix,
                 movecard, panel, person, pic, pop, puff, racket, ramp, ring, shade, shield, side, smooth, tick, traced, wide)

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
SF = "스트리트 파이터 6   ·   Street Fighter Replay Corner   ·   CAPCOM"
TURBO = "슈퍼 스트리트 파이터 2 터보   ·   FightSpy   ·   CAPCOM"
SMASH = "슈퍼 스매시브라더스 얼티밋   ·   Spazbo4 / LongplayArchive   ·   Nintendo"
TENNIS = "마리오 테니스 에이스   ·   Maveo83   ·   Nintendo"
UNITY = "직접 만든 Unity 실험"
DRAWN = "우리가 그린 그림"
LIVE = "실제 플레이   ·   1배속"
STILL = "실제 플레이   ·   정지 화면"
S = 1408/1920                          # recording pixels to the picture that side() draws

# ---- measured in the recordings ----------------------------------------------------------------------
MISS, HIT = 27.045, 19.895             # the kick at full reach: in the round where it misses, in the round where it lands
JP = ((25.21, 1398, 300), (25.61, 1341, 270), (26.01, 1404, 270), (26.41, 1200, 318), (26.71, 1383, 273), (26.91, 1296, 438),
      (27.01, 1374, 543), (27.3, 1380, 520))
FLASH = ((1.42, 1640, 250), (2., 380, 430), (3.2, 1540, 560), (3.82, 420, 650), (5., 720, 470), (5.62, 190, 760), (6.8, 1330, 480))
JURI = ((30.75, 1258, 480), (30.9, 1190, 610), (31.05, 1200, 560), (31.2, 1290, 700), (31.4, 1365, 725), (31.6, 1236, 640),
        (31.75, 1284, 380))
BLUEBODY = ((31.74, 1290, 640), (31.85, 1296, 640), (32.05, 1310, 640))
SMASHER = ((74.6, 1100, 420), (75.01, 1158, 285), (75.21, 1161, 240), (75.41, 1224, 285), (75.61, 1215, 408), (75.81, 1158, 573),
           (76.01, 1221, 312), (76.21, 1239, 294), (76.41, 1161, 432), (76.51, 1077, 480), (76.61, 960, 582), (76.71, 909, 651),
           (76.81, 849, 690))
ENERGY = (156, 132, 99)
BALL = ((4.6, 1476, 855), (5.2, 1464, 873))
DAISY = ((4.6, 615, 810), (5., 558, 825), (5.2, 528, 830), (5.4, 540, 828), (5.6, 843, 828), (5.8, 1116, 828), (6., 1149, 830),
         (6.17, 1185, 831))
# the Unity test: seconds and picture columns of the person who walks, on the left half and on the right half
SHORT = ((5.4, 760), (7.38, 510))
LONG = ((5.4, 1550), (5.85, 1493), (6.57, 1493), (6.7, 1476), (7.47, 1476), (8.8, 1308))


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
        a = min(120, part(c, 0, .64))
        return [("sfB", 0, a, 27.3-a/60, 27.34), ("sfB", a, c[1], MISS-.3*(c[1]-a)/60, MISS+.02, .3),
                ("sfD", c[2], c[3], max(18.42, HIT-(part(c, 2, .8)-c[2])/60), 21.),
                ("sfB", c[4], c[6], MISS-.2, MISS+.002, .13), ("sfD", c[4], c[6], HIT-.2, HIT+.002, .13)]
    if s == "02":
        return [("sfB", 0, c[2], max(1.2, min(1.35, 8.2-c[2]/60)), 8.3)]
    if s == "05":
        v = .3/max(.8, (c[1]-24)/60)
        return [("sfB", 0, c[1], MISS-.3, MISS+.002, v), ("sfD", 0, c[1], HIT-.3, HIT+.002, v)]
    if s == "07":
        return [("duel", 0, c[1], 2.45, 4.1), ("duel", c[2]+54, c[4], 5.38, 9.6), ("duel", c[4], c[5], 5.38, 8.2)]
    if s == "09":
        return [("sfB", 0, c[1], max(28.25, 31.3-c[1]/60), 31.4),
                ("sfB", c[1], c[2], 30.75, 31.74, .97/max(1., (c[2]-c[1]-20)/60)),
                ("sfB", c[2], c[3], 31.74, 32.02, .26/max(.6, (c[3]-c[2]-10)/60)),
                ("sfB", c[4], c[5], 32.06, 34.06, min(1., 1.98/((c[5]-c[4])/60))), ("sfB", c[5], c[6], 34.06, 36.95)]
    if s == "12":
        return [("sf2", c[2], c[3], 15.32, 18.6), ("sf2", c[3], c[4], 15.36, 15.75, .37/max(1., (c[4]-c[3]-12)/60)),
                ("sf2", c[4], c[5], 15.7, 16.6, .85/max(1., (c[5]-c[4])/60)),
                ("sf2", c[5], c[6], 16.62, 17.75, 1.08/max(1., (c[6]-c[5])/60))]
    if s == "14":
        return [("tennis", 0, c[1], max(39.75, 43.5-c[1]/60), 43.9), ("tennis", c[1], c[3], max(9.05, 11.62-(c[2]-c[1])/60), 15.2),
                ("tennis", c[3], c[4], 4.72, 7.15)]
    if s == "16":
        return [("smash", 0, c[2], max(47.32, 52.36-c[2]/60), 52.36), ("smash", c[4], c[5], 74.62, 76.24),
                ("smash", c[5], c[6], 76.24, 79.3)]
    if s == "18":
        v = .2/max(.8, .5*(c[1])/60)
        return [("sfB", 0, c[1], MISS-.2, MISS+.002, v), ("sfD", 0, c[1], HIT-.2, HIT+.002, v), ("sfB", c[4], c[5], 41.72, 54.8)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end, *speed = table[k]
    speed = speed[0] if speed else 1.
    b = min(b, a+max(1, round((end-x)*60/speed)))
    return m, x+(max(a, min(b-1, i))-a)/60*speed, a <= i < b


def audio_windows(s):
    """The recordings' own sound, at the same second as the picture. Very short cuts stay silent.

    The Street Fighter II picture file has no sound of its own; its sound is a separate file cut to the same zero."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m not in ("duel", "tennis") and (not speed or speed[0] == 1.) and b-a >= 108:
            out.append(("sf2Audio" if m == "sf2" else m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


def beat(i, start, period=46):
    return max(0., sin(2*pi*((i-start) % period)/period))**2


# ---- the people of our little fighting game ---------------------------------------------------------------

# Joint angles as in kit.POSES.
FIGHT = {
    "guard": (24, -8, -20, -36, 46, 132, 22, 120, 4),
    "cock": (22, -12, -22, -38, -34, 96, 34, 124, -3),
    "punch": (40, 4, -34, -46, 94, 90, 14, 126, 15),
    "crouch": (66, -38, 48, -66, 34, 128, 22, 118, 6),
    "lowkick": (80, 86, 74, -80, -24, 40, 60, 120, -12),
    "highkick": (98, 90, -4, -10, 16, 108, -34, 60, -24),
    "block": (16, -16, -16, -32, 66, 160, 52, 152, -4),
    "grab": (36, 2, -30, -44, 86, 98, 78, 88, 16),
    "hurt": (-6, -24, 22, 2, 20, 70, -46, -16, -26),
    "wobble": (14, -26, -26, -6, 124, 150, -118, -140, 14),
    "wobble2": (-10, -30, 24, 0, 110, 96, -128, -96, -16),
    "jump": (76, -46, 44, -66, 96, 134, -60, -10, 10),
    "jumpkick": (64, 58, 58, -80, 30, 110, -80, -30, -10),
    "held": (10, -20, -14, -40, 150, 120, -140, -110, -8),
    "flat": (4, -4, -6, -2, 160, 172, -150, -168, 0),
    "step": gait(.2, 26, 4)[:4]+(46, 132, 22, 120, 4),
    **{k: POSES[k] for k in ("stand", "cheer", "think", "point")},
}
KF, FLOOR, ARENA = 1.32, 664, (60, 176, 1400, 742)
RIVAL = "#6b3f2a"                      # the other player's hair
roll = smooth(-310, -310, 310, 310)(person.__wrapped__)     # person() with room to turn over


def act(i, keys, face=1):
    """Place, pose and height above the floor. keys: (frame, x, pose[, height]); 'walk' steps along the way to the next one."""
    full = [k if len(k) > 3 else (*k, 0) for k in keys]
    look = lambda name: FIGHT["guard" if name == "walk" else name]
    if i <= full[0][0] or len(full) == 1:
        return full[0][1], look(full[0][2]), full[0][3]
    if i >= full[-1][0]:
        return full[-1][1], look(full[-1][2]), full[-1][3]
    a, b = next((p, q) for p, q in zip(full, full[1:]) if p[0] <= i < q[0])
    u = (i-a[0])/(b[0]-a[0])
    if a[2] == "walk":
        x = mix(a[1], b[1], u)
        stride = gait(face*x/132, 27, 4)[:4]+FIGHT["guard"][4:]
        return x, between(FIGHT["guard"], stride, min(1., (i-a[0])/7, (b[0]-i)/7)), 0
    return mix(a[1], b[1], eased(u)), between(look(a[2]), look(b[2]), u), mix(a[3], b[3], eased(u))


def script(*rows):
    """Join groups of keys. A later group cuts off what is left of an earlier one."""
    out = []
    for group in rows:
        out = [k for k in out if k[0] < group[0][0]]+list(group)
    return out


def punch(t, x, to=None, back=None):
    to = x if to is None else to
    return [(t, x, "guard"), (t+7, x, "cock"), (t+13, to, "punch"), (t+24, to, "punch"), (t+38, to if back is None else back, "guard")]


def kick(t, x, to, stay=14):
    return [(t, x, "guard"), (t+9, mix(x, to, .3), "crouch"), (t+17, to, "lowkick"), (t+17+stay, to, "lowkick"),
            (t+32+stay, to, "guard")]


def struck(t, x, to, frames=26):
    return [(t, x, "guard"), (t+5, to, "hurt"), (t+frames, to, "guard")]


def reel(t, x, end, drift=26):
    """Stumbling after a kick that hit nothing."""
    out, k = [(t, x, "lowkick")], 0
    for q in range(t+14, end, 15):
        out.append((q, x+(drift if k % 2 else -drift), "wobble2" if k % 2 else "wobble"))
        k += 1
    return out+[(end+8, x, "guard")]


def fighter(f, i, keys, face=1, tone=G, k=KF, floor=FLOOR):
    x, p, h = act(i, keys, face)
    sway = 2.4*sin(i*.13+(0 if face > 0 else 1.7))
    p = (*p[:4], p[4]+sway, p[5]+2*sway, p[6]+sway, p[7]+2*sway, p[8]+.4*sway)
    if h > 6:
        f.d.ellipse((x-52*k, floor-5, x+52*k, floor+9), fill="#1a2a24")
    person(f, x, floor-h, k, p, face, tone, **({"hair": RIVAL} if face < 0 else {}))
    return x, p, h


def joints(x, y, k, p, face=1):
    """Where the front hand, the toe, the eye and the hip of a person() are on the screen."""
    def step(o, a, n):
        return o[0]+n*sin(a*pi/180), o[1]+n*cos(a*pi/180)
    front, back = step(step((4, 0), p[0], 56), p[1], 54), step(step((-4, 0), p[2], 56), p[3], 54)
    drop, lean = max(front[1], back[1])+7, p[8]*pi/180
    chest, neck = (72*sin(lean), -drop-72*cos(lean)), (86*sin(lean), -drop-86*cos(lean))
    fist = step(step(chest, p[4], 42), p[5], 38)
    put = lambda a, b: (x+face*a*k, y+b*k)
    return {"hand": put(*fist), "toe": put(front[0]+15, front[1]-drop), "eye": put(neck[0]+20+10*sin(lean), neck[1]-33),
            "hip": put(0, -drop), "head": put(neck[0]+6, neck[1]-30)}


def life(i, hits, full=1.):
    return full-sum(a*ramp(i, t, 12) for t, a in hits)


def bang(f, i, t, x, y, k=.82, c=R):
    q = i-t
    if 0 <= q < 18:
        burst(f, x, y, k*(.5+.5*min(1., q/4))*(1. if q < 12 else 1.02-(q-12)/6), c, q*.03)


@lru_cache(maxsize=1)
def hall():
    """The room the two people fight in: paper screens and a wooden floor."""
    w, h = ARENA[2]-ARENA[0], ARENA[3]-ARENA[1]
    im = Image.new("RGB", (2*w, 2*h), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 2*w-1, 2*h-1), radius=40, fill="#122019", outline=GRID, width=9)
    low = 2*(FLOOR-ARENA[1])
    for n in range(5):
        a = 110+n*500
        d.rectangle((a, 210, a+420, low), fill="#192b23", outline="#2b4238", width=9)
        for q in range(1, 4):
            d.line((a+105*q, 210, a+105*q, low), fill="#24382f", width=5)
        for q in range(1, 5):
            d.line((a, 210+q*(low-210)/5, a+420, 210+q*(low-210)/5), fill="#24382f", width=5)
    d.rectangle((9, low, 2*w-10, 2*h-26), fill="#2d3f37")
    d.rectangle((9, low, 2*w-10, low+14), fill="#567365")
    for n in range(1, 12):
        d.line((n*230, low+16, n*230-60, 2*h-26), fill="#25352e", width=6)
    return im.resize((w, h), Image.Resampling.LANCZOS)


def stage(f, me=1., you=1., timer=None):
    f.im.paste(hall(), ARENA[:2])
    for x0, x1, u, c, name, x in ((176, 650, me, G, "나", 126), (810, 1284, you, R, "상대", 1338)):
        f.d.rounded_rectangle((x0, 200, x1, 228), radius=8, fill="#33433d")
        w = (x1-x0)*clamp(u)
        if w > 6:                       # what is left stays next to the middle, as in many fighting games
            f.d.rounded_rectangle((x1-w, 200, x1, 228) if c == G else (x0, 200, x0+w, 228), radius=8, fill=c)
        f.text(x, 213, name, 34, c)
    if timer is not None:
        f.d.rounded_rectangle((686, 186, 774, 242), radius=12, fill=DEEP, outline=M, width=4)
        f.text(730, 213, f"{max(0, round(timer)):02d}", 42, WHITE)


RULES = (("주먹", "punch"), ("걷기", "step"), ("긴 발차기", "lowkick"), ("뛰기", "jump"), ("막기", "block"), ("잡기", "grab"))


def rules(f, i, have, fresh=None, dark=()):
    """The six places for a rule along the bottom. The newest one pops in at the frame fresh."""
    for j, (name, pose) in enumerate(RULES):
        x = 60+303*j
        box = (x, 764, x+283, 884)
        new = fresh is not None and j == have-1
        q = pop(i, fresh, 14) if new else 1. if j < have else 0.
        if q <= .05:
            dashed(f, box, GRID, 4)
            f.text(x+141, 824, str(j+1), 48, GRID)
            continue
        off = j in dark
        panel(f, box, DEEP, GRID if off else Y if new else M, 7 if new else 4, 16)
        person(f, x+(46 if pose == "lowkick" else 60), 872-(14 if pose == "jump" else 0), .36*q, FIGHT[pose], 1, "#5d7369" if off else G)
        f.text(x+194, 824, name, 36, "#7f958c" if off else Y if new else WHITE)


def choices(f, i, rows, title="내가 고를 것", top=330, step=88):
    panel(f, (1430, 176, 1860, 742), DEEP, GRID)
    f.text(1645, 228, title, 44, M)
    f.d.line((1470, 264, 1820, 264), fill=GRID, width=4)
    for j, (s, t, c) in enumerate(rows):
        chip(f, 1645, top+j*step, s, 46, c, "c", ramp(i, t, 12), 0.)


def buttons(f, i, me=(), you=(), locked=False):
    """The single button of each player. me and you hold the frames at which it goes down."""
    for x, hits, c in ((176, me, G), (1284, you, R)):
        down = any(0 <= i-t < 9 for t in hits)
        y = 706+(6 if down else 0)
        dead = locked and c == R
        f.d.ellipse((x-52, 686, x+52, 738), fill="#0c1512")
        f.d.ellipse((x-48, y-30, x+48, y+22), fill=c if down else DEEP, outline=GRID if dead else c, width=5)
        f.text(x, y-4, "주먹", 30, GRID if dead else BG if down else c)


# ---- pieces for recordings -----------------------------------------------------------------------------------

def full(src, by, sub="", crop=None, u=1., spot=(1908, 168, "r")):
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


def heap(f, i, begin, cx, low, rows=5, k=1., gap=4):
    """A mountain of cards with invented button orders, one more every few frames."""
    n = 0
    for r in range(rows):
        many = rows-r
        for q in range(many):
            u = pop(i, begin+gap*n, 12)
            if u > 0:
                movecard(f, cx+(q-(many-1)/2)*158*k, low-46*k-92*k*r, k*min(1.06, u), 3*n+r)
            n += 1


# ---- 01 · the same kick, twice -----------------------------------------------------------------------------------

NEAR_MISS, NEAR_HIT = (400, 620, 1200, 1070), (60, 620, 860, 1070)     # both 2.4 times larger


def s01(grab, i, n):
    c = starts("01")
    if i < c[1]:
        slow = i >= spans("01")[1][1]
        m, t, _ = at("01", i)
        f = full(grab(m, t), SF, "느리게 다시 보기" if slow else "")
        q = track(JP, t)
        if q and not slow:
            u = fade(i, 6, 10, spans("01")[0][2])
            y = max(250, q[1]-120)
            chip(f, q[0], y, "검은 옷", 50, Y, "c", u)
            if u > .5:
                f.d.polygon([(q[0]-20, y+44), (q[0]+20, y+44), (q[0], y+72)], fill=Y)
        if slow:
            ring(f, 770, 905, 100, BLUE, ramp(t, MISS-.05, .05), 9)
        return f.im
    if i < c[2]:
        f = full(grab("sfB", MISS), SF, "정지 화면", NEAR_MISS, (i-c[1])/20)
        u = ramp(i, c[1]+20, 12)
        ring(f, 818, 668, 124, BLUE, u, 11)
        traced(f, [(812, 664), (744, 666)], u, WHITE, 9, True)
        traced(f, [(838, 664), (902, 662)], u, WHITE, 9, True)
        chip(f, 818, 452, "안 닿았다", 70, BLUE, "c", ramp(i, c[1]+30, 10))
        return f.im
    if i < c[3]:
        m, t, _ = at("01", i, 2)
        f = full(grab(m, t), SF, "다른 판")
        return f.im
    if i < c[4]:
        f = full(grab("sfD", HIT), SF, "정지 화면", NEAR_HIT, (i-c[3])/20)
        u = ramp(i, c[3]+20, 12)
        ring(f, 690, 560, 190+10*beat(i, c[3]), R, u, 11)
        chip(f, 690, 300, "맞았다", 70, R, "c", ramp(i, c[3]+30, 10))
        return f.im
    f = Frame("같은 발차기, 다른 결과", "스트리트 파이터 6   ·   느리게")
    for j, (key, k, crop, name, col) in enumerate((("sfB", 3, (380, 560, 1180, 1010), "빗나갔다", BLUE), ("sfD", 4, (40, 560, 840, 1010), "맞았다", R))):
        x = 60+920*j
        _, t, on = at("01", i, k)
        cell(f, grab(key, t), crop, (x, 190, x+880, 685), col)
        u = ramp(i, c[4]+92, 12)
        chip(f, x+440, 768, name, 72, col, "c", u, 0.)
    q = pop(i, c[5]+4, 16)
    if q > .1:
        chip(f, 960, 440, "?", 250*min(1.08, q), Y, "c", 1., .72)
    return f.im


# ---- 02 · does it have to be complex -----------------------------------------------------------------------------

def s02(grab, i, n):
    c = starts("02")
    if i < c[2]:
        m, t, _ = at("02", i)
        f = full(grab(m, t), SF)
        for a, x, y in FLASH:
            u = min(ramp(t, a, .12), 1-ramp(t, a+.62, .2))
            if u > 0:
                chip(f, x, y, "?", 130, Y, "c", u, .3)
        half = part(c, 1, .42)
        heap(f, i, half, 960, 886, 5, 1., max(2, (c[2]-24-half)//15))
        return f.im
    if i < c[4]:
        f = Frame("두 발차기를 가른 것", "스트리트 파이터 6   ·   정지 화면")
        u = ramp(i, c[3]+4, 14)
        for j, (key, t, col) in enumerate((("sfB", MISS, BLUE), ("sfD", HIT, R))):
            x = 60+920*j
            cell(f, grab(key, t), None, (x, 190, x+880, 685), col)
            chip(f, x+440, 768, ("빗나갔다", "맞았다")[j], 60, col, "c", 1., 0.)
        for a, b in ((700, 110), (1180, 130)):
            x, y = 980+a*880/1920, 190+b*880/1920
            glow(f, x, y, 90, PURPLE, .5*(1-u)*beat(i, c[2]))
            if u > 0:
                cross(f, x, y+4, 46*u, WHITE, 13)
        if i >= part(c, 3, .5):
            v = ramp(i, part(c, 3, .5), 12)
            ring(f, 60+745*880/1920, 190+900*880/1920, 66, Y, v, 9)
            ring(f, 980+400*880/1920, 190+860*880/1920, 74, Y, v, 9)
        return f.im
    if i < c[5]:
        f = Frame("대전 게임은 꼭 복잡해야 재미있을까?", DRAWN)
        for x, name in ((490, "외울 게 산더미"), (1430, "규칙 몇 개")):
            panel(f, (x-410, 200, x+410, 800), DEEP, GRID)
            f.text(x, 742, name, 52, WHITE)
        heap(f, i, c[4]-60, 490, 700, 4, .92, 2)
        for j in range(3):
            u = pop(i, c[4]+24+8*j, 12)
            if u > 0:
                k = .55*min(1.05, u)
                panel(f, (1430-330+230*j, 380, 1430-130+230*j, 640), BG, G, 5)
                person(f, 1430-236+230*j, 628, .8*min(1., u), FIGHT[("punch", "step", "block")[j]], 1, G)
        u = ramp(i, part(c, 4, .45), 14)
        for x in (490, 1430):
            heart(f, x-46, 254, 26*u, R)
            chip(f, x+34, 250, "?", 66, Y, "c", u, 0.)
        return f.im
    f = Frame("규칙을 하나씩 넣어 보기", DRAWN)
    stage(f)
    fighter(f, i, [(0, 590, "guard")], 1, G)
    fighter(f, i, [(0, 870, "guard")], -1, R)
    choices(f, i, [("?", c[5]+30, Y)], top=490)
    t = part(c, 5, .55)
    rules(f, i, 0)
    for j in range(6):
        u = fade(i, c[5]+14+7*j, 6, c[5]+44+7*j)
        if u > 0:
            frame_box(f, (60+303*j, 764, 343+303*j, 884), Y, 7, 12) if u > .5 else None
    if i >= t:
        frame_box(f, (60, 764, 343, 884), Y, 5+round(4*beat(i, t)), 12)
    return f.im


# ---- 03 · one punch button ------------------------------------------------------------------------------------------

def s03(grab, i, n):
    c = starts("03")
    a, b = 650, 812
    if i < c[4]:
        f = Frame("규칙 하나   ·   주먹", DRAWN)
        t1, t2, t3 = c[1]+8, part(c, 1, .52), c[2]+12
        mash = list(range(c[3]+4, c[4]-20, 24))
        mine = script([(0, a, "guard")], punch(t1, a), struck(t2+13, a, a-12), punch(t3, a), [(t3+44, a, "cheer"), (c[3]-6, a, "cheer")],
                      *([(t, a, "cock"), (t+6, a, "punch"), (t+12, a, "punch"), (t+18, a, "cock")] for t in mash))
        his = script([(0, b, "guard")], struck(t1+13, b, b+12), punch(t2, b), [(t3+7, b, "guard"), (t3+14, b, "cock")],
                     [(t3+15, b, "cock"), (t3+20, b+14, "hurt"), (t3+58, b+14, "hurt"), (c[3]-6, b, "guard")],
                     *([(t+12, b, "cock"), (t+18, b, "punch"), (t+22, b, "punch"), (t+28, b, "cock")] for t in mash[:-1]))
        hits_me, hits_you = [(t2+13, .22)], [(t1+13, .22), (t3+13, .3)]
        if i >= c[3]:
            hits_me, hits_you = [(t+18, .055) for t in mash[:-1]], [(t+6, .055) for t in mash]
        stage(f, life(i, hits_me), life(i, hits_you))
        press = ([t1, t3]+mash, [t2, t3+7]+[t+12 for t in mash]) if i >= c[1] else ((), ())
        if i >= part(c, 0, .3):
            buttons(f, i, *press)
        _, q, _ = fighter(f, i, his, -1, R)
        fighter(f, i, mine, 1, G)
        bang(f, i, t1+13, 800, 440)
        bang(f, i, t2+13, 662, 440, c=G)
        bang(f, i, t3+13, 806, 440)
        for t in mash:
            bang(f, i, t+6, 796, 440, .5)
            bang(f, i, t+18, 664, 440, .5, G)
        if t3 <= i < c[3]:                # who pressed first, on a short line of time
            u = fade(i, t3, 8, c[3])
            if u > .4:
                f.d.line((420, 706, 1040, 706), fill=M, width=6)
                for t, col, name in ((t3, G, "먼저"), (t3+7, R, "나중")):
                    if i >= t:
                        x = 640+22*(t-t3)
                        f.dot(x, 706, col, 15)
                        chip(f, x-(30 if col == G else -30), 706, name, 34, col, "r" if col == G else "l", 1., .9)
            chip(f, 640, 274, "이겼다!", 52, G, "c", fade(i, t3+30, 10, c[3]), .5)
        choices(f, i, [("빨리 누르기", c[3]+18, Y)], top=470)
        rules(f, i, 1, 8)
        return f.im
    f = Frame("몇 판을 해도 똑같다", DRAWN)
    for j in range(6):
        x, y = 60+610*(j % 3), 176+294*(j//3)
        v = ramp(i, c[4]+8*j, 8)
        if v < .3:
            continue
        panel(f, (x, y, x+580, y+272), "#122019", GRID)
        f.d.rectangle((x+6, y+232, x+574, y+240), fill="#567365")
        q = (i-c[4]) % 40
        mine = punch(4, x+235)
        his = script([(0, x+325, "guard")], struck(17, x+325, x+334, 20))
        fighter(f, q, his, -1, R, .72, y+234)
        fighter(f, q, mine, 1, G, .72, y+234)
        bang(f, q, 17, x+322, y+112, .42)
        f.text(x+58, y+38, f"{j+1}판", 38, WHITE)
        shade(f, (x+4, y+4, x+576, y+268), .62*ramp(i, part(c, 4, .55)+5*j, 14), DEEP)
    u = ramp(i, part(c, 4, .55)+16, 12)
    chip(f, 960, 459, "또 빨리 누르기…", 76, Y, "c", u, .85)
    rules(f, i, 1)
    return f.im


# ---- 04 · walking -------------------------------------------------------------------------------------------------------

def s04(grab, i, n):
    c = starts("04")
    f = Frame("규칙 둘   ·   걷기", DRAWN)
    a, b, away = 650, 812, 556
    tp = c[1]+34                         # his punch
    tb = part(c, 3, .34)                 # my step in
    te = tb+30                           # my punch
    mine = script([(0, a, "guard"), (c[0]+20, a, "walk"), (c[0]+48, 566, "guard"), (c[0]+58, 566, "walk"), (c[0]+88, a, "guard")],
                  [(tp-6, a, "walk"), (tp+13, away, "guard")], [(tb, away, "walk"), (tb+28, a, "guard")], punch(te, a))
    his = script([(0, b, "guard"), (c[0]+34, b, "walk"), (c[0]+62, 896, "guard"), (c[0]+74, 896, "walk"), (c[0]+104, b, "guard")],
                 [(tp, b, "guard"), (tp+7, b, "cock"), (tp+13, b, "punch"), (c[2]+6, b, "punch"), (te+12, b, "cock")],
                 [(te+13, b, "cock"), (te+18, b+16, "hurt"), (te+52, b+16, "hurt"), (te+72, b+16, "guard")],
                 [(c[5]+10, b+16, "walk"), (c[5]+44, 900, "guard"), (c[5]+54, 900, "walk"), (c[5]+88, 834, "guard"),
                  (c[5]+100, 834, "walk"), (c[5]+134, 900, "guard")])
    stage(f, 1., life(i, [(te+13, .34)]))
    buttons(f, i, (te,), (tp,), c[2] <= i < te+13)
    if i >= c[4]:
        u = ramp(i, c[4]+4, 12)
        ring(f, 176, 704, 74+5*beat(i, c[4]), Y, u*(1-ramp(i, c[5], 10)), 9)
        chip(f, 262, 704, "그대로 하나", 42, Y, "l", fade(i, c[4]+10, 10, c[5]+4), .9)
    x, p, _ = fighter(f, i, his, -1, R)
    z, q, _ = fighter(f, i, mine, 1, G)
    if tp+13 <= i < c[2]:
        u = ramp(i, tp+13, 10)
        fist = joints(x, FLOOR, KF, p, -1)["hand"]
        traced(f, [(fist[0]-14, fist[1]), (z+46, fist[1])], u, Y, 9, True)
        traced(f, [(z+60, fist[1]), (fist[0]-16, fist[1])], u, Y, 9, True)
        chip(f, (fist[0]+z)/2+16, 274, "안 닿는다", 52, Y, "c", u, .7)
    if c[2] <= i < te+13:
        u = clamp((i-c[2])/(te+13-c[2])*.94)
        v = ramp(i, c[2]+4, 10)
        chip(f, b+10, 262, "팔 거두는 중", 40, R, "c", v, .8)
        gauge(f, b-120, 296, 260, 24, u, R)
        lock(f, 1284, 640, .62*v, R)
    bang(f, i, te+13, 802, 440, 1.)
    if i >= c[5]:
        u = ramp(i, c[5]+6, 14)
        eye, toe = joints(z, FLOOR, KF, q)["eye"], joints(x, FLOOR, KF, p, -1)["toe"]
        for k in range(11):
            if k/11 < u and k % 2 == 0:
                f.d.line((mix(eye[0]+14, toe[0]-26, k/11), mix(eye[1], toe[1]-20, k/11), mix(eye[0]+14, toe[0]-26, (k+1)/11),
                          mix(eye[1], toe[1]-20, (k+1)/11)), fill=Y, width=8)
        ring(f, toe[0]+12, toe[1]-8, 46, Y, u, 8)
    if i < c[5]:
        choices(f, i, [("빨리 누르기", -99, M)], top=470)
    else:
        choices(f, i, [("다가갈까?", c[5]+6, Y), ("물러날까?", c[5]+24, Y), ("헛치길 기다릴까?", c[5]+42, Y)], top=370, step=116)
    rules(f, i, 2, 8)
    return f.im


# ---- 05 · half a step ------------------------------------------------------------------------------------------------------

UPPER, LOWER = (232, 600, 1492, 1000), (0, 600, 1120, 1000)
up = lambda x, y: (60+(x-232)*.85, 172+(y-600)*.85)
down = lambda x, y: (179+x*.85, 528+(y-600)*.85)


def strips(f, grab, ta, tb):
    """The two kicks, one above the other, lined up on the foot that stays on the floor."""
    for key, t, crop, box, col, name in (("sfB", ta, UPPER, (60, 172, 1131, 512), BLUE, "빗나갔다"),
                                         ("sfD", tb, LOWER, (179, 528, 1131, 868), R, "맞았다")):
        cell(f, grab(key, t), crop, box, col)
        chip(f, box[0]+8, box[1]+36, name, 38, col, "l", 1., .82)


def half_step(f, i, begin, u=1.):
    """How much nearer the hips were in the round where the kick landed."""
    a, b = up(460, 640)[0], down(225, 640)[0]
    v = ramp(i, begin, 14)*u
    for x, y0, col in ((a, 172, BLUE), (b, 528, R)):
        for y in range(y0, 868, 34):
            if (y-y0)/(868-y0) < v:
                f.d.line((x, y, x, min(866, y+20)), fill=col, width=7)
    traced(f, [(a+8, 600), (b-6, 600)], ramp(i, begin+12, 14)*u, Y, 13, True)


def s05(grab, i, n):
    c = starts("05")
    f = Frame("기술은 같고 자리가 달랐다", "스트리트 파이터 6   ·   느리게" if i < c[1] else "스트리트 파이터 6   ·   정지 화면")
    ta, tb = (at("05", i, k)[1] for k in (0, 1)) if i < c[1] else (MISS, HIT)
    strips(f, grab, ta, tb)
    if i < c[1]:
        chip(f, 1500, 340, "딛고 선 발을", 46, M, "c", ramp(i, 8, 12), 0.)
        chip(f, 1500, 420, "같은 줄에 맞춰 놓았다", 46, WHITE, "c", ramp(i, 14, 12), 0.)
        x = up(1187, 985)[0]
        traced(f, [(x, 868), (x, 172)], ramp(i, 14, 26), M, 6)
        return f.im
    if i < c[2]:
        u, img = fade(i, c[1]+2, 12, c[2]+1), grab("sfB", MISS)
        ring(f, *up(742, 896), 58, Y, u, 8)
        inset(f, img, (640, 800, 880, 980), 1510, 172, 600, Y, u)
        traced(f, [(up(742, 896)[0]+60, up(742, 896)[1]-16), (1206, 360)], u, Y, 6)
        if i >= c[1]+16:
            v = ramp(i, c[1]+16, 12)
            traced(f, [(1470, 412), (1384, 414)], v, WHITE, 9, True)
            traced(f, [(1470, 412), (1552, 410)], v, WHITE, 9, True)
        chip(f, 1510, 690, "발끝 앞에 빈 바닥", 56, Y, "c", ramp(i, c[1]+24, 12), 0.)
        return f.im
    half_step(f, i, c[2]+4)
    if i < c[3]:
        u = fade(i, c[2]+22, 12, c[3]+1)
        chip(f, 1500, 470, "반걸음쯤", 92, Y, "c", u, 0.)
        chip(f, 1500, 580, "더 가까웠다", 58, WHITE, "c", u, 0.)
    elif i < c[4]:
        for y, name, word, col, t in ((400, "기술", "같다", G, c[3]+4), (560, "서 있던 자리", "다르다", R, part(c, 3, .4))):
            u = ramp(i, t, 12)
            chip(f, 1480, y, name, 54, WHITE, "r", u, 0.)
            chip(f, 1530, y, word, 66, col, "l", u, 0.)
    else:
        u = ramp(i, c[4]+6, 14)
        chip(f, 1500, 262, "거리 싸움", 92, Y, "c", u, 0.)
        chip(f, 1500, 362, "Footsies", 56, M, "c", ramp(i, part(c, 4, .45), 12), 0.)
        f.d.rectangle((1170, 842, 1850, 850), fill="#567365")
        q = .5-.5*cos((i-c[4])*.075)
        a = script([(0, 1300, "walk"), (400, 1300, "guard")])
        x, z = 1330+46*q, 1690-46*(.5-.5*cos((i-c[4])*.075+1.6))
        stride = lambda v, face: between(FIGHT["guard"], gait(face*v/90, 24, 4)[:4]+FIGHT["guard"][4:], .8)
        person(f, x, 844, 1.12, stride(x, 1), 1, G)
        person(f, z, 844, 1.12, stride(z, -1), -1, R, hair=RIVAL)
        traced(f, [((x+z)/2, 800), (x+66, 800)], 1, Y, 9, True)
        traced(f, [((x+z)/2, 800), (z-66, 800)], 1, Y, 9, True)
    return f.im


# ---- 06 · a long kick -----------------------------------------------------------------------------------------------------

def s06(grab, i, n):
    c = starts("06")
    f = Frame("규칙 셋   ·   긴 발차기", DRAWN)
    a, b = 566, 900
    tp, tk = part(c, 0, .12), part(c, 0, .52)
    spam = list(range(c[1]+4, c[2]-34, 52))
    tm = c[2]+14                         # the kick that hits nothing
    t3, t4 = c[3]+12, c[4]+2
    mine = script([(0, a, "guard")], punch(tp, a), kick(tk, a, a+86, 24)+[(c[1], a, "guard")],
                  *(kick(t, a, a+70, 8) for t in spam), [(c[2], a, "guard")], kick(tm, a, a+86, 6), reel(tm+24, a+86, c[3]-10),
                  [(c[3]+2, a+86, "guard")], punch(t3, a+86), kick(t4, a+86, a+176, 12), [(c[5]+4, a+176, "walk"), (c[5]+34, a+60, "guard")])
    near, far = a+86+160, a+176+214
    his = script([(0, b, "guard")], *(kick(t, b, b-70, 8) for t in spam), [(c[2], b, "guard"), (tm+2, b, "walk"), (tm+18, b+70, "guard")],
                 [(part(c, 2, .62), b+70, "walk"), (c[3]-2, near, "guard"), (t3+2, near, "guard"), (t3+12, near, "crouch")],
                 [(t3+13, near, "crouch"), (t3+20, near+60, "hurt"), (t4-2, far, "guard"), (t4+4, far, "cock"), (t4+12, far, "punch")],
                 [(t4+17, far, "punch"), (t4+24, far+16, "hurt"), (c[5]+2, far+16, "guard"), (c[5]+4, far+16, "walk"),
                  (c[5]+34, a+60+190, "guard"), (c[5]+60, a+60+190, "walk"), (c[5]+92, a+60+330, "guard")])
    stage(f, life(i, [(t+18, .06) for t in spam]) if i < c[2] else 1.,
          life(i, [(t+18, .06) for t in spam]) if i < c[2] else life(i, [(t3+13, .2), (t4+17, .28)]))
    x, p, _ = fighter(f, i, his, -1, R)
    z, q, _ = fighter(f, i, mine, 1, G)
    if i < c[1]:                          # how far each one reaches, drawn on the floor
        u, v = ramp(i, tp+8, 8), ramp(i, tk+10, 10)
        for y, w, k, col, name in ((682, 146, u, Y, "주먹"), (720, 284, v, BLUE, "긴 발차기")):
            if k > 0:
                f.d.rounded_rectangle((a, y-9, a+w*k, y+9), radius=8, fill=col)
                chip(f, a-8, y, name, 31, col, "r", k, 0.)
    for t in spam:
        bang(f, i, t+18, 733, 640, .7, Y)
    if tm+24 <= i < c[3]:
        u = fade(i, tm+30, 10, c[3])
        chip(f, z, 268, "휘청휘청", 46, R, "c", u, .7)
        gauge(f, z-130, 304, 260, 24, clamp((i-tm-24)/(c[3]-tm-28)), R)
    bang(f, i, t3+13, near-14, 440, .95)
    bang(f, i, t4+17, far-44, 640, .95)
    if c[3] <= i < c[5]:
        word, col = ("가까우면 주먹", Y) if i < c[4] else ("멀면 긴 발차기", BLUE)
        chip(f, 730, 272, word, 54, col, "c", ramp(i, c[3] if i < c[4] else c[4], 8), .6)
    if i >= c[5]:
        u, x0 = ramp(i, c[5]+30, 14), a+60
        for p0, p1, col, name in ((x0, x0+176, Y, "주먹"), (x0+180, x0+380, BLUE, "긴 발차기")):
            f.d.rectangle((p0, 672, mix(p0, p1, u), 734), fill=dim(col, .42 if (x < x0+240) == (col == Y) else .14))
            chip(f, (p0+p1)/2, 703, name, 36, col, "c", u, 0.)
    if i < c[1]:
        choices(f, i, [("닿는 거리", tp, WHITE), ("주먹", tp+8, Y), ("긴 발차기", tk+10, BLUE)], "새로 생긴 차이", 350, 110)
    elif i < c[2]:
        choices(f, i, [("발차기", c[1]+10, BLUE), ("발차기", c[1]+40, BLUE), ("또 발차기", c[1]+70, BLUE)], top=370, step=116)
    elif i < c[3]:
        choices(f, i, [], "빗나갔을 때 빈틈")
        u, v = ramp(i, c[2]+26, 14), ramp(i, c[2]+40, 40)
        f.text(1480, 372, "주먹", 44, Y, "l")
        gauge(f, 1480, 408, 330, 34, .2*u, Y)
        f.text(1480, 532, "긴 발차기", 44, BLUE, "l")
        gauge(f, 1480, 568, 330, 34, v, BLUE)
    else:
        choices(f, i, [("가까우면", c[3], M), ("주먹", c[3]+4, Y), ("멀면", c[4], M), ("긴 발차기", c[4]+4, BLUE)], top=350, step=96)
    rules(f, i, 3, 8, (0, 1) if c[1]+20 <= i < c[2] else ())
    return f.im


def dim(color, u):
    """A colour mixed into the dark floor."""
    a, b = (tuple(int(q[k:k+2], 16) for k in (1, 3, 5)) for q in ("#2d3f37", color))
    return tuple(round(mix(p, q, u)) for p, q in zip(a, b))


# ---- 07 · the same walk, two arrivals ------------------------------------------------------------------------------------

LEFT7, RIGHT7 = (176, 422, 956, 692), (966, 422, 1746, 692)
ROWS7 = (172, 534)
K7 = 998/780


def col7(x, row):
    return 60+(x-(LEFT7, RIGHT7)[row][0])*K7


def s07(grab, i, n):
    c = starts("07")
    still = c[1] <= i < c[2]+54 or i >= c[5]
    f = Frame("다가가는 데 얼마나 걸릴까?", UNITY+("   ·   정지 화면" if still else "   ·   1배속"))
    if i < c[2]:
        ta = tb = at("07", i, 0)[1]
    elif i < c[4]:
        ta = tb = at("07", i, 1)[1]
    elif i < c[5]:
        ta, tb = 7.42, at("07", i, 2)[1]
    else:
        ta, tb = 7.42, 8.84
    for row, (crop, t, col) in enumerate(((LEFT7, ta, BLUE), (RIGHT7, tb, Y))):
        img = grab("duel", t)
        off = row == 0 and c[4] <= i < c[5]
        cell(f, dimmed(img, .5) if off else img, crop, (60, ROWS7[row], 1058, ROWS7[row]+346), GRID if off else col)
    u = ramp(i, c[1]+4, 12)
    chip(f, 1475, 226, "짧은 주먹", 56, BLUE, "c", u, 0.)
    chip(f, 1475, 588, "멀리 닿는 공격", 56, Y, "c", ramp(i, part(c, 1, .5), 12), 0.)
    if c[1] <= i < c[2]:
        for row, x1, col, t in ((0, 490, BLUE, c[1]+6), (1, 1630, Y, part(c, 1, .5))):
            v = ramp(i, t, 26)
            y = ROWS7[row]+(640-422)*K7
            traced(f, [(col7((370, 1160)[row], row), y), (col7(x1, row), y)], v, col, 14, True)
            chip(f, 1475, ROWS7[row]+150, "닿는 거리", 40, M, "c", v, 0.)
    if c[2] <= i < c[2]+70:
        v = fade(i, c[2]+4, 14, c[2]+70)
        for row in (0, 1):
            a, b = col7((400, 1190)[row], row), col7((730, 1520)[row], row)
            y = ROWS7[row]+44
            traced(f, [((a+b)/2, y), (a, y)], v, WHITE, 9, True)
            traced(f, [((a+b)/2, y), (b, y)], v, WHITE, 9, True)
            chip(f, (a+b)/2, y+52, "같은 거리", 40, WHITE, "c", v, .7)
    if c[2]+54 <= i < c[4] or i >= c[5]:
        for row, end, col in ((0, 1.98, BLUE), (1, 3.4, Y)):
            t = min(end, max(0., (ta if row == 0 else tb)-5.4)) if i < c[5] else end
            done = t >= end-.004
            y = ROWS7[row]
            f.text(1475, y+166, f"{t:.1f}초", 84, col if done else WHITE)
            gauge(f, 1130, y+230, 690, 40, t/3.4, col)
            if done and i < c[5]:
                ring(f, col7((510, 1300)[row], row), y+150, 118, col, ramp(ta if row == 0 else tb, 5.4+end, .2), 9)
                chip(f, 1475, y+304, "도착", 46, col, "c", ramp(ta if row == 0 else tb, 5.4+end, .2), 0.)
    if c[4] <= i < c[5]:
        hits = [t for t in (5.85, 6.7) if tb >= t]
        q = track(LONG, min(8.8, max(5.4, tb)))
        stopped = 5.85 <= tb < 6.57 or 6.7 <= tb < 7.47
        if stopped:
            chip(f, col7(q[0], 1), ROWS7[1]+34, "맞고 멈춤", 44, R, "c", 1., .85)
        for j in range(2):
            x = 1385+180*j
            if j < len(hits):
                burst(f, x, 760, .62*pop(tb, (5.85, 6.7)[j], .2), R)
                f.text(x, 846, f"{j+1}번", 40, R)
            else:
                f.d.ellipse((x-40, 720, x+40, 800), outline=GRID, width=5)
        chip(f, 1475, 226+110, "1.98초에 도착", 44, M, "c", ramp(i, c[4], 10), 0.)
        f.text(1475, 672, "다가가다 맞은 횟수", 42, M)
    if i >= c[5]:
        v = ramp(i, c[5]+8, 22)
        a, b = 1130+690*1.98/3.4, 1820
        f.d.rounded_rectangle((a, ROWS7[1]+230, mix(a, b, v), ROWS7[1]+270), radius=10, fill=R)
        for y in range(ROWS7[0]+274, ROWS7[1]+10, 26):
            f.d.line((a, y, a, y+14), fill=R, width=5) if v > .2 else None
        chip(f, (a+b)/2, ROWS7[1]+318, "1초 넘게 더", 54, R, "c", v, 0.)
    return f.im


# ---- 08 · jump, block, grab ------------------------------------------------------------------------------------------------

def tossed(f, i, t, k=KF):
    """The other player, lifted from in front of us, thrown over our head and laid on the floor behind us."""
    u = clamp((i-t)/44)
    cx, cy = mix(846, 372, u), mix(FLOOR-172, FLOOR-34, u*u)-210*4*u*(1-u)*(1-.25*u)
    turn = -mix(0, 270, eased(u))
    a = turn*pi/180
    p = between(FIGHT["held"], FIGHT["flat"], min(1., u*1.6))
    roll(f, cx+131*k*sin(a), cy+131*k*cos(a), k, p, -1, R, hair=RIVAL, tilt=turn)


def s08(grab, i, n):
    c = starts("08")
    have = 3 if i < c[0]+part(c, 0, .5) else 4 if i < c[1]+8 else 5 if i < c[4]+6 else 6
    title = ("규칙 넷   ·   뛰기", "규칙 다섯   ·   막기", "규칙 여섯   ·   잡기")[0 if i < c[1] else 1 if i < c[4] else 2]
    f = Frame(title, DRAWN)
    a, b = 560, 906
    tk = part(c, 0, .4)
    tb = c[1]+26                         # his punch, blocked
    p1, p2 = c[3]+8, c[3]+58             # one try each, both blocked
    tg = c[5]+4                          # the grab
    here, there = 700, 862
    mine = script([(0, a, "guard")],
                  [(tk+2, a, "crouch"), (tk+15, a+46, "jump", 96), (tk+27, a+88, "jump", 124), (tk+38, a+118, "jumpkick", 82),
                   (tk+50, a+132, "jumpkick", 26), (tk+58, here, "guard")],
                  [(tb, here, "guard"), (tb+8, here, "block"), (p1-4, here, "block")], punch(p1, here), [(p1+44, here, "block"),
                   (c[4]+20, here, "block"), (c[4]+30, here, "walk"), (c[4]+50, 742, "guard")],
                  [(tg, 742, "guard"), (tg+12, 756, "grab"), (tg+40, 756, "grab"), (tg+52, 742, "hurt"), (tg+76, 742, "guard"),
                   (tg+96, 742, "cheer")])
    his = script([(0, b, "guard")], kick(tk-8, b, b-92, 20), [(tk+38, b-92, "lowkick"), (tk+44, b-60, "hurt"), (tk+74, b-44, "guard")],
                 [(tb-8, there, "guard")], punch(tb, there), [(tb+48, there, "guard"), (c[2]+10, there, "block"), (p2-4, there, "block")],
                 punch(p2, there), [(p2+44, there, "block"), (tg+14, there, "block")], [(tg+20, there-16, "held")])
    timer = None
    if i >= c[2]:
        u = clamp((i-c[2])/(c[4]-c[2]))
        timer = mix(60, 12, u)
    stage(f, 1., life(i, [(tk+38, .22), (tg+64, .34)]), timer)
    if i < tg+20:
        fighter(f, i, his, -1, R)
    z, _, _ = fighter(f, i, mine, 1, G)
    if i >= tg+20:
        tossed(f, i, tg+20)
        q = (i-tg-62)/26
        if 0 < q < 1:
            for s in (-1, 1):
                puff(f, 330+s*(60+90*q), 640-26*q, .7*(1-q)+.1, "#8fa59b")
    bang(f, i, tk+38, 800, 520, .95)
    bang(f, i, tg+62, 372, 628, 1.)
    for t, x, col in ((tb+13, here+66, G), (p1+13, there-66, R), (p2+13, here+66, G)):
        q = i-t
        if 0 <= q < 26:
            shield(f, x, 452, (.62+.1*sin(q*.5))*(1 if q < 18 else (26-q)/8+.01), col)
    if tk+4 <= i < c[1]:
        u = ramp(i, tk+4, 34)
        traced(f, bow((a+10, 520), (here+20, 520), 210), u, Y, 9, True)
        chip(f, 960, 300, "뛰어넘기", 52, Y, "c", ramp(i, tk+20, 10), .6)
    if tb+13 <= i < c[2]:
        chip(f, 772, 274, "막았다", 52, G, "c", ramp(i, tb+14, 8), .6)
    if c[2] <= i < c[4]+10:
        u = fade(i, c[2]+10, 10, c[4]+10)
        chip(f, 730, 278, "둘 다 막기만" if i < c[3] else "때려도 막힌다" if i < part(c, 3, .52) else "먼저 못 움직인다", 52, R, "c", u, .6)
    if i >= c[5]:
        chip(f, 820 if i < tg+34 else 1010, 300, "붙잡아서" if i < tg+24 else "던진다!", 58, Y, "c", ramp(i, tg+8, 8), .6)
    if i < c[2]:
        rows = [("뛰어넘을까?", part(c, 0, .55), Y), ("막을까?", c[1]+14, Y)]
    elif i < c[4]:
        rows = [("막기", c[2]+4, M), ("막기", c[2]+30, M), ("또 막기", c[2]+60, R)]
    else:
        rows = [("뛰어넘을까?", -99, Y), ("막을까?", -99, Y), ("잡을까?", c[4]+16, Y)]
    choices(f, i, rows, top=370, step=116)
    rules(f, i, have, {4: part(c, 0, .5), 5: c[1]+8, 6: c[4]+6}.get(have))
    return f.im


# ---- 09 · a block that a grab opened -------------------------------------------------------------------------------------------

def s09(grab, i, n):
    c = starts("09")
    if c[3] <= i < c[4]:
        f = full(grab("sfB", 32.), SF, "정지 화면")
        u = ramp(i, c[3], 10)
        ring(f, 1300, 640, 262, BLUE, 1., 10)
        chip(f, 1300, 312, "드라이브 패리   ·   Drive Parry", 56, BLUE, "c", u, .82)
        v = ramp(i, part(c, 3, .4), 14)
        traced(f, [(790, 560), (1010, 600)], v, WHITE, 12, True)
        chip(f, 760, 520, "때리면", 48, WHITE, "r", v, .8)
        chip(f, 1300, 846, "받아 낸다", 52, BLUE, "c", ramp(i, part(c, 3, .55), 12), .82)
        return f.im
    m, t, _ = at("09", i)
    word = "" if i < c[1] else "1/3배속" if i < c[2] else "아주 느리게" if i < c[3] else "느리게" if i < c[5] else ""
    f = full(grab(m, t), SF, word)
    if c[1] <= i < c[2]:
        q = track(JURI, t)
        u = fade(i, c[1]+4, 10, c[2]-8)
        if q:
            chip(f, q[0]+90, max(250, q[1]-150), "흰 머리", 48, WHITE, "c", u, .8)
        if t >= 31.0:
            chip(f, 1650, 700, "맞고 물러난다", 48, R, "c", fade(i, c[1]+60, 10, c[2]-4), .8)
    if c[2] <= i < c[3]:
        q = track(BLUEBODY, max(31.74, min(32.05, t)))
        ring(f, q[0], 640, 262+8*beat(i, c[2], 40), BLUE, ramp(i, c[2]+4, 14), 10)
    if c[4] <= i < c[5]:
        u = fade(i, part(c, 4, .42), 10, c[5])
        chip(f, 960, 300, "막기에는 잡기", 60, Y, "c", u, .82)
    return f.im


# ---- 10 · each one answers another ------------------------------------------------------------------------------------------------

NODES = ((470, 330, "때리기", "punch", R), (770, 680, "막기", "block", BLUE), (190, 680, "잡기", "grab", Y))


def answers(f, i, c):
    """The same three answers, played by two people on the right."""
    low, a, b = 790, 1360, 1522
    f.d.rectangle((1060, low, 1860, low+10), fill="#567365")
    t0, t1, t2 = part(c, 0, .16), part(c, 1, .3), part(c, 2, .42)
    mine = script([(0, a, "guard")], punch(t0, a), [(c[1]+2, a, "guard")], [(t1, a, "guard"), (t1+12, a+16, "grab"), (c[2]-4, a+16, "grab"),
                   (c[2]+6, a, "guard")], punch(t2, a))
    his = script([(0, b, "guard"), (t0+4, b, "guard"), (t0+11, b, "block"), (t1+10, b, "block"), (t1+20, b, "held"), (c[2]-4, b, "held"),
                  (c[2]+4, 1700, "guard"), (c[2]+8, 1700, "walk"), (t2+2, b+26, "grab"), (t2+13, b+10, "grab")],
                 [(t2+14, b+10, "grab"), (t2+19, b+36, "hurt"), (t2+60, b+36, "hurt")])
    fighter(f, i, his, -1, R, KF, low)
    fighter(f, i, mine, 1, G, KF, low)
    if t0+13 <= i < c[1]:
        shield(f, b-66, low-212, .62, BLUE)
    bang(f, i, t2+13, b-14, low-224, .95)
    word, col, t = (("막힌다", BLUE, t0+13), ("붙잡힌다", Y, t1+12), ("맞는다", R, t2+13))[0 if i < c[1] else 1 if i < c[2] else 2]
    chip(f, 1460, 300, word, 68, col, "c", ramp(i, t, 10), 0.)


def s10(grab, i, n):
    c = starts("10")
    f = Frame("서로가 서로의 답", DRAWN)
    seen = (c[0]+2, part(c, 0, .5), part(c, 1, .5))
    for (x, y, name, pose, col), t in zip(NODES, seen):
        q = pop(i, t, 14)
        if q <= .05:
            f.d.ellipse((x-124, y-124, x+124, y+124), outline=GRID, width=4)
            continue
        r = 124*min(1.04, q)
        f.d.ellipse((x-r, y-r, x+r, y+r), fill=DEEP, outline=col, width=8)
        person(f, x-(14 if pose != "block" else 0), y+58, .62*min(1., q), FIGHT[pose], 1, G)
        f.text(x, y+88, name, 38, col)
    for j, (word, t) in enumerate((("막힌다", part(c, 0, .55)), ("붙잡힌다", part(c, 1, .55)), ("맞는다", part(c, 2, .55)))):
        (x0, y0, *_), (x1, y1, *_) = NODES[j], NODES[(j+1) % 3]
        n0 = ((x1-x0)**2+(y1-y0)**2)**.5
        ux, uy = (x1-x0)/n0, (y1-y0)/n0
        traced(f, [(x0+ux*136, y0+uy*136), (x1-ux*142, y1-uy*142)], ramp(i, t, 18), WHITE, 12, True)
        x, y = ((722, 470), (480, 740), (216, 470))[j]
        chip(f, x, y, word, 44, WHITE, "c", ramp(i, t+8, 10), .8)
    if i < c[3]:
        answers(f, i, c)
    if c[3] <= i < c[5]:
        u = ramp(i, c[3], 12)
        k = 1-.5*ramp(i, c[4], 14)
        for j, sign in enumerate(("scissors", "rock", "paper")):
            hand(f, 1270+210*j if k > .99 else mix(1230+110*j, 1270+210*j, 2*k-1), mix(268, 420, 2*k-1), 1.25*k*max(.01, pop(i, c[3]+6*j, 12)), sign)
        if i < c[4]:
            chip(f, 1480, 640, "가위바위보와 비슷하지만", 54, WHITE, "c", u, 0.)
            chip(f, 1480, 724, "다른 점 하나", 62, Y, "c", ramp(i, part(c, 3, .6), 12), 0.)
        else:
            chip(f, 1690, 268, "못 보고 낸다", 46, M, "c", ramp(i, c[4]+8, 12), 0.)
            v = ramp(i, c[4]+10, 14)
            f.d.line((1080, 372, 1860, 372), fill=GRID, width=4)
            f.d.rectangle((1080, 800, 1860, 808), fill="#567365")
            q = .5-.5*cos((i-c[4]-10)*.05)
            x0, x1 = 1170, mix(1310, 1700, q)
            person(f, x0, 802, .98, FIGHT["guard"], 1, G)
            p = between(FIGHT["guard"], gait(-x1/90, 24, 4)[:4]+FIGHT["guard"][4:], .7)
            person(f, x1, 802, .98, p, -1, R, hair=RIVAL)
            traced(f, [((x0+x1)/2, 842), (x0+10, 842)], v, Y, 8, True)
            traced(f, [((x0+x1)/2, 842), (x1-10, 842)], v, Y, 8, True)
            word = "가깝다   →   잡기" if q < .25 else "주먹이 닿는다   →   막기" if q < .6 else "멀다   →   긴 발차기"
            chip(f, 1470, 440, word, 50, Y, "c", v, 0.)
    if i >= c[5]:
        panel(f, (1090, 186, 1860, 836), DEEP, GRID)
        f.text(1475, 240, "지금까지 넣은 규칙", 46, M)
        for j, (name, pose) in enumerate(RULES):
            t = c[5]+8+12*j
            q = pop(i, t, 12)
            x, y = 1120+370*(j % 2), 300+138*(j//2)
            if q > .05:
                panel(f, (x, y, x+350, y+122), BG, G, 4, 16)
                person(f, x+(46 if pose == "lowkick" else 62), y+110-(14 if pose == "jump" else 0), .37*min(1., q), FIGHT[pose], 1, G)
                f.text(x+222, y+61, name, 42, WHITE)
        many = sum(i >= c[5]+8+12*j for j in range(6))
        f.text(1475, 774, f"{many}개", 84, Y)
    return f.im


# ---- 11 · two sticks, twenty-four moves ----------------------------------------------------------------------------------------------

MOVES = [FIGHT[k] for k in ("punch", "lowkick", "highkick", "jumpkick", "block", "grab", "cock", "crouch", "jump", "guard", "step", "bow",
                            "hurt", "flat", "point", "cheer") if k in FIGHT]
MOVES += [POSES[k] for k in ("strike", "ready", "duck", "fall", "back")]
MOVES += [(70, 60, -8, -14, 150, 160, 20, 60, -18), (30, -60, -6, -10, 90, 170, -50, -20, 4), (60, 10, -52, -66, 120, 100, -110, -90, 22),
          (110, 124, -2, -6, -20, 30, -60, -30, -30)]
MOVES = MOVES[:24]
assert len(MOVES) == 24
STICKS = [(a, b) for a in ((-1, 0), (1, 0), (0, 1), (0, -1), (.7, .7)) for b in ((0, 1), (1, 0), (-1, 0), (0, -1), (0, 0))][:24]


def arcade_floor(f, y=846):
    f.d.rectangle((60, y, 1860, y+10), fill="#567365")


def s11(grab, i, n):
    c = starts("11")
    if i < c[1]:
        f = Frame("기술이 많을수록 더 재미있을까?", DRAWN)
        heap(f, i, 2, 560, 850, 6, 1., 4)
        u = ramp(i, part(c, 0, .5), 14)
        traced(f, [(1080, 560), (1240, 560)], u, M, 13, True)
        heart(f, 1450, 520, 96*max(.01, pop(i, part(c, 0, .5)+8, 14)), R)
        chip(f, 1690, 560, "?", 230, Y, "c", ramp(i, part(c, 0, .62), 12), 0.)
        return f.im
    if i < c[2]:
        f = Frame("옛날 오락실로", DRAWN)
        arcade_floor(f)
        for j, col in enumerate((BLUE, Y, R, PURPLE, G)):
            cabinet(f, 260+350*j, 848, 1.28, col, ramp(i, c[1]+10*j, 8), .5+.5*sin(i*.2+j))
        x = mix(-120, 640, clamp((i-c[1])/(c[2]-c[1])))
        person(f, x, 872, 1.3, gait(x/150, 30), 1, G)
        return f.im
    if i < c[4]:
        f = Frame("가라테 챔프   ·   1984", "단순하게 그린 그림   ·   실제 동작표가 아님")
        cabinet(f, 270, 866, 1.5, Y, 1., .5+.5*sin(i*.18))
        t0 = c[3]+10
        step = max(4, (part(c, 3, .86)-t0)/24)
        now = int((i-t0)/step) if i >= t0 else -1
        a, b = STICKS[min(23, max(0, now))] if now >= 0 else ((0, 0), (0, 0))
        panel(f, (500, 520, 960, 846), "#33434c", "#5a6c76")
        q = ramp(i, c[2]+16, 14)
        if q > .05:
            lever(f, 620, 760, .95*q, *a, c=R)
            lever(f, 840, 760, .95*q, *b, c=BLUE)
        chip(f, 730, 470, "레버 두 개", 52, WHITE, "c", ramp(i, c[2]+24, 12), 0.)
        for j in range(24):
            x, y = 1030+140*(j % 6), 180+172*(j//6)
            on = j <= now
            panel(f, (x, y, x+128, y+158), DEEP if on else BG, Y if j == now else G if on else GRID, 6 if j == now else 3, 12)
            if on or i >= c[3]:
                person(f, x+58, y+148, .44, MOVES[j], 1, G if on else GRID)
        chip(f, 730, 260, f"{max(0, min(24, now+1))}가지 동작" if now >= 0 else "함께 움직이면?", 64, Y, "c", ramp(i, c[3], 10), 0.)
        return f.im
    if i < c[6]:
        f = Frame("첫 스트리트 파이터   ·   1987", "단순하게 그린 그림")
        cabinet(f, 360, 866, 1.6, R, 1., .5+.5*sin(i*.18))
        q = ramp(i, part(c, 4, .42), 16)
        if q > 0:
            y0 = round(mix(226, 190, eased(q)))
            keep = f.im.crop((750, 180, 1770, 880))
            f.d.rounded_rectangle((760, y0, 1760, y0+640), radius=26, fill=CREAM, outline="#8a7f60", width=8)
            f.text(1260, y0+64, "조작 안내", 56, "#2a3b35")
            for j, name in enumerate(("움직이기", "주먹", "발차기")):
                f.text(850, y0+168+92*j, name, 48, "#2a3b35", "l")
                tick(f, 1650, y0+168+92*j, 24, "#2f8f78", 10)
            v = ramp(i, part(c, 5, .16), 14)
            if v > .5:
                dashed(f, (810, y0+444, 1710, y0+596), "#c0503f", 7)
                f.text(850, y0+520, "필살기", 52, "#c0503f", "l")
                f.text(1670, y0+520, "적혀 있지 않음", 52, "#c0503f", "r")
            if q < 1:
                f.im.paste(Image.blend(keep, f.im.crop((750, 180, 1770, 880)), q), (750, 180))
        return f.im
    f = Frame("처음 앉은 사람 앞의 벽", DRAWN)
    arcade_floor(f)
    u = ramp(i, c[6]+4, 40)
    cabinet(f, 1600, 848, 1.3, R, 1., .5+.5*sin(i*.18))
    top = round(mix(848, 196, u))
    if top < 836:
        bricks(f, (880, top, 1180, 848))
    for j, name in enumerate(("숨은 필살기", "24가지 동작")):
        if u > .55+.3*j:
            chip(f, 1030, 330+230*j, name, 50, Y, "c", ramp(i, c[6]+30+10*j, 10), .85)
    x = mix(180, 620, clamp((i-c[6])/54))
    person(f, x, 850, 1.45, gait(x/150, 28) if i < c[6]+54 else "think", 1, G)
    chip(f, 560, 330, "이걸 다 외워야 해?", 54, WHITE, "c", ramp(i, c[6]+62, 12), 0.)
    return f.im


# ---- 12 · moves whose purpose shows --------------------------------------------------------------------------------------------------

K12 = 1103/1504
p12 = lambda x, y: (152+x*K12, y*K12)


def s12(grab, i, n):
    c = starts("12")
    if i < c[2]:
        f = Frame("스트리트 파이터 2   ·   1991", DRAWN)
        arcade_floor(f)
        first = part(c, 0, .55)
        for j in range(6):
            order = (2, 3, 1, 4, 0, 5).index(j)
            same = i >= (first if order == 0 else c[1]+6+9*order)
            cabinet(f, 210+300*j, 848, 1.18, Y if same else ("#5f7f94", "#7a6a94", "#6f8a7f")[j % 3], 1., .5+.5*sin(i*.2+j))
            if same:
                f.text(210+300*j, 384, "2", 60, "#2b3a44")
        for j, (x, tone, hair) in enumerate(((640, G, None), (980, BLUE, "#6b3f2a"), (330, Y, "#c9a15a"), (1290, R, None), (1610, PURPLE, "#6b3f2a"),
                                             (150, CREAM, None))):
            t = part(c, 0, .3)+22*j
            if i < t:
                continue
            u = clamp((i-t)/50)
            side_ = -1 if x < 960 else 1
            z = mix(x+side_*420, x, u)
            pose = gait(-side_*z/140, 30) if u < 1 else ("cheer" if (i//22+j) % 3 == 0 and i >= c[1] else "ready")
            person(f, z, 876, 1.08, pose, -side_, tone, **({"hair": hair} if hair else {}))
        return f.im
    if i < c[6]:
        m, t, _ = at("12", i)
        f = Frame("", "")
        f.d.rectangle((0, 120, 1920, 170), fill=BG)
        pic(f, grab(m, t), 152, 0, 1103, 792, (0, 0, 1504, 1080))
        f.text(1590, 106, "슈퍼 스트리트", 42, Y)
        f.text(1590, 160, "파이터 2 터보", 42, Y)
        f.text(1590, 230, LIVE if i < c[3] else "실제 플레이   ·   느리게", 32, M)
        f.text(960, 846, TURBO, 34, M)
        if i < c[3]:
            chip(f, 1590, 400, "나중에 나온 판", 52, WHITE, "c", ramp(i, c[2]+6, 12), 0.)
        elif i < c[4]:
            if 15.45 <= t < 15.6:
                ring(f, *p12(258, 566), 74, Y, 1., 9)
            elif t >= 15.6:
                ring(f, *p12(mix(560, 798, clamp((t-15.61)/.09)), 712), 70, Y, 1., 9)
            chip(f, 1590, 400, "장풍", 76, Y, "c", ramp(i, c[3]+6, 12), 0.)
            chip(f, 1590, 500, "멀리서 던진다", 46, WHITE, "c", ramp(i, c[3]+16, 12), 0.)
        elif i < c[5]:
            if t < 15.95:
                burst(f, *p12(680, 698), .8, R)
            u = ramp(i, c[4]+8, 12)
            for a, b in ((120, 200), (1330, 1410)):
                frame_box(f, (*p12(a, 98), *p12(b, 146)), R, 7, 4) if u > .5 else None
            chip(f, 1590, 400, "둘 다 줄었다", 56, R, "c", u, 0.)
            chip(f, 1590, 490, "체력 막대", 44, WHITE, "c", u, 0.)
        else:
            if 16.75 <= t < 17.35:
                x, y = p12(mix(1180, 700, clamp((t-16.8)/.25)), 985)
                traced(f, [(p12(1430, 0)[0], y+8), (max(p12(600, 0)[0], x), y+8)], 1, Y, 12, True)
            chip(f, 1590, 400, "미끄러져 들어가기", 52, Y, "c", ramp(i, c[5]+6, 12), 0.)
            chip(f, 1590, 490, "단숨에 가까이", 46, WHITE, "c", ramp(i, c[5]+18, 12), 0.)
        return f.im
    f = Frame("쓰임새가 한눈에 보인다", "슈퍼 스트리트 파이터 2 터보   ·   정지 화면")
    for j, (t, name, word, mark) in enumerate(((15.7, "장풍", "멀리서 할 일", (798, 708)), (17.1, "미끄러져 들어가기", "가까이 갈 방법", (640, 975)))):
        x, v = 60+920*j, ramp(i, c[6]+4+30*j, 12)
        crop = (100, 420, 1504, 1080)
        cell(f, grab("sf2", t), crop, (x, 190, x+880, 604), Y if v > .5 else GRID, max(.4, v))
        k = 880/1404
        ring(f, x+(mark[0]-100)*k, 190+(mark[1]-420)*k, 56, Y, ramp(i, c[6]+14+30*j, 12), 9)
        chip(f, x+440, 678, name, 54, Y, "c", v, 0.)
        chip(f, x+440, 768, word, 58, WHITE, "c", ramp(i, c[6]+20+30*j, 12), 0.)
    return f.im


# ---- 13 · how many rules ----------------------------------------------------------------------------------------------

def scale_of_rules(f, y, marks=()):
    """A line from few rules to many. marks: (place from 0 to 1, colour, word, opacity)."""
    f.d.rounded_rectangle((300, y-7, 1620, y+7), radius=7, fill=GRID)
    for j in range(12):
        x = 330+j*1260/11
        f.d.ellipse((x-10, y-10, x+10, y+10), fill="#7f958c")
    f.text(270, y, "적다", 44, M, "r")
    f.text(1650, y, "많다", 44, M, "l")
    for u, col, word, v in marks:
        if v <= .02:
            continue
        x = mix(330, 1590, u)
        f.d.ellipse((x-32*v, y-32*v, x+32*v, y+32*v), fill=col, outline=BG, width=6)
        if word:
            chip(f, x, y-66, word, 44, col, "c", v, .85)


def tv(f, box, i):
    x0, y0, x1, y1 = box
    f.d.rounded_rectangle((x0-14, y0-14, x1+14, y1+14), radius=16, fill="#2b3a44")
    f.d.rectangle(box, fill="#20466b")
    f.d.rectangle((x0, y1-22, x1, y1), fill="#6f5a3c")
    q = .5+.5*sin(i*.16)
    k, cx = (y1-y0)/330, (x0+x1)/2
    person(f, cx-(74-22*q)*k*1.7, y1-14, k, FIGHT["punch" if q > .75 else "guard"], 1, G)
    person(f, cx+(74-10*q)*k*1.7, y1-14, k, FIGHT["hurt" if q > .75 else "guard"], -1, R, hair=RIVAL)


def s13(grab, i, n):
    c = starts("13")
    f = Frame("규칙은 몇 개면 알맞을까?", DRAWN)
    if i < c[1]:
        q = .5+.5*sin(i*.06-1.2)
        scale_of_rules(f, 560, [(q, Y, "", ramp(i, 6, 10))])
        many = 1+round(11*q)
        w = 110
        for j in range(many):
            x = 960+(j-(many-1)/2)*w
            movecard(f, x, 330, .64, j)
        chip(f, mix(330, 1590, q), 690, "?", 130, Y, "c", ramp(i, 14, 10), 0.)
        return f.im
    one, two = ramp(i, c[1], 12), ramp(i, c[3], 12)
    dark_left = i >= c[3] and i < c[5]
    panel(f, (60, 180, 940, 700), "#122019", G if one > .5 and not dark_left else GRID)
    f.d.rectangle((66, 664, 934, 694), fill="#3a5248")
    tv(f, (370, 214, 630, 360), i)
    for j, (x, tone, hair, face) in enumerate(((170, G, None, 1), (300, BLUE, "#c9a15a", 1), (700, Y, RIVAL, -1), (830, R, None, -1))):
        pose = "cheer" if (i//26+2*j) % 5 == 0 else "ready" if j % 2 else "point"
        person(f, x, 672, .95, pose, face, tone, **({"hair": hair} if hair else {}))
    u = pop(i, c[2]+2, 14)
    if u > .05:
        h = 280*min(1.03, u)
        f.d.rounded_rectangle((390, 664-h, 610, 664), radius=16, fill=CREAM, outline="#8a7f60", width=6)
        if u > .8:
            f.text(500, 422, "설명", 40, "#2a3b35")
            for j, pose in enumerate(("punch", "block", "grab")):
                v = ramp(i, c[2]+12+7*j, 8)
                if v > .4:
                    person(f, 440, 516+66*j, .235, FIGHT[pose], 1, "#2f8f78")
                    f.d.line((492, 488+66*j, 492+86*v, 488+66*j), fill="#8a7f60", width=9)
        if i >= part(c, 2, .5):
            v = ramp(i, part(c, 2, .5), 10)
            if v > .5:
                bubble(f, (96, 214, 336, 316), (190, 410), ["좋아, 시작!"], 40, G)
    if i >= c[3]:
        panel(f, (980, 180, 1860, 700), "#122019", R if two > .5 and i < c[5] else GRID)
        f.d.rectangle((986, 664, 1854, 694), fill="#3a5248")
        month = min(6, 1+(i-c[3])//22)
        f.d.rounded_rectangle((1320, 214, 1520, 392), radius=14, fill=CREAM)
        f.d.rounded_rectangle((1320, 214, 1520, 262), radius=14, fill=R)
        for x in (1366, 1474):
            f.d.ellipse((x-9, 204, x+9, 236), outline="#dfe6e2", width=5)
        f.text(1420, 328, f"{month}월", 76, "#2a3b35")
        bout = max(0, (i-c[4])//30)
        poses = (("guard", "guard"), ("punch", "block"), ("grab", "lowkick"), ("block", "punch"), ("lowkick", "jump"), ("highkick", "crouch"))
        a, b = poses[bout % len(poses)] if i >= c[4] else poses[0]
        for x, pose, face, tone in ((1130, a, 1, G), (1710, b, -1, R)):
            person(f, x, 672-(56 if pose == "jump" else 0), 1.15, FIGHT[pose], face, tone, **({"hair": RIVAL} if face < 0 else {}))
        for j in range(9):
            v = pop(i, c[4]+4+9*j, 10)
            if v > .05:
                movecard(f, 1420+(j % 3-1)*104, 630-74*(j//3), .64*min(1.05, v), 2*j+1)
    if dark_left:
        shade(f, (64, 184, 936, 696), .5*two)
    few, lots = ramp(i, c[5]+4, 12), ramp(i, part(c, 5, .35), 12)
    scale_of_rules(f, 842, [(.12, G, "친구들과 한 판", few), (.76, R, "몇 달씩 맞붙기", lots)])
    return f.im


# ---- 14 · one tennis game, two sets of rules --------------------------------------------------------------------------------

def rally(f, i, begin):
    """Two people who only run and hit. Our own drawing."""
    ground = 742
    f.d.rectangle((120, ground, 1800, ground+30), fill="#2f6f8a")
    f.d.rectangle((120, ground, 1800, ground+6), fill=WHITE)
    f.d.rectangle((954, ground-128, 966, ground), fill="#dfe6e2")
    for y in range(ground-120, ground, 20):
        f.d.line((944, y, 976, y), fill="#8fa59b", width=3)
    span, spots = 48, ((0, 0, 330), (1, 0, 1590), (2, 0, 770), (3, 0, 1190))
    who = [("me", 330), ("you", 1590), ("me", 770), ("you", 1190)]
    q = i-begin+4*span
    leg, u = q//span, (q % span)/span
    (_, x0), (_, x1) = who[leg % 4], who[(leg+1) % 4]
    side_, high = (1 if who[leg % 4][0] == "me" else -1), 548
    a, b = x0+154*side_, x1+154 if who[(leg+1) % 4][0] == "me" else x1-154
    bounce = mix(a, b, .8)
    if u < .72:
        v = u/.72
        x, y = mix(a, bounce, v), mix(high, ground-14, v)-4*150*v*(1-v)
    else:
        v = (u-.72)/.28
        x, y = mix(bounce, b, v), mix(ground-14, high, v)-4*22*v*(1-v)
    for name, face, tone, hair, first in (("me", 1, G, None, 0), ("you", -1, R, RIVAL, 1)):
        k = (q-first*span)//(2*span)
        here, there = who[(first+2*k) % 4][1], who[(first+2*k+2) % 4][1]
        w = (q-first*span-2*k*span)/(2*span)
        run = clamp((w-.1)/.62)
        px = mix(here, there, run)
        hit = min(w, 1-w)*2*span
        swing = max(0., 1-hit/9)
        ahead = 1 if there > here else -1
        if 0 < run < 1:
            pose = between(gait(ahead*px/140, 32, 10*ahead*face)[:4]+(60, 120, -20, 40, 10*ahead*face), FIGHT["punch"], swing)
        else:
            pose = between(FIGHT["cock"], FIGHT["punch"], swing)
        body = ahead if 0 < run < 1 else face
        person(f, px, ground+2, 1.02, pose, body, tone, **({"hair": hair} if hair else {}))
        fist = joints(px, ground+2, 1.02, pose, body)["hand"]
        racket(f, fist[0], fist[1], .82, body*(mix(-30, 76, swing) if not 0 < run < 1 else 40)*pi/180, Y if name == "me" else BLUE)
    f.d.ellipse((x-17, y-17, x+17, y+17), fill="#d8ef5a", outline="#8fa03a", width=3)
    return leg


def book(f, y, title, sub, on, u=1.):
    edge = Y if on else GRID
    panel(f, (1440, y, 1888, y+160), DEEP, edge, 7 if on else 4)
    f.text(1664, y+56, title, 50, WHITE if on else M)
    f.text(1664, y+116, sub, 34, Y if on else M)


def s14(grab, i, n):
    c = starts("14")
    if i < c[4]:
        m, t, on = at("14", i)
        img = grab(m, t)
        f = side(img, "규칙이 두 벌" if i < c[1] else "표준 규칙", [], TENNIS, LIVE if on else STILL)
        if i < c[2]:
            u, v = ramp(i, part(c, 0, .5), 12), ramp(i, c[1]+4, 10)
            if u > .4:
                book(f, 290, "표준 규칙", "지금 이 경기" if v > .5 else "에너지를 쓴다", v > .5 or i < c[1])
            if ramp(i, part(c, 0, .72), 12) > .4:
                book(f, 490, "심플 모드", "에너지를 안 쓴다", i < c[1])
        elif i < c[3]:
            r = ENERGY[2]*S
            ring(f, ENERGY[0]*S, ENERGY[1]*S, r+12+4*beat(i, c[2], 40), Y, ramp(i, c[2], 12), 8)
            low = inset(f, img, (46, 22, 266, 242), 1664, 262, 330, Y, ramp(i, c[2]+4, 12))
            chip(f, 1664, low+56, "에너지를 쓰면", 48, Y, "c", ramp(i, c[2]+10, 12), 0.)
            chip(f, 1664, low+136, "시간이 느려진다", 52, WHITE, "c", ramp(i, part(c, 2, .5), 12), 0.)
        else:
            q = track(BALL, max(4.6, min(5.2, t)))
            u = ramp(t, 4.74, .2)
            if t < 6.05:
                ring(f, q[0]*S, q[1]*S, 58, Y, u, 8)
                chip(f, q[0]*S, q[1]*S-104, "공이 떨어질 곳", 42, Y, "c", u, .8)
            p = track(DAISY, min(6.17, t))
            if 5.2 <= t < 6.4:
                traced(f, [(545*S, 730*S), (min(1140., max(546., p[0]))*S, 730*S)], 1, G, 11, True)
            chip(f, 1664, 372, "꽤 먼 공", 56, Y, "c", ramp(i, c[3]+6, 12), 0.)
            chip(f, 1664, 470, "받아 냈다!", 64, G, "c", ramp(t, 6.02, .12), 0.)
        return f.im
    if i < c[5]:
        f = Frame("표준 규칙과 심플 모드", DRAWN)
        rows = (("달려가서 치기", WHITE), ("에너지로 시간 늦추기", Y), ("먼 공 단숨에 받기", Y))
        for x, name in ((490, "표준 규칙"), (1430, "심플 모드")):
            panel(f, (x-410, 190, x+410, 800), DEEP, GRID)
            f.text(x, 252, name, 56, M)
        go = part(c, 4, .42)
        for j, (word, col) in enumerate(rows):
            y = 376+140*j
            panel(f, (120, y-54, 860, y+54), BG, G if j == 0 else Y, 4, 16)
            f.text(490, y, word, 48, col)
            u = ramp(i, c[4]+8+8*j, 12)
            if u <= .3:
                continue
            fall = max(0, i-go-7*j) if j else 0
            y2 = y+.42*fall**2
            if y2 < 850:
                panel(f, (1060, y2-54, 1800, y2+54), BG, G if j == 0 else R if fall else Y, 4, 16)
                f.text(1430, y2, word, 48, WHITE if j == 0 else R if fall else col)
            elif j:
                dashed(f, (1060, y-54, 1800, y+54), GRID, 4)
        f.im.paste(BG if isinstance(BG, tuple) else Image.new("RGB", (900, 90), BG), (1000, 806))
        return f.im
    f = Frame("심플 모드   ·   달려가서 친다", DRAWN)
    rally(f, i, c[5])
    return f.im


# ---- 15 · take a rule away and play ----------------------------------------------------------------------------------------------

LIST = ("주먹", "걷기", "긴 발차기", "뛰기", "막기", "잡기", "공중 돌기")


def spun(f, cx, cy, turn, pose, face, tone, k=KF, hair=None):
    """A person turned around the middle of the body, which stays at (cx, cy)."""
    a = turn*pi/180
    roll(f, cx-face*131*k*sin(a), cy+131*k*cos(a), k, pose, face, tone, tilt=turn, **({"hair": hair} if hair else {}))


def bout(f, q, flip):
    """One exchange that uses every rule: a kick, a jump over it, a punch, a block and a grab."""
    a, b = 566, 900
    mine = script([(0, a, "guard")], kick(6, a, a+86, 8), [(44, a+86, "guard"), (50, a+60, "hurt"), (74, a+54, "guard"), (92, a+54, "guard"),
                   (99, a+54, "block"), (122, a+54, "block"), (130, a+54, "guard")],
                  [(134, a+54, "guard"), (145, a+74, "grab"), (160, a+74, "grab"), (172, a+70, "guard"), (196, a+70, "walk"), (230, a, "guard")])
    his = script([(0, b, "guard"), (10, b, "crouch"), (22, b-34, "jump", 96), (34, b-70, "jump", 126), (46, b-96, "jumpkick", 84),
                  (56, b-104, "jumpkick", 20), (64, b-104, "guard")], punch(88, b-104), [(140, b-104, "guard"), (148, b-112, "held"),
                  (160, b-112, "held"), (170, b-20, "hurt"), (194, b, "guard"), (230, b, "guard")])
    x, p, h = act(q, his, -1)
    if flip and 20 <= q < 48:
        spun(f, x, FLOOR-h-150, 360*eased((q-20)/28), FIGHT["jump"], -1, R, KF, RIVAL)
    else:
        fighter(f, q, his, -1, R)
    fighter(f, q, mine, 1, G)
    bang(f, q, 47, 690, 500, .8, G)
    if 101 <= q < 126:
        shield(f, a+54+68, 452, .62, G)
    bang(f, q, 164, 860, 470, .8)


def s15(grab, i, n):
    c = starts("15")
    f = Frame("하나씩 지우고 붙어 보기", DRAWN)
    gone = 6 if part(c, 1, .7) <= i < c[4] else 5 if i >= c[4] else None
    kept = i >= c[5]+30
    drop = c[4]+4 if gone == 5 else part(c, 1, .7)
    locked = gone == 5 and not kept
    timer = mix(60, 7, clamp((i-c[4])/(c[5]+30-c[4]))) if locked else None
    stage(f, timer=timer)
    if locked:
        q = i-c[4]
        sway = 9*sin(q*.09)
        fighter(f, i, [(0, 650+sway, "block")], 1, G)
        fighter(f, i, [(0, 812+9*sin(q*.09+1.4), "block")], -1, R)
        for x, col in ((650, G), (812, R)):
            shield(f, x+(64 if col == G else -64)*1., 452, .5+.04*sin(q*.2), col)
        for j in range(3):
            if (q//16) % 4 > j:
                f.dot(706+24*j, 330, M, 9)
    else:
        bout(f, (i-(c[5]+30 if kept else 0)) % 230, i < part(c, 1, .7))
    panel(f, (1430, 176, 1860, 742), DEEP, GRID)
    f.text(1645, 226, "우리 게임의 규칙", 42, M)
    f.d.line((1470, 260, 1820, 260), fill=GRID, width=4)
    for j, name in enumerate(LIST):
        y, u = 304+66*j, ramp(i, 6+9*j, 10)
        if u <= .05:
            continue
        off = (j == gone and not (j == 5 and kept)) or (j == 6 and i >= c[4])
        chip(f, 1452, y, name, 42, "#7f958c" if off else WHITE, "l", u, 0.)
        if off:
            v = ramp(i, drop, 12) if j == gone else 1.
            traced(f, [(1462, y+2), (1466+44*len(name.replace(" ", ""))+12*name.count(" ")+16, y+2)], v, R, 8)
        if j == 6 and i >= c[3]+8:
            chip(f, 1846, y, "덜어 낸다", 36, R, "r", ramp(i, c[3]+8, 12), 0.)
        if j == 5 and kept:
            chip(f, 1846, y, "꼭 필요", 38, G, "r", ramp(i, c[5]+30, 12), 0.)
        if j == 5 and i >= c[4]:
            frame_box(f, (1444, y-32, 1848, y+32), G if kept else R, 5, 10)
    panel(f, (60, 764, 1860, 884), DEEP, GRID)
    if i < c[1]:
        words = [("먼저 규칙을 모두 적는다", WHITE)]
    elif i < c[2]:
        words = [("하나를 지우고", R), ("다시 붙어 본다", WHITE)]
    elif i < c[4]:
        words = [("공중 돌기를 지웠다", R), ("싸움은 그대로", WHITE)]+([("없어도 되는 규칙", M)] if i >= c[3] else [])
    else:
        words = [("잡기를 지웠다", R), ("둘 다 막기만 한다", WHITE)]+([("꼭 필요한 규칙", G)] if i >= c[5] else [])
    begin = 0 if i < c[1] else c[1] if i < c[2] else c[2] if i < c[4] else c[4]
    step = 590
    for j, (word, col) in enumerate(words):
        t = (begin+4, begin+34, (c[3] if i < c[4] else c[5])+4)[j]
        x = 960+(j-(len(words)-1)/2)*step
        chip(f, x, 824, word, 50, col, "c", ramp(i, t, 12), 0.)
        if j:
            traced(f, [(x-step/2-28, 824), (x-step/2+26, 824)], ramp(i, t, 10), M, 9, True)
    return f.im


# ---- 16 · easier for the hands ---------------------------------------------------------------------------------------------------------

UNDER = (24, 132, "l")         # the credit goes under the headline: the player tags stand at the top right


def s16(grab, i, n):
    c = starts("16")
    if c[2] <= i < c[4]:
        f = Frame("버튼 두 개를 같이 누르면", DRAWN)
        q = (i-c[2]) % 84
        press = q < 16
        for x, name, col in ((250, "점프", BLUE), (500, "공격", R)):
            y = 400+(10 if press else 0)
            f.d.ellipse((x-104, 332, x+104, 540), fill="#0c1512")
            f.d.ellipse((x-98, y-92, x+98, y+104), fill=col if press else DEEP, outline=col, width=8)
            f.text(x, y+4, name, 54, BG if press else col)
        f.text(375, 420, "+", 70, WHITE)
        f.d.rectangle((700, 780, 1840, 790), fill="#567365")
        a, b = 900, 1500
        high, low = bow((a, 780), (b, 780), 440), bow((a, 780), (b, 780), 210)
        for k in range(0, 24, 2):
            f.d.line((*high[k], *high[k+1]), fill="#5d7369", width=6)
        chip(f, 1200, 252, "보통 점프", 42, M, "c", 1., .9)
        traced(f, low, clamp((q-6)/40), Y, 8)
        u = clamp((q-6)/44)
        x, y = mix(a, b, u), 780-4*210*u*(1-u)
        pose = FIGHT["crouch"] if q < 6 else between(FIGHT["jump"], FIGHT["jumpkick"], clamp((u-.25)*4)) if u < 1 else FIGHT["guard"]
        person(f, x, y, 1.02, pose, 1, G)
        if 20 <= q < 40:
            burst(f, x+104, y-96, .5*(1-(q-20)/24)+.1, R, q*.05)
        chip(f, 1200, 846, "낮게 뛰면서 공격", 52, Y, "c", ramp(i, c[2]+20, 12), 0.)
        v = ramp(i, c[3]+2, 12)
        if v > 0:
            chip(f, 375, 640, "손은 쉬워졌다", 60, G, "c", v, 0.)
            tick(f, 375, 746, 40, G, 15, v)
        return f.im
    m, t, on = at("16", i)
    if i < c[2]:
        f = full(grab(m, t), SMASH, LIVE, spot=UNDER)
        chip(f, 24, 62, "쉬워지면 싱거워질까?", 50, Y, "l", 1., .8)
        chip(f, 960, 806, "슈퍼 스매시브라더스 얼티밋", 50, WHITE, "c", fade(i, c[1]+4, 12), .8)
        return f.im
    f = full(grab(m, t), SMASH, LIVE if on else STILL, spot=UNDER)
    chip(f, 24, 62, "그래도 고를 것은 남는다", 50, Y, "l", 1., .8)
    if i < c[5]:
        x, y = track(SMASHER, t)
        if on:
            chip(f, x-112, y, "언제 뛰어들까?", 50, Y, "r", ramp(i, c[4]+4, 12), .8)
            ring(f, x, y, 88, Y, 1., 7)
        else:
            stop = spans("16")[1][1]+round((76.24-74.62)*60)
            u = ramp(i, stop, 16)
            ring(f, x, y, 88, Y, 1., 7)
            for j, (a, b) in enumerate(((849, 716), (1000, 800), (1400, 690))):
                traced(f, bow((x, y+96), (a, b), 0), ramp(i, stop+6*j, 14), (G, BLUE, PURPLE)[j], 12, True)
            chip(f, x-112, y-6, "어디에 내릴까?", 54, Y, "r", u, .8)
        return f.im
    x = track(SMASHER, t)
    if x is not None and t < 76.81:
        ring(f, x[0], x[1], 88, Y, 1., 7)
    v = ramp(t, 76.78, .1)*(1-ramp(t, 77.6, .2))
    if v > 0:
        ring(f, 849, 690, 96, G, v, 10)
        chip(f, 849, 512, "여기 내렸다", 50, G, "c", v, .8)
    w = ramp(t, 77.98, .06)*(1-ramp(t, 78.7, .2))
    if w > 0:
        ring(f, 1131, 606, 120, R, w, 10)
        chip(f, 1131, 414, "그리고 명중", 50, R, "c", w, .8)
    return f.im


# ---- 17 · three questions -------------------------------------------------------------------------------------------------------------

def fork_road(f, cx, low, k=1., u=1., pick=None):
    """A person in front of a road that splits into three."""
    for j, (dx, col) in enumerate(((-150, G), (0, Y), (150, BLUE))):
        a, b = (cx, low-96*k), (cx+dx*k, low-236*k)
        on = pick is None or pick == j
        traced(f, [a, b], clamp(2*u-1), col if on else GRID, 26*k if pick == j else 20*k, True)
    traced(f, [(cx, low-14*k), (cx, low-96*k)], clamp(2*u), M, 22*k)


def s17(grab, i, n):
    c = starts("17")
    f = Frame("새 규칙을 넣기 전에", DRAWN)
    if i < c[1]:
        q = pop(i, 4, 16)
        if q > .05:
            h, w = 96*min(1.03, q), 300*min(1.03, q)
            y = 306+6*sin(i*.08)
            f.d.rounded_rectangle((960-w, y-h, 960+w, y+h), radius=22, fill=CREAM, outline="#8a7f60", width=8)
            if q > .7:
                f.text(1000, y, "새 규칙", 74, "#2a3b35")
                f.d.ellipse((960-250, y-44, 960-162, y+44), fill="#2f8f78")
                f.text(960-206, y-3, "+", 76, WHITE)
    if i < c[4]:
        for j, (word, two, col) in enumerate((("무엇을", "고민하게 되나?", Y), ("빼면 무엇이", "무너지나?", R), ("어려운 건", "손? 아니면 선택?", BLUE))):
            x, t = 334+626*j, c[j+1]
            u = ramp(i, t, 12)
            box = (x-290, 190, x+290, 860)
            if u <= .05:
                top = 190 if i >= c[1] else 452
                dashed(f, (box[0], top, box[2], 860), Y if i < c[1] and i >= part(c, 0, .55)+8*j else GRID, 5)
                f.text(x, (top+860)/2, str(j+1), 170 if i >= c[1] else 130, GRID)
                continue
            live = i < c[j+2]
            panel(f, box, DEEP, col if live else GRID, 7 if live else 4)
            f.text(x-240, 236, str(j+1), 54, col)
            f.text(x, 736, word, 50, WHITE)
            f.text(x, 806, two, 52, col)
            q = i-t
            if j == 0:
                person(f, x-150, 676, 1.18, "think", 1, G)
                bubble(f, (x-70, 218, x+262, 470), (x-104, 402), [], 40)
                words = ("때릴까?", "막을까?", "잡을까?")
                for s in range(3):
                    v = ramp(i, t+8+9*s, 8)
                    hot = (q//24) % 3 == s and q > 40
                    chip(f, x+96, 270+74*s, words[s], 46, Y if hot else WHITE, "c", v, 0.)
            elif j == 1:
                out = eased(clamp((q-24)/22))
                fall = clamp((q-46)/26)
                for r in range(5):
                    for s in range(2):
                        bx, by = x-76+76*s, 640-76*r
                        if r == 1 and s == 1:
                            bx += 170*out
                            colour = R
                        else:
                            colour = ("#7fa79a", "#6b9184")[(r+s) % 2]
                            if r > 1:
                                by += 76*min(1., fall**2*1.2) if s == 1 else 0
                                bx += (34 if s == 1 else 20)*fall**2*(r-1)
                        f.d.rounded_rectangle((bx, by-36, bx+72, by+36), radius=8, fill=colour, outline=DEEP, width=4)
                f.d.rectangle((x-220, 678, x+220, 686), fill="#567365")
            else:
                for s in range(6):
                    bx, by = x-212+62*(s % 3), 372+70*(s//3)
                    hot = (q//7) % 6 == s
                    f.d.ellipse((bx-26, by-26, bx+26, by+26), fill=(R, Y, BLUE)[s % 3] if hot else BG, outline=(R, Y, BLUE)[s % 3], width=5)
                f.text(x-150, 560, "손", 60, WHITE)
                f.text(x-22, 440, "?", 84, Y)
                fork_road(f, x+152, 570, .7, ramp(i, t+16, 26))
                f.text(x+152, 624, "선택", 60, WHITE)
        return f.im
    late = i >= c[5]
    for j, (x, name, word, col) in enumerate(((490, "손이 어렵다", "쉽게 바꾼다", G), (1430, "고르기가 어렵다", "그대로 둔다", Y))):
        on = (j == 1) == late
        panel(f, (x-410, 190, x+410, 860), DEEP, col if on else GRID, 7 if on else 4)
        f.text(x, 252, name, 56, WHITE)
        chip(f, x, 798, word, 66, col, "c", ramp(i, part(c, 4+j, .5), 12), 0.)
    u = eased(clamp((i-part(c, 4, .35))/26))
    for s, (dx, col) in enumerate(((-230, R), (0, Y), (230, BLUE))):
        x, r = 490+dx*(1-u), mix(88, 112, u)
        if s == 1 or u < .98:
            f.d.ellipse((x-r, 500-r, x+r, 500+r), fill=BG, outline=col if s != 1 or u < .9 else G, width=9)
            f.text(x, 500, "123"[s] if u < .5 else "", 76, col)
    if u >= .98:
        press = (i//22) % 2
        f.d.ellipse((490-104, 396+6*press, 490+104, 604+6*press), fill=G if press else BG, outline=G, width=9)
        f.text(490, 500+6*press, "하나로", 52, BG if press else G)
    pick = ((i-c[5])//24) % 3 if late else None
    fork_road(f, 1430, 700, 1.3, 1., pick)
    person(f, 1430-232, 700, .98, "think", 1, G)
    if late:
        for j, (dx, name) in enumerate(((-150, "때리기"), (0, "막기"), (150, "잡기"))):
            chip(f, 1430+dx*1.45, 336, name, 44, (G, Y, BLUE)[j] if pick == j else M, "c", ramp(i, c[5]+6, 10), 0.)
    return f.im


# ---- 18 · half a step ------------------------------------------------------------------------------------------------------------------

EXTRA = (("공중 돌기", 1330, 300), ("필살기 스무 개", 1560, 430), ("숨은 조작", 1300, 560), ("또 다른 게이지", 1580, 690))
POINTS = (("반걸음이 가른 결과", BLUE), ("서로의 답이 되는 규칙", G), ("빼도 그대로면 덜기", R))


def s18(grab, i, n):
    c = starts("18")
    if i < c[1]:
        f = Frame("결과를 가른 것", "스트리트 파이터 6   ·   느리게")
        ta, tb = (at("18", i, k)[1] for k in (0, 1))
        strips(f, grab, ta, tb)
        u = part(c, 0, .55)
        half_step(f, i, u)
        chip(f, 1500, 470, "겨우", 60, WHITE, "c", ramp(i, u+8, 12), 0.)
        chip(f, 1500, 580, "반걸음", 110, Y, "c", ramp(i, u+14, 12), 0.)
        return f.im
    if i < c[2]:
        f = Frame("꼭 복잡할 필요는 없다", "스트리트 파이터 6   ·   정지 화면   ·   우리가 그린 카드")
        for j, (key, t, crop, col) in enumerate((("sfB", MISS, (380, 560, 1180, 1010), BLUE), ("sfD", HIT, (40, 560, 840, 1010), R))):
            cell(f, grab(key, t), crop, (60, 186+344*j, 640, 512+344*j), col)
        go = part(c, 1, .45)
        for r in range(5):
            for q in range(5-r):
                k = sum(5-s for s in range(r))+q
                late = max(0, i-go-2*(14-k))
                x, y = 1290+(q-(4-r)/2)*190+late*(q-(4-r)/2)*2.2, 800-122*r+.36*late**2
                if y < 830:
                    movecard(f, x, y, 1.2, 3*k+r)
                elif y < 1100:
                    movecard(f, x, y, 1.2, 3*k+r)
        chip(f, 1290, 470, "이만큼은 없어도 된다", 66, Y, "c", ramp(i, go+34, 14), 0.)
        return f.im
    if i < c[4]:
        f = Frame("남길 규칙, 덜어 낼 규칙", DRAWN)
        for j, (x, y, name, pose, col) in enumerate(NODES):
            x, y = x+150, y-6
            q = pop(i, c[2]+5*j, 12)
            if q > .05:
                r = 124*min(1.03, q)
                f.d.ellipse((x-r, y-r, x+r, y+r), fill=DEEP, outline=col, width=8)
                person(f, x-(14 if pose != "block" else 0), y+58, .62*min(1., q), FIGHT[pose], 1, G)
                f.text(x, y+88, name, 38, col)
        for j in range(3):
            (x0, y0, *_), (x1, y1, *_) = NODES[j], NODES[(j+1) % 3]
            n0 = ((x1-x0)**2+(y1-y0)**2)**.5
            ux, uy = (x1-x0)/n0, (y1-y0)/n0
            traced(f, [(x0+150+ux*136, y0-6+uy*136), (x1+150-ux*142, y1-6-uy*142)], ramp(i, c[2]+16+8*j, 14), WHITE, 12, True)
        for j, (name, x, y) in enumerate(EXTRA):
            late = max(0, i-c[3]-8-9*j)
            y1 = y+.5*late**2
            u = ramp(i, c[2]+10+6*j, 10)
            if u > .3 and y1 < 846:
                w = 190+15*len(name)
                col = R if late else M
                f.d.rounded_rectangle((x-w/2-30, y1-46, x+w/2+30, y1+46), radius=18, fill=BG, outline=col, width=4)
                f.text(x, y1, name, 44, col)
        if i >= c[3]+44:
            chip(f, 1440, 500, "덜어 냈다", 76, G, "c", ramp(i, c[3]+44, 12), 0.)
        return f.im
    m, t, on = at("18", i)
    f = side(grab(m, t), "외울 것보다 고를 것", [], SF, LIVE if on else STILL)
    for name, y, w, col, u in (("외울 것", 276, 70, M, ramp(i, c[4]+4, 10)), ("고를 것", 352, 262, Y, ramp(i, c[4]+22, 10))):
        chip(f, 1428, y, name, 44, col, "l", u, 0.)
        if u > .3:
            f.d.rounded_rectangle((1612, y-17, 1612+max(24, w*ramp(i, c[4]+8, 40)), y+17), radius=9, fill=col)
    for j, (word, col) in enumerate(POINTS):
        u = ramp(i, c[4]+150+40*j, 14)
        if u > .05:
            y = 484+110*j
            f.d.ellipse((1436, y-27, 1490, y+27), outline=col, width=5)
            f.text(1463, y, str(j+1), 34, col)
            chip(f, 1492, y, word, 38, WHITE, "l", u, 0.)
    return f.im


SCENES = {f"{n:02}": fn for n, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                s16, s17, s18), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
