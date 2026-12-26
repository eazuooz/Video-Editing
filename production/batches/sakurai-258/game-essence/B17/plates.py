"""GE17 · Why Kirby hardly ever goes down.

Every recording plays at its own speed; where the picture stands still it says so. Marks follow positions and seconds read
from the recordings. Kirby's Dream Land and Super Mario Bros. keep their own shape inside a box. Nothing in the recordings
shows Mario being beaten or Kirby meeting a pit: those rules are drawn by us and the picture says so. The table of the two
games, the four harsher rules, the height that people must clear, the pit that looks different to each person, the place to
stand and the three questions are our own drawings that run the rule; their sizes belong to the drawing only. The two walkers
are our own Unity demonstration with its own captions cut away.
"""
import json
from math import pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, DEEP, G, GRID, M, R, WHITE, Y, Frame, blob, bow, burst, chip, clamp, cross, dashed, dimmed, foe,
                 frame_box, gait, gauge, mix, panel, person, pic, ramp, ring, shade, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
KBOX, KK = (86, 160, 897, 890), 730/1080               # where Kirby's Dream Land (1200x1080) is shown, and its scale
PIPS = (100, 1020, 740, 1078)                          # the word KIRBY and the six bars of health
PIP_X = tuple(386+60*k for k in range(6))              # the middles of the six bars
GORDO, HIT = 47.6, 139.88                              # beside the spiky enemy; one bar is lost
FOE_AT, KIRBY_AT, DRAW = (440, 650), (500, 780), 30.72  # the enemy in the wall frame and Kirby while it is drawn in
BURST_AT, KIRBY_THEN, BURST = (100, 590), (510, 770), 32.17   # where the star burst, and Kirby at that moment
BOSS = 111.                                            # the box goes back to the boss as a star
NBOX, NK, NES = (86, 160, 865, 890), 730/1080, (384, 0, 1536, 1080)   # Super Mario Bros.: the game picture between the bars
JUMP, STOMP = 8.2, 8.47                                # in the air beside the Goomba; standing on it
MARIO, GOOMBA, HUNDRED = (924, 680), (1019, 900), (919, 810)
HP = (20, 930, 170, 1056)                              # Cuphead: the health card
TWO, ONE = 16.6, 28.8                                  # it turns to 2, and to 1
HERO = (960, 505)                                      # Vampire Survivors: the character stays in the middle
STRIP = (220, 290, 1700, 822)                          # the Unity capture without its own title and caption
EBOX, EK = (131, 236, 1789, 832), 1658/1480
EDGE = 4.5                                             # the left walker stops, the right one leaves the platform

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

PUFF = "별의 커비   ·   LongplayArchive   ·   Nintendo / HAL Laboratory"
NESBY = "슈퍼 마리오브라더스   ·   Gameplay Project   ·   CC BY   ·   Nintendo"
CUP = "컵헤드   ·   LongplayArchive   ·   Studio MDHR"
VSBY = "뱀파이어 서바이버즈   ·   The Game Archivist   ·   poncle"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
MODEL = "원리 도식   ·   잰 값 아님"
LIVE = "실제 플레이   ·   1배속"
QUIET = "실제 플레이   ·   1배속   ·   소리 없음"
STILL = "실제 플레이   ·   정지 화면"
FAINT = "#7f958c"
NIGHT = "#0c1714"
DULL = "#5f7a72"
COL = 1382                                             # the middle of the note column beside Kirby's box
SIDE = 1368                                            # and beside the box of Super Mario Bros.


# ---- time ----------------------------------------------------------------------------------------------

def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def starts(s):
    """First frame of every cue, and the end of the scene."""
    n, loc = length(s), CUE_FRAMES.get(s, ())
    given = [loc[k] if len(loc) > k else round(u*n) for k, u in enumerate(DRAFT[s])]
    return [0]+given[1:]+[n]


def lead(m, j, lo, hi, end=None, last=None):
    """A span that shows the source second hi at frame j and starts no earlier in the source than lo.
    Where the scene has more room than the recording, the first picture waits."""
    x = max(lo, hi-j/60)
    return m, j-round((hi-x)*60), j if end is None else end, x, hi if last is None else last


def spans(s):
    """Footage: (media, first frame, end frame, source second at the first frame, last usable second)."""
    c = starts(s)
    n = c[-1]
    if s == "01":                                      # floating up beside the spiky enemy, then the swim that follows
        return [lead("puff", c[2], 42.6, GORDO), ("puff", c[2], n, 48.6, 62.)]
    if s == "03":                                      # the stomp lands shortly after cue 2 begins
        return [lead("nes", c[2]+40, 2.6, STOMP)]
    if s == "04":
        return [("nes", 0, c[2], 161.8, 168.), ("nes", c[2], n, 172.6, 180.6)]
    if s == "05":                                      # the enemy is being drawn in a moment into cue 1; the star in cue 3
        return [lead("puff", c[1]+90, 28.4, DRAW), ("puff", c[3], c[3]+87, DRAW, BURST)]
    if s == "06":                                      # the bump comes just before cue 2
        return [lead("puff", c[2]-18, 136.6, HIT, n, 143.9)]
    if s == "07":
        return [("puff", 0, c[2], 124.6, 131.), ("puff", c[2], n, 162., 168.9)]
    if s == "10":                                      # the edge is reached half a second before cue 3
        a = c[3]-30-round(EDGE*60)
        return [("edge", max(0, a), n, max(0., -a/60), 6.4)]
    if s == "12":                                      # the card turns to 2 early in cue 4, and to 1 in cue 5
        return [lead("cup", c[4]+54, 7., TWO, c[5], 17.9), ("cup", c[5], n, ONE-1.2, 34.95)]
    if s == "13":                                      # the last star flies a moment into cue 3
        return [lead("puff", c[3]+100, 100.6, BOSS, n, 113.4)]
    if s == "15":
        k = min(336, c[2])
        return [("puff", 0, k, 12.4, 18.), ("puff", k, n, 18.8, 27.)]
    if s == "16":
        return [("vs", 0, c[3], 46., 58.), ("vs", c[3], n, 88., 100.)]
    if s == "19":
        return [lead("puff", c[2], 39.4, GORDO), ("puff", c[2], n, 54.4, 62.)]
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
    """The game's own sound of Kirby's Dream Land and Super Mario Bros., at the same second as the picture."""
    n, out = length(s), []
    for m, a, b, x, end in spans(s):
        b = min(b, a+round((end-x)*60))
        if m in ("puff", "nes") and b-a >= 84:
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


def said(f, x, y, s, size, color, i, start, align="c", frames=12):
    """Words that fade in at the frame start."""
    u = ramp(i, start, frames)
    if u <= 0:
        return
    keep = f.im.copy() if u < 1 else None
    f.text(x, y, s, size, color, align)
    if keep is not None:
        blended(f, keep, u)


def badge(f, x, y, n, c=Y, r=30):
    """A number on a disc."""
    f.d.ellipse((x-r, y-r, x+r, y+r), fill=c)
    f.text(x, y-2, str(n), round(r*1.25), BG)


def star(f, x, y, r, c=Y):
    from math import cos
    if r > 1:
        f.d.polygon([(x+(r if k % 2 == 0 else r*.45)*sin(k*pi/5), y-(r if k % 2 == 0 else r*.45)*cos(k*pi/5))
                     for k in range(10)], fill=c)


def both(f, x, y, a, b, c, w=7, u=1.):
    """A line with a head at each end."""
    if u > 0:
        traced(f, [((x+a)/2, (y+b)/2), (a, b)], u, c, w, True)
        traced(f, [((x+a)/2, (y+b)/2), (x, y)], u, c, w, True)


def boxed(f, src, box, crop, on):
    """A recording at its own shape in a box, with a note that says whether it runs."""
    pic(f, src, box[0], box[1], box[2]-box[0], box[3]-box[1], crop)
    frame_box(f, box, GRID, 5, 6)
    chip(f, box[2]-12, box[1]+26, LIVE if on else STILL, 25, WHITE, "r", 1., .62)


