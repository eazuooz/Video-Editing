"""GE15 · Why we start again after losing everything.

Every recording plays at its own speed unless the picture says otherwise. Marks follow positions and seconds read from the
recordings in 1920x1080 pixels. The road with the flags, the dungeon made of letters, the locked silhouettes, the empty frame
and the clock are our own drawings, not measurements. The two rows of rewards are our own Unity demonstration. No recording
here shows the player going down in Vampire Survivors or Hades II; where we speak of that rule the picture says so.
"""
import json
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageChops

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, PURPLE, R, WHITE, Y, Frame, blade, bow, bubble, burst, chest, chip, clamp,
                 clock, coin, cross, dashed, die, face, flag, foe, frame_box, gait, gauge, house, key, lock, mix, panel, person,
                 pic, pop, potion, ramp, ring, shade, shield, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
TIMER = (858, 44, 1056, 112)                           # Vampire Survivors: the game clock
ARMS, LEVEL = (2, 38, 252, 118), (1786, 0, 1920, 44)   # the weapons we hold; our level
OFFER, CARD = 36.6, (598, 114, 1305, 957)              # the level-up window opens; its place on the screen
ROWS = ((266, 430), (439, 600), (610, 772))            # its three offers
NAMES = (("King Bible", "Pummarola", "Spellbinder"), ("King Bible", "Whip", "Runetracer"), ("Lightning Ring", "King Bible", "Axe"))
GOLD, PURSE = (608, 112, 1312, 915), (836, 140, 1130, 214)   # the chest window at 13.0 s; the gold it gives
WEB, MENU, LEAF, DOWN = 27.0, 30.6, 34.0, 35.5         # Rescue Team DX: String Shot; the move menu; Razor Leaf; the enemy is gone
STAIRS, FLOOR, AGAIN = 56.0, 59.0, 65.6                # standing on the stairs; the B2F card; play goes on below
WORM, LEAFY, STEP = (1370, 760), (955, 480), (960, 545)
LIST, GLOW, AWAKE, OPENED = 16.5, 18.5, 19.4, 8.4      # Hades II hub: the weapon list; the flash; the new weapon; card IX opens
AXE_ROW, PRICE, NINE = (40, 176, 852, 284), (56, 730, 404, 990), (462, 190, 604, 372)
TEN = (612, 190, 754, 372)                             # the next card, which shows up dim once IX is open
GATE = (1102.5, 1150.5, 1193.5)                        # Elden Ring: the same cave mouth on three attempts
DIED, WON = (1130.5, 1174.3), 1218.0
OPEN, VIEW, FORT = 1362.3, 1368.9, (810, 445)          # the field is seen through the door; the still view; the castle in it
STAGE = (76, 476, 1829, 806)                           # the Unity capture without its own captions and numbers
FIRST = (2.65, 5.37, 6.72, 8.05, 9.42, 10.77)          # each pair of rewards appears: equal start numbers
SECOND = (14.0, 15.35, 16.7, 18.07, 19.42, 20.77)      # and with the right number raised by one
LEFT, RIGHT = (281, 373, 466, 560, 653, 746), (1065, 1158, 1251, 1343, 1436, 1530)   # where they stand in our picture

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
REFERENCE_SECONDS["17"] = max(11., REFERENCE_SECONDS["17"])
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

