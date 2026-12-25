"""GE14 · Why a quick retry keeps us playing a hard game.

Every recording plays at its own speed unless the picture says otherwise. Marks follow positions and seconds read from the
recordings in 1920x1080 pixels, and every stopwatch counts the recording's own seconds. The cooling heart, the people who
leave, the field of spikes and the checklist are our own drawings, not measurements. The two Unity scenes are our own
demonstration; their seconds come from the state log that was written with every frame.
"""
import json
from math import pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, DEEP, G, GRID, M, R, WHITE, Y, Frame, bow, bubble, bulb, burst, chip, clamp, clock, cross, dimmed,
                 eased, flag, frame_box, gait, heart, mix, panel, person, pic, pop, ramp, ring, shade, shield, side, tick, tint,
                 traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
FELL, BACK = (124.5, 128.52), (126.1, 130.05)          # first room: she drops into the pit; she stands at its start again
PIT, HOME = (1335, 1028), (325, 962)
BURST, WIPE, RING = 124.57, 125.19, 125.86             # the body bursts, the screen is wiped, the ring gathers
EDGE = 124.45                                          # the last step before the pit
DOWN, UP_B = (178.45, 183.55, 188.6), (180.2, 185.3, 190.4)   # second room: three falls in a row; back at its start
HOME_B = (195, 955)
SEVEN = (170.8, 179.18, 184.28, 189.26, 206.11, 211.11, 221.52)   # every wipe of that room
GOT, KEPT, COUNTED = 227.75, 228.2, 229.4              # the strawberry is touched, it is ours, the counter shows x5
BERRY = (((182.72, 188, 70), (182.82, 189, 109), (183.02, 189, 169), (183.42, 189, 184), (183.6, 195, 190)),
         ((187.62, 188, 73), (187.82, 188, 158), (188.02, 190, 194), (188.62, 188, 196)),
         ((225.66, 188, 70), (226.03, 188, 120), (226.43, 188, 162), (226.83, 189, 192), (227.23, 188, 210), (227.7, 186, 205)))
BLOW, WORDS, GONE, DARK, LOAD, UP = 1588.35, 1594.6, 1597., 1600., 1600.8, 1606.2
HANDOVER = 1602.5                                      # scene 03 ends and scene 04 starts on this second
LEAP, COINS, LESS, LAND = 2145.9, 2149.6, 2150.66, 2152.92    # off the cliff; the counter alone; ten coins fewer; standing
PURSE = (840, 468, 1080, 568)                          # the coin counter on the black screen
PLAT = ((222.56, 787, 112), (222.71, 805, 232), (222.86, 829, 330), (223.01, 885, 378), (223.16, 920, 395), (223.31, 943, 400),
        (223.46, 953, 386))                            # centre of the platform that carries Bowser back
PERCH = 223.15                                         # he stands on it
SHOWN, FREE = (6.4, 13.5), (7.9, 13.75)                # Unity room: the picture is complete; walking is accepted
ROOM = (76, 312, 1844, 690)                            # the stage of that capture without its own captions and bars
POOL = (200, 250, 1720, 796)                           # the same for the capture with the rising water
SUNK = 18.                                             # both figures have come down

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
REFERENCE_SECONDS["18"] = max(11., REFERENCE_SECONDS["18"])
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}
_voice = REFERENCE_SECONDS["03"]
_need = (round(DRAFT["03"][1]*_voice*60)+12+round((HANDOVER-BLOW)*60))/60
if _need > _voice:                                     # the recording runs on until the loading screen
    DRAFT["03"] = tuple(u*_voice/_need for u in DRAFT["03"])
    REFERENCE_SECONDS["03"] = _need