def kx(p):
    return KBOX[0]+p[0]*KK, KBOX[1]+p[1]*KK


def nx(p):
    return NBOX[0]+(p[0]-NES[0])*NK, NBOX[1]+p[1]*NK


def floor(f, x0, x1, y, gaps=(), c=GRID, depth=26):
    """A floor with pits in it."""
    edges = [x0]+[v for g in gaps for v in g]+[x1]
    for a, b in zip(edges[::2], edges[1::2]):
        f.d.rounded_rectangle((a, y, b, y+depth), radius=6, fill=c)


def knob(f, x0, x1, y, u, c=Y, lo="", hi="", size=28):
    """A slider: a track and a knob at the fraction u."""
    x = mix(x0, x1, clamp(u))
    f.d.rounded_rectangle((x0, y-5, x1, y+5), radius=5, fill=GRID)
    f.d.rounded_rectangle((x0, y-5, max(x0+10, x), y+5), radius=5, fill=tint(c, BG, .45))
    f.d.ellipse((x-17, y-17, x+17, y+17), fill=c, outline=BG, width=4)
    if lo:
        f.text(x0-18, y-2, lo, size, M, "r")
    if hi:
        f.text(x1+18, y-2, hi, size, M, "l")


def switch(f, x, y, u, c=Y):
    """A switch: off at the left, on at the right."""
    f.d.rounded_rectangle((x-44, y-20, x+44, y+20), radius=20, fill=tint(DEEP, c, .5*clamp(u)), outline=GRID, width=3)
    a = mix(x-24, x+24, clamp(u))
    f.d.ellipse((a-15, y-15, a+15, y+15), fill=tint(M, c, clamp(u)))


