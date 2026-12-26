"""GE16 · Why walk up to a monster with a gun in hand.

Every recording plays at its own speed; where the picture stands still it says so. Marks follow positions and seconds read
from the recordings in 1920x1080 pixels. Space Invaders, Darius and Gradius are not shown: the one-shot screen, the two guns
at different distances, the time left to step aside, the screen three wide, the power meter and the two weapons are our own
drawings that run the rule, and their numbers belong to the drawing only. The two shooters are our own Unity demonstration
with its own captions cut away. Names of players in the hunting recording are neither enlarged nor read.
"""
import json
from math import ceil, pi, sin, cos
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, DEEP, G, GRID, M, PURPLE, R, WHITE, Y, Frame, blade, burst, chip, clamp, clock, coin, cross,
                 dashed, foe, frame_box, gait, gauge, glow, heart, mix, panel, person, pic, ramp, ring, shade, tint,
                 traced, trooper)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
MARK = (960, 537)                                      # Monster Hunter: World: the aiming mark in the middle of the screen
WORD = (860, 496, 1060, 576)                           # the words OUT OF RANGE on it
NEAR = (810, 452, 1110, 621)                           # the mark and what is around it
SHORT, LONG = (1500, 812, 1800, 908), (1480, 716, 1800, 896)   # the ammo list, closed (rows only: a name tag floats above) and opened
EMPTY = (1425, 838, 1535, 886)                         # the word RELOAD beside the list
OUT, FIRE, PAGE, DRY = 3.85, 4.03, 20.3, 10.5          # out of range; the mark is orange; the opened list; RELOAD on the mark
ZBOX, ZK = (86, 160, 1196, 900), 740/1080              # where Mega Man Zero is shown (3:2), and its scale
BULLETS, THREE = ((1044, 507), (1213, 515), (1502, 515)), 45.40   # three shots in the air at once
PBOX, PK = (86, 158, 1306, 890), 1220/1080             # the upper screen of Kid Icarus: Uprising
UPPER = (0, 0, 1080, 648)
LIFE, SCORE = (5, 30, 372, 84), (896, 4, 1076, 88)     # all that its upper screen shows: health and score
SPIKY, ROUND = ((703, 301), 152, 40.40), ((422, 208), 50, 53.7)   # the aiming mark near an enemy and far from one
BEFORE, AFTER = 49.3, 49.72                            # the score before and after the swing
WOUND, SWEEP = (1150, 480), 11.3                       # Metroid Dread: the wound on the belly; the arm has swept us away
STRIP = (76, 380, 1844, 768)                           # the Unity capture without its own captions
SHOT1, GONE, AGAIN, STRUCK, TWICE, REACHED, LATE = 4.02, 5.22, 5.23, 5.87, 6.52, 7.38, 8.73

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
REFERENCE_SECONDS["17"] = max(11., REFERENCE_SECONDS["17"])
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

HUNT = "몬스터 헌터 월드   ·   Completing Coop   ·   CC BY"
ZERO = "록맨 제로   ·   LongplayArchive   ·   CAPCOM"
PIT = "신 광신화 파르테나의 거울   ·   LongplayArchive   ·   Nintendo"
KRAID = "메트로이드 드레드   ·   LongplayArchive   ·   Nintendo"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
MODEL = "원리 도식   ·   실제 화면 아님"
LIVE = "실제 플레이   ·   1배속"
QUIET = "실제 플레이   ·   1배속   ·   소리 없음"
STILL = "실제 플레이   ·   정지 화면"
FAINT = "#7f958c"
NIGHT = "#0c1714"
TOP = (960, 25, "c")                                   # the credit on the hunt: its top right corner holds the key hints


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
    """Footage: (media, first frame, end frame, source second at the first frame, last usable second)."""
    c = starts(s)
    n = c[-1]
    if s == "01":                                      # a later moment from afar, then the walk into the mouth
        return [("hbg", 0, c[2], max(33.6, 37.9-c[2]/60), 37.9), ("hbg", c[2], c[3], max(1.05, OUT-(c[3]-c[2])/60), OUT),
                ("hbg", c[4], c[6], OUT, 9.3), ("hbg", c[6], n, 41.3, 45.)]
    if s == "06":                                      # one take in order; it waits where the words need longer
        return [("duel", 0, c[2], max(0., 3.7-c[2]/60), 3.7), ("duel", c[2], c[3], 3.7, GONE),
                ("duel", c[3], c[4], GONE, STRUCK+.03), ("duel", c[4], c[5], STRUCK+.03, 6.9), ("duel", c[5], n, 6.9, 10.95)]
    if s == "07":                                      # three shots are in the air shortly after cue 3 begins
        j = c[3]+18
        return [("zero", 0, c[2], max(31.4, 35.6-c[2]/60), 35.6),
                ("zero", c[2], j, max(41.9, THREE+1/60-(j-c[2])/60), THREE+1/60), ("zero", c[4], n, 46.1, 49.7)]
    if s == "09":                                      # the boss drives us off; then, from earlier, the stand before the wound
        return [("kraid", 0, c[1], 11.3, 15.), ("kraid", c[1], c[4], max(1.5, SWEEP-(c[4]-c[1])/60), SWEEP),
                ("kraid", c[4], c[5], 17.4, 21.), ("kraid", c[5], n, 24.6, 31.4)]
    if s == "12":                                      # the opened list stands still from a third of cue 2
        j = part(c, 2, .35)
        return [("hbg", 0, j, max(13.9, PAGE+1/60-j/60), PAGE+1/60), ("hbg", c[4], c[5], 29.7, 33.9),
                ("hbg", c[5], c[6], 5.25, 5.25), ("hbg", c[6], c[7], 9.4, 13.7), ("hbg", c[7], n, PAGE, PAGE)]
    if s == "13":
        j = c[2]+12
        return [("pit", 0, j, max(50.2, ROUND[2]+1/60-j/60), ROUND[2]+1/60), ("pit", c[3], c[5], 41., 46.3),
                ("pit", c[5], n, 59., 62.3)]
    if s == "14":                                      # the spiky mark stands still in cue 1; the swing lands early in cue 3
        j, k = part(c, 1, .3), c[2]+36
        return [("pit", 0, j, max(36.6, SPIKY[2]+1/60-j/60), SPIKY[2]+1/60), ("pit", c[2], k, 40.42, 41.),
                ("pit", k, c[5], 46.9, AFTER+1/60), ("pit", c[5], n, 66.6, 70.6)]
    if s == "17":
        return [("hbg", 0, c[2], 2.9, 9.), ("hbg", c[2], c[3], FIRE, FIRE), ("hbg", c[3], n, PAGE, PAGE)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


def audio_windows(s):
    """The game's own sound of Metroid Dread and Kid Icarus, at the same second as the picture. The others stay silent."""
    n, out = length(s), []
    for m, a, b, x, end in spans(s):
        b = min(b, a+round((end-x)*60))
        if m in ("kraid", "pit") and b-a >= 84:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


# ---- pieces ---------------------------------------------------------------------------------------------------

def full(src, by, sub="", spot=(1908, 25, "r")):
    """A recording that fills the picture without a title band."""
    f = Frame("", "")
    f.im.paste(src if src.size == (1920, 1080) else src.resize((1920, 1080), Image.Resampling.BILINEAR), (0, 0))
    chip(f, *spot[:2], by+("   ·   "+sub if sub else ""), 25, WHITE, spot[2], 1., .62)
    return f


def cell(f, img, crop, box, edge=GRID, u=1.):
    """A part of a recording in a frame."""
    if u <= 0:
        return
    x, y, a, b = (round(q) for q in box)
    keep = f.im.crop((x-4, y-4, a+4, b+4))
    pic(f, img, x, y, a-x, b-y, tuple(round(q) for q in crop))
    frame_box(f, (x, y, a, b), edge, 6, 4)
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop((x-4, y-4, a+4, b+4)), u), (x-4, y-4))


def blended(f, keep, u):
    """Show what was drawn since keep was copied at the opacity u."""
    if u < 1:
        f.im.paste(Image.blend(keep, f.im, clamp(u)), (0, 0))


def badge(f, x, y, n, c=Y, r=30):
    """A number on a disc."""
    f.d.ellipse((x-r, y-r, x+r, y+r), fill=c)
    f.text(x, y-2, str(n), round(r*1.25), BG)