SNOW = "셀레스트   ·   UltraPita   ·   Maddy Makes Games"
GRACE = "엘든 링   ·   Royalty Free Game Clips   ·   FromSoftware"
FALL = "슈퍼 마리오 오디세이   ·   Fox - No Copyright Gameplay   ·   Nintendo"
STOCK = "슈퍼 스매시브라더스 for Wii U   ·   Spazbo4 / LongplayArchive   ·   Nintendo"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
LIVE = "실제 플레이   ·   1배속"
STILL = "실제 플레이   ·   정지 화면"
MUTE = "실제 플레이   ·   소리 없음"
FAINT = "#7f958c"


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
    n = c[-1]
    if s == "01":                                      # every event is on screen by the time its words begin
        x = max(120.3, FELL[0]-.2-c[1]/60, BACK[0]-.3-c[2]/60, FELL[1]-.35-c[3]/60, BACK[1]-.3-c[4]/60)
        return [("snow", 0, n, x, 145.5)]
    if s == "02":
        go = c[2]+14
        return [("snow", 0, go, max(120.7, EDGE-c[1]/60), BURST), ("snow", go, n, BURST, 126.15)]
    if s == "03":
        return [("grace", 0, n, max(1584.7, BLOW-(c[1]+12)/60), HANDOVER)]
    if s == "04":
        return [("grace", 0, n, HANDOVER, 1611.9)]
    if s == "06":
        x = max(175.7, DOWN[0]-.25-c[1]/60, DOWN[1]-1.2-c[3]/60, DOWN[2]-.15-c[6]/60)
        return [("snow", 0, n, x, 195.5)]
    if s == "07":
        hit = part(c, 4, .78)                          # "…gets the strawberry"
        a = max(c[3], hit-round((GOT-222.45)*60))
        return [("snow", 0, a, 222.9, 222.9), ("snow", a, n, GOT-(hit-a)/60, 232.3)]
    if s == "08":
        a = max(0, c[3]-round(SHOWN[0]*60))            # the picture is complete as cue 3 begins
        hold = c[5]-42                                 # and the bar turns green as cue 5 begins
        return [("lock", a, hold, SHOWN[0]-(c[3]-a)/60, 7.2), ("lock", hold, c[6], 7.2, 11.55), ("lock", c[6], n, 12., 19.9)]
    if s == "10":
        x = max(2141.6, LEAP-.3-c[1]/60, LESS-.5-c[4]/60, LAND-1.2-c[5]/60)
        return [("fall", 0, n, x, 2158.9)]
    if s == "12":
        v = .3
        return [("snow", c[1], n, max(123.3, BURST-v*(c[2]-c[1])/60), 126.2, v)]
    if s == "13":
        fly = c[1]+72                                  # he is launched late in cue 1
        return [("stock", 0, c[4], max(216.7, 220.9-fly/60), PERCH), ("stock", c[4], n, PERCH, 224.4)]
    if s == "14":
        d0 = part(c, 3, .8)-round((SUNK-14.)*60)       # the way down starts here and ends on "again"
        return [("tide", 0, d0, max(3.1, 11.9-d0/60), 11.9), ("tide", d0, n, 14., 27.8)]
    if s == "15":
        return [("grace", max(0, c[2]-60), n, 1606.6, 1625.9)]
    if s == "18":
        last = part(c, 5, .9)
        return [("snow", 0, c[2], max(122.7, 130.25-c[2]/60), 131.3), ("grace", c[2], c[3], 1601., 1604.8),
                ("fall", c[3], c[4], 2149.4, 2153.3), ("stock", c[4], c[5], 222.4, 224.4),
                ("snow", c[5], n, max(223.5, GOT-(last-c[5])/60), 232.3)]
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
    """The recordings' own sound, at the same second as the picture. Smash stays silent, and so do slow and very short cuts."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m in ("snow", "fall") and (not speed or speed[0] == 1.) and b-a >= 84:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


# ---- pieces for recordings -----------------------------------------------------------------------------------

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
    pic(f, img, x, y, a-x, b-y, crop)
    frame_box(f, (x, y, a, b), edge, 6, 4)
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop((x-4, y-4, a+4, b+4)), u), (x-4, y-4))


def inset(f, img, crop, cx, y, w, edge=Y, u=1.):
    """A small part of the recording, enlarged; its height follows from its width."""
    h = w*(crop[3]-crop[1])/(crop[2]-crop[0])
    cell(f, img, crop, (cx-w/2, y, cx+w/2, y+h), edge, u)
    return y+h


def blended(f, keep, u):
    """Show what was drawn since keep was copied at the opacity u."""
    if u < 1:
        f.im.paste(Image.blend(keep, f.im, clamp(u)), (0, 0))


def waited(f, t, start, stop, turn, x, y, r=74):
    """A stopwatch on a recording: the recording's own seconds since control was lost. One turn of the hand is `turn` seconds."""
    if t < start:
        return
    e = min(t, stop)-start
    done = t >= stop
    shade(f, (x-150, y-104, x+150, y+186), .72)
    clock(f, x, y, r, e/turn, G if done else R)
    chip(f, x, y+126, f"{e:.1f}초", 70, G if done else WHITE, "c", 1., 0.)


def pad(f, x, y, k=1., lit=1., c=G):
    """A game controller. It is grey while the game takes no input."""
    d, col = f.d, tint("#3a4a44", c, lit)
    d.rounded_rectangle((x-96*k, y-44*k, x+96*k, y+40*k), radius=round(38*k), fill=col)
    for s in (-1, 1):
        d.ellipse((x+s*66*k-34*k, y-6*k, x+s*66*k+34*k, y+70*k), fill=col)
    d.rectangle((x-70*k, y-12*k, x-32*k, y+2*k), fill=BG)
    d.rectangle((x-58*k, y-24*k, x-44*k, y+14*k), fill=BG)
    for a, b in ((40, -16), (64, 2)):
        d.ellipse((x+(a-10)*k, y+(b-10)*k, x+(a+10)*k, y+(b+10)*k), fill=BG)


def strikes(f, x, y, count, whole, label="쓰러짐"):
    """One mark for every time we went down."""
    shade(f, (x-24, y-46, x+158+whole*76, y+46), .8)
    chip(f, x, y, label, 44, WHITE, "l", 1., 0.)
    for j in range(whole):
        a = x+186+j*76
        if j < count:
            f.d.ellipse((a-28, y-28, a+28, y+28), fill=R)
            f.d.line((a-12, y-12, a+12, y+12), fill=WHITE, width=7)
            f.d.line((a-12, y+12, a+12, y-12), fill=WHITE, width=7)
        else:
            f.d.ellipse((a-28, y-28, a+28, y+28), outline=FAINT, width=4)


# ---- 01 · fall, and stand again ----------------------------------------------------------------------------------

def room_marks(f, t):
    """The pit and the start of the first room, while they matter."""
    for q, back in zip(FELL, BACK):
        if q <= t < q+1.2:
            u = clamp((t-q)/.12)
            if u > .4:
                cross(f, PIT[0], PIT[1]-78, 30, R, 12)
            chip(f, PIT[0], PIT[1]-168, "떨어짐", 50, R, "c", u, .82)
        if back-.4 <= t < back+.5:
            traced(f, bow((PIT[0]-60, PIT[1]-130), (HOME[0]+90, HOME[1]-110), 300), clamp((t-back+.4)/.4), G, 8, True)
        if back-.03 <= t < back+1.5:
            u = clamp((t-back+.03)/.15)
            ring(f, HOME[0], HOME[1]-8, 80, G, u, 8)
            chip(f, HOME[0]+14, HOME[1]-160, "다시 시작", 50, G, "c", u, .82)


def s01(grab, i, n):
    c = starts("01")
    m, t, on = at("01", i)
    f = full(grab(m, t), SNOW, LIVE if on else STILL)
    count = sum(q <= t for q in FELL)
    if i < c[6]:
        if count:
            chip(f, 90, 112, f"떨어짐 {count}번", 60, R, "l", 1., .84)
        else:
            chip(f, 90, 112, "셀레스트", 64, Y, "l", ramp(i, 6, 12), .84)
    elif i < c[7]:
        chip(f, 960, 112, "어려운데, 왜 자꾸 또 하게 될까?", 60, Y, "c", ramp(i, c[6]+2, 10), .88)
    elif i < c[8]:
        chip(f, 960, 112, "답은 쓰러진 뒤의 몇 초", 60, WHITE, "c", ramp(i, c[7]+2, 10), .88)
    else:
        for x, s, col, t0 in ((500, "그 시간을 재고", G, c[8]), (960, "줄일 것", WHITE, c[9]), (1360, "남길 것", WHITE, part(c, 9, .5))):
            chip(f, x, 112, s, 54, col, "c", ramp(i, t0+2, 10), .88)
    room_marks(f, t)
    return f.im