def pips(f, x, y, lit, total=6, size=26, gap=8, c=Y):
    """Bars of health; the lost ones are dark."""
    for k in range(total):
        a = x+k*(size+gap)
        on = k < lit
        f.d.rounded_rectangle((a, y, a+size, y+size), radius=max(4, size//4), fill=c if on else DEEP,
                              outline=c if on else GRID, width=3)


def card(f, en, ko, meaning, u):
    """A definition over the dimmed picture."""
    if u <= 0:
        return
    keep = f.im.copy()
    part = f.im.crop((0, 150, 1920, 900))
    f.im.paste(Image.blend(part, Image.new("RGB", part.size, BG), .74), (0, 150))
    panel(f, (470, 290, 1450, 650), DEEP, Y, 5, 26)
    f.text(960, 356, en, 40, M)
    f.text(960, 458, ko, 96, Y)
    f.text(960, 576, meaning, 42, WHITE)
    blended(f, keep, u)


def named(f, i, start, end, en, ko, meaning, x=86, align="l"):
    """The card of a term during its cue; near the end it shrinks into a chip that stays."""
    card(f, en, ko, meaning, ramp(i, start+2, 10)*(1-ramp(i, end-18, 12)) if i < end else 0.)
    chip(f, x, 196, f"{ko} ({en})   ·   {meaning}", 28, Y, align, ramp(i, end-12, 12), .8)


def crowd(f, x, y, count, lit, k=.24, gap=60, tone=G):
    """A row of small people; the first lit of them are bright."""
    for q in range(count):
        on = q < lit
        person(f, x+gap*q, y, k, "cheer" if on else "stand", 1, tone if on else DULL)
    if lit < count:
        shade(f, (x+gap*lit-gap/2, y-270*k, x+gap*(count-1)+gap/2, y+8), .55)


# ---- 01 · six bars that do not go down ---------------------------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    m, t, on = at("01", i)
    src = grab(m, t)
    f = Frame("줄지 않는 여섯 칸", PUFF)
    boxed(f, src, KBOX, None, on)
    x = COL
    if i < c[2]:
        said(f, x, 300, "별의 커비", 76, Y, i, 6)
        said(f, x, 390, "게임보이   ·   1992", 34, M, i, 6)
        said(f, x, 560, "가시 돋친 적 옆을", 50, WHITE, i, c[1]+4)
        said(f, x, 632, "둥둥 떠서 지나간다", 50, WHITE, i, c[1]+4)
    elif i < c[3]:
        u = ramp(i, c[2]+2, 12)
        w, h = 840, 76
        x0, y0 = x-w//2, 410
        keep = f.im.copy()
        f.text(x, 300, "화면 아래의 체력", 48, WHITE)
        frame_box(f, (*kx(PIPS[:2]), *kx(PIPS[2:])), Y, 4, 4)
        cell(f, src, PIPS, (x0, y0, x0+w, y0+h), Y)
        blended(f, keep, u)
        if u > .5:
            traced(f, [kx((PIPS[2], 1050)), (x0, y0+h/2)], 1, Y, 4)
        for k in range(6):
            v = ramp(i, c[2]+22+9*k, 8)
            if v > 0:
                badge(f, x0+(PIP_X[k]-PIPS[0])*w/640, y0+h+52, k+1, Y, round(26*v))
        said(f, x, 660, "여섯 칸", 72, Y, i, c[2]+80)
    elif i < c[4]:
        f.text(1080, 232, "녹화 시각", 26, M, "r")
        for k, (s, name) in enumerate(((30., "0:30"), (60., "1:00"), (90., "1:30"), (120., "2:00"))):
            v = ramp(i, c[3]+4+12*k, 10)
            y0 = 276+92*k
            cell(f, grab("puff", s), PIPS, (1120, y0, 1760, y0+58), GRID, v)
            said(f, 1080, y0+29, name, 38, WHITE, i, c[3]+4+12*k, "r", 10)
        said(f, x, 690, "이 녹화에서 2분 17초 동안", 40, WHITE, i, c[3]+56)
        said(f, x, 762, "한 칸도 줄지 않는다", 54, G, i, c[3]+56)
    else:
        said(f, x, 330, "액션 게임인데", 52, Y, i, c[4]+2)
        said(f, x, 412, "왜 이렇게 안 쓰러질까?", 62, Y, i, c[4]+2)
        said(f, x, 600, "짜릿함을 조금 덜어 내고", 46, WHITE, i, c[5]+4)
        said(f, x, 672, "더 많은 사람을 불러들였다", 52, G, i, c[5]+4)
    return f.im


# ---- 02 · what we will look at -----------------------------------------------------------------------------------------

def s02(grab, i, n):
    c = starts("02")
    f = Frame("오늘 볼 것", DRAWN)
    gy = 630
    grow = ramp(i, c[2]+10, max(30, c[3]-c[2]-40)) if i >= c[2] else 0.
    lvl = mix(.3, .9, grow)
    f.line(110, gy, 1810, gy, GRID, 5)
    if i >= c[2]:                                      # the people who follow
        keep = f.im.copy()
        gone = round(5*grow)
        for q in range(8):
            out = q < gone
            person(f, 160+70*q, gy, .6, "think" if out else gait(i/40+q*.13, 20, 3), 1, DULL if out else BLUE)
        if gone:
            shade(f, (122, gy-176, 160+70*gone-35, gy+4), .58)
        f.text(405, gy+52, "따라오는 사람", 32, M)
        blended(f, keep, ramp(i, c[2]+2, 12))
    px = mix(800, 880, ramp(i, 4, max(30, c[1]-20)))
    person(f, px, gy, .8, gait(i/36, 26, 4) if i < c[1]-16 else "ready", 1, G)
    foe(f, 1130, gy-68, .8, R, i/9)
    ring(f, 1130, gy-70, 100, R, ramp(i, 16, 14), 6)
    said(f, 1130, gy+58, "위험", 46, R, i, 16)
    r = 52+62*grow
    star(f, 1500, gy-100-r*.4, r*ramp(i, 44, 12), Y)
    said(f, 1500, gy+58, "보상", 46, Y, i, 44)
    traced(f, bow((px+60, gy-226), (1450, gy-190-r*.6), 130), ramp(i, 56, 40), Y, 8, True)
    if i >= c[2]:                                      # the level
        keep = f.im.copy()
        f.text(1478, 252, "게임성", 40, Y, "r")
        gauge(f, 1500, 238, 300, 28, lvl, Y, DEEP)
        blended(f, keep, ramp(i, c[2]+2, 12))
    if c[3] <= i:                                      # rules pile up; the newcomers lose the thread
        sheets = 1+round(4*ramp(i, c[3]+6, max(30, c[4]-c[3]-50)))
        for q in range(sheets):
            a, b = 340+16*q, 372-27*q
            f.d.rounded_rectangle((a, b, a+176, b+56), radius=8, fill=NIGHT, outline=M, width=3)
            for k in range(2):
                f.d.line((a+18, b+20+16*k, a+156-30*k, b+20+16*k), fill=FAINT, width=4)
        said(f, 340+16*sheets+232, 396-27*sheets, "규칙", 36, M, i, c[3]+6)
        for q in range(3):
            said(f, 160+70*q, gy-210, "?", 60, R, i, c[3]+30+14*q, "c", 8)
    named(f, i, c[1], c[2], "Game Essence", "게임성", "위험을 무릅쓰고 얻어 내는 짜임")
    names = ("마리오와 커비의 규칙 견주기", "커비의 규칙을 매섭게 바꾸기", "누구를 위한 게임인가")
    for k in range(3):
        u = ramp(i, c[4+k]+4, 12)
        if u <= 0:
            continue
        keep = f.im.copy()
        x0 = 110+590*k
        now = i < c[5+k]
        panel(f, (x0, 748, x0+520, 886), DEEP, G if now else GRID, 5, 20)
        badge(f, x0+260, 784, k+1, Y if now else M, 26)
        f.text(x0+260, 846, names[k], 34, WHITE if now else M)
        blended(f, keep, u)
    return f.im


# ---- 03 · the chance beside the danger -----------------------------------------------------------------------------

def s03(grab, i, n):
    c = starts("03")
    m, t, on = at("03", i)
    f = Frame("위험 곁의 기회", NESBY)
    held = i >= c[3]
    boxed(f, grab(m, JUMP if held else t), NBOX, NES, on and not held)
    x, j = SIDE, c[2]+40
    a, b = nx(MARIO), nx(GOOMBA)
    if i < c[3]:
        said(f, x, 270, "슈퍼 마리오브라더스", 58, Y, i, 6)
        said(f, x, 346, "첫 장면   ·   1-1", 34, M, i, 6)
        said(f, x, 500, "굼바가 걸어온다", 48, WHITE, i, c[1]+4)
        if i >= j:
            ring(f, *nx(HUNDRED), 44, Y, ramp(i, j+2, 10), 6)
            said(f, x, 640, "위에서 밟으면", 46, WHITE, i, j+2)
            said(f, x, 708, "쓰러뜨리고 점수를 얻는다", 50, G, i, j+2)
    elif i < c[4]:
        u = ramp(i, c[3]+4, 12)
        ring(f, *a, 40, WHITE, u, 6)
        ring(f, *b, 40, R, u, 6)
        both(f, a[0]+30, a[1]+46, b[0]-22, b[1]-40, Y, 6, u)
        chip(f, b[0]+150, b[1]-84, "이만큼 가까이", 32, Y, "c", u, .8)
        said(f, x, 420, "밟으려면", 52, WHITE, i, c[3]+4)
        said(f, x, 500, "바로 곁까지 가야 한다", 56, Y, i, c[3]+4)
    elif i < c[5]:                                     # the rule that the recording does not show, drawn by us
        gy = 560
        v = clamp((i-c[4]-10)/max(40, c[5]-c[4]-40))
        panel(f, (930, 250, 1810, 640), NIGHT, GRID, 4, 18)
        f.line(960, gy, 1780, gy, GRID, 5)
        fx = mix(1640, 1380, min(1., v/.55))
        foe(f, fx, gy-40, .46, R, i/8)
        if v < .55:
            person(f, mix(1100, 1300, v/.55), gy, .62, gait(v*3, 26, 4), 1, G)
        else:
            p = min(1., (v-.55)/.3)
            person(f, 1300-30*p, gy, .62, "fall", 1, G, None, "#5a3a22", -78*p)
            burst(f, 1340, gy-90, .42*(1-abs(1-2*min(1., p*1.6))), R, i/6)
            if p >= 1:
                cross(f, 1250, gy-190, 30, R, 10)
        f.text(1370, 292, "우리 그림   ·   자료의 규칙", 26, M)
        said(f, x, 716, "옆에서 닿으면", 46, WHITE, i, c[4]+4)
        said(f, x, 786, "작은 마리오는 쓰러진다", 52, R, i, c[4]+4)
    else:
        u = ramp(i, c[5]+4, 12)
        ring(f, *b, 42, R, u, 6)
        chip(f, b[0]+120, b[1]+10, "위험", 40, R, "c", u, .82)
        traced(f, [(a[0]+16, a[1]+40), (b[0]-6, b[1]-44)], u, G, 8, True)
        chip(f, a[0]-214, a[1]-34, "반격의 기회", 40, G, "c", u, .82)
        said(f, x, 420, "위험 바로 곁에", 52, R, i, c[5]+4)
        said(f, x, 500, "반격의 기회를 두었다", 56, G, i, c[5]+4)
    return f.im


# ---- 04 · platforms with no floor ------------------------------------------------------------------------------------

def s04(grab, i, n):
    c = starts("04")
    m, t, on = at("04", i)
    f = Frame("바닥 없는 발판", NESBY)
    boxed(f, grab(m, t), NBOX, NES, on)
    x = SIDE
    said(f, x, 270, "뒤로 갈수록", 46, WHITE, i, 6)
    said(f, x, 340, "더 매서워진다", 56, Y, i, 6)
    if i >= c[1]:
        u = ramp(i, c[1]+4, 12)
        y = NBOX[3]-26
        for q in range(12):
            a = NBOX[0]+24+62*q
            if u*12 > q:
                f.d.line((a, y, a+38, y), fill=R, width=7)
        chip(f, (NBOX[0]+NBOX[2])/2, y-52, "바닥 없음", 44, R, "c", u, .84)
    if i >= c[2]:
        said(f, x, 500, "화면 아래로 떨어지면", 46, WHITE, i, c[2]+4)
        said(f, x, 572, "커진 마리오도 한 번에 잃는다", 50, R, i, c[2]+4)
        said(f, x, 640, "자료의 규칙   ·   이 녹화에는 떨어지는 장면이 없다", 26, M, i, c[2]+4)
    if i >= c[3]:
        said(f, x-170, 780, "재미있다", 54, G, i, c[3]+4)
        said(f, x+170, 780, "처음에는 어렵다", 54, R, i, c[3]+16)
    return f.im


# ---- 05 · drawing the enemy in from a distance -------------------------------------------------------------------------

def s05(grab, i, n):
    c = starts("05")
    m, t, on = at("05", i)
    f = Frame("떨어져서 빨아들이기", PUFF)
    boxed(f, grab(m, t), KBOX, None, on)
    x, j = COL, c[1]+90
    said(f, x, 250, "별의 커비", 64, Y, i, 6)
    if i < c[3]:
        if i >= j:
            u = ramp(i, j+2, 10)
            a, b = kx(FOE_AT), kx(KIRBY_AT)
            ring(f, *a, 44, R, u, 6)
            both(f, a[0]+22, a[1]+36, b[0]-10, b[1]-30, G, 6, u)
            chip(f, a[0]-10, a[1]-86, "몸 하나쯤 떨어진 자리", 30, G, "c", u, .82)
            said(f, x, 390, "닿기 전에", 48, WHITE, i, j+2)
            said(f, x, 462, "떨어진 곳에서 빨아들인다", 52, G, i, j+2)
        said(f, x, 610, "위험이 아직 작을 때", 46, WHITE, i, c[2]+4)
        said(f, x, 682, "먼저 손을 쓴다", 54, Y, i, c[2]+4)
    else:
        said(f, x, 390, "머금은 적은", 48, WHITE, i, c[3]+4)
        said(f, x, 462, "별로 바꿔 뱉는다", 54, Y, i, c[3]+4)
        if i >= c[4]:
            u = ramp(i, c[4]+4, 14)
            a, b = kx(BURST_AT), kx(KIRBY_THEN)
            reach = KK*((FOE_AT[0]-KIRBY_AT[0])**2+(FOE_AT[1]-KIRBY_AT[1])**2)**.5
            traced(f, [(b[0]-34, a[1]), (a[0]+26, a[1])], u, Y, 8, True)
            chip(f, (a[0]+b[0])/2, a[1]-50, "별이 날아간 거리", 30, Y, "c", u, .82)
            traced(f, [(b[0]-40, b[1]-52), (b[0]-40-reach, b[1]-52)], u, G, 8, True)
            chip(f, b[0]-40-reach-112, b[1]-52, "빨아들인 거리", 30, G, "c", u, .82)
            said(f, x, 610, "별은 훨씬 멀리 간다", 54, Y, i, c[4]+4)
            said(f, x, 682, "이 장면의 화면에서 읽은 길이", 28, M, i, c[4]+4)
    return f.im


# ---- 06 · only one bar goes ------------------------------------------------------------------------------------------------

def s06(grab, i, n):
    c = starts("06")
    m, t, on = at("06", i)
    src = grab(m, t)
    f = Frame("한 칸만 줄어든다", PUFF)
    boxed(f, src, KBOX, None, on)
    x, j = COL, c[2]-18
    w, h = 840, 76
    x0, y0 = x-w//2, 330
    lost = t >= HIT
    f.text(x, 262, "체력", 44, M)
    frame_box(f, (*kx(PIPS[:2]), *kx(PIPS[2:])), R if lost else Y, 4, 4)
    cell(f, src, PIPS, (x0, y0, x0+w, y0+h), R if lost else Y)
    if lost:
        ring(f, x0+(PIP_X[5]-PIPS[0])*w/640, y0+h/2, 50, R, ramp(i, j+2, 10), 7)
        said(f, x, 500, "여섯 칸에서 한 칸만", 54, R, i, j+4)
    said(f, x, 620, "그대로 계속 간다", 50, G, i, c[2]+50)
    said(f, x, 770, "여섯 칸   =   실수 몇 번의 여유", 46, Y, i, c[3]+4)
    return f.im


# ---- 07 · flying over ------------------------------------------------------------------------------------------------------

def s07(grab, i, n):
    c = starts("07")
    m, t, on = at("07", i)
    f = Frame("날아서 넘는다", PUFF)
    boxed(f, grab(m, t), KBOX, None, on)
    x = COL
    if i < c[2]:
        said(f, x, 320, "날 수 있다", 72, Y, i, 6)
        said(f, x, 500, "숨을 들이마시면", 48, WHITE, i, c[1]+4)
        said(f, x, 572, "얼마든지 떠 있다", 54, G, i, c[1]+4)
        return f.im
    gy, pit = 580, (1290, 1500)                        # the pit that the recording does not show, drawn by us
    panel(f, (930, 250, 1810, 670), NIGHT, GRID, 4, 18)
    floor(f, 956, 1784, gy, (pit,), GRID, 34)
    f.text(1370, 292, "우리 그림   ·   이 녹화에는 구멍이 나오지 않는다", 26, M)
    if i < c[3]:
        v = clamp((i-c[2]-8)/max(40, c[3]-c[2]-30))
        p = min(1., v/.5)
        bx = mix(1050, 1395, p)
        drop = 0 if v < .5 else 200*min(1., (v-.5)/.3)**2
        if drop < 120:
            blob(f, bx, gy+drop, .95, 0, "#bcc9d1", 1)
            f.d.rectangle((pit[0], gy+34, pit[1], 666), fill=NIGHT)
        if v > .62:
            cross(f, 1395, gy-90, 40, R, 12)
        said(f, x, 740, "구멍에 빠지면 잃는다", 50, R, i, c[2]+4)
        said(f, x, 806, "마리오와 같다", 36, M, i, c[2]+4)
    else:
        v = clamp((i-c[3]-6)/max(40, n-c[3]-30))
        p = min(1., v/.8)
        bx = mix(1050, 1660, p)
        arc = lambda q: 170*sin(pi*min(1., q*1.1))**.6 if q < .91 else 0
        lift = arc(p)
        traced(f, [(1050+610*q/20, gy-84-arc(q/20)) for q in range(19)], p, G, 5)
        blob(f, bx, gy-lift+5*sin(i/9)*(lift > 0), .95 if lift < 6 else 1.15, 0, "#bcc9d1", 1)
        if v > .82:
            tick(f, 1720, gy-190, 36, G, 12)
        said(f, x, 740, "날아서 넘으니", 46, WHITE, i, c[3]+4)
        said(f, x, 808, "빠질 일이 드물다", 54, G, i, c[3]+4)
    return f.im


# ---- 08 · the two games side by side -------------------------------------------------------------------------------------

ROWS, COLX, ROW = (222, 416, 610), (700, 1390), 186    # the tops of the three rows, the middles of the columns, a row's height


def a_stomp(f, x, gy, v, i):
    f.line(x-270, gy, x+230, gy, GRID, 4)
    fx = x+90
    if v < .45:
        foe(f, fx, gy-27, .32, R, i/9)
        person(f, mix(x-210, x-10, v/.45), gy, .38, gait(v*5, 26, 4), 1, G)
    elif v < .72:
        p = (v-.45)/.27
        foe(f, fx, gy-27, .32, R, 0)
        person(f, mix(x-10, fx, p), mix(gy, gy-46, p)-24*sin(pi*p), .38, "ready", 1, G)
    else:
        f.d.ellipse((fx-34, gy-14, fx+34, gy), fill=R)
        person(f, fx, gy-14, .38, "cheer", 1, G)
        star(f, fx+92, gy-92, 24*min(1., (v-.72)/.1), Y)


def a_inhale(f, x, gy, v, i):
    f.line(x-270, gy, x+230, gy, GRID, 4)
    bx, far = x-170, x+170
    if v < .35:
        foe(f, far, gy-27, .32, R, i/9)
        blob(f, bx, gy, .62, 0, "#bcc9d1", 1)
        both(f, bx+62, gy+18, far-30, gy+18, G, 4)
    elif v < .75:
        p = ((v-.35)/.4)**2
        fx = mix(far, bx+56, p)
        for q in range(3):
            a = mix(bx+70, fx-36, (q+(i/7) % 1)/3)
            f.d.line((a, gy-40+12*(q-1), a+28, gy-40+12*(q-1)), fill=G, width=4)
        foe(f, fx, gy-27-10*p, mix(.32, .16, p), R, 0)
        blob(f, bx, gy, .62, -.3, "#bcc9d1", 1)
    else:
        blob(f, bx, gy, .74, .25, "#bcc9d1", 1)


def a_touch(f, x, gy, v, i):
    f.line(x-270, gy, x+230, gy, GRID, 4)
    px = x-60
    if v < .5:
        foe(f, mix(x+200, px+60, v/.5), gy-27, .32, R, i/8)
        person(f, px, gy, .38, "stand", 1, G)
    else:
        p = min(1., (v-.5)/.3)
        foe(f, px+60+30*p, gy-27, .32, R, 0)
        person(f, px-20*p, gy, .38, "fall", 1, G, None, "#5a3a22", -80*p)
        if p >= 1:
            cross(f, px-110, gy-84, 24, R, 9)


def a_bar(f, x, gy, v, i):
    f.line(x-270, gy, x+230, gy, GRID, 4)
    bx = x-150
    hit = v >= .5
    fx = mix(x+200, bx+84, v/.5) if not hit else bx+84+90*min(1., (v-.5)/.25)
    foe(f, fx, gy-27, .32, R, i/8 if not hit else 0)
    blob(f, bx-8*sin(pi*min(1., (v-.5)/.2)) if hit else bx, gy, .62, .2 if hit and v < .62 else 0, "#bcc9d1", 1)
    pips(f, x+20, gy-136, 5 if hit else 6, 6, 28, 8, Y)
    if hit:
        a = x+20+5*36
        f.d.rounded_rectangle((a-4, gy-140, a+32, gy-104), radius=9, outline=R, width=4)


def a_jump(f, x, gy, v, i):
    floor(f, x-270, x+230, gy, ((x-30, x+76),), GRID, 18)
    if v < .35:
        person(f, mix(x-230, x-56, v/.35), gy, .38, gait(v*6, 30, 6), 1, G)
    elif v < .75:
        p = (v-.35)/.4
        person(f, mix(x-56, x+110, p), gy-40*sin(pi*p), .38, "ready", 1, G)
    else:
        person(f, x+110+30*min(1., (v-.75)/.2), gy, .38, "stand", 1, G)


def a_float(f, x, gy, v, i):
    floor(f, x-270, x+230, gy, ((x-30, x+76),), GRID, 18)
    p = clamp((v-.15)/.75)
    lift = 62*sin(pi*p)**.5 if 0 < p < 1 else 0
    blob(f, mix(x-200, x+150, p), gy-lift+4*sin(i/9)*(lift > 0), .7 if lift > 4 else .58, 0, "#bcc9d1", 1)


ACTS = ((a_stomp, a_inhale), (a_touch, a_bar), (a_jump, a_float))
TOLD = (("곁에서 밟는다", "떨어져서 빨아들인다"), ("쓰러진다", "한 칸만 잃는다"), ("뛰어야 한다", "날아서 넘는다"))
RISK = ((.86, .3), (.92, .22), (.8, .18))


def s08(grab, i, n):
    c = starts("08")
    f = Frame("두 게임을 나란히", "우리 그림   ·   규칙만 옮김   ·   통계 아님")
    said(f, COLX[0], 190, "슈퍼 마리오브라더스", 36, WHITE, i, 6)
    said(f, COLX[1], 190, "별의 커비", 36, WHITE, i, 6)
    names = ("적을 만나면", "닿았을 때", "구멍 앞에서")
    for k in range(3):
        boxes = [(COLX[s]-300, ROWS[k], COLX[s]+300, ROWS[k]+ROW) for s in (0, 1)]
        if i < c[k+1]:
            for box in boxes:
                dashed(f, box, GRID, 4)
            f.text(230, ROWS[k]+ROW/2, names[k], 36, FAINT)
            continue
        keep = f.im.copy()
        now = i < c[k+2]
        v = clamp((i-c[k+1]-10)/max(40, c[k+2]-c[k+1]-36))
        f.text(230, ROWS[k]+ROW/2, names[k], 36, Y if now else WHITE)
        for s in (0, 1):
            panel(f, boxes[s], DEEP, (R, G)[s] if now else GRID, 4, 18)
            ACTS[k][s](f, COLX[s], ROWS[k]+ROW-28, v, i)
            f.text(COLX[s]-280, ROWS[k]+28, TOLD[k][s], 28, (R, G)[s] if now else M, "l")
            if i >= c[4]:                              # how much risk this cell carries
                x1, y0, y1 = boxes[s][2]-34, ROWS[k]+28, ROWS[k]+ROW-28
                h = (y1-y0)*RISK[k][s]*ramp(i, c[4]+6+8*k, 14)
                f.d.rounded_rectangle((x1-12, y0, x1+12, y1), radius=8, fill=NIGHT, outline=GRID, width=2)
                if h > 6:
                    f.d.rounded_rectangle((x1-12, y1-h, x1+12, y1), radius=8, fill=(R, G)[s])
        blended(f, keep, ramp(i, c[k+1]+2, 12))
    if i >= c[4]:
        for s in (0, 1):
            said(f, COLX[s]+266, 196, "위험", 28, (R, G)[s], i, c[4]+4)
    if i >= c[5]:
        keep = f.im.copy()
        f.text(230, 848, "끝까지 가는 사람", 30, WHITE)
        for s in (0, 1):
            crowd(f, COLX[s]-240, 884, 9, (3, 8)[s], .24, 60, G if s else "#e9b872")
        blended(f, keep, ramp(i, c[5]+4, 14))
    return f.im


# ---- 09 · making the rules harsher, one at a time ----------------------------------------------------------------------

def s09(grab, i, n):
    c = starts("09")
    f = Frame("규칙을 매섭게", DRAWN)
    gy, pit = 590, (860, 1010)
    k = max(q for q in range(7) if i >= c[q])
    v = (i-c[k])/max(1, c[k+1]-c[k])
    # the four rules: 1 is the gentle setting, 0 the harsh one
    reach = 1-ramp(i, c[1]+6, round(.3*(c[2]-c[1])))
    bars = 1-ramp(i, c[2]+6, round(.25*(c[3]-c[2])))
    wings = 1-ramp(i, c[3]+6, round(.22*(c[4]-c[3])))
    grip = 1-ramp(i, c[4]+6, round(.22*(c[5]-c[4])))
    far = mix(150, 420, reach)
    panel(f, (86, 196, 1180, 716), NIGHT, GRID, 4, 18)
    floor(f, 110, 1160, gy, (pit,), GRID, 34)
    bx, squash, size, look, won, lost = 240, 0., 1., 1, 0., False
    if k <= 2:                                         # an enemy walks up
        mouth = bx+64
        f.d.polygon([(mouth, gy-46), (mouth+far, gy-112), (mouth+far, gy-4)], fill=tint(G, NIGHT, .78))
        f.text(mouth+far/2, gy+70, "빨아들이는 거리", 30, M)
        if k == 0:
            foe(f, 790+30*sin(i/30), gy-46, .55, R, i/9)
        elif k == 1:
            edge = mouth+far+44
            if v < .34:
                foe(f, 790, gy-46, .55, R, i/9)
            elif v < .68:
                foe(f, mix(790, edge, (v-.34)/.34), gy-46, .55, R, i/8)
            elif v < .8:
                p = (v-.68)/.12
                foe(f, mix(edge, mouth+14, p*p), gy-46-8*p, mix(.55, .26, p), R, 0)
                squash = -.3
            else:
                size, squash, won = 1.14, .25, min(1., (v-.8)/.08)
            if .56 < v < .8:
                both(f, bx+78, gy-168, mouth+far, gy-168, Y, 5)
                chip(f, (bx+78+mouth+far)/2, gy-216, "바짝", 36, Y, "c", 1., .8)
        else:
            if v < .3:
                foe(f, 790, gy-46, .55, R, i/9)
            elif v < .6:
                foe(f, mix(790, bx+116, (v-.3)/.3), gy-46, .55, R, i/5)
            else:
                p = min(1., (v-.6)/.15)
                foe(f, bx+116+70*p, gy-46, .55, R, 0)
                burst(f, bx+92, gy-70, .6*(1-abs(1-2*p)), R, i/6)
                squash, lost = p, True
    elif k == 3:                                       # the pit without flight
        if wings > 0:
            pts = [(580+520*q/24, gy-100-250*sin(pi*q/24)) for q in range(25)]
            for a, b in zip(pts[::2], pts[1::2]):
                f.d.line((*a, *b), fill=tint(NIGHT, G, .7*wings), width=5)
        if v < .28:
            bx = 580
        elif v < .46:
            bx = mix(580, 770, (v-.28)/.18)
        elif v < .8:
            p = (v-.46)/.34
            blob(f, mix(770, 1085, p), gy-150*sin(pi*p), 1., -.2, "#bcc9d1", 1)
            size = 0
        else:
            bx, won = 1085, min(1., (v-.8)/.08)
            both(f, pit[1], gy+62, 1085, gy+62, Y, 5)
    else:                                              # stopping at the edge with a body that slides
        if k == 4:
            if v < .26:
                bx = 420
            elif v < .5:
                bx = mix(420, 650, (v-.26)/.24)
            elif v < .84:
                p = (v-.5)/.34
                bx = mix(650, 780, 1-(1-p)**2.4)
                for q in range(3):
                    f.d.line((bx-104-28*q, gy-10, bx-84-28*q, gy-10), fill=M, width=5)
            else:
                bx, won = 780, min(1., (v-.84)/.08)
            if v >= .4:
                f.d.line((650, gy-196, 650, gy-120), fill=FAINT, width=4)
                chip(f, 650, gy-224, "멈추려던 자리", 28, M, "c", 1., .8)
            if v >= .84:
                both(f, 780+74, gy+62, pit[0], gy+62, Y, 5, 0.)
        else:
            bx, won = 780, 1.
    if size:
        blob(f, bx, gy, size, squash, "#bcc9d1", look)
    if lost and squash >= 1:
        cross(f, bx, gy-190, 40, R, 12)
        chip(f, bx+250, gy-190, "한 번에 끝", 40, R, "c", 1., .8)
    lvl = .16+.2*(4-reach-bars-wings-grip)
    if won > 0:
        star(f, bx+6, gy-200-22*lvl, (24+50*lvl)*won, Y)
    # the four controls
    rows = (("빨아들이는 거리", reach), ("체력", bars), ("비행", wings), ("미끄러짐", 1-grip))
    for q, (name, val) in enumerate(rows):
        y = 262+122*q
        changed = (val < 1) if q != 3 else (val > 0)
        f.text(1240, y, name, 34, Y if k == q+1 else WHITE if changed else M, "l")
        if q == 0:
            knob(f, 1322, 1740, y+58, val, G if val > .5 else R, "짧게", "길게", 26)
        elif q == 1:
            pips(f, 1240, y+38, 1+round(5*val), 6, 40, 12, Y)
        else:
            on = val
            switch(f, 1284, y+58, on, G if q == 2 else R)
            f.text(1350, y+56, ("켜짐" if on > .5 else "꺼짐"), 30, WHITE if on > .5 else M, "l")
    # how much game essence there is now
    f.text(262, 780, "게임성", 44, Y, "r")
    gauge(f, 290, 765, 740, 32, lvl, Y, DEEP)
    star(f, 1090, 780, 16+30*lvl, Y)
    if k == 5:
        said(f, 633, 250, "아슬아슬하게 해냈을 때의 기쁨이 커진다", 40, Y, i, c[5]+4)
    if k == 6:
        frame_box(f, (278, 753, 1042, 809), Y, 4, 20)
        said(f, 660, 852, "게임성이 올라갔다", 46, Y, i, c[6]+2)
    elif k >= 1:
        said(f, 660, 852, "규칙 하나를 바꿀 때마다 한 칸씩", 32, M, i, c[1]+30)
    return f.im


# ---- 10 · two walkers at the edge ------------------------------------------------------------------------------------------

def ex(p):
    return EBOX[0]+(p[0]-STRIP[0])*EK, EBOX[1]+(p[1]-STRIP[1])*EK


def s10(grab, i, n):
    c = starts("10")
    m, t, on = at("10", i)
    f = Frame("발판 끝의 두 사람", OURS)
    pic(f, grab(m, t), EBOX[0], EBOX[1], EBOX[2]-EBOX[0], EBOX[3]-EBOX[1], STRIP)
    frame_box(f, EBOX, GRID, 5, 6)
    chip(f, EBOX[2]-12, EBOX[1]+26, "1배속" if on else "정지 화면", 25, WHITE, "r", 1., .62)
    left, right = ex((489, 0))[0], ex((1281, 0))[0]
    if i < c[1]:
        said(f, 960, 196, "게임이 대신 해 주던 일을 플레이어에게 맡기면?", 40, WHITE, i, 4)
    elif i < c[2]:
        said(f, 960, 196, "같은 빠르기   ·   같은 출발", 42, WHITE, i, c[1]+4)
    else:
        said(f, left, 196, "끝에서 게임이 세워 준다", 42, G, i, c[2]+4)
        said(f, right, 196, "그대로 둔다", 42, R, i, c[3]-20)
    if i >= c[4]:
        u = ramp(i, c[4]+4, 12)
        a, b = ex((1514, 545))
        ring(f, a, b, 38, Y, u, 6)
        chip(f, a-150, b-120, "끝을 보고 멈추는 것은 플레이어의 몫", 32, Y, "c", u, .84)
    if i >= c[5]:
        said(f, 960, 862, "해낼 거리가 생긴다   ·   떨어지는 사람도 생긴다", 42, Y, i, c[5]+4)
    return f.im


# ---- 11 · the two pull against each other ----------------------------------------------------------------------------

CAN = (200, 420, 260, 330, 230, 380, 290, 440, 210, 350, 250, 310)   # how high each of the twelve can get over, drawing only


def s11(grab, i, n):
    c = starts("11")
    f = Frame("서로 당기는 둘", MODEL)
    gy = 720
    lvl = mix(.12, .45, ramp(i, 10, max(40, c[1]-30)))
    if i >= c[1]:
        lvl = mix(.45, .8, ramp(i, c[1]+6, max(40, c[2]-c[1]-30)))
    if i >= c[3]:
        p = clamp((i-c[3]-6)/max(40, c[4]-c[3]-20))
        lvl = .8-.55*sin(pi*p)
    h = .92*(150+300*lvl)
    passed = 0
    f.line(110, gy, 1810, gy, GRID, 5)
    for q, can in enumerate(CAN):
        x, can = 340+124*q, .92*can
        ok = can >= h
        passed += ok
        f.d.line((x, gy-140, x, gy-can), fill=tint(NIGHT, G if ok else R, .55), width=3)
        f.d.line((x-24, gy-can, x+24, gy-can), fill=G if ok else tint(NIGHT, R, .8), width=6)
        person(f, x, gy, .5, "cheer" if ok else "think", 1, G if ok else DULL)
        if ok:
            star(f, x, gy-can-30-18*lvl, 12+22*lvl, Y)
    f.d.line((120, gy-h, 1800, gy-h), fill=R, width=8)
    chip(f, 122, gy-h-34, "넘어야 할 높이", 30, R, "l", 1., .82)
    chip(f, 122, gy-h+36, "=   위험", 30, R, "l", 1., .82)
    if i < c[2]:
        said(f, 1560, 196, "해냈을 때의 보상", 30, Y, i, 20, "r")
        star(f, 1600, 194, 12+22*lvl, Y)
    if i >= c[2]:
        keep = f.im.copy()
        f.text(382, 800, "대중성", 42, G, "r")
        gauge(f, 410, 785, 520, 30, passed/12, G, DEEP)
        blended(f, keep, ramp(i, c[2]+2, 12))
    if i >= c[3]:
        keep = f.im.copy()
        f.text(382, 858, "게임성", 42, Y, "r")
        gauge(f, 410, 843, 520, 30, lvl, Y, DEEP)
        blended(f, keep, ramp(i, c[3]+2, 12))
    else:
        said(f, 1700, 800, "넘지 못한 사람은 멈춰 선다", 32, M, i, c[1]+10, "r")
    if i >= c[4]:
        u = ramp(i, c[4]+4, 12)
        traced(f, [(1010, 868), (1010, 816)], u, Y, 8, True)
        traced(f, [(1080, 790), (1080, 842)], u, G, 8, True)
        said(f, 1420, 829, "둘은 서로 당긴다", 50, WHITE, i, c[4]+4)
    named(f, i, c[2], c[3], "Broad Appeal", "대중성", "얼마나 많은 사람이 즐길 수 있는가", 1834, "r")
    return f.im


# ---- 12 · a game that sets the risk high ---------------------------------------------------------------------------------

def s12(grab, i, n):
    c = starts("12")
    m, t, on = at("12", i)
    src = grab(m, t)
    f = full(src, CUP, QUIET if on else STILL)
    if c[1] <= i < c[3]:
        chip(f, 960, 170, "컵헤드", 76, Y, "c", ramp(i, c[1]+2, 10), .84)
        if i >= c[2]:
            chip(f, 960, 268, "피하면서 쏜다", 40, WHITE, "c", ramp(i, c[2]+4, 10), .84)
    if c[3] <= i < c[6]:
        u = ramp(i, c[3]+2, 12)
        left = 3 if i < c[5] and t < TWO else 2 if i < c[5] or t < ONE else 1
        tone = (R, R, Y, Y)[left] if left > 1 else R
        tone = Y if left == 3 else R
        cell(f, src, HP, (60, 560, 390, 837), tone, u)
        frame_box(f, (HP[0]-6, HP[1]-6, HP[2]+6, HP[3]+6), tone, 5, 8)
        if u > .5:
            traced(f, [(130, 837), (100, 924)], 1, tone, 5)
        chip(f, 225, 512, "체력   " + ("", "하나", "둘", "셋")[left], 46, tone, "c", u, .84)
    if c[6] <= i:
        chip(f, 960, 170, "어렵기로 이름난 게임", 56, WHITE, "c", ramp(i, c[6]+2, 10), .84)
        if i >= c[7]:
            chip(f, 960, 270, "한 번이 무겁다   →   넘었을 때의 기쁨이 크다", 44, G, "c", ramp(i, c[7]+4, 12), .84)
    return f.im


# ---- 13 · the side Kirby chose ---------------------------------------------------------------------------------------------

def s13(grab, i, n):
    c = starts("13")
    m, t, on = at("13", i)
    f = Frame("커비가 고른 쪽", PUFF)
    boxed(f, grab(m, t), KBOX, None, on)
    x = COL
    said(f, x, 262, "위험을 낮게 잡은 쪽", 54, Y, i, 6)
    said(f, x, 360, "아슬아슬한 맛은 덜하다", 44, M, i, c[1]+4)
    if i >= c[2]:
        keep = f.im.copy()
        lit = ((i-c[2])//42) % 3 if i < c[3] else 3
        for q, name in enumerate(("빨아들이기", "머금기", "별로 뱉기")):
            a = x-292+292*q
            on_ = lit in (q, 3)
            f.d.rounded_rectangle((a-126, 470, a+126, 556), radius=18, fill=tint(DEEP, G, .28) if on_ else DEEP,
                                  outline=G if on_ else GRID, width=4)
            f.text(a, 511, name, 36, WHITE if on_ else M)
            if q:
                traced(f, [(a-160, 513), (a-134, 513)], 1, M, 6, True)
        f.text(x, 620, "움직임만으로 즐겁다", 50, G)
        blended(f, keep, ramp(i, c[2]+2, 12))
    said(f, x, 750, "보스가 미는 상자도", 44, WHITE, i, c[3]+4)
    said(f, x, 818, "빨아들여 별로 돌려준다", 50, Y, i, c[3]+4)
    return f.im


# ---- 14 · a different height for each person -----------------------------------------------------------------------------

def s14(grab, i, n):
    c = starts("14")
    f = Frame("사람마다 다른 높이", MODEL)
    gy, pit = 640, (900, 1100)
    e = 0. if i < c[3] else ramp(i, c[3]+4, max(40, c[4]-c[3]-30))      # 0 is used to it, 1 is new to it
    floor(f, 330, 1590, gy, (pit,), GRID, 30)
    f.d.rectangle((pit[0], gy+30, pit[1], gy+60), fill=NIGHT)
    person(f, 720, gy, .8, "think" if e > .5 else "ready", 1, tint(G, BLUE, e))
    said(f, 1000, gy+96, "같은 구멍", 34, M, i, 8)
    if i >= c[1]:
        said(f, 1000, 204, "어렵다는 느낌", 50, WHITE, i, c[1]+4)
    if i >= c[2]:
        u = ramp(i, c[2]+4, 12)
        h = mix(54, 312, e)
        tone = tint(G, R, e)
        keep = f.im.copy()
        f.d.rectangle((pit[0], gy-h, pit[1], gy), fill=tint(NIGHT, tone, .3))
        dashed(f, (pit[0], gy-h, pit[1], gy), tone, 5, 22)
        f.text(1000, gy-h-40, "낮은 턱" if e < .5 else "높은 벽", 44, tone)
        blended(f, keep, u)
        knob(f, 560, 1360, 772, e, tone, "익숙한 사람", "처음 하는 사람", 32)
        said(f, 960, 824, "익숙함 하나만 바꾼다   ·   구멍은 그대로", 30, M, i, c[2]+4)
    if i >= c[4]:                                      # the maker stands at the end that is used to it
        u = ramp(i, c[4]+4, 14)
        keep = f.im.copy()
        f.d.rounded_rectangle((150, gy-96, 420, gy-80), radius=6, fill=M)
        f.d.rectangle((170, gy-80, 184, gy), fill=FAINT)
        f.d.rectangle((386, gy-80, 400, gy), fill=FAINT)
        f.d.rounded_rectangle((300, gy-196, 410, gy-116), radius=8, fill=DEEP, outline=M, width=5)
        f.d.rectangle((350, gy-116, 360, gy-96), fill=M)
        person(f, 230, gy, .8, "point", 1, Y)
        f.text(285, gy+58, "만드는 사람", 40, Y)
        f.d.rectangle((pit[0]+20, gy-54, pit[1]-20, gy), fill=tint(NIGHT, G, .5), outline=G, width=4)
        traced(f, [(300, gy-232), (pit[0]+16, gy-58)], 1, G, 4)
        chip(f, 560, gy-300, "익숙한 눈에는 낮은 턱만 보인다", 34, G, "c", 1., .8)
        blended(f, keep, u)
    return f.im


# ---- 15 · the answer that fits the goal ----------------------------------------------------------------------------------

def s15(grab, i, n):
    c = starts("15")
    m, t, on = at("15", i)
    f = Frame("목표에 맞는 답", PUFF)
    boxed(f, grab(m, t), KBOX, None, on)
    x = COL
    keep = f.im.copy()
    panel(f, (950, 196, 1814, 420), DEEP, Y if i < c[1] else GRID, 4, 20)
    f.text(x, 240, "자료에 적힌 제작 의도", 30, M)
    f.text(x, 308, "액션 게임이 처음인 사람도", 46, WHITE)
    f.text(x, 374, "쉽게 즐기도록", 54, Y)
    blended(f, keep, ramp(i, 6, 12))
    said(f, x, 490, "낮은 위험   =   목표에 맞는 답", 48, G, i, c[1]+4)
    if i >= c[2]:
        keep = f.im.copy()
        panel(f, (950, 560, 1814, 716), DEEP, Y if i < c[3] else GRID, 4, 20)
        f.text(x, 612, "끝낸 뒤에 열리는 더 어려운 판", 42, WHITE)
        f.text(x, 672, "엑스트라 게임   ·   자료", 30, M)
        blended(f, keep, ramp(i, c[2]+4, 12))
    if i >= c[3]:
        keep = f.im.copy()
        person(f, 1040, 884, .5, "think", 1, BLUE)
        f.text(1090, 760, "?", 48, R)
        f.text(1450, 810, "그런 커비조차 벅찬 사람도 있다", 40, R)
        blended(f, keep, ramp(i, c[3]+4, 12))
    return f.im


# ---- 16 · asking for even less ---------------------------------------------------------------------------------------------

def s16(grab, i, n):
    c = starts("16")
    m, t, on = at("16", i)
    f = full(grab(m, t), VSBY, QUIET if on else STILL)
    if c[1] <= i < c[2]:
        chip(f, 960, 200, "뱀파이어 서바이버즈", 72, Y, "c", ramp(i, c[1]+2, 10), .84)
    elif c[2] <= i < c[3]:
        u = ramp(i, c[2]+4, 12)
        ring(f, *HERO, 74, G, u, 7)
        for s in (-1, 1):
            traced(f, [(HERO[0]+s*90, HERO[1]-70), (HERO[0]+s*250, HERO[1]-70)], u, Y, 7, True)
        chip(f, 960, HERO[1]-150, "공격은 저절로", 46, Y, "c", u, .84)
        chip(f, 960, HERO[1]+140, "플레이어는 움직이기만", 46, G, "c", u, .84)
    elif c[3] <= i < c[4]:
        chip(f, 960, 190, "겨누기   ·   쏘기를 덜어 냈다   →   낮은 문턱", 50, WHITE, "c", ramp(i, c[3]+4, 12), .84)
        chip(f, 960, 270, "우리 풀이", 28, M, "c", ramp(i, c[3]+4, 12), .8)
    elif i >= c[4]:
        chip(f, 960, 190, "아주 간단한 게임만 해 온 사람들", 50, WHITE, "c", ramp(i, c[4]+4, 12), .84)
        chip(f, 960, 282, "아직 빈자리가 있을지도 모른다", 54, Y, "c", ramp(i, c[4]+60, 12), .84)
        chip(f, 960, 362, "추측", 28, M, "c", ramp(i, c[4]+60, 12), .8)
    return f.im


# ---- 17 · who the game is for ------------------------------------------------------------------------------------------------

def s17(grab, i, n):
    c = starts("17")
    f = Frame("누구를 위한 게임인가", "우리 그림   ·   난이도 순위 아님")
    said(f, 960, 204, "누가 하는 게임인가?", 58, Y, i, 4)
    u = .5                                             # where the risk is set: 0 low, 1 high
    if i >= c[1]:
        u = mix(.5, .08, ramp(i, c[1]+6, 30))
    if i >= c[2]:
        u = mix(.08, .92, ramp(i, c[2]+6, 36))
    if i >= c[3]:
        u = mix(.92, .5, ramp(i, c[3]+6, 30))
    low, high = clamp(1.16-1.4*u), clamp(1.4*u-.24)
    for box, key, sec, lit, name, edge in (((150, 262, 550, 622), "puff", 45., low, "별의 커비", G),
                                           ((1130, 262, 1770, 622), "cup", 12., high, "컵헤드", R)):
        f.im.paste(dimmed(grab(key, sec).resize((box[2]-box[0], box[3]-box[1]), Image.Resampling.BILINEAR), mix(.3, 1., lit)),
                   box[:2])
        frame_box(f, box, edge if lit > .7 else GRID, 6, 6)
        chip(f, box[0]+12, box[1]+26, name+"   ·   정지 화면", 25, WHITE, "l", 1., .62)
    gy = 600
    person(f, 700, gy, .7, "cheer" if low > .8 else "think", 1, BLUE)
    person(f, 985, gy, .7, "cheer" if high > .8 else "ready", -1, "#e9b872")
    f.text(700, 644, "처음 하는 사람", 28, WHITE if low > .8 else M)
    f.text(985, 644, "매서운 맛을 찾는 사람", 28, WHITE if high > .8 else M)
    knob(f, 430, 1490, 716, u, tint(G, R, u), "위험 낮게", "위험 높게", 30)
    if i >= c[3]:
        said(f, 960, 790, "옳은 쪽은 없다", 44, WHITE, i, c[3]+6)
    if i >= c[4]:
        for x, gain, loss in ((350, "더 많은 사람", "아슬아슬한 맛"), (1450, "넘었을 때의 기쁨", "함께할 사람")):
            said(f, x, 790, "얻는 것   "+gain, 34, G, i, c[4]+4)
            said(f, x, 846, "잃는 것   "+loss, 34, R, i, c[4]+20)
    return f.im


# ---- 18 · three questions for our own game -------------------------------------------------------------------------------

def s18(grab, i, n):
    c = starts("18")
    f = Frame("내 게임에 묻기", DRAWN)
    gy = 560
    k = max(q for q in range(5) if i >= c[q])
    v = (i-c[k])/max(1, c[k+1]-c[k])
    asked = ("처음 잡는 사람은 누구인가", "첫 판에서 무엇에 쓰러지는가", "위험을 낮추면 어떤 재미가 사라지는가")
    for q in range(3):
        y = 290+130*q
        if i < c[q+1]:
            dashed(f, (110, y-48, 830, y+48), GRID, 4)
            f.text(160, y, str(q+1), 44, GRID)
            continue
        keep = f.im.copy()
        now = k == q+1
        panel(f, (110, y-48, 830, y+48), DEEP, Y if now else GRID, 4, 18)
        badge(f, 162, y, q+1, Y if now else M, 26)
        f.text(206, y-2, asked[q], 34, WHITE if now or k == 4 else M, "l")
        if k == 4:
            tick(f, 790, y, 18, G, 8, ramp(i, c[4]+6+10*q, 10))
        blended(f, keep, ramp(i, c[q+1]+2, 12))
    f.line(900, gy, 1810, gy, GRID, 5)
    small = ramp(i, c[3]+8, 30) if k >= 3 else 0.
    px, pose, tilt = 1000, "stand", 0.
    if k == 2:
        if v < .5:
            px, pose = mix(1000, 1290, v/.5), gait(v*5, 26, 4)
        else:
            p = min(1., (v-.5)/.25)
            px, pose, tilt = 1290-20*p, "fall", -78*p
    elif k == 3:
        p = clamp((v-.3)/.6)
        px, pose = mix(1000, 1560, p), gait(p*8, 26, 4) if 0 < p < 1 else "stand"
    elif k == 4:
        px, pose = 1560, "stand"
    fk = mix(.55, .3, small)
    foe(f, 1380, gy-84*fk, fk, R, i/9 if k != 2 or v < .5 else 0)
    star(f, 1690, gy-90, mix(50, 24, small), Y)
    person(f, px, gy, .66, pose, 1, G, None, "#5a3a22", tilt)
    if k == 1:
        u = ramp(i, c[1]+4, 12)
        ring(f, 1000, gy-90, 112, Y, u, 6)
        chip(f, 1000, gy-240, "누구?", 40, Y, "c", u, .8)
    elif k == 2 and v >= .5:
        ring(f, 1380, gy-42, 70, R, ramp(i, c[2]+round(.5*(c[3]-c[2])), 10), 6)
        chip(f, 1380, gy-150, "무엇에?", 40, R, "c", 1., .8)
    elif k == 3:
        chip(f, 1380, gy-120, "위험을 낮추면", 32, G, "c", ramp(i, c[3]+8, 12), .8)
        chip(f, 1690, gy-170, "재미도 함께 작아진다", 32, Y, "c", ramp(i, c[3]+50, 12), .8)
    if k == 4:
        u = ramp(i, c[4]+30, 14)
        keep = f.im.copy()
        knob(f, 1040, 1680, 716, .42, Y, "위험 낮게", "위험 높게", 28)
        f.text(1040+640*.42, 664, "설 자리", 36, Y)
        blended(f, keep, u)
    return f.im


# ---- 19 · why Kirby hardly ever goes down ----------------------------------------------------------------------------------

def s19(grab, i, n):
    c = starts("19")
    m, t, on = at("19", i)
    f = Frame("좀처럼 쓰러지지 않는 이유", PUFF)
    boxed(f, grab(m, t), KBOX, None, on)
    x = COL
    said(f, x, 240, "커비는 왜 이렇게", 46, Y, i, 4)
    said(f, x, 310, "안 쓰러질까?", 62, Y, i, 4)
    lines = (("처음 하는 사람도 즐기도록", "위험을 낮췄다", G), ("위험을 올리면 짜릿함은 커지고", "함께할 사람은 줄어든다", WHITE),
             ("어디에 설지는", "누구를 위한 게임인가가 정한다", Y))
    for k, (a, b, tone) in enumerate(lines):
        u = ramp(i, c[k+1]+4, 12)
        if u <= 0:
            continue
        keep = f.im.copy()
        y = 440+150*k
        badge(f, 990, y+22, k+1, tone, 28)
        f.text(1040, y, a, 36, M, "l")
        f.text(1040, y+52, b, 46, tone, "l")
        blended(f, keep, u)
    return f.im


SCENES = {f"{k:02}": fn for k, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                 s16, s17, s18, s19), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