def alien(f, x, y, k=1., c=R, step=0):
    """Our own round invader with feelers; not a figure from any game."""
    d, w = f.d, max(2, round(7*k))
    for s in (-1, 1):
        d.line((x+s*16*k, y-18*k, x+s*30*k, y-40*k), fill=c, width=w)
        d.ellipse((x+s*30*k-6*k, y-46*k, x+s*30*k+6*k, y-34*k), fill=c)
        lift = 7*k if (step+(s > 0)) % 2 else 0
        d.line((x+s*20*k, y+14*k, x+s*26*k, y+36*k-lift), fill=c, width=w)
    d.ellipse((x-34*k, y-26*k, x+34*k, y+24*k), fill=c)
    for s in (-1, 1):
        d.ellipse((x+s*13*k-8*k, y-12*k, x+s*13*k+8*k, y+6*k), fill=BG)


def bolt(f, x, y, c=Y, k=1., flat=True):
    """One shot."""
    a, b = (18*k, 6*k) if flat else (6*k, 18*k)
    f.d.rounded_rectangle((x-a, y-b, x+a, y+b), radius=max(2, round(6*k)), fill=c)


def cannon(f, x, y, c=G, k=1.):
    """Our own gun pointing up; (x, y) is the middle of its foot and the muzzle is 72k above it."""
    d = f.d
    d.rounded_rectangle((x-48*k, y-26*k, x+48*k, y), radius=round(8*k), fill=c)
    d.rectangle((x-24*k, y-46*k, x+24*k, y-24*k), fill=c)
    d.rectangle((x-7*k, y-72*k, x+7*k, y-44*k), fill=c)


def turret(f, x, y, c=G, k=1.):
    """Our own gun seen from above, pointing right; the muzzle is 78k ahead of (x, y)."""
    d = f.d
    d.rounded_rectangle((x-44*k, y-44*k, x+44*k, y+44*k), radius=round(14*k), fill=tint(c, BG, .5))
    d.rounded_rectangle((x+6*k, y-11*k, x+78*k, y+11*k), radius=round(6*k), fill=c)
    d.ellipse((x-30*k, y-30*k, x+30*k, y+30*k), fill=c)
    d.ellipse((x-10*k, y-10*k, x+10*k, y+10*k), fill=BG)


def ship(f, x, y, k=1., c=G, flame=0.):
    """Our own small ship seen from the side, flying right; the nose is 72k ahead of (x, y)."""
    d = f.d
    d.polygon([(x-58*k, y-8*k), (x-(86+10*sin(flame))*k, y), (x-58*k, y+8*k)], fill=Y)
    d.polygon([(x-52*k, y-16*k), (x-78*k, y-46*k), (x-16*k, y-16*k)], fill=tint(c, BG, .3))
    d.polygon([(x-60*k, y-18*k), (x+18*k, y-15*k), (x+72*k, y+2*k), (x+18*k, y+17*k), (x-60*k, y+18*k), (x-46*k, y)], fill=c)
    d.ellipse((x-6*k, y-13*k, x+28*k, y+3*k), fill=BLUE)


def capsule(f, x, y, k=1., c="#ff9f43"):
    """A power capsule of our own drawing."""
    f.d.rounded_rectangle((x-30*k, y-18*k, x+30*k, y+18*k), radius=round(18*k), fill=c, outline=WHITE, width=max(2, round(4*k)))
    f.d.ellipse((x-8*k, y-8*k, x+8*k, y+8*k), fill=WHITE)


def sight(f, x, y, r, c=WHITE, w=6):
    """An aiming mark: a ring and four ticks."""
    ring(f, x, y, r, c, 1., w)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f.d.line((x+a*r*.5, y+b*r*.5, x+a*r*1.45, y+b*r*1.45), fill=c, width=w)


def star(f, x, y, r, c=Y):
    f.d.polygon([(x+(r if k % 2 == 0 else r*.45)*sin(k*pi/5), y-(r if k % 2 == 0 else r*.45)*cos(k*pi/5)) for k in range(10)],
                fill=c)


def slots(f, x, y, free, total=4, size=56, gap=22):
    """Places for shots: bright while that shot may still be fired, dark while it is in the air."""
    for k in range(total):
        a = x+k*(size+gap)
        on = k < free
        f.d.rounded_rectangle((a, y, a+size, y+size), radius=10, fill=Y if on else DEEP, outline=Y if on else GRID, width=4)


def stars(f, box, i, speed=2.):
    """Small dots drifting left: the screen scrolls."""
    x0, y0, x1, y1 = box
    for k in range(18):
        x = x1-14-((k*397+i*speed*(1+k % 3*.5)) % (x1-x0-28))
        y = y0+16+(k*163) % (y1-y0-32)
        f.d.ellipse((x-2, y-2, x+2, y+2), fill="#34504a")


def both(f, x, y, a, b, c, w=7):
    """A line with a head at each end."""
    traced(f, [((x+a)/2, (y+b)/2), (a, b)], 1, c, w, True)
    traced(f, [((x+a)/2, (y+b)/2), (x, y)], 1, c, w, True)


# ---- 01 · walking into the mouth with a gun ------------------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    m, t, on = at("01", i)
    src = grab(m, t)
    f = full(src, HUNT, QUIET if on else STILL, TOP)
    if i < c[2]:
        chip(f, 960, 76, "같은 사냥의 뒤쪽 장면", 28, M, "c", ramp(i, 6, 12), .7)
        chip(f, 90, 420, "몬스터 헌터 월드", 64, Y, "l", ramp(i, 6, 12), .84)
        if i >= c[1]:
            chip(f, 90, 514, "헤비보우건   ·   커다란 총", 44, WHITE, "l", ramp(i, c[1]+4, 10), .84)
    elif i < c[3]:
        chip(f, 90, 420, "괴물의 입 앞까지", 56, WHITE, "l", ramp(i, c[2]+4, 10), .84)
    elif i < c[4]:
        u = ramp(i, c[3]+2, 12)
        ring(f, *MARK, 74, R, u, 7)
        cell(f, src, WORD, (1140, 240, 1860, 528), R, u)
        if u > .5:
            traced(f, [(1140, 528), (1016, 578)], 1, R, 6)
        chip(f, 1500, 586, "OUT OF RANGE = 사거리 밖", 46, R, "c", u, .88)
        chip(f, 1154, 264, "조준 표시를 키운 화면", 26, WHITE, "l", u, .7)
    elif i < c[5]:
        chip(f, 90, 420, "한 걸음 더 → 발사", 56, G, "l", ramp(i, c[4]+4, 10), .84)
    elif i < c[6]:
        chip(f, 960, 250, "총인데, 왜 코앞까지 갈까?", 64, Y, "c", ramp(i, c[5]+2, 10), .88)
    else:
        chip(f, 960, 76, "같은 사냥의 뒤쪽 장면", 28, M, "c", 1., .7)
        chip(f, 960, 250, "가까이 갈수록 얻는 것이 크다", 60, G, "c", ramp(i, c[6]+2, 10), .88)
    return f.im


# ---- 02 · what we will look at -----------------------------------------------------------------------------------------