# ---- 02 · the retry time ------------------------------------------------------------------------------------------

SMALL = (40, 168, 1320, 888)


def small(p):
    """A place of the recording inside the smaller picture of scene 02."""
    return SMALL[0]+p[0]*(SMALL[2]-SMALL[0])/1920, SMALL[1]+p[1]*(SMALL[3]-SMALL[1])/1080


def s02(grab, i, n):
    c = starts("02")
    m, t, on = at("02", i)
    f = Frame("얼마나 걸렸을까", SNOW)
    pic(f, grab(m, t), SMALL[0], SMALL[1], SMALL[2]-SMALL[0], SMALL[3]-SMALL[1])
    frame_box(f, SMALL, GRID, 4, 4)
    chip(f, 62, 200, LIVE if on else STILL, 28, WHITE, "l", 1., .66)
    e = min(1.6, max(0., int((t-FELL[0])*10+1e-6)/10))
    gone, back = t >= FELL[0], t >= BACK[0]
    x = 1620
    clock(f, x, 330, 140, e/2., G if back else R)
    f.text(x, 500, "한 바퀴 = 2초", 30, M)
    f.text(x, 606, f"{e:.1f}초", 124, G if back else WHITE)
    if i >= c[3] and back:
        frame_box(f, (x-230, 524, x+230, 688), Y, 6, 18)
    if i < c[4]:
        f.text(x, 742, "떨어진 걸 안 순간", 42, R if gone else FAINT)
        f.text(x, 808, "다시 움직이는 순간", 42, G if back else FAINT)
    else:
        f.text(x, 772, "2초도 안 걸린다", 56, Y)
    if gone and t < WIPE+.25:
        a, b = small((PIT[0], PIT[1]-40))
        ring(f, a, b, 58, R, 1., 8)
        if not on:
            chip(f, a, b-100, "시계 시작", 44, R, "c", ramp(i, c[1]+18, 10), .84)
    if back:
        a, b = small((HOME[0], HOME[1]-8))
        ring(f, a, b, 58, G, 1., 8)
        chip(f, a+20, b-100, "시계 멈춤", 44, G, "c", 1., .84)
    if i >= c[5]:
        u = ramp(i, c[5]+4, 14)
        keep = f.im.copy()
        f.d.rectangle((0, 150, 1920, 1080), fill=BG)
        panel(f, (330, 236, 1590, 800), DEEP, Y, 6, 26)
        f.text(960, 384, "재도전 시간", 132, Y)
        f.text(960, 520, "Retry Time", 60, WHITE)
        f.text(960, 640, "쓰러진 걸 안 순간부터 다시 움직일 때까지", 48, G)
        f.text(960, 736, "이 영상에서 부르는 이름", 32, M)
        blended(f, keep, u)
    return f.im


# ---- 03 · 04 · eighteen seconds without a cut -----------------------------------------------------------------------------------

def elden(f, t, i, c, second):
    """What both halves of the long wait share: the phase, the stopwatch and the idle hands."""
    for a, b, s, col in ((BLOW, WORDS, "쓰러지는 모습", R), (WORDS, GONE, "화면의 글자", R), (GONE, DARK, "아직 그대로", Y),
                         (DARK, LOAD, "어두운 화면", M), (LOAD, 1605.4, "불러오는 화면", Y)):
        if a <= t < b:
            chip(f, 90, 230, s, 58, col, "l", clamp((t-a)/.2), .84)
    waited(f, t, BLOW, UP+.04, 20., 1700, 216)
    idle = second or i >= c[3]
    if idle:
        u = 1. if second else ramp(i, c[3]+4, 12)
        free = t >= UP
        shade(f, (70, 330, 600, 470), .72*u)
        if u > .5:
            pad(f, 180, 396, 1., 1. if free else 0.)
        chip(f, 300, 400, "다시 조작!" if free else "손은 구경만", 50, G if free else WHITE, "l", u, 0.)


def s03(grab, i, n):
    c = starts("03")
    m, t, on = at("03", i)
    f = full(grab(m, t), GRACE, LIVE if on else STILL)
    if t < BLOW:
        chip(f, 90, 230, "엘든 링", 64, Y, "l", ramp(i, 6, 12), .84)
    elden(f, t, i, c, False)
    return f.im


def s04(grab, i, n):
    c = starts("04")
    m, t, on = at("04", i)
    f = full(grab(m, t), GRACE, LIVE if on else STILL)
    elden(f, t, i, c, True)
    if i >= c[3]:
        chip(f, 960, 330, "약 18초", 120, Y, "c", ramp(i, c[3]+8, 12), .86, Y)
    return f.im


# ---- 05 · while we wait ---------------------------------------------------------------------------------------------------