SURV = "뱀파이어 서바이버즈   ·   The Game Archivist   ·   poncle"
DX = "포켓몬 불가사의 던전 구조대 DX   ·   LongplayArchive   ·   Nintendo"
AXE = "하데스 II   ·   Jamaiplays   ·   CC BY"
HUB = "하데스 II   ·   ScatterGamez   ·   CC BY"
GRACE = "엘든 링   ·   Royalty Free Game Clips   ·   FromSoftware"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
LIVE = "실제 플레이   ·   1배속"
QUIET = "실제 플레이   ·   1배속   ·   소리 없음"
STILL = "실제 플레이   ·   정지 화면"
FAINT = "#7f958c"
LOW = (1908, 132, "r")                                 # where the credit goes when the game shows numbers in the top right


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
    if s == "01":                                      # the late part of the run, then its first minute
        return [("storm", 0, c[4], max(15.2, 27.4-c[4]/60), 27.4), ("field", c[4], n, .6, 18.)]
    if s == "04":                                      # the menu opens as cue 2 begins
        j = min(c[4]+336, max(c[4]+1, n-120))          # the card of the next floor has passed
        return [("dx", 0, c[4], max(23.4, MENU-c[2]/60), 37.4), ("dx", c[4], j, 55.6, 61.2), ("dx", j, n, AGAIN, 71.6)]
    if s == "05":                                      # the window opens as cue 2 begins
        return [("field", 0, c[3], max(28.6, OFFER-c[2]/60), 42.4)]
    if s == "06":
        return [("axe", 0, n, 3., 19.)]
    if s == "07":                                      # all six pairs are out as cue 4 begins
        return [("draw", max(0, c[4]-522), c[4], 2.2, 10.95), ("draw", c[4], n, 13.95, 21.4)]
    if s == "11":
        x = max(13.3, LIST-c[1]/60)                    # the list opens as cue 1 begins
        a = max(1, round((16.9-x)*60))
        b = max(a+54, c[2]-round((AWAKE-16.9)*60))     # the list waits: time to read it, and the new weapon comes in cue 2
        return [("hub", 0, a, x, 16.9), ("hub", a, b, 16.9, 16.9), ("hub", b, c[3], 16.9, 27.), ("hub", c[3], n, 6.6, 12.6)]
    if s == "12":
        d = part(c, 4, .45)
        return [("cave", 0, c[2], max(1098.6, 1102.3-c[1]/60), 1105.4), ("cave", c[2], c[3], 1129.2, 1133.4),
                ("cave", c[3], c[4], 1148.8, 1153.), ("cave", c[4], d, 1174.2, 1176.6), ("cave", d, c[5], 1192.4, 1196.),
                ("cave", c[6], n, 1217.4, 1221.)]
    if s == "13":                                      # the field shows as cue 1 begins; then the look towards the castle
        j = part(c, 1, .5)
        return [("cave", 0, j, max(1357., OPEN-c[1]/60), 1366.), ("cave", j, n, 1367.9, VIEW)]
    if s == "17":
        return [("storm", 0, c[1], 15.4, 20.), ("cave", c[2], c[3], max(1362., 1369.8-(c[3]-c[2])/60), 1370.),
                ("hub", c[3], n, 18.6, 24.)]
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
    """The dungeon recording's own sound, at the same second as the picture. The other recordings stay silent."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m == "dx" and (not speed or speed[0] == 1.) and b-a >= 84:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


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
    pic(f, img, x, y, a-x, b-y, crop)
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


def gem(f, x, y, r, c="#ff6f6f"):
    p = [(x+r*sin(2*pi*k/6), y-r*sin(2*pi*k/6+pi/2)) for k in range(6)]
    f.d.polygon(p, fill=c)
    f.d.polygon([p[0], p[1], (x, y)], fill="#ffa39a")
    f.d.polygon([p[5], p[0], (x, y)], fill="#ff8a84")


def thing(f, kind, x, y, k=1.):
    """One of the three rewards of the demonstration."""
    if kind == "p":
        potion(f, x, y+6*k, .36*k)
    elif kind == "g":
        gem(f, x, y, 28*k)
    else:
        coin(f, x, y, 28*k)


def castle(f, x, y, k=1., c="#2c4039"):
    """A far castle on a rock; (x, y) is the middle of its foot."""
    d = f.d
    d.polygon([(x-150*k, y), (x-120*k, y-70*k), (x+120*k, y-70*k), (x+150*k, y)], fill=c)
    for a, w, h in ((-92, 44, 150), (-30, 56, 210), (48, 40, 170), (100, 34, 120)):
        d.rectangle((x+(a-w/2)*k, y-(70+h)*k, x+(a+w/2)*k, y-70*k), fill=c)
        for q in (-1, 0, 1):
            d.rectangle((x+(a+q*w*.36-w*.11)*k, y-(84+h)*k, x+(a+q*w*.36+w*.11)*k, y-(70+h)*k), fill=c)
    d.polygon([(x-58*k, y-280*k), (x-30*k, y-340*k), (x-2*k, y-280*k)], fill=c)


_DARK = {}


def dark(f, name, box, draw, c="#2c4039"):
    """The outline of one of our pictures, filled with one colour: something we have not met yet."""
    if name not in _DARK:
        t = Frame("", "")
        t.d.rectangle((0, 0, 1920, 1080), fill=BG)
        draw(t)
        cut = t.im.crop(box)
        _DARK[name] = ImageChops.difference(cut, Image.new("RGB", cut.size, BG)).convert("L").point(lambda v: 255 if v > 12 else 0)
    mask = _DARK[name]
    f.im.paste(Image.new("RGB", mask.size, c), box[:2], mask)


# ---- 01 · everything is lost, and we start again ----------------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    m, t, on = at("01", i)
    f = full(grab(m, t), SURV, QUIET if on else STILL, LOW)
    if i < c[4]:
        if i < c[1]:
            chip(f, 90, 196, "뱀파이어 서바이버즈", 64, Y, "l", ramp(i, 6, 12), .84)
        elif i < c[2]:
            u = ramp(i, c[1]+4, 10)
            if u > .5:
                frame_box(f, TIMER, Y, 6, 10)
            chip(f, 957, 168, "게임 시계 20분", 52, Y, "c", u, .84)
        else:
            u, gone = ramp(i, c[2]+4, 10), i >= c[3]+6
            if u > .5:
                frame_box(f, ARMS, R, 6, 10)
                frame_box(f, LEVEL, R, 6, 6)
            chip(f, 20, 164, "모은 무기", 44, R if gone else WHITE, "l", u, .84)
            chip(f, 1776, 22, "레벨", 40, R if gone else WHITE, "r", u, .84)
            if gone:
                v = ramp(i, c[3]+6, 10)
                cross(f, 127, 78, 30, R, 10)
                cross(f, 1853, 22, 18, R, 8)
                chip(f, 960, 300, "쓰러지면 전부 사라진다", 64, R, "c", v, .88)
                chip(f, 960, 384, "규칙 설명   ·   이 녹화에 쓰러지는 장면은 없다", 30, M, "c", v, .8)
        return f.im
    u = ramp(i, c[4]+4, 10)
    if i < c[5]:
        if u > .5:
            frame_box(f, TIMER, G, 6, 10)
        chip(f, 957, 168, "같은 판의 처음   ·   게임 시계 0분대", 48, G, "c", u, .84)
    elif i < c[6]:
        chip(f, 960, 230, "다 잃고 처음부터인데, 왜 또 시작할까?", 60, Y, "c", ramp(i, c[5]+2, 10), .88)
    else:
        badge_chip(f, 560, 230, 1, "판이 매번 달라진다", ramp(i, c[6]+2, 10))
        badge_chip(f, 1290, 230, 2, "다음에 볼 것이 남아 있다", ramp(i, c[7]+2, 10))
    return f.im


def badge_chip(f, x, y, n, words, u, c=G, size=48):
    """A numbered answer on a recording, centred on x."""
    box = chip(f, x+30, y, words, size, c, "c", u, .88)
    if box and u > .5:
        badge(f, box[0]-36, y, n, c, 28)


# ---- 02 · where a fall sends us back ---------------------------------------------------------------------------------

def s02(grab, i, n):
    c = starts("02")
    f = Frame("쓰러지면 어디로 돌아갈까", DRAWN)
    gy, far, posts = 470, 1580, (640, 1040, 1400)
    f.line(140, gy, 1780, gy, GRID, 6)
    house(f, 230, gy, .9)
    for x in posts:
        flag(f, x, gy, .8, G, i/9)
    trip = part(c, 0, .78)
    if i < trip:
        u = clamp((i-6)/max(1, trip-6))
        person(f, mix(340, far-20, u), gy, .62, gait(u*9), 1, G)
    else:
        person(f, far, gy, .62, "fall", 1, FAINT, tilt=18*ramp(i, trip, 8))
        if ramp(i, trip+4, 8) > .4:
            cross(f, far, gy-222, 26, R, 10)
    if i >= c[1]:
        u = ramp(i, c[1]+4, 22)
        traced(f, bow((far-30, gy-196), (posts[2]+56, gy-176), 70), u, G, 8, True)
        if u > .9:
            person(f, posts[2]+60, gy, .62, "stand", 1, G)
        f.text(posts[2], gy+62, "바로 앞 저장 지점", 40, G if i < c[2] else FAINT)
    if i >= c[2]:
        u = ramp(i, c[2]+4, 30)
        traced(f, bow((far-30, gy-196), (300, gy-176), 112), u, R, 8, True)
        if u > .9:
            person(f, 330, gy, .62, "stand", 1, R)
        f.text(250, gy+62, "맨 처음", 46, R)
    if i >= c[3]:
        f.text(330, 670, "키운 것 · 모은 것", 40, M)
        gone = i >= part(c, 3, .5)
        for j, x in enumerate((700, 1000, 1300)):
            if ramp(i, c[3]+4+6*j, 10) <= .4:
                continue
            panel(f, (x-130, 596, x+130, 744), DEEP, R if gone else GRID, 5, 20)
            if j == 0:
                f.text(x, 668, "Lv. 12", 56, FAINT if gone else Y)
            elif j == 1:
                for q in (-56, 0, 56):
                    coin(f, x+q, 670, 30)
            else:
                blade(f, x, 690, .56, .7)
            if gone and ramp(i, part(c, 3, .5)+5*j, 8) > .4:
                cross(f, x, 670, 46, R, 12)
    if i >= c[4]:
        keep = f.im.copy()
        f.text(640, 814, "영구 사망 (Permadeath)", 64, Y)
        blended(f, keep, ramp(i, c[4]+2, 12))
    if i >= c[5]:
        u = ramp(i, c[5]+4, 12)
        traced(f, [(1090, 814), (1210, 814)], u, WHITE, 8, True)
        if u > .5:
            f.text(1500, 814, "이 규칙이 중심인 갈래", 46, WHITE)
    return f.im


# ---- 03 · a dungeon made of letters ----------------------------------------------------------------------------------

SIDE, OX, OY = 40, 100, 200
MAPS = {
    "A": dict(rooms=((2, 2, 9, 6), (14, 1, 23, 5), (12, 8, 21, 11), (2, 9, 7, 11)),
              halls=((10, 4), (11, 4), (12, 4), (13, 4), (17, 6), (17, 7), (8, 10), (9, 10), (10, 10), (11, 10), (4, 7), (4, 8)),
              me=(4, 4), foe=(18, 3), loot=((20, 9), (4, 10))),
    "B": dict(rooms=((1, 1, 6, 4), (10, 2, 17, 7), (20, 1, 24, 6), (4, 8, 12, 11), (16, 9, 24, 11)),
              halls=((7, 3), (8, 3), (9, 3), (18, 4), (19, 4), (5, 5), (5, 6), (5, 7), (13, 10), (14, 10), (15, 10)),
              me=(2, 2), foe=(13, 4), loot=((22, 3), (20, 10))),
    "C": dict(rooms=((1, 1, 11, 5), (15, 1, 24, 4), (13, 7, 22, 11), (2, 8, 8, 11)),
              halls=((12, 3), (13, 3), (14, 3), (18, 5), (18, 6), (9, 9), (10, 9), (11, 9), (12, 9), (5, 6), (5, 7)),
              me=(4, 3), foe=(9, 3), loot=((20, 2), (16, 9))),
    "D": dict(rooms=((3, 1, 10, 4), (14, 1, 20, 6), (1, 7, 7, 11), (11, 8, 24, 11)),
              halls=((11, 3), (12, 3), (13, 3), (5, 5), (5, 6), (8, 9), (9, 9), (10, 9), (17, 7)),
              me=(5, 2), foe=(19, 10), loot=((2, 9), (22, 9))),
}


def spot(c, r):
    return OX+c*SIDE+SIDE/2, OY+r*SIDE+SIDE/2


def dungeon(f, name, me=None, enemy=None, down=False):
    """Rooms, passages and treasure. The @ is us and the Z is a monster, as in the old games drawn with letters."""
    m = MAPS[name]
    for c0, r0, c1, r1 in m["rooms"]:
        f.d.rectangle((OX+c0*SIDE+8, OY+r0*SIDE+8, OX+(c1+1)*SIDE-8, OY+(r1+1)*SIDE-8), fill="#0f1e1a", outline=M, width=3)
        for a in range(c0+1, c1):
            for b in range(r0+1, r1):
                x, y = spot(a, b)
                f.d.ellipse((x-2, y-2, x+2, y+2), fill="#48635b")
    for a, b in m["halls"]:
        x, y = spot(a, b)
        f.d.rectangle((x-9, y-9, x+9, y+9), fill="#4a625b")
    for a, b in m["loot"]:
        x, y = spot(a, b)
        f.d.polygon([(x, y-13), (x+11, y), (x, y+13), (x-11, y)], fill=Y)
    x, y = spot(*(enemy or m["foe"]))
    f.text(x, y-2, "Z", 36, R)
    x, y = spot(*(me or m["me"]))
    f.text(x, y-3, "@", 36, R if down else G)
    if down:
        cross(f, x, y, 22, R, 8)


def trait(f, y, n, words, u, c=G):
    if u <= 0:
        return
    keep = f.im.copy()
    panel(f, (1180, y-50, 1840, y+50), DEEP, c, 5, 20)
    badge(f, 1240, y, n, c, 28)
    f.text(1290, y, words, 42, WHITE, "l")
    blended(f, keep, u)


def s03(grab, i, n):
    c = starts("03")
    f = Frame("글자로 그린 던전", DRAWN+"   ·   실제 게임 화면 아님")
    f.text(1510, 232, "로그 (Rogue) · 1980", 50, Y)
    keep = f.im.copy()
    u, me, enemy, down, note = 1., None, None, False, ""
    if i < c[1]:
        name, u = "A", ramp(i, 8, 16)
    elif i < c[2]:
        a, b = part(c, 1, .3), part(c, 1, .66)
        name = "A" if i < a else "B" if i < b else "C"
        u = 1. if i < a else ramp(i, a, 10) if i < b else ramp(i, b, 10)
        note = "새 게임 "+("1" if i < a else "2" if i < b else "3")
    elif i < c[3]:
        name = "C"
        moves = [part(c, 2, q) for q in (.12, .36, .58, .8)]
        walk = [ramp(i, q, 9) for q in moves]
        me, enemy = (4+walk[0]+walk[2], 3), (9-walk[1]-walk[3], 3)
        turn = sum(i >= q+9 for q in moves)
        note = "적의 차례" if turn in (1, 3) else "내 차례"
    else:
        hit, wipe = part(c, 3, .22), part(c, 3, .56)
        if i < wipe:
            name, me, enemy, down = "C", (6, 3), (7, 3), i >= hit
            u = 1-ramp(i, hit+18, max(4, wipe-hit-18))
            note = "쓰러짐" if down else "적의 차례"
        else:
            name, u, note = "D", ramp(i, wipe, 12), "처음부터 · 새 던전"
    dungeon(f, name, me, enemy, down)
    if down and i < part(c, 3, .22)+8:
        burst(f, *spot(6, 3), .5, R, i/3)
    blended(f, keep, u)
    if note:
        col = R if note in ("적의 차례", "쓰러짐") else G if note in ("내 차례", "처음부터 · 새 던전") else M
        f.text(620, 764, note, 46, col)
    trait(f, 340, 1, "할 때마다 새 던전", ramp(i, c[1]+4, 12))
    trait(f, 460, 2, "차례 주고받기", ramp(i, c[2]+4, 12))
    trait(f, 580, 3, "쓰러지면 처음부터", ramp(i, c[3]+4, 12))
    if i >= c[4]:
        keep = f.im.copy()
        frame_box(f, (1162, 274, 1858, 646), Y, 6, 26)
        f.text(1510, 716, "로그라이크 (Roguelike)", 54, Y)
        f.text(1510, 786, "로그와 닮은 게임", 36, M)
        blended(f, keep, ramp(i, c[4]+4, 12))
    return f.im


# ---- 04 · taking turns in a dungeon that changes ---------------------------------------------------------------------

def s04(grab, i, n):
    c = starts("04")
    m, t, on = at("04", i)
    f = full(grab(m, t), DX, LIVE if on else STILL, (12, 25, "l"))
    if i < c[1]:
        chip(f, 90, 150, "포켓몬 불가사의 던전 구조대 DX", 56, Y, "l", ramp(i, 6, 12), .84)
    elif i < c[4]:
        if WEB <= t < MENU-.1:
            u = clamp((t-WEB)/.2)
            chip(f, 960, 150, "적의 차례", 56, R, "c", u, .86)
            if t < WEB+1.4:
                ring(f, WORM[0], WORM[1], 104, R, u, 8)
        elif MENU-.1 <= t < LEAF:
            chip(f, 960, 150, "내 차례   ·   고르는 동안 모두 멈춤", 52, G, "c", clamp((t-MENU+.1)/.2), .86)
        elif LEAF <= t < DOWN:
            chip(f, 960, 150, "잎날가르기 (Razor Leaf)", 52, G, "c", clamp((t-LEAF)/.2), .86)
        elif t >= DOWN:
            chip(f, 960, 150, "적을 쓰러뜨렸다", 56, G, "c", clamp((t-DOWN)/.2), .86)
    elif i < c[5]:
        chip(f, 960, 150, "계단   →   다음 층", 56, Y, "c", ramp(i, c[4]+4, 10), .86)
        if STAIRS <= t < 57.4:
            ring(f, STEP[0], STEP[1], 124, Y, clamp((t-STAIRS)/.25), 8)
    elif i < c[6]:
        u = ramp(i, c[5]+4, 10)
        chip(f, 960, 150, "들어갈 때마다 구조가 바뀐다", 54, Y, "c", u, .88)
        chip(f, 960, 226, "닌텐도의 공식 소개", 30, M, "c", u, .8)
    else:
        chip(f, 470, 150, "바뀌는 던전", 52, G, "c", ramp(i, c[6]+2, 10), .88)
        chip(f, 900, 150, "차례 주고받기", 52, G, "c", ramp(i, part(c, 6, .3), 10), .88)
    return f.im


# ---- 05 · only a part of it: roguelite ------------------------------------------------------------------------------------

def s05(grab, i, n):
    c = starts("05")
    if i < c[3]:
        m, t, on = at("05", i)
        f = full(grab(m, t), SURV, QUIET if on else STILL, LOW)
        if i < c[1]:
            u = ramp(i, part(c, 0, .45), 12)
            chip(f, 960, 196, "로그라이트 (Roguelite)", 64, Y, "c", u, .88)
            chip(f, 960, 282, "세 가지 가운데 일부만", 38, WHITE, "c", u, .84)
        elif i < c[2]:
            chip(f, 960, 196, "차례가 없다   ·   적이 쉬지 않고 온다", 50, WHITE, "c", ramp(i, c[1]+4, 10), .86)
        elif t >= OFFER+.45:
            u = clamp((t-OFFER-.45)/.3)
            for j, (a, b) in enumerate(ROWS):
                if u > .3+.2*j:
                    frame_box(f, (CARD[0]+6, a, CARD[2]-6, b), Y, 6, 8)
                    badge(f, CARD[0]-40, (a+b)/2, j+1, Y, 30)
            chip(f, 1620, 690, "후보 셋", 64, Y, "c", u, .86)
        return f.im
    if i < c[6]:
        f = Frame("레벨이 오를 때마다 나오는 후보", SURV+"   ·   정지 화면")
        when = (c[3]-20, c[3]+4, c[4]+4)
        for j, (x, sec, order) in enumerate(((330, 41., "먼저"), (960, 84.1, "그 뒤"), (1590, 106., "더 뒤"))):
            u = ramp(i, when[j], 12)
            if u <= 0:
                continue
            keep = f.im.copy()
            cell(f, grab("field", sec), CARD, (x-220, 178, x+220, 703), Y if j == sum(i >= q for q in when)-1 else GRID)
            f.text(x, 738, order, 36, WHITE)
            f.text(x, 782, " · ".join(NAMES[j]), 25, M)
            blended(f, keep, u)
        if i >= c[5]:
            keep = f.im.copy()
            f.text(960, 846, "무엇이 나올지 모른다   →   판마다 다른 싸움", 44, Y)
            blended(f, keep, ramp(i, c[5]+4, 12))
        return f.im
    if i < c[7]:
        f = Frame("금화는 남는다", SURV+"   ·   정지 화면")
        box = (150, 190, 630, 738)
        cell(f, grab("storm", 13.), GOLD, box, GRID)
        k = (box[2]-box[0])/(GOLD[2]-GOLD[0])
        mark = tuple(round(box[j % 2]+(PURSE[j]-GOLD[j % 2])*k) for j in range(4))
        u = ramp(i, c[6]+6, 12)
        if u > .4:
            frame_box(f, (mark[0]-6, mark[1]-6, mark[2]+6, mark[3]+6), Y, 6, 10)
        f.text(390, 782, "이번 판에서 얻은 금화", 36, M)
        traced(f, [(660, 250), (840, 250), (840, 430), (1010, 430)], ramp(i, c[6]+14, 20), Y, 8, True)
        v = ramp(i, part(c, 6, .4), 12)
        if v > 0:
            keep = f.im.copy()
            panel(f, (1040, 230, 1780, 640), DEEP, G, 5, 26)
            f.text(1410, 290, "다음 판", 50, G)
            for q, x in enumerate((1200, 1410, 1620)):
                panel(f, (x-84, 360, x+84, 528), BG, GRID, 4, 18)
                if q == 0:
                    blade(f, x, 462, .5, .7)
                elif q == 1:
                    shield(f, x, 444, .56, G)
                else:
                    potion(f, x, 456, .56, R)
                f.text(x+54, 384, "+", 44, Y)
            f.text(1410, 586, "금화로 능력을 사 둔다", 40, WHITE)
            f.text(1410, 700, "모은 금화가 다음 판을 조금 돕는다", 44, Y)
            f.text(1410, 764, "스팀 상점 소개를 따름", 30, M)
            blended(f, keep, v)
        return f.im
    f = Frame("두 이름 사이의 선", DRAWN)
    u = ramp(i, c[7]+4, 12)
    keep = f.im.copy()
    f.text(500, 430, "로그라이크", 84, G)
    f.text(1420, 430, "로그라이트", 84, Y)
    for q, col in ((-1.3, GRID), (1.1, GRID), (0., WHITE)):
        x = 960+110*sin((i-c[7])/16+q)
        for y in range(250, 620, 44):
            f.line(x, y, x, y+26, col, 7)
    f.text(960, 720, "어디서 가르는지는 사람마다 조금씩 다르다", 46, M)
    blended(f, keep, u)
    return f.im


# ---- 06 · the same frame with quick action ------------------------------------------------------------------------------

def s06(grab, i, n):
    c = starts("06")
    m, t, on = at("06", i)
    k = 1080/1020                                      # the viewers' chat below this line is left out
    f = full(grab(m, t).crop((0, 0, 1813, 1020)).resize((1920, 1080), Image.Resampling.BILINEAR), AXE,
             QUIET if on else STILL, (1908, 132, "r"))
    if i < c[1]:
        chip(f, 130, 200, "하데스 II", 64, Y, "l", ramp(i, 6, 12), .84)
        chip(f, 960, 200, "빠른 액션", 60, WHITE, "c", ramp(i, part(c, 0, .55), 10), .86)
    elif i < c[2]:
        chip(f, 960, 200, "쉴 새 없이 피하고 때린다", 56, WHITE, "c", ramp(i, c[1]+4, 10), .86)
    elif i < c[3]:
        u = ramp(i, c[2]+4, 10)
        if u > .5:
            frame_box(f, (6, round(372*k), round(96*k), round(572*k)), Y, 6, 12)
        chip(f, 130, 500, "이번 판에 받은 힘", 46, Y, "l", u, .86)
        chip(f, 960, 200, "신들이 주는 힘은 판마다 다르다", 54, Y, "c", u, .88)
        chip(f, 960, 278, "스팀 상점 소개를 따름", 28, M, "c", u, .8)
    else:
        u = ramp(i, c[3]+4, 10)
        if u > .5:
            frame_box(f, (round(590*k), 8, round(1345*k), round(88*k)), G, 6, 10)
        chip(f, 960, 200, "같은 보스   ·   판마다 다른 싸움", 56, G, "c", u, .88)
    return f.im


# ---- 07 · the start number ----------------------------------------------------------------------------------------------

def s07(grab, i, n):
    c = starts("07")
    m, t, on = at("07", i)
    f = Frame("판마다 달라지는 순서는 어떻게 만들까", OURS+("" if on else "   ·   정지 화면"))
    top = 330
    pic(f, grab(m, t), 84, top, STAGE[2]-STAGE[0], STAGE[3]-STAGE[1], STAGE)
    frame_box(f, (84, top, 84+STAGE[2]-STAGE[0], top+STAGE[3]-STAGE[1]), GRID, 4, 6)
    y = top+595-STAGE[1]
    second = i >= c[4]
    shown = ramp(i, max(0, c[1]-8), 12)
    for x, name, num, col in ((526, "기계 A", "123", G), (1402, "기계 B", "124" if second else "123", Y if second else G)):
        f.text(x, 190, name, 34, M)
        if shown > 0:
            keep = f.im.copy()
            panel(f, (x-250, 222, x+250, 310), DEEP, col, 5, 20)
            f.text(x, 264, "시작 숫자  "+num, 50, col)
            blended(f, keep, shown)
    if c[2] <= i < c[3] or (second and i < c[5]):
        beat = .5+.5*sin((i-(c[4] if second else c[2]))/5)
        for x in ((1402,) if second else (526, 1402)):
            frame_box(f, (x-262, 210, x+262, 322), tint(GRID, WHITE, beat), 5, 24)
    out = sum(t >= q for q in (SECOND if second else FIRST))
    for j in range(out):
        if second:
            cross(f, RIGHT[j], y+78, 15, R, 7)
        else:
            tick(f, RIGHT[j], y+78, 17, G, 7)
    if not second and i >= c[3]:
        words = "여섯 개 모두 같은 순서" if out == 6 else f"지금까지 {out}개 모두 같다"
        f.text(960, 736, words, 46, G)
    if second and c[5] <= i < c[6]:
        f.text(960, 736, "순서가 달라졌다", 50, R)
    if i >= c[6]:
        keep = f.im.copy()
        f.text(960, 740, "시드 (Seed)   =   이 시작 숫자", 60, Y)
        for x in (526, 1402):
            frame_box(f, (x-262, 210, x+262, 322), Y, 6, 24)
        blended(f, keep, ramp(i, c[6]+4, 12))
    if i >= c[7]:
        keep = f.im.copy()
        f.text(960, 832, "판마다 시드를 바꾼다   →   판마다 다른 던전", 42, WHITE)
        blended(f, keep, ramp(i, c[7]+4, 12))
    return f.im


# ---- 08 · many runs from a little material -----------------------------------------------------------------------------

def s08(grab, i, n):
    c = starts("08")
    if i < c[1]:
        f = Frame("적은 재료로 여러 판", DRAWN)
        for q, x in enumerate((300, 450)):
            if ramp(i, 6+8*q, 10) > .4:
                person(f, x, 600, .9, "stand", 1, G if q == 0 else BLUE)
        f.text(375, 668, "작은 팀", 48, Y)
        u = ramp(i, part(c, 0, .35), 14)
        if u > 0:
            keep = f.im.copy()
            panel(f, (760, 300, 1040, 560), DEEP, G, 5, 22)
            f.text(900, 350, "무대 하나", 38, G)
            foe(f, 850, 470, .42)
            foe(f, 950, 470, .42, PURPLE)
            die(f, 1140, 430, .8, 5)
            for q in range(3):
                panel(f, (1300, 250+q*130, 1700, 350+q*130), BG, GRID, 4, 16)
                f.text(1380, 300+q*130, f"판 {q+1}", 40, WHITE)
                for w, kind in enumerate(("pgc", "cpg", "gcp")[q]):
                    thing(f, kind, 1500+w*70, 300+q*130, .8)
            traced(f, [(1050, 430), (1085, 430)], 1, M, 6)
            traced(f, [(1200, 430), (1280, 430)], 1, M, 6, True)
            blended(f, keep, u)
        return f.im
    if i < c[3]:
        f = Frame("같은 들판, 같은 적", SURV+"   ·   정지 화면")
        cell(f, grab("field", 2.), None, (120, 190, 920, 640), GRID)
        cell(f, grab("storm", 20.), None, (1000, 190, 1800, 640), GRID, ramp(i, c[1]+10, 12))
        f.text(520, 678, "판의 처음", 38, M)
        if i >= c[1]+10:
            f.text(1400, 678, "20분 뒤", 38, M)
        if i >= part(c, 1, .5):
            keep = f.im.copy()
            f.text(960, 748, "들판도 적도 같은 그림을 다시 쓴다", 50, G)
            blended(f, keep, ramp(i, part(c, 1, .5), 12))
        if i >= c[2]:
            keep = f.im.copy()
            f.text(960, 826, "새로 그릴 무대가 적게 든다", 50, Y)
            blended(f, keep, ramp(i, c[2]+4, 12))
        return f.im
    f = Frame("한 사람이 만들기 시작한 게임", DRAWN)
    person(f, 470, 720, 1.3, "think", 1, G)
    keep = f.im.copy()
    panel(f, (820, 290, 1760, 660), DEEP, GRID, 5, 26)
    f.text(1290, 370, "뱀파이어 서바이버즈", 56, Y)
    f.text(1290, 468, "처음에는 한 사람이 만들기 시작", 46, WHITE)
    f.text(1290, 548, "그림은 구입한 에셋 꾸러미를 활용", 40, M)
    f.text(1290, 614, "위키백과를 따름", 28, FAINT)
    blended(f, keep, ramp(i, c[3]+4, 12))
    if i >= c[4]:
        u = ramp(i, c[4]+2, 12)
        keep = f.im.copy()
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
        for x in (900, 1020):
            f.d.rounded_rectangle((x-36, 300, x+36, 520), radius=16, fill=Y)
        f.text(960, 640, "그런데, 잠깐", 80, Y)
        blended(f, keep, u)
    return f.im


# ---- 09 · shuffling alone ----------------------------------------------------------------------------------------------

RUNS = ("pggpcp", "cppcgc", "gcppgc", "pcgcpg", "cgpgcp", "gpcpgg", "ppgcgc", "cgcppg", "gpgcpc", "pcpggc")


def row(f, y, label, order, u=1., col=WHITE):
    if u <= 0:
        return
    keep = f.im.copy()
    f.text(790, y, label, 38, col)
    for w, kind in enumerate(order):
        thing(f, kind, 920+w*112, y, .9)
    blended(f, keep, u)


def s09(grab, i, n):
    c = starts("09")
    if i < c[2]:
        f = Frame("섞기만 해서는", DRAWN)
        panel(f, (140, 220, 600, 520), DEEP, Y, 5, 26)
        f.text(370, 276, "재료는 세 가지", 44, Y)
        for w, kind in enumerate("pgc"):
            thing(f, kind, 250+w*120, 400, 1.5)
        for q in range(3):
            row(f, 260+q*110, f"판 {q+1}", RUNS[q], ramp(i, part(c, 0, .2+.22*q), 12))
        if i >= c[1]:
            u = ramp(i, c[1]+4, 12)
            keep = f.im.copy()
            w = 1180
            h = round(w*(STAGE[3]-STAGE[1])/(STAGE[2]-STAGE[0]))
            cell(f, grab("draw", 21.3), STAGE, (370, 580, 370+w, 580+h), Y)
            f.text(960, 580+h+44, "아까 시연에 나온 것도   물약 · 보석 · 동전   세 가지", 40, WHITE)
            blended(f, keep, u)
        return f.im
    f = Frame("같은 것의 되풀이", DRAWN)
    roll = (i-c[2])*1.6
    for q in range(12):
        y = 250+q*96-roll % 96
        if 190 < y < 700:
            k = q+int(roll//96)
            row(f, y, f"판 {k+4}", RUNS[k % len(RUNS)], 1., M)
    f.d.rectangle((700, 150, 1700, 200), fill=BG)
    f.line(86, 145, 1834, 145, GRID, 3)
    f.d.rectangle((700, 690, 1700, 900), fill=BG)
    tired = ramp(i, c[2]+10, max(20, c[3]-c[2]))
    face(f, 380, 430, 1.3, 0., .9*tired, 0., 0.)
    f.text(380, 746, "또 이거네", 44, tint(BG, M, tired))
    if i >= c[3]:
        u = ramp(i, c[3]+4, 14)
        keep = f.im.copy()
        f.text(1200, 742, "처음 보는 것", 40, M, "r")
        gauge(f, 1230, 724, 420, 36, .62*(1-ramp(i, c[3]+8, max(20, n-c[3]-30))), G)
        f.text(960, 822, "몇 판 뒤에는 다 본 것처럼 느껴진다", 48, R)
        blended(f, keep, u)
    return f.im


# ---- 10 · something to see next ----------------------------------------------------------------------------------------

def s10(grab, i, n):
    c = starts("10")
    f = Frame("무엇이 다시 시작하게 할까", DRAWN)
    person(f, 330, 760, 1.1, "think", 1, G)
    if i < c[1]:
        f.text(330, 330, "?", 150, tint(BG, Y, ramp(i, 8, 12)))
    else:
        if ramp(i, c[1]+2, 10) > .4:
            bubble(f, (110, 220, 560, 400), (330, 470), ["다음엔", "뭐가 나올까?"], 50, Y, Y)
    boxes = ((860, "아직 못 만난 적", c[2]+4), (1220, "못 써 본 무기", part(c, 2, .55)), (1580, "못 가 본 곳", c[3]+4))
    seen = i >= c[4]+6
    for j, (x, name, start) in enumerate(boxes):
        u = ramp(i, start, 12)
        if u <= 0:
            continue
        keep = f.im.copy()
        panel(f, (x-160, 250, x+160, 640), DEEP, Y if seen else GRID, 5, 24)
        ink = tint("#2c4039", "#5b7a70", ramp(i, c[4]+6, 14))
        if j == 0:
            dark(f, "foe", (x-150, 300, x+150, 600), lambda t: foe(t, 860, 470, 1.25), ink)
        elif j == 1:
            dark(f, "blade", (x-150, 290, x+150, 620), lambda t: blade(t, 1220, 480, 1.25, .5), ink)
        else:
            castle(f, x, 580, .78, ink)
        lock(f, x+104, 574, .36, Y if seen else M)
        f.text(x, 690, name, 40, WHITE)
        blended(f, keep, u)
    if i >= c[4]:
        keep = f.im.copy()
        f.text(1220, 790, "잠겨 있어도, 있다는 것은 미리 보여 준다", 46, Y)
        blended(f, keep, ramp(i, c[4]+6, 12))
    return f.im


# ---- 11 · what opens at the hub -----------------------------------------------------------------------------------------

def s11(grab, i, n):
    c = starts("11")
    if i >= c[5]:
        f = Frame("돌아올 때마다 늘어나는 것", HUB+"   ·   정지 화면")
        cell(f, grab("hub", 20.5), (530, 70, 1650, 700), (120, 200, 880, 628), G)
        cell(f, grab("hub", 10.5), (10, 180, 770, 608), (1040, 200, 1800, 628), G, ramp(i, c[5]+10, 12))
        f.text(500, 682, "새 무기", 50, G)
        if i >= c[5]+10:
            f.text(1420, 682, "새 카드", 50, G)
        if i >= part(c, 5, .4):
            keep = f.im.copy()
            f.text(960, 790, "지고 돌아올 때마다 볼 것이 하나씩 늘어난다", 52, Y)
            blended(f, keep, ramp(i, part(c, 5, .4), 12))
        return f.im
    m, t, on = at("11", i)
    f = full(grab(m, t), HUB, QUIET if on else STILL)
    if i < c[1] and t < LIST-.05:
        u = ramp(i, 6, 12)
        chip(f, 120, 130, "하데스 II   ·   거점", 58, Y, "l", u, .84)
        chip(f, 120, 206, "쓰러지면 여기로 돌아온다 (공개 자료)   ·   이 녹화에 그 장면은 없다", 28, M, "l", u, .8)
    elif i < c[3]:
        if LIST-.05 <= t < 17.5:
            u = clamp((t-LIST)/.2) if on else 1.
            frame_box(f, AXE_ROW, Y, 6, 10)
            frame_box(f, PRICE, G, 6, 10)
            chip(f, PRICE[0]+4, PRICE[1]-44, "드는 재료", 44, G, "l", u, .86)
            chip(f, 1380, 210, "모아 온 재료   →   새 무기", 52, Y, "c", u, .86)
        elif t >= AWAKE:
            chip(f, 440, 420, "새 도끼가 열렸다", 60, G, "c", clamp((t-AWAKE)/.3), .86)
    else:
        chip(f, 1110, 726, "능력을 붙이는 카드", 46, Y, "c", ramp(i, c[3]+4, 10), .86)
        if t < OPENED-.1:
            frame_box(f, NINE, Y, 6, 10)
            chip(f, 628, 282, "흐린 카드 = 아직 안 연 카드", 38, WHITE, "l", ramp(i, c[3]+8, 10), .86)
        elif t >= OPENED+1.2:
            frame_box(f, NINE, G, 8, 10)
            chip(f, 533, 424, "새로 열렸다", 42, G, "c", clamp((t-OPENED-1.2)/.3), .9)
            if t >= OPENED+1.8:
                frame_box(f, TEN, Y, 6, 10)
                chip(f, 772, 150, "다음에 열 카드", 38, Y, "r", clamp((t-OPENED-1.8)/.3), .9)
    return f.im


# ---- 12 · the same view three times --------------------------------------------------------------------------------------

def tally(f, tries, falls, won=False):
    chip(f, 1890, 112, f"도전 {tries}", 50, G if won else WHITE, "r", 1., .84)
    if falls:
        chip(f, 1890, 190, f"쓰러짐 {falls}", 44, R, "r", 1., .84)
    if won:
        chip(f, 1890, 190 if not falls else 264, "이겼다", 50, G, "r", 1., .84)


def s12(grab, i, n):
    c = starts("12")
    if c[5] <= i < c[6]:
        f = Frame("같은 풍경을 세 번", GRACE+"   ·   정지 화면")
        for j, (x, sec) in enumerate(zip((30, 660, 1290), GATE)):
            u = ramp(i, c[5]+2+8*j, 12)
            if u <= 0:
                continue
            keep = f.im.copy()
            cell(f, grab("cave", sec), None, (x, 250, x+600, 588), R)
            f.text(x+300, 204, ("첫 번째", "두 번째", "세 번째")[j], 44, WHITE)
            blended(f, keep, u)
        if i >= part(c, 5, .35):
            keep = f.im.copy()
            f.text(960, 690, "막히면 같은 풍경만 다시 본다", 56, R)
            f.text(960, 776, "막히는 사람이 많을수록 이런 사람도 늘어난다", 40, M)
            blended(f, keep, ramp(i, part(c, 5, .35), 12))
        return f.im
    m, t, on = at("12", i)
    f = full(grab(m, t), GRACE, "실제 플레이   ·   소리 없는 녹화" if on else STILL)
    d = part(c, 4, .45)
    if i < c[1]:
        chip(f, 960, 190, "어려움은 조심해서 다룬다", 56, WHITE, "c", ramp(i, 6, 12), .86)
    elif i < c[2]:
        chip(f, 960, 190, "엘든 링   ·   첫 동굴의 보스", 56, Y, "c", ramp(i, c[1]+4, 10), .86)
    elif c[2] <= i < c[3]:
        tally(f, 1, int(t >= DIED[0]))
    elif c[3] <= i < c[4]:
        tally(f, 2, 1)
        chip(f, 960, 190, "똑같은 입구", 56, R, "c", ramp(i, c[3]+6, 10), .86)
    elif c[4] <= i < d:
        tally(f, 2, 1+int(t >= DIED[1]))
    elif d <= i < c[5]:
        tally(f, 3, 2)
    elif i >= c[6]:
        tally(f, 3, 2, t >= WON)
    return f.im


# ---- 13 · what lies beyond the door ---------------------------------------------------------------------------------------

def s13(grab, i, n):
    c = starts("13")
    m, t, on = at("13", i)
    f = full(grab(m, t), GRACE, "실제 플레이   ·   소리 없는 녹화" if on else STILL)
    j = part(c, 1, .5)
    if i >= j+60:
        u = ramp(i, j+60, 12)
        ring(f, FORT[0], FORT[1], 150, Y, u, 8)
        chip(f, FORT[0], FORT[1]-214, "멀리 보이는 성", 46, Y, "c", u, .86)
    if c[2] <= i < c[3]:
        chip(f, 1400, 330, "저기까지 가 보고 싶다", 52, WHITE, "c", ramp(i, c[2]+4, 10), .86)
    if c[3] <= i < c[4]:
        chip(f, 960, 150, "다음 풍경", 68, Y, "c", ramp(i, c[3]+4, 10), .88)
    if i >= c[4]:
        u = ramp(i, c[4]+4, 12)
        keep = f.im.copy()
        shade(f, (1150, 236, 1880, 800), .86)
        frame_box(f, (1150, 236, 1880, 800), GRID, 5, 24)
        f.text(1515, 290, "만든 곳의 앞선 게임들", 40, M)
        for q in range(3):
            y = 372+q*84
            v = ramp(i, c[4]+12+10*q, 10)
            f.text(1210, y, f"앞선 게임 {q+1}", 36, WHITE, "l")
            f.text(1490, y, "고생", 34, R, "l")
            traced(f, [(1580, y), (1640, y)], v, M, 6, True)
            if v > .6:
                f.text(1668, y, "보여 줌", 34, G, "l")
                tick(f, 1832, y, 16, G, 8)
        if i >= c[5]:
            w = ramp(i, c[5]+4, max(20, n-c[5]-30))
            f.text(1210, 636, "이번에도 보여 줄 거라는 믿음", 40, Y, "l")
            gauge(f, 1210, 684, 610, 40, .12+.8*w, Y)
        f.text(1515, 766, DRAWN, 26, FAINT)
        blended(f, keep, u)
    return f.im


# ---- 14 · the frame alone is not enough -----------------------------------------------------------------------------------

def s14(grab, i, n):
    c = starts("14")
    f = Frame("틀만 가져와서는", DRAWN)
    box = (160, 220, 980, 760)
    out = ramp(i, c[4]+4, 20)
    dashed(f, box, M, 5, 30)
    f.text(570, 262, "틀", 44, M)
    f.text(360, 326, "다 잃고 처음부터", 34, FAINT)
    f.text(780, 326, "판마다 섞기", 34, FAINT)
    keep = f.im.copy()
    fills = (("볼 것의 양", c[1]), ("이야기", c[2]), ("꼼꼼함", c[3]))
    for j, (name, start) in enumerate(fills):
        u = ramp(i, start+4, 12)
        if u <= 0:
            continue
        hold = f.im.copy()
        y = 430+j*120
        if j == 0:
            for w, x in enumerate(range(240, 941, 100)):
                (foe, lambda g, a, b, k: blade(g, a, b+10, k*.9, .6), lambda g, a, b, k: chest(g, a, b+10, k*.8),
                 lambda g, a, b, k: potion(g, a, b, k), lambda g, a, b, k: key(g, a, b, k),
                 lambda g, a, b, k: shield(g, a, b, k*.8), foe, lambda g, a, b, k: coin(g, a, b, 70*k))[w](f, x, y, .34)
        elif j == 1:
            person(f, 300, y+56, .4, "point", 1, G)
            person(f, 560, y+56, .4, "stand", -1, BLUE)
            bubble(f, (350, y-52, 500, y+2), (330, y+10), ["…"], 30, WHITE, M)
            traced(f, [(640, y), (720, y-24), (800, y+16), (900, y-10)], 1, Y, 6, True)
        else:
            for x in range(240, 941, 100):
                tick(f, x, y, 18, G, 8)
        f.im.paste(Image.blend(hold, f.im, u), (0, 0))
        hold = f.im.copy()
        panel(f, (1100, 300+j*140, 1760, 400+j*140), DEEP, G, 5, 22)
        badge(f, 1160, 350+j*140, j+1, G, 28)
        f.text(1220, 350+j*140, name, 46, WHITE, "l")
        f.im.paste(Image.blend(hold, f.im, u), (0, 0))
    if out > 0:
        f.im.paste(Image.blend(f.im, keep, out), (0, 0))
        hold = f.im.copy()
        walk = ramp(i, c[4]+14, max(30, n-c[4]-30))
        person(f, mix(1180, 1700, walk), 640, .9, gait(walk*5), 1, FAINT)
        f.text(1400, 760, "어렵고 다 잃는다는 것만으로는", 42, R)
        f.text(1400, 826, "남을 이유가 되지 않는다", 46, R)
        f.im.paste(Image.blend(hold, f.im, out), (0, 0))
    return f.im


# ---- 15 · time is limited ------------------------------------------------------------------------------------------------

def shelf(f, u):
    """Other games that wait for us."""
    if u <= 0:
        return
    keep = f.im.copy()
    f.line(1000, 520, 1800, 520, GRID, 8)
    for q, (col, draw) in enumerate(((BLUE, lambda x: blade(f, x, 430, .4, .5)), (PURPLE, lambda x: die(f, x, 420, .6, 5)),
                                     ("#b0654f", lambda x: shield(f, x, 420, .44, CREAM)), ("#3f7f6c", lambda x: coin(f, x, 420, 34)),
                                     ("#8a7a3c", lambda x: potion(f, x, 426, .42, R)))):
        x = 1080+q*160
        f.d.rounded_rectangle((x-62, 320, x+62, 516), radius=14, fill=col)
        f.d.rounded_rectangle((x-50, 334, x+50, 500), radius=10, fill=DEEP)
        draw(x)
    f.text(1400, 580, "기다리는 다른 게임", 42, WHITE)
    blended(f, keep, u)


def s15(grab, i, n):
    c = starts("15")
    f = Frame("시간은 한정돼 있다", DRAWN)
    spent = .12+.5*clamp(i/max(1, n))
    clock(f, 400, 400, 150, spent, Y)
    f.text(400, 600, "플레이어의 시간", 44, Y)
    shelf(f, ramp(i, c[1]+4, 12))
    if i >= c[2]:
        go = ramp(i, part(c, 2, .5), max(20, n-part(c, 2, .5)-20))
        ring(f, 520, 760, 70, R, 1., 6)
        f.text(520, 856, "같은 곳", 34, R)
        if go <= 0:
            turn = (i-c[2])/40
            person(f, 520+62*sin(2*pi*turn), 812, .5, gait(turn*4), 1 if sin(2*pi*turn+pi/2) > 0 else -1, G)
        else:
            x = mix(600, 1330, go)
            traced(f, [(610, 760), (1400, 760), (1400, 640)], .25+.75*go, G, 7, True)
            person(f, x, 812, .5, gait(go*6), 1, G)
            f.text(980, 716, "다른 게임으로", 40, G)
    return f.im


# ---- 16 · three questions for our own game ---------------------------------------------------------------------------------

ASK = (("field", 41.5, (240, 60, 1680, 870), "뱀파이어 서바이버즈", ("판마다", "무엇이 달라지는가")),
       ("cave", 1368.8, (240, 180, 1520, 900), "엘든 링", ("다음에 볼 것을", "미리 보여 주는가")),
       ("cave", 1150.5, (320, 60, 1600, 780), "엘든 링", ("여러 번 막힌 사람은", "무엇을 보게 되는가")))


def s16(grab, i, n):
    c = starts("16")
    f = Frame("내 게임에 물어볼 세 가지", DRAWN)
    for j, (media, sec, crop, game, words) in enumerate(ASK):
        x = 120+j*580
        u = ramp(i, 6+10*j, 12)
        if u <= 0:
            continue
        keep = f.im.copy()
        lit = i >= c[2+j]
        panel(f, (x, 200, x+520, 800), DEEP, Y if lit and (j == 2 or i < c[3+j]) else GRID, 5, 26)
        if not lit:
            f.text(x+260, 480, str(j+1), 200, tint(DEEP, FAINT, .4+.6*ramp(i, c[1], 12)))
        else:
            badge(f, x+56, 256, j+1, Y, 30)
        if lit:
            v = ramp(i, c[2+j]+4, 12)
            hold = f.im.copy()
            cell(f, grab(media, sec), crop, (x+30, 310, x+490, 569), GRID)
            f.text(x+490, 258, game+"   ·   정지 화면", 24, M, "r")
            f.text(x+260, 650, words[0], 44, WHITE)
            f.text(x+260, 722, words[1], 44, Y)
            f.im.paste(Image.blend(hold, f.im, v), (0, 0))
        blended(f, keep, u)
    return f.im


# ---- 17 · why we start again --------------------------------------------------------------------------------------------

LAST = ("판마다 달라지게", "다음에 볼 것을 미리 보여 주기", "틀보다 매력 먼저")


def s17(grab, i, n):
    c = starts("17")
    if c[1] <= i < c[2]:
        f = full(grab("field", 41.), SURV, STILL, LOW)
    else:
        m, t, on = at("17", i)
        by = {"storm": SURV, "cave": GRACE, "hub": HUB}[m]
        sub = STILL if not on else "실제 플레이   ·   소리 없는 녹화" if m == "cave" else QUIET
        f = full(grab(m, t), by, sub, LOW if m == "storm" else (1908, 25, "r"))
    if i < c[4]:
        if i < c[1]:
            chip(f, 960, 230, "다 잃고도 왜 또 시작할까?", 64, Y, "c", ramp(i, 6, 12), .88)
        for j, start in enumerate((c[1], c[2], c[3])):
            u = ramp(i, start+4, 10)
            if u > 0:
                box = chip(f, 150, 250+j*92, LAST[j], 48, G if i < (c[2], c[3], c[4])[j] else WHITE, "l", u, .88)
                if box and u > .5:
                    badge(f, 104, 250+j*92, j+1, G, 28)
        return f.im
    u = ramp(i, c[4]+2, 14)
    keep = f.im.copy()
    shade(f, (0, 0, 1920, 1080), .93)
    f.text(960, 220, "다시 하고 싶은 까닭을 게임 안에", 66, Y)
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