def s02(grab, i, n):
    c = starts("02")
    f = Frame("오늘 볼 것", DRAWN)
    f.text(960, 208, "가까이 가야 이득인 싸움은 어디에서 왔을까", 44, WHITE if i < c[1] else M)
    names = ("화면에 한 발", "넓은 화면 · 보스 · 파워업", "요즘 게임에 남은 맛")
    for k in range(3):
        x0 = 110+590*k
        box, mid = (x0, 270, x0+520, 720), x0+260
        u = ramp(i, c[k+1]+4, 12)
        if u <= 0:
            dashed(f, box, GRID, 4)
            f.text(mid, 495, str(k+1), 120, GRID)
            continue
        keep = f.im.copy()
        now = i < c[k+2]
        panel(f, box, DEEP, G if now else GRID, 5, 22)
        if k == 0:
            for q in range(5):
                alien(f, x0+90+85*q, 350, .62, R, i//30)
            cannon(f, mid, 690, G, .8)
            bolt(f, mid, 610-(i*3) % 220, Y, .9, False)
        elif k == 1:
            for q in range(3):
                f.d.rounded_rectangle((x0+40+148*q, 310, x0+184+148*q, 392), radius=8, fill=NIGHT, outline=M, width=3)
            ship(f, x0+80, 351, .36)
            bolt(f, x0+130+(i*5) % 320, 351, Y, .6)
            ship(f, x0+130, 505, .7, G, i/4)
            foe(f, x0+400, 500, .55, R, 0)
            for q in range(6):
                lit = q == (i//24) % 6
                f.d.rounded_rectangle((x0+46+73*q, 610, x0+110+73*q, 656), radius=8, fill=Y if lit else NIGHT,
                                      outline=Y if lit else GRID, width=3)
        else:
            sight(f, x0+130, 380, 44, "#ffa44a", 7)
            for q in range(3):
                f.d.rounded_rectangle((x0+250, 322+52*q, x0+470, 362+52*q), radius=8, fill=NIGHT, outline=G if q == 1 else GRID,
                                      width=3)
                bolt(f, x0+284, 342+52*q, (Y, G, BLUE)[q], .7)
                f.text(x0+430, 342+52*q, ("60", "9", "80")[q], 30, WHITE)
            clock(f, x0+130, 590, 50, (i/90) % 1, R)
            blade(f, x0+380, 620, .62, .5)
        f.text(mid, 772, names[k], 40, WHITE if now else M)
        blended(f, keep, u)
    for k in (1, 2):
        u = ramp(i, c[k+1]+10, 14)
        if u > 0:
            traced(f, [(110+590*k-62, 495), (110+590*k-8, 495)], u, Y, 9, True)
    return f.im


# ---- 03 · one shot on the screen ---------------------------------------------------------------------------------------

SCR = (480, 172, 1440, 866)                            # our drawn screen
COLS, TIERS = tuple(960+(k-2.5)*112 for k in range(6)), (286, 366, 446)
FOOT, SPEED = 840, 4.2
GUN = FOOT-66                                          # where a shot leaves the gun


def sway(t):
    """Sideways drift of the invaders, in pixels."""
    p = (t/620+.25) % 1
    return 70*(4*abs(p-.5)-1)


def sink(t):
    return .045*t


def volley(c):
    """Our shots: (frame fired, x, frame it ends, the invader it hits or None). The next leaves only after the last is gone."""
    out = []

    def one(t0, aim):
        if aim is None:                                # it passes between two columns
            tm = t0+(GUN-TIERS[1]-sink(t0))/(SPEED+.045)
            x, end = 960+sway(tm), t0+ceil((GUN-SCR[1]-12)/SPEED)
        else:
            end = t0+round((GUN-TIERS[aim[1]]-24-sink(t0))/(SPEED+.045))
            x = COLS[aim[0]]+sway(end)
        out.append((t0, x, end, aim))
        return end

    one(c[1]+24, (4, 2))
    one(c[3]+10, (1, 2))
    one(one(c[4]+6, None)+3, (3, 2))
    return out


def gun_x(i, shots):
    """The gun slides to the place of its next shot."""
    x, t = 960., 0
    for t0, sx, end, aim in shots:
        if i <= t0+8:
            a = max(t, t0-70)
            return mix(x, sx, ramp(i, a, max(1, t0-6-a)))
        x, t = sx, t0+8
    return x


def s03(grab, i, n):
    c = starts("03")
    f = Frame("화면에 한 발", MODEL)
    shots = volley(c)
    panel(f, SCR, NIGHT, GRID, 5, 18)
    lost = {aim: end for t0, x, end, aim in shots if aim and end <= i}
    for row, y0 in enumerate(TIERS):
        for col, x0 in enumerate(COLS):
            x, y = x0+sway(i), y0+sink(i)
            if (col, row) in lost:
                if i-lost[(col, row)] < 14:
                    burst(f, x, y, .5, R, i/5)
                continue
            alien(f, x, y, .8, (PURPLE, R, "#ffb07c")[row], i//30)
    f.line(SCR[0]+24, FOOT+2, SCR[2]-24, FOOT+2, GRID, 4)
    gx = gun_x(i, shots)
    cannon(f, gx, FOOT, G, .9)
    flying = [(x, GUN-SPEED*(i-t0)) for t0, x, end, aim in shots if t0 <= i < end]
    for x, y in flying:
        bolt(f, x, y, Y, 1., False)
        if c[3] <= i < c[4]:
            ring(f, x, y, 36, Y, ramp(i, c[3]+20, 10), 5)
    t0 = shots[2][0]
    for a in (t0+46, t0+94):                           # the trigger is pulled, and nothing leaves
        if a <= i < a+18 and flying:
            cross(f, gx, GUN-30, 16, R, 7)
            f.text(gx+150, GUN-30, "발사 안 됨", 34, R)
    f.text(1680, 300, "스페이스 인베이더", 44, Y)
    f.text(1680, 372, "1978", 64, WHITE)
    if i >= c[2]:
        keep = f.im.copy()
        f.text(270, 290, "화면의 내 탄", 40, M)
        f.d.rounded_rectangle((205, 336, 335, 466), radius=16, fill=DEEP, outline=Y if flying else GRID, width=5)
        if flying:
            bolt(f, 270, 401, Y, 1.7, False)
        f.text(270, 516, "한 발까지", 42, Y if i >= c[3] else M)
        f.text(270, 650, "다음 탄", 40, M)
        f.text(270, 716, "기다림" if flying else "쏠 수 있음", 50, R if flying else G)
        blended(f, keep, ramp(i, c[2]+4, 12))
    if i >= c[5]:
        keep = f.im.copy()
        f.text(1680, 600, "한 발의 제한", 46, R)
        traced(f, [(1680, 644), (1680, 722)], ramp(i, c[5]+10, 16), WHITE, 8, True)
        f.text(1680, 772, "싸움의 모양", 46, G)
        blended(f, keep, ramp(i, c[5]+4, 12))
    return f.im


# ---- 04 · the same gun at two distances ------------------------------------------------------------------------------

LANES = (300, 560)                                     # the far gun's lane and the near gun's
FOE_X, FAR_X, NEAR_X, PACE = 1480, 250, 1010, 8.


def lane(f, y, edge=GRID):
    f.d.rounded_rectangle((120, y-92, 1570, y+92), radius=26, fill=NIGHT, outline=edge, width=4)


def rounds(start, gun, i):
    """Shots of a gun that fires again the moment its shot lands: (frame fired, x it left from, frame it lands)."""
    out, t = [], start
    while t <= i:
        x = gun(t)+78
        land = t+ceil((FOE_X-62-x)/PACE)
        out.append((t, x, land))
        t = land+2
    return out


def s04(grab, i, n):
    c = starts("04")
    f = Frame("거리만 다른 두 포대", "원리 도식   ·   그림 속 모형")
    guns = (lambda t: mix(FAR_X, NEAR_X, ramp(t, c[5]+24, max(40, n-c[5]-70))), lambda t: NEAR_X)
    for k, y in enumerate(LANES):
        hot = (k == 0 and c[2] <= i < c[3]) or (k == 1 and c[3] <= i < c[4])
        lane(f, y, Y if hot else GRID)
        gx = guns[k](i)
        fired = rounds(c[2]+10, guns[k], i) if i >= c[2]+10 else []
        hits = sum(1 for t0, x, land in fired if land <= i)
        if i >= c[1]:
            u = ramp(i, c[1]+6+10*k, 14)
            a, b = gx+92, FOE_X-74
            if u > 0 and b-a > 60:
                f.line(a, y+66, mix(a, b, u), y+66, M, 4)
                f.line(a, y+54, a, y+78, M, 4)
                if u >= 1:
                    f.line(b, y+54, b, y+78, M, 4)
                    f.text((a+b)/2, y+40, ("먼 거리", "가까운 거리")[k] if i < c[5] or k else "거리", 30, M)
        for t0, x, land in fired:
            if t0 <= i < land:
                bolt(f, x+PACE*(i-t0), y, Y)
                gauge(f, gx-60, y-80, 120, 14, (i-t0)/(land-t0), M)
            elif 0 <= i-land < 8:
                burst(f, FOE_X-66, y, .3, Y, i/4)
        turret(f, gx, y, G, 1.2)
        foe(f, FOE_X, y-6, .68, R, 0)
        if i >= c[2]:
            f.text(1720, y-44, "맞힌 수", 34, M)
            f.text(1720, y+22, str(hits), 84, Y if hits else GRID)
            if c[4] <= i < c[5]:
                frame_box(f, (1630, y-76, 1810, y+76), Y, 5, 14)
    if i >= c[1]:
        keep = f.im.copy()
        f.text(800, 430, "탄의 빠르기는 같다", 40, WHITE if i < c[2] else M)
        blended(f, keep, ramp(i, c[1]+4, 12))
    if c[4] <= i < c[5]:
        f.text(1720, 430, "같은 시간", 40, Y)
    if c[2] <= i < c[5]:
        keep = f.im.copy()
        f.text(800, 716, "막대: 탄이 닿아 다음 탄이 나갈 때까지", 34, M)
        blended(f, keep, ramp(i, c[2]+10, 12))
    if i >= c[5]:
        keep = f.im.copy()
        f.text(800, 724, "가까이 갈수록 다음 탄이 빨리 나간다", 48, G)
        blended(f, keep, ramp(i, c[5]+4, 12))
    f.text(960, 836, "그림 속 모형의 값   ·   실제 게임의 값이 아님", 28, FAINT)
    return f.im


# ---- 05 · what the near place costs ---------------------------------------------------------------------------------

NEED = 54                                              # frames our gun needs to see a shot and to step out of its way


def s05(grab, i, n):
    c = starts("05")
    f = Frame("가까운 자리의 값", DRAWN)
    fire = (c[1]+10, c[2]+20)                          # the enemy shoots in the far lane, then in the near one
    for k, y in enumerate(LANES):
        gx, t0 = (FAR_X, NEAR_X)[k], fire[k]
        trip = ceil((FOE_X-62-gx-40)/PACE)             # frames the enemy's shot needs to reach our gun
        lane(f, y, R if k == 1 and c[3] <= i < c[5] else GRID)
        safe = trip >= NEED
        dy = 0.
        if i >= t0:
            dy = 64*ramp(i, t0+24, 30) if safe else 64*ramp(min(i, t0+trip), t0+24, 30)
            dy -= 64*ramp(i, t0+trip+36, 30) if safe else dy*ramp(i, c[3]-24, 20)
            x = FOE_X-62-PACE*(i-t0)
            if x > 140 and (safe or i < t0+trip):
                bolt(f, x, y, R)
        struck = not safe and i >= t0+trip
        if i < c[1]:
            glow(f, FOE_X-78, y, 34+8*sin(i/5), R, ramp(i, 14, 20))
        turret(f, gx, y+dy, tint(G, R, .75) if struck and i < c[3]-24 else G, 1.2)
        if struck and i-t0-trip < 16:
            burst(f, gx+40, y+dy, .5, R, i/4)
        foe(f, FOE_X, y-6, .68, R, 0)
        if i >= t0:                                    # the time to step aside, against the time it takes
            keep = f.im.copy()
            by = y+122
            f.text(150, by+8, "피할 시간", 32, G if safe else R, "l")
            gauge(f, 330, by, trip*3, 18, clamp((i-t0)/trip), G if safe else R, DEEP)
            f.d.rectangle((330+NEED*3-3, by-12, 330+NEED*3+3, by+30), fill=WHITE)
            if i >= t0+trip:
                f.text(350+max(trip, NEED)*3, by+8, "피하고도 남는다" if safe else "피하기에 모자란다", 32, G if safe else R, "l")
            blended(f, keep, ramp(i, t0, 10))
        if k == 1 and c[3] <= i < c[5]:
            keep = f.im.copy()
            f.text(gx-330, y-34, "빨리 쏜다", 38, G)
            f.text(gx-330, y+34, "피할 시간이 짧다", 38, R)
            blended(f, keep, ramp(i, c[3]+4, 12))
    if i < c[1]:
        f.text(1480, 430, "적도 쏜다", 44, R)
    if i >= fire[0]:
        f.text(330, 742, "흰 눈금: 보고 피하는 데 드는 시간", 28, M, "l")
    if c[4] <= i < c[5]:
        keep = f.im.copy()
        f.text(790, 822, "위험", 64, R)
        both(f, 880, 822, 1040, 822, WHITE, 8)
        f.text(1130, 822, "보상", 64, G)
        blended(f, keep, ramp(i, c[4]+4, 12))
    if i >= c[5]:
        keep = f.im.copy()
        f.text(960, 822, "위험과 보상 (Risk and Reward)", 62, Y)
        blended(f, keep, ramp(i, c[5]+2, 12))
    return f.im


# ---- 06 · what one miss costs ------------------------------------------------------------------------------------------

def s06(grab, i, n):
    c = starts("06")
    m, t, on = at("06", i)
    f = Frame("빗나간 한 발의 값", OURS)
    w, h = STRIP[2]-STRIP[0], STRIP[3]-STRIP[1]
    pic(f, grab(m, t), 76, 262, w, h, STRIP)
    frame_box(f, (76, 262, 76+w, 262+h), GRID, 5, 6)
    chip(f, 76+w-12, 286, "1배속" if on else "정지 화면", 25, WHITE, "r", 1., .62)
    left, right = 518, 1402
    if i < c[1]:
        f.text(960, 212, "멀리서 빗나가면 다음 발이 늦어진다", 44, WHITE)
    else:
        keep = f.im.copy()
        f.text(left, 212, "탄이 사라지면 바로 다음 발", 44, G)
        f.text(right, 212, "다음 발까지 4초", 44, R)
        blended(f, keep, ramp(i, c[1]+4, 12))
    if i >= c[2]:
        a = ("첫 발" if t < GONE-.05 else "빗나감" if t < AGAIN else "곧바로 다시 쏜다" if t < STRUCK-.02 else
             "맞힘" if t < TWICE else "두 번 맞힘" if t < LATE else "상대가 늦게 도착")
        b = ("첫 발" if t < GONE-.05 else "빗나감" if i < c[4] else "기다리는 중" if t < REACHED-.03 else "다음 발 전에 상대가 도착")
        f.text(left, 694, a, 46, R if a == "빗나감" else G if t >= AGAIN else WHITE)
        f.text(right, 694, b, 46, WHITE if b == "첫 발" else R)
        if i >= c[4]:
            keep = f.im.copy()
            gauge(f, right-220, 748, 440, 22, clamp((SHOT1+4.-min(t, REACHED))/4.), R, DEEP)
            f.text(right, 800, "다음 발까지 남은 시간", 30, M)
            blended(f, keep, ramp(i, c[4]+2, 10))
    if i >= c[6]:
        keep = f.im.copy()
        f.text(960, 850, "다음 발이 늦을수록 한 발이 무겁다", 46, Y)
        blended(f, keep, ramp(i, c[6]+2, 12))
    return f.im


# ---- 07 · the rule that stayed -----------------------------------------------------------------------------------------

def zx(p):
    return ZBOX[0]+p[0]*ZK, ZBOX[1]+p[1]*ZK


def s07(grab, i, n):
    c = starts("07")
    m, t, on = at("07", i)
    f = Frame("지금도 남은 규칙", ZERO)
    pic(f, grab(m, t), ZBOX[0], ZBOX[1], ZBOX[2]-ZBOX[0], ZBOX[3]-ZBOX[1])
    frame_box(f, ZBOX, GRID, 5, 6)
    chip(f, ZBOX[2]-12, ZBOX[1]+26, (LIVE if on else STILL)+"   ·   소리 없음", 25, WHITE, "r", 1., .62)
    x = 1522
    if i >= c[1]:
        keep = f.im.copy()
        f.text(x, 250, "록맨 제로", 60, Y)
        blended(f, keep, ramp(i, c[1]+2, 10))
    if i >= c[2]:
        keep = f.im.copy()
        dim = i >= c[3]
        f.text(x, 360, "탄이 사라지는 때", 34, M)
        f.text(x, 420, "적에게 맞았을 때", 40, M if dim else WHITE)
        f.text(x, 478, "화면 밖으로 나갔을 때", 40, M if dim else WHITE)
        blended(f, keep, ramp(i, c[2]+4, 12))
    if i >= c[3]:
        held, seen = c[3]+18, 0
        for k, p in enumerate(BULLETS):
            u = ramp(i, held+8+16*k, 10)
            if u > 0:
                seen += 1
                if i < c[4]:
                    a, b = zx(p)
                    ring(f, a, b, 30, Y, u, 6)
                    if u > .5:
                        badge(f, a, b-58, k+1, Y, 24)
        keep = f.im.copy()
        f.text(x, 590, "화면에 세 발까지", 52, Y)
        slots(f, x-106, 640, seen if i < c[4] else 3, 3)
        f.text(x, 740, "무기 설명 자료 기준   ·   처음 단계", 28, M)
        blended(f, keep, ramp(i, c[3]+4, 12))
    if i >= c[4]:
        keep = f.im.copy()
        f.text(x, 828, "가까우면 곧바로 다음 발", 42, G)
        blended(f, keep, ramp(i, c[4]+4, 12))
    return f.im


# ---- 08 · the screen grows three wide ----------------------------------------------------------------------------------

WIDE, FLY = (90, 300, 1830, 640), 7.5                  # three screens side by side, 580 each; our shot in pixels a frame


def crossing(c, i):
    """Where the ship is, its shots in the air and the enemies, by running the four-shot rule frame by frame."""
    ship_x = lambda t: mix(200., 1330., ramp(t, c[5]+6, 50))
    shots, foes, last, fired = [], [], -99, [0, 0]
    for t in range(c[3]+12, i+1):
        for s in shots:
            s[0] += FLY
        for e in foes:
            if e[1] > 0:
                e[0] -= 2.2
        if t in (c[6]+10, c[6]+70, c[6]+130):
            foes.append([1810., 2, -99])
        for s in shots:
            for e in foes:
                if e[1] > 0 and abs(s[0]-e[0]) < 40:
                    s[0], e[1] = 9999., e[1]-1
                    e[2] = t
        shots = [s for s in shots if s[0] < WIDE[2]-14]
        if len(shots) < 4 and t-last >= 9:
            shots.append([ship_x(t)+72])
            last = t
            fired[t >= c[5]+56] += 1
    return ship_x(i), [s[0] for s in shots], foes, fired


def s08(grab, i, n):
    c = starts("08")
    f = Frame("넓어진 화면", MODEL)
    u = ramp(i, c[1]+4, 34)
    panel(f, (670-580*u, WIDE[1], 1250+580*u, WIDE[3]), NIGHT, GRID, 5, 16)
    stars(f, (670-580*u, WIDE[1], 1250+580*u, WIDE[3]), i)
    y = 470
    if u > .95:
        for x in (670, 1250):
            for q in range(WIDE[1]+12, WIDE[3]-12, 30):
                f.line(x, q, x, q+16, GRID, 4)
        if i < c[3]:
            for k in range(3):
                f.text(380+580*k, y, str(k+1), 150, "#16241f")
    if i >= c[1]:
        keep = f.im.copy()
        f.text(960, 215, "다라이어스 (Darius)   ·   화면 셋을 옆으로", 44, Y)
        blended(f, keep, ramp(i, c[1]+4, 12))
    if i < c[3]+12:
        sx = mix(760., 200., ramp(i, c[1]+10, 40))
        air, foes, fired = ([832+(i*FLY) % 400] if i < c[1] else []), [], [0, 0]
    else:
        sx, air, foes, fired = crossing(c, i)
    for x in air:
        bolt(f, x, y, Y)
    for x, left, when in foes:
        if left > 0:
            alien(f, x, y, 1., R, i//20)
        elif i-when < 14:
            burst(f, x, y, .55, R, i/4)
    ship(f, sx, y, 1., G, i/3)
    if i >= c[2]:
        keep = f.im.copy()
        f.text(790, 708, "쏠 수 있는 탄", 36, M, "r")
        slots(f, 815, 680, 4-len(air))
        if i >= c[3]:
            f.text(1150, 708, f"왼쪽 끝에서 {fired[0]}발", 36, WHITE if i < c[5] else M, "l")
        if i >= c[5]+56:
            f.text(1470, 708, f"앞쪽에서 {fired[1]}발", 36, G, "l")
        blended(f, keep, ramp(i, c[2]+4, 12))
    for a in (c[3]+104, c[4]+70):                      # the trigger is pulled, and nothing leaves
        if a <= i < a+18 and len(air) == 4:
            cross(f, sx+96, y-40, 16, R, 7)
    if i >= c[6]:
        v = ramp(i, c[6]+4, 14)
        a = sx+84
        f.line(a, 610, mix(a, WIDE[2]-10, v), 610, R, 6)
        f.line(a, 596, a, 624, R, 6)
    words = ((c[3], "왼쪽 끝: 탄이 화면 셋을 다 건너야 한다", WHITE), (c[4], "그동안 다음 탄은 나가지 않는다", R),
             (c[5], "앞쪽: 탄이 금방 나가 곧 다시 쏜다", G), (c[6], "대신 적이 나타나는 곳과 가깝다", R))
    for k, (start, s, col) in enumerate(words):
        if start <= i < (words[k+1][0] if k < 3 else n):
            keep = f.im.copy()
            f.text(960, 810, s, 44, col)
            blended(f, keep, ramp(i, start+4, 10))
    return f.im


# ---- 09 · in front of a boss -------------------------------------------------------------------------------------------

def s09(grab, i, n):
    c = starts("09")
    m, t, on = at("09", i)
    f = full(grab(m, t), KRAID, LIVE if on else STILL)
    if c[1] <= i < c[3]:
        chip(f, 90, 300, "메트로이드 드레드", 64, Y, "l", ramp(i, c[1]+4, 10), .84)
        chip(f, 90, 392, "보스 크레이드", 46, WHITE, "l", ramp(i, c[1]+40, 10), .84)
    elif c[3] <= i < c[4]:
        if t < 10.2:                                   # after that the body leans and the arm comes down
            ring(f, *WOUND, 100, Y, ramp(i, c[3]+2, 14), 7)
            chip(f, WOUND[0], WOUND[1]-150, "배의 상처", 46, Y, "c", ramp(i, c[3]+4, 10), .86)
        chip(f, 90, 560, "그 앞에 서서 쏜다", 46, WHITE, "l", ramp(i, c[3]+40, 10), .86)
    elif c[4] <= i < c[5]:
        chip(f, 330, 470, "벽에 매달려 머리를 쏜다", 46, WHITE, "l", ramp(i, c[4]+4, 10), .86)
    elif c[5] <= i < c[6]:
        chip(f, 960, 250, "머리가 이쪽으로 달려든다", 56, R, "c", ramp(i, c[5]+4, 10), .88)
    elif i >= c[6]:
        chip(f, 960, 250, "맞히기 좋은 자리 = 맞기 쉬운 자리", 56, Y, "c", ramp(i, c[6]+2, 10), .88)
    return f.im


# ---- 10 · saving up and choosing ---------------------------------------------------------------------------------------

CELLS = ("스피드업", "미사일", "더블", "레이저", "옵션", "?")
AREA = (90, 250, 1830, 640)


def meter(f, y, lit):
    for k, name in enumerate(CELLS):
        x = 150+k*275
        on = k == lit
        f.d.rounded_rectangle((x, y, x+250, y+70), radius=12, fill=Y if on else DEEP, outline=Y if on else GRID, width=4)
        f.text(x+125, y+34, name, 36, BG if on else M)


def s10(grab, i, n):
    c = starts("10")
    f = Frame("모아서 고르기", MODEL)
    panel(f, AREA, NIGHT, GRID, 5, 18)
    stars(f, AREA, i, 3.)
    f.text(960, 205, "그라디우스 (Gradius)", 44, Y)
    y, sx = 445, 400
    nose = sx+94
    kills = [c[1]+50+30*k for k in range(4)]           # the wave goes down, front first
    wave = lambda k, t: 900+k*100-1.*(t-c[1])
    grabbed = [kills[3]+ceil((wave(3, kills[3])-nose)/6)]          # the capsule of the wave reaches the ship
    grabbed += [c[2]+10+108, c[2]+70+108]              # two more drift in
    press = part(c, 3, .55)
    again = [c[4]+62, c[4]+128]
    struck = c[5]+6+ceil((1800-nose)/14)
    if c[1] <= i:
        for k in range(4):
            x = wave(k, min(i, kills[k]))
            if i < kills[k]:
                alien(f, x, y, 1.15, R, i//20)
            elif i-kills[k] < 12:
                burst(f, x, y, .6, R, i/4)
            start = kills[k]-ceil((wave(k, kills[k])-nose)/18)
            if start <= i < kills[k]:
                bolt(f, nose+18*(i-start), y, Y)
    drift = [(kills[3], wave(3, kills[3]), 6, grabbed[0]), (c[2]+10, 1300, 8, grabbed[1]), (c[2]+70, 1300, 8, grabbed[2]),
             (c[4]+4, 900, 8, again[0]), (c[4]+70, 900, 8, again[1])]
    for born, x0, v, taken in drift:
        if born <= i < taken:
            x = x0-v*(i-born)
            capsule(f, x, y, 1.25*min(1., (i-born+2)/8))
            if born == kills[3] and i < c[2]:
                f.text(x, y-62, "캡슐", 38, Y)
    lit = None
    if i < press:
        got = sum(1 for g in grabbed if g <= i)
        lit = got-1 if got else None
    elif i < struck:
        got = sum(1 for g in again if g <= i)
        lit = got-1 if got else None
    armed = press <= i < struck
    if armed:                                          # Double: one shot ahead and one up at 45 degrees, together
        p = (i-press-14) % 44
        if i >= press+14:
            if nose+18*p < AREA[2]-20:
                bolt(f, nose+18*p, y, Y)
            if y-12.7*p > AREA[1]+20:
                f.d.line((nose+12.7*p-12, y-12.7*p+12, nose+12.7*p+12, y-12.7*p-12), fill=Y, width=11)
        f.text(sx, y+92, "더블", 38, Y)
    if c[5]+6 <= i < struck:
        bolt(f, 1800-14*(i-c[5]-6), y, R)
    hit = i >= struck
    ship(f, sx, y+6*sin(i/14), 1.3, tint(G, R, .7) if hit and i-struck < 30 else G, i/3)
    if hit and i-struck < 16:
        burst(f, sx+30, y, .7, R, i/4)
    if hit:
        f.text(sx, y+92, "더블", 38, FAINT)
        cross(f, sx, y+92, 26, R, 8)
    if c[3] <= i < c[4]:                               # the button that takes the lit slot
        down = press <= i < press+18
        f.text(1640, 480, "파워업 단추", 32, M)
        f.d.ellipse((1596, 520, 1684, 608), fill=DEEP, outline=WHITE, width=5)
        r = 26 if down else 32
        f.d.ellipse((1640-r, 564-r, 1640+r, 564+r), fill=R)
    meter(f, 680, lit)
    if press <= i < press+24:
        frame_box(f, (150+2*275-8, 672, 150+2*275+258, 758), WHITE, 6, 14)
    words = ((c[1], "무리를 모두 쓰러뜨리면 캡슐", WHITE), (c[2], "캡슐 하나에 불이 한 칸", WHITE), (c[3], "불이 온 칸에서 단추를 누르면 그 힘", WHITE),
             (c[4], "지금 쓸까, 더 모을까", Y), (c[5], "한 번 맞으면 전부 잃는다", R))
    for k, (start, s, col) in enumerate(words):
        if start <= i < (words[k+1][0] if k < 4 else n):
            keep = f.im.copy()
            f.text(960, 818, s, 44, col)
            blended(f, keep, ramp(i, start+4, 10))
    if c[4] <= i < c[5] and lit is not None:
        traced(f, [(150+lit*275+250, 664), (150+4*275+125, 664)], ramp(i, again[0]+10, 30), Y, 6, True)
    return f.im


# ---- 11 · Double or Laser -----------------------------------------------------------------------------------------------

def s11(grab, i, n):
    c = starts("11")
    f = Frame("더블이냐 레이저냐", MODEL)
    left, right = (90, 250, 940, 700), (980, 250, 1830, 700)
    one = c[1] <= i < c[3] or c[5] <= i
    two = c[3] <= i < c[4] or c[5] <= i
    panel(f, left, NIGHT, Y if c[1] <= i < c[3] else GRID, 5, 18)
    panel(f, right, NIGHT, Y if c[3] <= i < c[4] else GRID, 5, 18)
    f.text(515, 205, "더블 (Double)", 46, Y if i < c[3] or i >= c[4] else M)
    f.text(1405, 205, "레이저 (Laser)", 46, Y if i < c[1] or i >= c[3] else M)
    y = 520
    stars(f, left, i)
    stars(f, right, i)
    ship(f, 230, y, 1., G, i/3)                        # Double: ahead and up, one pair at a time
    if i >= c[1]:
        p = (i-c[1]-10) % 50
        nose = 302
        if i >= c[1]+10:
            if nose+13*p < left[2]-20:
                bolt(f, nose+13*p, y, Y)
            if y-9.2*p > left[1]+24:
                f.d.line((nose+9.2*p-12, y-9.2*p+12, nose+9.2*p+12, y-9.2*p-12), fill=Y, width=11)
        up = (nose+180, y-180)
        struck = i >= c[1]+10 and 18 <= p < 30
        alien(f, *up, .9, WHITE if struck else R, i//20)
        if struck:
            burst(f, up[0]-20, up[1]+20, .28, Y, i/4)
    else:
        alien(f, 482, 340, .9, R, i//20)
    if i >= c[2]:                                      # against the plain shot: fewer go ahead
        keep = f.im.copy()
        ship(f, 230, 644, .6, FAINT, i/3)
        for q in range(4):
            x = 290+((i-c[2])*13+q*150) % 600
            bolt(f, x, 644, FAINT, .8)
        f.text(900, 600, "기본 탄", 32, FAINT, "r")
        f.text(900, 474, "더블", 32, Y, "r")
        blended(f, keep, ramp(i, c[2]+4, 12))
    ship(f, 1120, y, 1., G, i/3)                       # Laser: through everything in its line
    beam = i >= c[3] and (i-c[3]-16) % 96 < 30 and i >= c[3]+16
    back = i >= c[3]+16 and 30 <= (i-c[3]-16) % 96 < 60
    if beam:
        f.d.rounded_rectangle((1192, y-9, right[2]-16, y+9), radius=9, fill=BLUE)
        f.d.rounded_rectangle((1192, y-3, right[2]-16, y+3), radius=3, fill=WHITE)
    for q in range(3):
        x = 1450+120*q
        if beam:
            burst(f, x, y, .5, BLUE, i/4)
        elif not back:
            alien(f, x, y, .9, R, i//20)
    if i >= c[5]:
        alien(f, 1510, 330, .9, R, i//20)
        f.text(1690, 330, "위쪽은 그대로", 32, M)
    if c[4] <= i:
        keep = f.im.copy()
        f.text(960, 205, "둘 중 하나", 40, R)
        blended(f, keep, ramp(i, c[4]+4, 12))
    if i >= c[5]:
        keep = f.im.copy()
        f.text(515, 754, "위를 덮는다", 46, G)
        f.text(1405, 754, "앞을 뚫는다", 46, G)
        blended(f, keep, ramp(i, c[5]+4, 12))
    if i >= c[6]:
        keep = f.im.copy()
        f.text(960, 832, "제한이 있어서 고르는 일이 재미가 된다", 48, Y)
        blended(f, keep, ramp(i, c[6]+2, 12))
    return f.im


# ---- 12 · choosing today's ammo ----------------------------------------------------------------------------------------

def three(grab, i, c):
    """Distance, ammo left and time, each on the game's own screen."""
    f = Frame("한 발 대신 고르는 것", HUNT)
    items = ((grab("hbg", FIRE), NEAR, "거리", "조준 표시가 주황색인 거리"), (grab("hbg", PAGE), LONG, "남은 탄", "탄마다 다른 수"),
             (grab("hbg", DRY), NEAR, "시간", "RELOAD   ·   재장전"))
    for k, (img, crop, name, note) in enumerate(items):
        x = 120+k*580
        u = ramp(i, c[7]+2+14*k, 12)
        if u <= 0:
            continue
        keep = f.im.copy()
        cell(f, img, crop, (x, 250, x+520, 543), GRID)
        badge(f, x+150, 612, k+1, Y, 28)
        f.text(x+196, 612, name, 54, Y, "l")
        f.text(x+260, 690, note, 34, M)
        blended(f, keep, u)
    f.text(960, 806, "실제 플레이   ·   정지 화면을 키움   ·   소리 없음", 28, FAINT)
    return f.im


def s12(grab, i, n):
    c = starts("12")
    if i >= c[7]:
        return three(grab, i, c)
    m, t, on = at("12", i)
    src = grab(m, t)
    f = full(src, HUNT, QUIET if on else STILL, TOP)
    j = part(c, 2, .35)
    if i < c[1]:
        chip(f, 90, 420, "요즘 게임의 고르기", 56, WHITE, "l", ramp(i, 6, 12), .84)
    elif i < c[2]:
        chip(f, 90, 420, "몬스터 헌터 월드", 64, Y, "l", ramp(i, c[1]+4, 10), .84)
    elif i < c[4]:
        if ramp(i, c[2]+4, 10) > .5:
            frame_box(f, LONG, Y, 6, 8)
        if i < j:
            chip(f, 1640, 660, "탄의 목록", 44, Y, "c", ramp(i, c[2]+4, 10), .86)
        else:
            v = ramp(i, j+2, 12)
            cell(f, src, LONG, (120, 240, 920, 690), Y, v)
            if v > .5:
                traced(f, [(920, 690), (LONG[0], LONG[1])], 1, Y, 5)
            chip(f, 134, 264, "탄의 목록을 키운 화면", 26, WHITE, "l", v, .7)
            if i >= c[3]:
                w = ramp(i, c[3]+6, 12)
                if w > .5:
                    frame_box(f, (744, 252, 868, 678), G, 6, 8)
                chip(f, 806, 208, "가진 수", 40, G, "c", w, .86)
                chip(f, 520, 742, "제 힘이 나는 거리도 탄마다 다르다", 40, WHITE, "c", ramp(i, part(c, 3, .5), 12), .86)
    elif i < c[5]:
        chip(f, 960, 400, "조준 표시", 44, WHITE, "c", 1. if i < c[4]+30 else 0., .84)
        if i >= c[4]+30:
            ring(f, *MARK, 72, Y, ramp(i, c[4]+30, 12), 6)
            chip(f, 960, 400, "주황색 = 알맞은 거리", 48, Y, "c", ramp(i, c[4]+30, 8), .86)
    elif i < c[6]:
        u = ramp(i, c[5]+4, 12)
        if u > .5:
            frame_box(f, SHORT, Y, 6, 8)
        cell(f, src, SHORT, (120, 300, 900, 550), Y, u)
        chip(f, 510, 256, "용격탄 (Wyvern Ammo)   ·   남은 3발", 40, Y, "c", u, .86)
        v = ramp(i, part(c, 5, .5), 12)
        cell(f, grab("hbg", OUT-1/60), WORD, (120, 640, 660, 856), R, v)
        chip(f, 690, 716, "서너 걸음 밖이면 사거리 밖", 40, R, "l", v, .86)
        chip(f, 690, 784, "거리는 자료 기준", 28, M, "l", v, .7)
    else:
        u = ramp(i, c[6]+6, 10)
        if t < 12.4:
            if u > .5:
                frame_box(f, EMPTY, R, 6, 6)
            chip(f, 1290, 790, "RELOAD = 탄창이 비었다", 40, R, "c", u, .86)
        elif t >= 12.6:
            chip(f, 960, 250, "재장전하기 전에는 쏠 수 없다", 52, R, "c", 1., .88)
    return f.im


# ---- 13 · a game that removed the limit -----------------------------------------------------------------------------

def px(p):
    return PBOX[0]+p[0]*PK, PBOX[1]+p[1]*PK


def pbox(b):
    return (*px(b[:2]), *px(b[2:]))


def stage(grab, s, i, title):
    """The upper screen of Kid Icarus: Uprising on the left; our words go on the right."""
    m, t, on = at(s, i)
    f = Frame(title, PIT)
    pic(f, grab(m, t), PBOX[0], PBOX[1], PBOX[2]-PBOX[0], PBOX[3]-PBOX[1], UPPER)
    frame_box(f, PBOX, GRID, 5, 6)
    chip(f, PBOX[2]-12, PBOX[3]-28, LIVE if on else STILL, 25, WHITE, "r", 1., .62)
    return f, t


def s13(grab, i, n):
    c = starts("13")
    f, t = stage(grab, "13", i, "제한을 푼 게임")
    x = 1572
    if i >= c[1]:
        keep = f.im.copy()
        f.text(x, 226, "신 광신화", 48, Y)
        f.text(x, 286, "파르테나의 거울", 48, Y)
        blended(f, keep, ramp(i, c[1]+2, 10))
    keep = f.im.copy()
    if c[2] <= i < c[3]:
        if ramp(i, c[2]+14, 10) > .5:
            frame_box(f, pbox(LIFE), G, 6, 8)
            frame_box(f, pbox(SCORE), G, 6, 8)
        f.text(x, 410, "화면 위의 표시", 34, M)
        f.text(x, 468, "체력 막대", 42, WHITE)
        f.text(x, 526, "점수", 42, WHITE)
        f.text(x, 640, "남은 탄 표시", 44, Y)
        f.text(x, 706, "없음", 60, Y)
        blended(f, keep, ramp(i, c[2]+14, 12))
    elif c[3] <= i < c[5]:
        f.text(x, 440, "멀리 있는 적이", 42, WHITE)
        f.text(x, 498, "차례로 터진다", 42, WHITE)
        if i >= c[4]:
            f.text(x, 640, "쓸어 버리는", 46, G)
            f.text(x, 700, "시원함", 60, G)
        blended(f, keep, min(1., ramp(i, c[3]+4, 12)) if i < c[4] else 1.)
    elif i >= c[5]:
        f.text(x, 460, "가까이 갈 까닭", 46, WHITE)
        f.text(x, 530, "하나가 줄었다", 46, R)
        blended(f, keep, ramp(i, c[5]+4, 12))
    return f.im


# ---- 14 · a reason to move in all the same ----------------------------------------------------------------------------

def s14(grab, i, n):
    c = starts("14")
    f, t = stage(grab, "14", i, "그래도 다가갈 이유")
    x = 1572
    j, k = part(c, 1, .3), c[2]+36
    keep = f.im.copy()
    if i < c[1]:
        f.text(x, 440, "다른 까닭을", 46, WHITE)
        f.text(x, 500, "넣었다", 46, WHITE)
        blended(f, keep, ramp(i, 8, 12))
    elif i < c[2]:
        if i >= j+4:
            (a, b), r, when = SPIKY
            frame_box(f, pbox((a-r, b-r, a+r, b+r)), Y, 6, 12)
            cell(f, grab("pit", when), (a-r, b-r, a+r, b+r), (x-236, 250, x-12, 474), Y)
            (a, b), r, when = ROUND
            cell(f, grab("pit", when), (a-r, b-r, a+r, b+r), (x+12, 250, x+236, 474), GRID)
            f.text(x-124, 514, "가까울 때", 36, Y)
            f.text(x+124, 514, "멀 때", 36, M)
            f.text(x, 620, "조준 표시의", 42, WHITE)
            f.text(x, 678, "모양이 바뀐다", 42, WHITE)
            blended(f, keep, ramp(i, j+4, 12))
    elif i < c[3]:
        f.text(x, 440, "쏘는 대신", 46, WHITE)
        f.text(x, 504, "무기로 직접 친다", 46, G)
        blended(f, keep, ramp(i, c[2]+4, 12))
    elif i < c[4]:
        held = k+172                                   # the swing has landed and the picture stands still
        if i < held:
            f.text(x, 440, "큰 적에게", 46, WHITE)
            f.text(x, 504, "다가가 내려친다", 46, WHITE)
        else:
            frame_box(f, pbox(SCORE), G, 6, 8)
            f.text(x, 262, "치기 전", 34, M)
            cell(f, grab("pit", BEFORE), SCORE, (x-190, 292, x+190, 469), GRID)
            traced(f, [(x, 486), (x, 546)], ramp(i, held+6, 12), G, 8, True)
            f.text(x, 580, "친 뒤", 34, G)
            cell(f, grab("pit", AFTER), SCORE, (x-190, 610, x+190, 787), G)
            f.text(x, 830, "점수", 40, G)
            blended(f, keep, ramp(i, held, 12))
    elif i < c[5]:
        panel(f, (x-240, 240, x+240, 660), DEEP, Y, 5, 22)
        f.text(x, 292, "무기 한 자루", 40, Y)
        blade(f, x, 420, .5, pi/2)
        for q, (name, lit) in enumerate((("쏘는 힘", 2), ("치는 힘", 5))):
            f.text(x-210, 500+70*q, name, 38, WHITE, "l")
            for s in range(6):
                star(f, x-40+44*s, 500+70*q, 18, Y if s < lit else GRID)
        f.text(x, 626, "별의 수는 예시", 28, M)
        f.text(x, 730, "두 값이 따로", 42, G)
        f.text(x, 788, "매겨진다", 42, G)
        blended(f, keep, ramp(i, c[4]+4, 12))
    else:
        f.text(x, 420, "멀리서 쏠까", 46, WHITE)
        f.text(x, 490, "붙어서 칠까", 46, WHITE)
        f.text(x, 640, "고민이", 46, Y)
        f.text(x, 700, "다시 생긴다", 46, Y)
        blended(f, keep, ramp(i, c[5]+4, 12))
    return f.im


# ---- 15 · where the limit sits -----------------------------------------------------------------------------------------

def s15(grab, i, n):
    c = starts("15")
    f = Frame("제한을 두는 자리", DRAWN)
    freed, back = i >= c[2], i >= c[5]
    if i >= c[1]:                                      # the old limit, and the reason to move in that it made
        keep = f.im.copy()
        box = (110, 220, 620, 440)
        panel(f, box, DEEP, R if freed else G, 5, 22)
        f.text(365, 262, "옛 게임", 32, M)
        slots(f, 222, 296, 3)
        f.text(365, 398, "화면의 탄 수", 42, FAINT if freed else WHITE)
        if freed:
            cross(f, 365, 330, 70, R, 12)
        traced(f, [(634, 330), (742, 330)], ramp(i, c[1]+20, 16), FAINT if freed and not back else Y, 9, True)
        blended(f, keep, ramp(i, c[1]+4, 12))
        keep = f.im.copy()
        near = 1. if not freed else 1-ramp(i, c[2]+10, 30) if not back else ramp(i, c[5]+4, 30)
        px0 = mix(800, 940, near)
        person(f, px0, 420, .58, gait((i/40) % 1) if 0 < near < 1 else "ready", 1, G)
        foe(f, 1110, 350, .6, R, 0)
        f.text(960, 478, "다가갈 까닭", 46, Y if near > .5 else FAINT)
        blended(f, keep, ramp(i, c[1]+24, 12))
    if freed:                                          # without it: shots everywhere, and no need to go near
        keep = f.im.copy()
        box = (1290, 220, 1810, 440)
        panel(f, box, DEEP, GRID, 5, 22)
        for q in range(9):
            bolt(f, 1330+((i-c[2])*9+q*57) % 440, 262+(q*37) % 96, Y, .7)
        f.text(1440, 400, "시원함", 40, G)
        traced(f, [(1512, 414), (1512, 386)], 1, G, 7, True)
        f.text(1650, 400, "긴장", 40, R)
        traced(f, [(1708, 386), (1708, 414)], 1, R, 7, True)
        blended(f, keep, ramp(i, c[2]+4, 12))
    if i >= c[3]:
        keep = f.im.copy()
        f.text(960, 560, "제한을 다른 곳에", 42, WHITE)
        blended(f, keep, ramp(i, c[3]+4, 12)*(1-ramp(i, c[5]-2, 10)))
        names = ("사거리", "가진 탄의 수", "재장전", "근접 공격")
        for q, name in enumerate(names):
            x = 130+q*420
            box = (x, 600, x+380, 760)
            u = ramp(i, part(c, 4, q*.22)+2, 10) if i >= c[4] else 0
            if u <= 0:
                dashed(f, box, GRID, 4)
                continue
            keep = f.im.copy()
            panel(f, box, DEEP, G, 5, 22)
            if q == 0:
                sight(f, x+70, 680, 30, "#ffa44a", 6)
            elif q == 1:
                for s in range(3):
                    bolt(f, x+52+28*s, 680, Y, 1., False)
            elif q == 2:
                clock(f, x+70, 680, 38, (i/80) % 1, R)
            else:
                blade(f, x+70, 694, .42, .5)
            f.text(x+238, 680, name, 40, WHITE)
            blended(f, keep, u)
            if back:
                traced(f, [(x+190, 592), (mix(x+190, 960, .55), 520)], ramp(i, c[5]+4+4*q, 14), Y, 6, True)
    if i >= c[6]:
        keep = f.im.copy()
        f.text(960, 832, "위험한 곳으로 들어갈 것인가?", 56, Y)
        blended(f, keep, ramp(i, c[6]+2, 12))
    return f.im


# ---- 16 · three questions for our own game ------------------------------------------------------------------------------

ASK = ("가까이 가면 무엇을 얻는가", "그 자리에서 무엇을 잃을 수 있는가", "한 발을 쏘고 나면 무엇을 기다려야 하는가")


def s16(grab, i, n):
    c = starts("16")
    f = Frame("내 게임에 묻기", DRAWN)
    gy, spot = 440, 1230
    none = i >= c[4]
    f.line(140, gy, 1780, gy, GRID, 6)
    trooper(f, 300, gy, .62, "ready", 1, G)
    foe(f, 1560, gy-62, .72, R, 0)
    f.d.ellipse((spot-90, gy-14, spot+90, gy+14), outline=FAINT if none else Y, width=5)
    if none:                                           # nothing to gain, to lose or to wait for: we just shoot from afar
        for q in range(5):
            bolt(f, 420+((i-c[4])*12+q*230) % 1080, gy-150, Y)
    else:
        if i >= c[1]:
            u = ramp(i, c[1]+4, 12)
            coin(f, spot-46, gy-120-18*sin(i/12), 34*u)
        if i >= c[2]:
            heart(f, spot+50, gy-128-18*sin(i/12+1), 17*ramp(i, c[2]+4, 12))
        if i >= c[3]:
            u = ramp(i, c[3]+4, 12)
            if u > .3:
                clock(f, 300, gy-250, 46*u, (i/70) % 1, R)
    for q, words in enumerate(ASK):
        if i < c[q+1]:
            continue
        keep = f.im.copy()
        y = 560+q*92
        now = i < c[q+2] and not none
        badge(f, 420, y, q+1, FAINT if none else G if now else M, 28)
        f.text(472, y, words, 44, FAINT if none else G if now else WHITE, "l")
        blended(f, keep, ramp(i, c[q+1]+4, 12))
    if none:
        keep = f.im.copy()
        f.text(960, 846, "답이 없으면 멀리서 쏘기만 하는 게임", 46, R)
        blended(f, keep, ramp(i, c[4]+4, 12))
    return f.im


# ---- 17 · why we go that close ------------------------------------------------------------------------------------------

LAST = ("가까운 자리에 더 큰 보상", "옛 게임: 화면의 한 발", "지금: 사거리와 남은 탄")


def s17(grab, i, n):
    c = starts("17")
    m, t, on = at("17", i)
    f = full(grab(m, t), HUNT, QUIET if on else STILL, TOP)
    if i < c[4]:
        if i < c[1]:
            chip(f, 960, 250, "총이 있는데, 왜 코앞까지 갈까?", 64, Y, "c", ramp(i, 6, 12), .88)
        for j, start in enumerate((c[1], c[2], c[3])):
            u = ramp(i, start+4, 10)
            if u > 0:
                box = chip(f, 150, 340+j*92, LAST[j], 48, G if i < (c[2], c[3], c[4])[j] else WHITE, "l", u, .88)
                if box and u > .5:
                    badge(f, 104, 340+j*92, j+1, G, 28)
        return f.im
    u = ramp(i, c[4]+2, 14)
    keep = f.im.copy()
    shade(f, (0, 0, 1920, 1080), .93)
    f.text(960, 220, "쏘는 재미는 다가갈 이유에서", 66, Y)
    for j, words in enumerate(LAST):
        y = 400+j*130
        panel(f, (420, y-52, 1500, y+52), DEEP, G, 5, 22)
        badge(f, 486, y, j+1, G, 30)
        f.text(550, y, words, 50, WHITE, "l")
    blended(f, keep, u)
    return f.im


SCENES = {f"{k:02}": fn for k, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                              s16, s17), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