def s05(grab, i, n):
    c = starts("05")
    f = Frame("기다리는 동안", "우리가 그린 그림   ·   마음의 크기는 잰 값이 아니에요")
    x0, sc = 560, 60.                                  # eighteen seconds are 1080 pixels
    p = 18*clamp((i-c[1])/max(1, c[3]-c[1]))           # the seconds that have passed in this drawing
    for y, name, wait, col in ((350, "셀레스트", 1.6, G), (630, "엘든 링", 18., R)):
        f.text(86, y-34, name, 48, col, "l")
        f.text(86, y+32, f"{wait:g}초", 58, WHITE, "l")
        f.d.rounded_rectangle((x0, y-24, x0+sc*wait, y+24), radius=10, outline=col, width=4)
        if p > 0:
            f.d.rounded_rectangle((x0, y-24, x0+max(10, sc*min(p, wait)), y+24), radius=10, fill=col)
        free = p >= wait
        pad(f, x0+sc*wait+112, y, .8, 1. if free else 0.)
        cool = clamp(min(p, wait)/18.)
        heart(f, 430, y-152, mix(17, 6, cool), tint(R, "#5b6e7a", cool))
        person(f, 430, y+64, .5, "cheer" if free and wait < 5 else "stand", 1, tint(G, "#6f7f79", cool))
    for s in (0, 6, 12, 18):
        f.d.line((x0+sc*s, 468, x0+sc*s, 486), fill=M, width=3)
        f.text(x0+sc*s, 512, f"{s}초", 30, M)
    if 0 < p < 18:
        f.d.line((x0+sc*p, 296, x0+sc*p, 690), fill=Y, width=4)
    if i >= c[1]:
        u = ramp(i, c[1]+6, 12)
        if u > .5:
            f.text(1160, 694, "기다리는 동안 손은 쉰다", 40, WHITE)
    if i >= c[2]:
        f.text(392, 478, "하고 싶은 마음", 32, M, "r")
    if i >= c[3]:
        f.text(86, 806, "그만두는 사람", 44, R, "l")
        q = clamp((i-c[3]-10)/max(1, c[4]-c[3]-24))
        for j in range(8):
            x = x0+sc*(2.5+2*j)
            if pop(i, c[3]+2*j, 10) < .5:
                continue
            left = q*8.6 > j+1
            person(f, x, 850, .34, "back" if left else "stand", 1, "#3a4a44" if left else M)
            if left:
                cross(f, x, 738, 11, R, 6)
        if 0 < q < 1:
            f.d.line((x0+sc*18*q, 746, x0+sc*18*q, 858), fill=R, width=4)
    if i >= c[4]:
        frame_box(f, (60, 176, 880, 428), Y, 6, 18)
        chip(f, 1330, 300, "식기 전에 조작을 돌려주면", 54, Y, "c", ramp(i, c[4]+4, 12), 0.)
    if i >= c[5]:
        chip(f, 1330, 384, "손이 먼저 움직인다", 54, G, "c", ramp(i, c[5]+4, 12), 0.)
    return f.im


# ---- 06 · again and again ------------------------------------------------------------------------------------------------

def s06(grab, i, n):
    c = starts("06")
    m, t, on = at("06", i)
    f = full(grab(m, t), SNOW, LIVE if on else STILL)
    strikes(f, 760, 100, sum(q <= t for q in DOWN), 3)
    for q in UP_B:
        if q-.03 <= t < q+1.3:
            u = clamp((t-q+.03)/.15)
            ring(f, HOME_B[0], HOME_B[1], 78, G, u, 8)
            chip(f, HOME_B[0]+30, HOME_B[1]-150, "다시 출발", 50, G, "c", u, .82)
    for table in BERRY[:2]:
        p = track(table, t)
        if p:
            ring(f, p[0], p[1], 64, Y, 1., 8)
            chip(f, p[0]+92, p[1]+4, "딸기", 48, Y, "l", 1., .82)
    if i >= c[7]:
        chip(f, 960, 214, "쉬는 틈 없이 다음 판", 58, G, "c", ramp(i, c[7]+4, 12), .86)
    return f.im


# ---- 07 · seven times, and the eighth ----------------------------------------------------------------------------------------

def s07(grab, i, n):
    c = starts("07")
    live = spans("07")[1][1]
    if i >= live:
        m, t, on = at("07", i, 1)
        f = full(grab(m, t), SNOW, LIVE if on else STILL)
        if i < c[4]:
            chip(f, 960, 112, "18초씩이었다면, 여덟 번째를 했을까?", 56, Y, "c", ramp(i, live+4, 12), .88)
        elif t < KEPT:
            chip(f, 960, 112, "여덟 번째", 64, Y, "c", 1., .88)
        else:
            chip(f, 960, 112, "여덟 번째에 딸기!", 64, G, "c", clamp((t-KEPT)/.2), .88)
        p = track(BERRY[2], t)
        if p:
            ring(f, p[0], p[1], 64, Y, 1., 8)
        if t >= COUNTED:
            ring(f, 112, 92, 86, G, clamp((t-COUNTED)/.25), 8)
        return f.im
    f = full(dimmed(grab("snow", 222.9), .26), SNOW, STILL)
    x0, x1 = 200, 1720
    px = lambda s: x0+(s-158)/(232-158)*(x1-x0)
    f.text(960, 164, "이 방에서 보낸 1분 남짓", 46, M)
    f.d.line((x0, 300, x1, 300), fill=FAINT, width=8)
    f.text(x0, 372, "방에 들어옴", 34, M)
    f.d.ellipse((px(KEPT)-26, 274, px(KEPT)+26, 326), outline=Y, width=6)
    f.text(px(KEPT), 372, "딸기", 34, Y)
    for j, s in enumerate(SEVEN):
        u = pop(i, 8+9*j, 12)
        if u > .05:
            r = 26*min(1.08, u)
            f.d.ellipse((px(s)-r, 300-r, px(s)+r, 300+r), fill=R)
            if u > .8:
                f.text(px(s), 298, str(j+1), 36, WHITE)
    f.text(960, 232, "쓰러진 일곱 번", 44, R)
    left, sc = 800, 7.2                                # 126 seconds are 907 pixels
    if i >= c[1]:
        u = ramp(i, c[1]+4, 12)
        chip(f, 200, 520, "7번 × 약 2초", 56, WHITE, "l", u, 0.)
        w = 14*sc*eased(clamp((i-c[1]-10)/24))
        f.d.rounded_rectangle((left, 494, left+max(8, w), 546), radius=8, fill=G)
        chip(f, left+14*sc+30, 520, "14초", 66, G, "l", ramp(i, part(c, 1, .55), 12), 0.)
    if i >= c[2]:
        u = ramp(i, c[2]+4, 12)
        chip(f, 200, 690, "7번 × 18초", 56, WHITE, "l", u, 0.)
        w = 126*sc*eased(clamp((i-c[2]-10)/50))
        f.d.rounded_rectangle((left, 664, left+max(8, w), 716), radius=8, fill=R)
        chip(f, left+126*sc, 782, "126초 = 2분 6초", 62, R, "r", ramp(i, part(c, 2, .5), 12), 0.)
    return f.im


# ---- 08 · the picture is back, the control is not ----------------------------------------------------------------------------------

def s08(grab, i, n):
    c = starts("08")
    m, t, on = at("08", i)
    f = Frame("화면이 돌아온 때, 조작이 돌아온 때", OURS)
    box = (50, 166, 1870, 555)
    pic(f, grab(m, t), box[0], box[1], box[2]-box[0], box[3]-box[1], ROOM)
    frame_box(f, box, GRID, 4, 4)
    chip(f, 72, 196, "시연 화면   ·   1배속" if on else "시연 화면   ·   잠시 멈춤", 28, WHITE, "l", 1., .66)
    if i < c[1]:
        chip(f, 700, 838, "화면이 돌아오면 끝일까?", 58, Y, "c", ramp(i, 6, 12), 0.)
    run = t >= 12.
    since, shown, free = (12. if run else 0.), SHOWN[run], FREE[run]
    for j, (name, ok, words) in enumerate((("화면", t >= shown, ("바뀌는 중", "다 나옴")), ("조작", t >= free, ("잠김", "풀림")))):
        y = 650+j*96
        f.text(206, y, name, 52, WHITE, "r")
        f.d.rounded_rectangle((236, y-28, 836, y+28), radius=28, fill=G if ok else (Y, R)[j])
        f.text(536, y, words[ok], 40, BG)
    if c[4] <= i < c[5] and t < free:
        beat = .5+.5*sin((i-c[4])/7.)
        frame_box(f, (226, 708, 846, 784), tint(BG, WHITE, .4+.6*beat), 6, 34)
        f.arrow(1010, 746, 870, 746, Y, 9)
    e = max(0., min(t, free)-since)
    f.text(1500, 620, "조작 없이 기다린 시간", 40, M)
    f.text(1500, 706, f"{e:.2f}초", 96, G if t >= free else WHITE)
    if run:
        f.text(1500, 792, "처음에는 7.90초", 42, R)
    if i >= c[8]:
        chip(f, 700, 838, "보여 주기만 하는 시간도 기다리는 시간", 54, Y, "c", ramp(i, c[8]+6, 12), 0.)
    return f.im


# ---- 09 · what to cut -------------------------------------------------------------------------------------------------------

THIRDS = ((BLOW, WORDS, "쓰러지는 모습", R, 1591.), (WORDS, 1600.2, "글자와 멈춘 화면", Y, 1596.), (1600.2, UP, "불러오기", BLUE, 1603.))


def s09(grab, i, n):
    c = starts("09")
    f = Frame("18초를 나눠 보면", "엘든 링   ·   정지 화면과 화면에서 잰 시간")
    x0, sc = 160, 89.6                                 # 17.85 seconds are 1600 pixels
    shown = (part(c, 2, 0.), part(c, 2, .3), part(c, 2, .55))
    squeeze = (c[4]+6, c[4]+6, part(c, 4, .5))         # staging first, loading second
    f.d.rounded_rectangle((x0, 560, x0+sc*(UP-BLOW), 624), radius=10, outline=FAINT, width=4)
    x = x0
    for j, (a, b, name, col, still) in enumerate(THIRDS):
        w = sc*(b-a)
        k = 1-.62*eased(clamp((i-squeeze[j])/40))
        split = i >= shown[j]
        f.d.rounded_rectangle((x+3, 562, x+w*k-3, 622), radius=8, fill=col if split else R)
        if split:
            u = ramp(i, shown[j], 12)
            cx = x0+sc*((a+b)/2-BLOW)
            cell(f, grab("grace", still), None, (cx-240, 188, cx+240, 458), col, u)
            if u > .6:
                f.text(cx, 498, name, 40, col)
                if k > .99:
                    f.text(x+w*k/2, 668, f"{b-a:.1f}초", 40, col)
            if i >= c[3] and k > .99:
                pad(f, x+w/2, 592, .5, 0.)
        x += w*k
    if i < c[1]:
        f.text(960, 330, "무엇을 줄일까?", 96, Y)
        f.text(960, 690, "쓰러져서 다시 서기까지 18초", 44, M)
    if c[3] <= i < c[4]:
        chip(f, 960, 760, "세 토막 모두 손이 쉬는 시간", 54, WHITE, "c", ramp(i, c[3]+4, 12), 0.)
    if c[4] <= i < c[5]:
        chip(f, 960, 760, "연출은 짧게, 불러오기는 빠르게", 54, G, "c", ramp(i, c[4]+4, 12), 0.)
    if i >= c[5]:
        u = ramp(i, c[5]+4, 12)
        lit = i >= c[6]
        chip(f, 420, 780, "잃는 것", 48, FAINT if lit else WHITE, "c", u, 0.)
        chip(f, 800, 780, "되돌아갈 거리", 48, FAINT if lit else WHITE, "c", u, 0.)
        if lit:
            chip(f, 1360, 780, "먼저 이 시간부터", 60, Y, "c", ramp(i, c[6]+4, 12), 0.)
            frame_box(f, (x0-14, 546, x0+sc*(UP-BLOW)+14, 638), Y, 6, 16)
    return f.im


# ---- 10 · ten coins -------------------------------------------------------------------------------------------------------------

def s10(grab, i, n):
    c = starts("10")
    m, t, on = at("10", i)
    img = grab(m, t)
    f = full(img, FALL, LIVE if on else STILL)
    if t < LEAP:
        chip(f, 90, 330, "슈퍼 마리오 오디세이", 60, Y, "l", ramp(i, 6, 12), .84)
    waited(f, t, LEAP, LAND, 10., 210, 440)
    if COINS-.1 <= t < 2151.7:
        u = clamp((t-COINS+.1)/.2)
        inset(f, img, PURSE, 960, 620, 600, Y, u)
        if t >= LESS:
            chip(f, 960, 380, "동전 10개가 줄었다", 62, R, "c", clamp((t-LESS)/.2), 0.)
    if t >= LAND:
        u = clamp((t-LAND)/.2)
        frame_box(f, (52, 38, 432, 130), Y, 6, 12)
        chip(f, 452, 84, "281 → 271", 52, Y, "l", u, .84)
        if t < LAND+2.4:
            ring(f, 962, 770, 140, G, u, 8)
            chip(f, 962, 570, "마을 앞에서 다시", 56, G, "c", u, .84)
    return f.im


# ---- 11 · alive again on the very spot -------------------------------------------------------------------------------------------

THORNS = [770+60*j for j in range(8)]


def thorns(f, x0, x1, y, h=48):
    k = round((x1-x0)/40)
    w = (x1-x0)/k
    for j in range(k):
        f.d.polygon([(x0+j*w, y), (x0+(j+.5)*w, y-h), (x0+(j+1)*w, y)], fill="#c9d6dd")


def s11(grab, i, n):
    c = starts("11")
    if i >= c[5]:
        f = Frame("조금 앞으로 되돌려 놓기", STILL)
        u = ramp(i, c[5]+2, 12)
        cell(f, grab("snow", 126.15), None, (90, 196, 930, 668), G, u)
        cell(f, grab("fall", 2153.2), None, (990, 196, 1830, 668), G, u)
        if u > .6:
            ring(f, 90+HOME[0]*840/1920, 196+(HOME[1]-8)*472/1080, 50, G, 1., 7)
            ring(f, 990+962*840/1920, 196+770*472/1080, 62, G, 1., 7)
            f.text(510, 730, "셀레스트 · 방의 처음", 54, G)
            f.text(1410, 730, "마리오 · 마을 앞", 54, G)
            f.text(510, 806, SNOW, 26, M)
            f.text(1410, 806, FALL, 26, M)
        return f.im
    f = Frame("제자리에서 바로 살아나면", DRAWN)
    gy = 730
    f.d.line((120, gy, 1800, gy), fill="#3a5149", width=8)
    thorns(f, 750, 1250, gy-4)
    flag(f, 1640, gy, 1., G, i*.1)
    f.text(1690, gy+56, "목표", 40, M)
    if i < c[4]:
        x = track(((0, 280), (max(20, c[1]-24), 772), (c[2], 800), (c[3]+30, 1310), (max(c[3]+31, c[4]-10), 1500), (max(c[3]+32, c[4]+1), 1500)), i)[0]
        k = sum(x >= h for h in THORNS)
        struck = k > 0 and x-THORNS[k-1] < (30 if i < c[2] else 20) and x < 1260
        if struck:
            burst(f, x, gy-90, .8, R, k*.7)
        moving = x < 1499 and not c[1] <= i < c[2]
        person(f, x, gy, 1., gait(i/13., 32, 6) if moving else "stand", 1, WHITE if struck else G)
        f.text(420, 250, f"쓰러짐 {k}번", 72, R if k else FAINT)
        if i >= c[1]:
            f.text(420, 350, "기다림 0초", 60, G)
        if c[2] <= i < c[3]:
            chip(f, 900, 820, "가시밭도 그냥 밀고 지나간다", 54, WHITE, "c", ramp(i, c[2]+4, 12), 0.)
        if i >= c[3]:
            bubble(f, (x-110, gy-470, x+110, gy-370), (x+6, gy-300), ["…"], 64, M)
            chip(f, 900, 820, "피할 까닭이 없으니 생각도 멈춘다", 54, Y, "c", ramp(i, c[3]+4, 12), 0.)
        return f.im
    t = i-c[4]
    flag(f, 540, gy, .8, Y, i*.1)
    chip(f, 540, gy+60, "조금 앞에서 다시", 44, Y, "c", ramp(i, c[4]+2, 12), 0.)
    if t < 24:
        person(f, mix(660, 782, t/24), gy, 1., gait(i/13., 32, 6), 1, G)
    elif t < 56:
        burst(f, 782, gy-90, .8, R, .3)
        person(f, 782, gy, 1., "fall", 1, "#3a4a44")
        traced(f, bow((770, gy-250), (660, gy-250), 60), clamp((t-24)/20), Y, 8, True)
        if t > 44:
            person(f, 662, gy, 1., "stand", 1, G)
    elif t < 92:
        person(f, 662, gy, 1., "think", 1, G)
        bulb(f, 662, gy-330, .7, clamp((t-62)/14))
    else:
        u = eased(clamp((t-92)/46))
        hop = bow((662, gy), (1350, gy), 330, 40)
        traced(f, hop, 1., "#35524a", 6)
        k = min(40, round(u*40))
        person(f, hop[k][0], hop[k][1], 1., "cheer" if 0 < u < 1 else "stand", 1, G)
        if u > .3:
            chip(f, 1160, 820, "이제는 넘을 길을 찾는다", 54, G, "c", clamp((u-.3)/.2), 0.)
    f.text(420, 250, "조금 앞으로", 72, Y)
    return f.im


# ---- 12 · short and clear ----------------------------------------------------------------------------------------------------------

LOSS = ((FELL[0], WIPE, "펑", R), (WIPE, RING, "닦임", Y), (RING, BACK[0], "나타남", G))


def s12(grab, i, n):
    c = starts("12")
    m, t, on = at("12", i)
    f = full(grab(m, t), SNOW, "실제 플레이   ·   0.3배속" if on else STILL)
    if i < c[1]:
        chip(f, 960, 112, "진 순간은 어떻게 보여 줄까?", 60, Y, "c", ramp(i, 6, 12), .88)
        return f.im
    if i < c[5]:
        for a, b, s, col in ((BURST, WIPE, "펑! 몸이 흩어진다", R), (WIPE, RING, "화면이 한 번 닦인다", Y), (RING, 127., "벌써 처음 자리에", G)):
            if a <= t < b:
                chip(f, 960, 112, s, 60, col, "c", 1., .88)
        if t >= BACK[0]:
            ring(f, HOME[0], HOME[1]-8, 80, G, 1., 8)
        return f.im
    u = ramp(i, c[5]+4, 14)
    keep = f.im.copy()
    shade(f, (300, 170, 1620, 560), .88)
    x0, sc = 400, 640.                                 # 1.6 seconds are 1024 pixels
    f.d.line((x0, 232, x0+sc, 232), fill=Y, width=6)
    for x in (x0, x0+sc):
        f.d.line((x, 216, x, 248), fill=Y, width=6)
    chip(f, x0+sc/2, 196, "1초", 46, Y, "c", 1., 0.)
    for a, b, s, col in LOSS:
        f.d.rounded_rectangle((x0+sc*(a-FELL[0])+3, 280, x0+sc*(b-FELL[0])-3, 350), radius=10, fill=col)
        chip(f, x0+sc*((a+b)/2-FELL[0]), 396, s, 46, col, "c", 1., 0.)
        chip(f, x0+sc*((a+b)/2-FELL[0]), 314, f"{b-a:.1f}", 40, BG, "c", 1., 0.)
    chip(f, 960, 490, "졌다는 건 또렷하게, 길이는 1초쯤", 54, WHITE, "c", 1., 0.)
    if i >= c[6]:
        pad(f, x0+sc*1.6+100, 314, .8, ramp(i, c[6]+4, 12))
    blended(f, keep, u)
    return f.im


# ---- 13 · the place we come back to ------------------------------------------------------------------------------------------------------

def s13(grab, i, n):
    c = starts("13")
    m, t, on = at("13", i)
    f = full(grab(m, t), STOCK, MUTE if on else STILL)
    if i < c[1]:
        chip(f, 90, 250, "돌아오는 자리", 64, Y, "l", ramp(i, 6, 12), .84)
    p = track(PLAT, t)
    if p and i < c[4]:
        ring(f, p[0], p[1]-40, 170, Y, 1., 8)
        if t >= PERCH-.02:
            chip(f, p[0]+196, p[1]-150, "돌아오는 발판", 52, Y, "l", ramp(i, c[2]+4, 10), .84)
    if c[3] <= i < c[4]:
        u = ramp(i, c[3]+4, 12)
        if u > .5:
            shield(f, 560, 380, .62, G)
        chip(f, 560, 500, "여기서는 맞지 않는다", 50, G, "c", u, .84)
    if c[4] <= i < c[5]:
        chip(f, 960, 560, "내려온 뒤에도 2초 동안 끄떡없다", 54, G, "c", ramp(i, part(c, 4, .35), 12), .86)
    if i >= c[5]:
        chip(f, 960, 560, "언제 내려갈지는 내가 고른다", 56, Y, "c", ramp(i, c[5]+4, 12), .86)
        chip(f, 960, 650, "가만히 있어도 5초 뒤에는 내려간다", 40, WHITE, "c", ramp(i, c[5]+24, 12), .86)
    if i >= c[3]:
        chip(f, 1900, 150, "규칙은 SmashWiki의 설명", 28, WHITE, "r", 1., .62)
    return f.im


# ---- 14 · is that place still safe ------------------------------------------------------------------------------------------------------------

def pool(p):
    """A place of the Unity capture inside the picture of scene 14."""
    return 140+(p[0]-POOL[0])*1640/(POOL[2]-POOL[0]), 164+(p[1]-POOL[1])*589/(POOL[3]-POOL[1])


def s14(grab, i, n):
    c = starts("14")
    m, t, on = at("14", i)
    f = Frame("돌아온 자리가 물에 잠겼다면", OURS)
    pic(f, grab(m, t), 140, 164, 1640, 589, POOL)
    frame_box(f, (140, 164, 1780, 753), GRID, 4, 4)
    done = t >= SUNK
    if 9.3 <= t < 11.9 and m == "tide":
        chip(f, 960, 226, "뛰어오른 사이에 물이 찬다", 48, BLUE, "c", clamp((t-9.3)/.3), .84)
    f.text(550, 800, "처음 자리로 그대로", 50, R if done else (WHITE if i >= c[2] else FAINT))
    f.text(1370, 800, "지금 안전한 자리를 확인", 50, G if done and i >= c[4] else (WHITE if i >= c[4] else FAINT))
    if done:
        a, b = pool((630, 640))
        ring(f, a, b, 96, R, clamp((t-SUNK)/.3), 8)
        f.text(550, 860, "물속이라 또 쓰러진다", 38, R)
        if i >= c[4]:
            a, b = pool((1280, 500))
            ring(f, a, b, 120, G, ramp(i, c[4]+8, 14), 8)
            f.text(1370, 860, "발판 위에 선다", 38, G)
    if i >= c[5]:
        chip(f, 960, 300, "손도 못 대 보고 또 지면 그만둔다", 58, Y, "c", ramp(i, c[5]+6, 12), .9)
    return f.im


# ---- 15 · as the game intends ------------------------------------------------------------------------------------------------------------------

def s15(grab, i, n):
    c = starts("15")
    m, t, on = at("15", i)
    f = full(grab(m, t), GRACE, LIVE if on else STILL)
    if i < c[2]:
        chip(f, 90, 250, "그럼 잘못 만든 걸까?", 62, Y, "l", ramp(i, 6, 12), .84)
        chip(f, 90, 350, "그렇지 않다", 62, G, "l", ramp(i, c[1]+2, 10), .84)
        return f.im
    if t < 1609.6:
        u = ramp(i, c[2]+4, 12)
        ring(f, 762, 712, 92, Y, u, 8)
        chip(f, 650, 712, "쉼터", 56, Y, "r", u, .84)
    rows = ((c[2], "쉼터에서 다시 일어난다", WHITE, 50), (c[3], "가진 룬은 쓰러진 자리에", WHITE, 50),
            (c[3]+16, "이 녹화에서는 가진 룬이 0이었어요", M, 32), (c[5], "기다림도 벌칙도 크게", R, 50))
    y = 250
    for t0, s, col, size in rows:
        chip(f, 90, y, s, size, col, "l", ramp(i, t0+2, 12), .84)
        y += 92 if size == 50 else 70
    if c[4] <= i < c[6]:
        chip(f, 960, 112, "한 번의 도전을 무겁게", 58, Y, "c", ramp(i, c[4]+4, 12), .88)
    if i >= c[6]:
        chip(f, 960, 112, "얼마나 빨리 돌려줄지는 게임의 의도대로", 56, Y, "c", ramp(i, c[6]+4, 12), .88)
    return f.im


# ---- 16 · three dials ------------------------------------------------------------------------------------------------------------------------------

DIALS = ((720, "셀레스트", "snow", 126.15, G, ("1.6초", "그 방의 진행뿐", "방의 처음")),
         (1180, "슈퍼 마리오 오디세이", "fall", 2153.2, Y, ("약 7초", "동전 10개", "마을 앞")),
         (1640, "엘든 링", "grace", 1607., R, ("약 18초", "가진 룬", "쉼터부터")))


def s16(grab, i, n):
    c = starts("16")
    f = Frame("세 가지 손잡이", "정지 화면   ·   화면에서 읽은 값")
    lit = {720: c[4], 1640: part(c, 4, .5), 1180: c[5]}
    for x, name, m, t, col, vals in DIALS:
        cell(f, grab(m, t), None, (x-200, 172, x+200, 397), col if i >= lit[x] else GRID)
        f.text(x, 430, name, 36, col)
    for j, (s, t0) in enumerate((("다시 서기까지", c[1]), ("잃는 것", c[2]), ("되돌아갈 거리", c[3]))):
        y = 520+j*104
        on = i >= t0
        f.text(100, y, s, 48, WHITE if on else FAINT, "l")
        f.d.line((90, y-52, 1850, y-52), fill=GRID, width=3)
        if on:
            u = ramp(i, t0+2, 12)
            for x, name, m, t, col, vals in DIALS:
                note = j == 1 and x == 1640
                chip(f, x, y-14*note, vals[j], 46, col, "c", u, 0.)
                if note:
                    chip(f, x, y+28, "되찾을 수 있다", 30, M, "c", u, 0.)
    f.d.line((90, 780, 1850, 780), fill=GRID, width=3)
    for x, s, col in ((720, "셋 다 작게", G), (1640, "셋 다 크게", R), (1180, "그 사이", Y)):
        if i >= lit[x]:
            frame_box(f, (x-216, 160, x+216, 884), col, 5, 16)
            chip(f, x, 836, s, 48, col, "c", ramp(i, lit[x]+2, 12), 0.)
    if i >= c[6]:
        chip(f, 100, 836, "내 게임은 어디쯤?", 48, WHITE, "l", ramp(i, c[6]+4, 12), 0.)
    return f.im


# ---- 17 · time it in your own game ------------------------------------------------------------------------------------------------------------------------

LIST = ("쓰러진 순간부터 다시 움직일 때까지 잰다", "그 사이에 나오는 것을 하나씩 적는다", "손이 쉬는 것은 줄인다", "졌다는 신호는 1초쯤 남긴다",
        "돌아온 자리가 안전한지 확인한다")


def s17(grab, i, n):
    c = starts("17")
    f = Frame("내 게임에서 재 보기", DRAWN)
    person(f, 300, 860, 2., "think", 1, G)
    clock(f, 500, 380, 96, (i/60 % 6)/6 if i < c[2] else .27, R)
    f.text(500, 520, "재 보기", 44, M)
    panel(f, (700, 186, 1850, 884), DEEP, GRID, 5, 24)
    for j, s in enumerate(LIST):
        y = 262+134*j
        t0 = c[j+1]
        on = i >= t0
        f.d.rounded_rectangle((744, y-30, 804, y+30), radius=10, outline=G if on else FAINT, width=5)
        f.text(840, y, s, 44, WHITE if on else FAINT, "l")
        if on:
            tick(f, 774, y, 22, G, 9, ramp(i, t0+4, 12))
    if i >= c[2]:
        u = ramp(i, c[2]+10, 12)
        chip(f, 840, 262+134+58, "쓰러지는 모습 · 글자 · 불러오기 · …", 32, M, "l", u, 0.)
    return f.im


# ---- 18 · answer ----------------------------------------------------------------------------------------------------------------------------------------------

def s18(grab, i, n):
    c = starts("18")
    k = 0 if i < c[2] else 1 if i < c[3] else 2 if i < c[4] else 3 if i < c[5] else 4
    m, t, on = at("18", i, k)
    by = {"snow": SNOW, "grace": GRACE, "fall": FALL, "stock": STOCK}[m]
    f = side(grab(m, t), "다시 손에 쥐여 주기", [], by, MUTE if m == "stock" else LIVE if on else STILL)
    rows = ((c[1], "2초 만에", "다시 손에", G), (c[2], "손이 쉬는 시간은", "줄이고", WHITE), (c[3], "잃은 것은", "짧고 또렷하게", WHITE),
            (c[4], "안전한 자리에", "돌려놓기", WHITE))
    for j, (t0, a, b, col) in enumerate(rows):
        y = 270+138*j
        u = ramp(i, t0+2, 12)
        if u > 0:
            chip(f, 1664, y, a, 44, col, "c", u, 0.)
            chip(f, 1664, y+58, b, 44, col, "c", u, 0.)
        else:
            f.d.line((1604, y+30, 1724, y+30), fill=GRID, width=5)
    if k == 4 and t >= KEPT:
        chip(f, 704, 86, "여덟 번째에 딸기!", 56, G, "c", clamp((t-KEPT)/.2), .86)
    return f.im


SCENES = {f"{n:02}": fn for n, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                s16, s17, s18), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
