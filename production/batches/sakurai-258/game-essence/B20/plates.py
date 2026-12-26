"""GE20 · What play is made of, and how games use the four parts.

Every recording plays at its own speed; where the picture stands still the heading says so. Marks follow positions and
seconds read from the recordings. The two chests are our own Unity demonstration with its own words cut away; the draws are
the ones in that demonstration's state record. The puppies, the book, the boxes, the fighters, the cliff, the table of
parts, the two tennis pictures and the questions are our own drawings; their sizes belong to the drawing only. The book is
drawn by us and is not the real cover.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, R, SKIN, WHITE, Y, Frame, between, blade, bow, bricks, burst,
                 chip, clamp, coin, cross, dashed, die, dog, eased, face, frame_box, gait, gauge, glow, mix, panel, person,
                 pic, potion, racket, ramp, ring, shade, shield, smooth, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT = (312, 156, 1608, 885)                            # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
TOP, COL = (86, 160, 906, 621), 1370                    # a smaller picture at the top left, and the middle beside it
SNATCH, KEYS = 22.85, (1000, 670)                       # goose: the keys come off the belt
STRUCK, NOTE = 29.1, (336, 848, 1584, 1016)             # the line on the list is crossed out; where the list lies
HONK, WINGS = 17.9, 18.9                                # it honks; its wings are wide open
FARSIDE, NEARSIDE = (960, 150), (960, 760)              # tennis: the two halves of the court
GAUGES = ((148, 132), (1764, 132))                      # the round energy gauges at the top corners
PASSED = 23.6                                           # the ball goes past the near side
OPENED, STOPPED = 64.8, 71.0                            # survivors: the chest opens; one picture is left
WINDOW, LEFTOVER = (600, 112, 1316, 970), (960, 404)    # the window of the chest; the picture that is left
CLOSED = 85.0                                           # and the window is gone
LEVEL, ROWS = 80.65, ((616, 268, 1302, 434), (616, 442, 1302, 608), (616, 614, 1302, 778))   # the three options
STRIP, LBOX, LK = (76, 340, 1844, 786), (86, 206, 1834, 647), 1748/1768   # the Unity capture without its own words
PAID = 5.0                                              # the coin is spent and the right chance rises
DRAWS, GOOD = (10.0, 11.6, 13.22, 14.8, 16.42, 18.0), (10.0, 11.6, 16.42)   # the six draws; the good ones on the right
RAISED, STRIKE, LIFTED = 3.62, 3.8, 4.15                # sifu: the staff drawn back; it lands; both feet are off the ground
CLOSE = (300, 60, 1500, 1035)                           # the two of them, for the three stills
SPEED = ((.6, 20), (1., 49), (3.6, 203), (4., 259), (4.6, 296), (7., 293), (8.6, 329), (10., 357), (10.6, 370), (12.6, 413),
         (13., 419), (14.6, 449), (16., 467), (16.6, 505), (17.6, 552), (17.7, 558), (18.6, 552), (19.5, 620), (19.6, 626))
PLATE = (955, 838)                                      # trackmania: the number on the back of the car
POINTS, BURN = (1570, 8, 1910, 156), (148, 952)         # ring fit: the score; the round calorie display

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

GOOSEBY = "언타이틀드 구스 게임   ·   LongplayArchive   ·   House House"
TENNISBY = "마리오 테니스 에이스   ·   Maveo83   ·   Nintendo"
VSBY = "뱀파이어 서바이버즈   ·   The Game Archivist   ·   poncle"
SIFUBY = "시푸   ·   AAAndThisGuy   ·   Sloclap"
TRACKBY = "트랙매니아   ·   Royalty Free Gameplay   ·   Ubisoft"
RINGBY = "링 피트 어드벤처   ·   Marc Ruef   ·   Nintendo"
OURS = "우리가 만든 Unity 시연"
MODEL = "원리 도식   ·   잰 값 아님"
FAINT = "#7f958c"
NIGHT = "#0c1714"
DULL = "#5f7a72"
STONE = "#8d979b"
WATER = "#3f86a8"
PAPER = "#e9dfc4"
INKY = "#33261a"
PARTS = (("경쟁", R), ("우연", Y), ("흉내", G), ("현기증", BLUE))


def tagged(by, on):
    return f"{by}   ·   {'실제 플레이 1배속' if on else '정지 화면'}"


# ---- time ----------------------------------------------------------------------------------------------

def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def starts(s):
    """First frame of every cue, and the end of the scene."""
    n, loc = length(s), CUE_FRAMES.get(s, ())
    given = [loc[k] if len(loc) > k else round(u*n) for k, u in enumerate(DRAFT[s])]
    return [0]+given[1:]+[n]


def cue(s, i):
    """Which cue the frame i is in, how far through it, and all the cue starts."""
    c = starts(s)
    k = max(q for q in range(len(c)-1) if i >= c[q])
    return c, k, (i-c[k])/max(1, c[k+1]-c[k])


def lead(m, j, lo, hi, end=None, last=None):
    """A span that shows the source second hi at frame j and starts no earlier in the source than lo.
    Where the scene has more room than the recording, the first picture waits."""
    x = max(lo, hi-j/60)
    return m, j-round((hi-x)*60), j if end is None else end, x, hi if last is None else last


def spans(s):
    """Footage: (media, first frame, end frame, source second at the first frame, last usable second)."""
    c = starts(s)
    n = c[-1]
    if s == "01":                                      # the line on the list is crossed out late in cue 2
        return [lead("goose", c[2]+round(.6*(c[3]-c[2])), 21.9, STRUCK, n, 32.9)]
    if s == "03":                                      # the first half of the rally
        return [("tennis", 0, n, 3., 13.)]
    if s == "04":                                      # the ball gets past a second into cue 3
        return [lead("tennis", c[3]+75, 13., PASSED, n, 23.9)]
    if s == "05":                                      # the chest opens as cue 2 begins
        return [lead("vs", c[2]+8, 59., OPENED, n, 76.9)]
    if s == "06":                                      # the three options appear as cue 1 names them
        return [lead("vs", c[1]+66, 78., LEVEL, n, 89.9)]
    if s == "07":                                      # the coin in cue 2; the still stretch before the draws is left out
        cut = c[3]+30
        return [lead("chest", c[2]+80, 0., PAID, cut, 9.5), ("chest", cut, n, 9.6, 20.9)]
    if s == "08":                                      # it honks and opens its wings near the end of cue 2
        return [lead("goose", c[2]+round(.62*(c[3]-c[2])), 10.5, HONK, n, 22.3)]
    if s == "10":                                      # the staff lands at the start of cue 1
        return [lead("sifu", c[1]+14, 2.3, STRIKE, n, 6.1)]
    if s == "11":
        return [("track", 0, n, .5, 19.5)]
    if s == "15":                                      # the exercise game comes in with cue 1
        return [("ring", c[1], n, 0., 12.3)]
    if s == "18":                                      # the keys once more
        return [("goose", 0, n, 21.9, 32.9)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"goose": "gooseAudio", "sifu": "sifuAudio", "tennis": "tennis", "track": "track", "ring": "ring"}


def audio_windows(s):
    """The game's own sound, at the same second as the picture, where a recording runs."""
    n, out = length(s), []
    for m, a, b, x, end in spans(s):
        b = min(b, a+round((end-x)*60))
        if m in SOUND and b-a >= 84:
            out.append((SOUND[m], max(0, a)/n, b/n, x+(max(0, a)-a)/60, x+(b-a)/60))
    return out


tumbler = smooth(-330, -330, 330, 330)(person.__wrapped__)   # the same person with room to turn over


# ---- pieces ---------------------------------------------------------------------------------------------------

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


def shot(f, src, box=SHOT, crop=None):
    """A recording in a box."""
    pic(f, src, box[0], box[1], box[2]-box[0], box[3]-box[1], crop)
    frame_box(f, box, GRID, 5, 6)


def on(p, box=SHOT, crop=(0, 0, 1920, 1080)):
    """Where a point of a recording lands in its box."""
    k = (box[2]-box[0])/(crop[2]-crop[0])
    return box[0]+(p[0]-crop[0])*k, box[1]+(p[1]-crop[1])*k


def area(q, box=SHOT, crop=(0, 0, 1920, 1080), grow=0):
    """Where a rectangle of a recording lands in its box."""
    a, b = on(q[:2], box, crop)
    x, y = on(q[2:], box, crop)
    return round(a-grow), round(b-grow), round(x+grow), round(y+grow)


def named(f, i, start, end, en, ko, meaning, tone=Y, x=960, y=846, align="c"):
    """The card of a term during its cue; near the end it shrinks into a chip that stays."""
    u = ramp(i, start+2, 10)*(1-ramp(i, end-18, 12)) if i < end else 0.
    if u > 0:
        keep = f.im.copy()
        shade(f, (0, 150, 1920, 900), .74)
        panel(f, (330, 290, 1590, 650), DEEP, tone, 5, 26)
        f.text(960, 356, en, 42, M)
        f.text(960, 458, ko, 92, tone)
        f.text(960, 576, meaning, 40, WHITE)
        blended(f, keep, u)
    chip(f, x, y, f"{ko} ({en})   ·   {meaning}", 28, tone, align, ramp(i, end-12, 12), .84)


def notes(f, i, start, lines, x=COL, y=320, gap=74):
    """Lines of words in the note column: (words, size, colour)."""
    for q, (s, size, tone) in enumerate(lines):
        said(f, x, y+gap*q, s, size, tone, i, start+3*q)


def goose(f, x, y, k=1., face=1, neck=0., wings=0., honk=0.):
    """A white goose from the side, our own drawing. (x, y) is the ground under it; neck 1 lowers the head."""
    d = f.d
    p = lambda a, b: (x+face*a*k, y+b*k)
    w = lambda n: max(2, round(n*k))
    for a in (-10, 16):
        d.line([p(a, -44), p(a+2, -6)], fill="#ef8a3a", width=w(9))
        d.line([p(a-4, -4), p(a+22, -4)], fill="#ef8a3a", width=w(9))
    d.polygon([p(-70, -84), p(-108, -112), p(-62, -58)], fill="#f3f3ee")
    a, b = p(0, -78)
    d.ellipse((a-76*k, b-42*k, a+76*k, b+42*k), fill="#f7f7f3")
    hx, hy = mix(78, 132, neck), mix(-206, -60, neck)
    line = [p(46, -92), p(mix(74, 96, neck), mix(-140, -110, neck)), p(hx, hy)]
    d.line(line, fill="#f7f7f3", width=w(27), joint="curve")
    for q in line:
        d.ellipse((q[0]-13.5*k, q[1]-13.5*k, q[0]+13.5*k, q[1]+13.5*k), fill="#f7f7f3")
    a, b = p(hx+4, hy)
    d.ellipse((a-22*k, b-19*k, a+22*k, b+19*k), fill="#f7f7f3")
    gap = 7*honk
    d.polygon([p(hx+20, hy-8), p(hx+58, hy-gap), p(hx+20, hy+2)], fill="#ef8a3a")
    d.polygon([p(hx+20, hy), p(hx+54, hy+2+gap), p(hx+20, hy+11)], fill="#d9742a")
    a, b = p(hx+10, hy-5)
    d.ellipse((a-4*k, b-4*k, a+4*k, b+4*k), fill="#2a1d16")
    if wings > 0:
        up = 120*wings
        d.polygon([p(-38, -92), p(-78, -96-up), p(-30, -112-up*.9), p(18, -100-up*.5), p(34, -92)], fill="#ffffff",
                  outline="#cdd6d0")
    else:
        a, b = p(-14, -82)
        d.ellipse((a-48*k, b-22*k, a+48*k, b+24*k), fill="#e4e8e2")
    if honk > .1:
        for t in (-.5, 0, .5):
            q = [p(hx+72+(70*u)*cos(t), hy+(70*u)*sin(t)) for u in (0, .55)]
            d.line(q, fill=Y, width=w(7))


def swirl(f, x, y, r, turn=0., c=BLUE, w=8, turns=2.6):
    """A spiral, the sign of a whirlpool."""
    pts = []
    for q in range(61):
        u = q/60
        t = turn+u*turns*2*pi
        pts.append((x+r*u*cos(t), y+r*u*sin(t)))
    traced(f, pts, 1, c, w)


def part(f, e, x, y, k, i, c=None):
    """The small moving picture of one of the four parts, about 150k wide and high around (x, y)."""
    if e == 0:                                          # two rackets and a ball between them
        u = abs((i/36) % 2-1)
        racket(f, x-62*k, y+62*k, .9*k, .5-.3*(1-u), R)
        racket(f, x+62*k, y+62*k, .9*k, -.5+.3*u, BLUE)
        a, b = x+mix(-34, 34, u)*k, y-(20+110*u*(1-u))*k
        f.d.ellipse((a-11*k, b-11*k, a+11*k, b+11*k), fill=WHITE)
    elif e == 1:                                        # a die that keeps changing
        n = (3, 5, 1, 6, 2, 4)[(i//24) % 6]
        die(f, x, y-6*k*abs(sin(i/24*pi)), .95*k, n, WHITE)
    elif e == 2:                                        # the goose
        goose(f, x-24*k, y+84*k, .72*k, 1, 0., 0., 1. if (i//40) % 2 else 0.)
    else:
        swirl(f, x, y, 70*k, i/14, BLUE, max(3, 9*k))


def quad(f, box, i, lit, names=True, gap=16):
    """Four boxes with the four parts; lit gives how far each is shown."""
    x0, y0, x1, y1 = box
    w, h = (x1-x0-gap)/2, (y1-y0-gap)/2
    for e in range(4):
        a, b = x0+(e % 2)*(w+gap), y0+(e//2)*(h+gap)
        name, tone = PARTS[e]
        u = lit[e]
        panel(f, (round(a), round(b), round(a+w), round(b+h)), tint(DEEP, tone, .16*u), tone if u > .5 else GRID, 5, 20)
        if u <= 0:
            f.text(a+w/2, b+h/2-4, "?", round(h*.42), FAINT)
            continue
        keep = f.im.copy() if u < 1 else None
        k = h/250
        part(f, e, a+w/2, b+h*.40, k, i)
        if names:
            f.text(a+w/2, b+h-34*max(1., k), name, max(30, round(40*k)), tone)
        if keep is not None:
            blended(f, keep, u)


def pawn(f, x, y, k, c, kind=0):
    """A chess piece."""
    d = f.d
    h = (34, 46, 56)[kind]
    d.polygon([(x-15*k, y), (x+15*k, y), (x+6*k, y-h*k), (x-6*k, y-h*k)], fill=c)
    d.rounded_rectangle((x-18*k, y-7*k, x+18*k, y+3*k), radius=max(1, round(3*k)), fill=c)
    r = 11*k
    d.ellipse((x-r, y-h*k-r*1.1, x+r, y-h*k+r*.9), fill=c)
    if kind == 2:
        d.line((x, y-(h+26)*k, x, y-(h+8)*k), fill=c, width=max(2, round(5*k)))
        d.line((x-7*k, y-(h+19)*k, x+7*k, y-(h+19)*k), fill=c, width=max(2, round(5*k)))


def chessboard(f, x, y, s, i, start):
    """A chess board s wide with a few pieces; one of them moves after the frame start."""
    q = s/8
    for a in range(8):
        for b in range(8):
            f.d.rectangle((x+a*q, y+b*q, x+(a+1)*q, y+(b+1)*q), fill="#d9cba6" if (a+b) % 2 == 0 else "#6d8a6b")
    f.d.rectangle((x, y, x+s, y+s), outline=CREAM, width=5)
    k = q/48
    for a, b, kind, c in ((0, 0, 1, INKY), (4, 0, 2, INKY), (6, 1, 0, INKY), (2, 1, 0, INKY), (5, 2, 0, INKY),
                          (3, 6, 0, WHITE), (6, 6, 0, WHITE), (4, 7, 2, WHITE), (7, 7, 1, WHITE)):
        pawn(f, x+(a+.5)*q, y+(b+.88)*q, k, c, kind)
    u = ramp(i, start, 24)
    pawn(f, x+mix(1.5, 5.5, u)*q, y+mix(6.88, 2.88, u)*q, k, Y, 1)


def speaker(f, x, y, k, i, c=Y):
    """A loudspeaker with waves."""
    f.d.polygon([(x-40*k, y-16*k), (x-16*k, y-16*k), (x+12*k, y-42*k), (x+12*k, y+42*k), (x-16*k, y+16*k), (x-40*k, y+16*k)], fill=c)
    for q in range(3):
        if (i//10) % 4 > q:
            r = (30+20*q)*k
            f.d.arc((x+8*k-r, y-r, x+8*k+r, y+r), -45, 45, fill=c, width=max(3, round(7*k)))


# ---- 01 · the goose that took the keys ---------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    m, t, run = at("01", i)
    f = Frame("열쇠를 훔친 거위", tagged(GOOSEBY, run))
    src = grab(m, t)
    small = ramp(i, c[4], 16)
    if small < 1:
        shot(f, src)
        if 22.45 <= t < 23.15:
            a, b = on(KEYS)
            ring(f, a, b, 78, Y, ramp(t*60, 22.45*60, 10), 7)
            chip(f, a-100, b, "열쇠", 42, Y, "r", 1., .84)
        if k == 1:
            chip(f, 960, 212, "언타이틀드 구스 게임   ·   2019   ·   하우스 하우스", 36, Y, "c", ramp(i, c[1]+4, 10), .82)
        if 28.5 <= t < 31.2:
            box = area(NOTE, grow=2)
            frame_box(f, box, Y, 6, 8)
            chip(f, 960, box[1]-40, "할 일   ·   정원사의 열쇠 훔치기", 38, Y, "c", ramp(t*60, 28.5*60, 10), .84)
        if k == 3:
            chip(f, 960, 212, "점수를 겨루는 상대가 없다", 48, WHITE, "c", ramp(i, c[3]+round(.35*(c[4]-c[3])), 12), .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    shot(f, src, TOP)
    f.text(496, 672, "겨루는 상대가 없는데", 40, WHITE)
    f.text(496, 744, "왜 재미있을까?", 58, Y)
    if k <= 5:
        said(f, COL, 400, "?", 210, Y, i, c[4]+6)
    if k == 5:
        said(f, COL, 600, "게임보다 오래된 것", 40, M, i, c[5]+4)
        said(f, COL, 676, "놀이", 80, G, i, c[5]+round(.55*(c[6]-c[5])))
    if k == 6:
        half = c[6]+round(.5*(n-c[6]))
        quad(f, (1020, 170, 1720, 720), i, [0., 0., 0., 0.])
        said(f, COL, 776, "놀이의 네 가지 재료", 48, Y, i, c[6]+6)
        said(f, COL, 842, "게임에서는 어떻게 쓸까?", 38, WHITE, i, half)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 02 · older than games ----------------------------------------------------------------------------------------

def book(f, u, i, four=0.):
    """An open book, drawn by us; u opens it and four turns the right page into four fields."""
    x, y0, y1, w = 960, 250, 770, mix(40, 520, eased(u))
    for s, tone in ((-1, PAPER), (1, "#f1e9d2")):
        f.d.polygon([(x, y0+18), (x+s*w, y0), (x+s*w, y1), (x, y1+18)], fill=tone, outline="#a88f62")
    f.d.line((x, y0+18, x, y1+18), fill="#a88f62", width=6)
    if u < .98:
        return
    f.text(700, 360, "1958", 92, INKY)
    f.text(700, 470, "로제 카유아", 58, INKY)
    f.text(700, 540, "Roger Caillois", 34, "#6b5636")
    if four > 0:
        for e in range(4):
            q = ramp(four*100, 8+22*e, 14)
            if q > 0:
                a, b = 1100+230*(e % 2), 372+236*(e//2)
                keep = f.im.copy()
                f.d.rounded_rectangle((a-104, b-106, a+104, b+106), radius=16, fill=tint(DEEP, PARTS[e][1], .12),
                                      outline=PARTS[e][1], width=5)
                part(f, e, a, b, 1., i)
                blended(f, keep, q)


def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("게임보다 오래된 것", "우리가 그린 그림")
    if k <= 2:
        gy = 730
        f.line(100, gy, 1820, gy, GRID, 5)
        if k == 0:                                      # two children throw a ball
            u = abs((i/40) % 2-1)
            person(f, 620, gy, 1.1, between("ready", "cheer", max(0., 1-3*u)), 1, G, None, HAIR)
            person(f, 1300, gy, 1.1, between("ready", "cheer", max(0., 3*u-2)), -1, BLUE, None, "#5a3a22")
            a, b = mix(690, 1230, u), 470-4*170*u*(1-u)
            f.d.ellipse((a-26, b-26, a+26, b+26), fill=R, outline=CREAM, width=4)
            said(f, 960, 215, "사람만 노는 것이 아니다", 54, Y, i, c[0]+30)
        elif k == 1:                                    # one puppy chases the other, there and back
            u = (i-c[1])/max(1, c[2]-c[1])
            back = u > .52
            q = clamp(u/.52) if not back else 1-clamp((u-.52)/.48)
            a = mix(420, 1560, eased(q))
            s = -1 if back else 1
            hop = lambda p: 34*abs(sin(p))
            dog(f, a, gy-hop(i/5), 1.5, sin(i/3), s, "#e9d9b8", 1.)
            dog(f, a-s*330, gy-hop(i/5+1.3), 1.3, sin(i/3+1), s, "#c99f73", 1.)
            said(f, 960, 250, "강아지의 쫓기 놀이", 54, Y, i, c[1]+4)
        else:                                           # two grown-ups at a board
            person(f, 640, gy, 1.2, "point" if (i//50) % 2 else "ready", 1, G, None, "#cfd4d2")
            person(f, 1280, gy, 1.2, "think", -1, BLUE, None, HAIR)
            f.d.rectangle((800, 560, 1120, 578), fill="#8a6a4a")
            for a in (840, 1080):
                f.d.rectangle((a-9, 578, a+9, gy), fill="#6b4f39")
            for q, (a, tone, kind) in enumerate(((840, WHITE, 0), (900, WHITE, 1), (965, Y, 2), (1035, INKY, 1), (1085, "#6b5636", 0))):
                pawn(f, a, 558-(16 if q == (i//50) % 5 else 0), 1.1, tone, kind)
            said(f, 960, 250, "어른이 되어서도", 54, Y, i, c[2]+4)
        return f.im
    book(f, ramp(i, c[3]+4, 26), i, 0. if k < 5 else ramp(i, c[5]+4, max(30, round(.8*(c[6]-c[5])))) if k == 5 else 1.)
    if k <= 4:
        said(f, 1220, 420, "놀이와", 86, INKY, i, c[4]+round(.3*(c[5]-c[4])))
        said(f, 1220, 530, "인간", 86, INKY, i, c[4]+round(.3*(c[5]-c[4])))
    if k == 3:
        said(f, 960, 200, "프랑스의 학자가 놀이를 책으로 정리했다", 38, WHITE, i, c[3]+10)
    elif k == 4:
        f.text(960, 200, "책 제목   ·   놀이와 인간", 42, Y)
    elif k == 5:
        said(f, 960, 200, "놀이를 네 갈래로", 48, Y, i, c[5]+4)
    elif k == 6:
        f.text(960, 200, "하나씩 게임으로 확인하기", 48, G)
    chip(f, 960, 846, "책은 우리가 그린 그림   ·   실제 표지 아님", 26, M, "c", ramp(i, c[3]+20, 12), .6)
    return f.im


# ---- 03 · one: competition -----------------------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    m, t, run = at("03", i)
    f = Frame("첫째, 경쟁", tagged(TENNISBY, run))
    src = grab(m, t)
    small = ramp(i, c[3], 16)
    if small < 1:
        shot(f, src)
        if k == 0:
            chip(f, 960, 830, "첫째   ·   경쟁", 60, R, "c", ramp(i, 8, 12), .84)
        elif k == 1:
            chip(f, 960, 830, "마리오 테니스 에이스   ·   2018   ·   닌텐도", 36, Y, "c", ramp(i, c[1]+4, 10), .84)
        elif k == 2:
            a, b = on(FARSIDE)
            chip(f, a, b-30, "한쪽이 보내면", 38, BLUE, "c", ramp(i, c[2]+4, 10), .84)
            a, b = on(NEARSIDE)
            chip(f, a, 836, "다른 쪽이 받아친다", 38, R, "c", ramp(i, c[2]+round(.45*(c[3]-c[2])), 10), .84)
    if small > 0:
        keep = f.im.copy() if small < 1 else None
        if keep is not None:
            f.d.rectangle((0, 150, 1920, 900), fill=BG)
        shot(f, src, TOP)
        f.text(496, 676, "같은 규칙", 46, WHITE)
        f.text(496, 744, "솜씨로 가리는 승부", 46, R)
        chessboard(f, 1160, 190, 420, i, c[5]+16)
        if k == 5:
            frame_box(f, (1150, 180, 1590, 620), Y, 6, 10)
        f.text(COL, 676, "체스", 50, Y if k == 5 else WHITE)
        if k == 5:
            said(f, COL, 746, "대표적인 예", 36, M, i, c[5]+8)
        if keep is not None:
            blended(f, keep, small)
    named(f, i, c[4], c[5], "Agon", "경쟁 · 아곤", "같은 규칙 아래 솜씨로 승부를 가리는 놀이", R)
    return f.im


# ---- 04 · working out how to win ------------------------------------------------------------------------------------

def s04(grab, i, n):
    c, k, v = cue("04", i)
    m, t, run = at("04", i)
    f = Frame("이길 방법을 궁리하는 재미", tagged(TENNISBY, run))
    src = grab(m, t)
    small = ramp(i, c[4], 16)
    if small < 1:
        shot(f, src)
        if k == 0:
            chip(f, 960, 830, "이기는 순간만 재미있을까?", 46, Y, "c", ramp(i, 8, 12), .84)
        elif k == 1:
            chip(f, 960, 830, "양쪽이 계속 고른다", 46, WHITE, "c", ramp(i, c[1]+round(.4*(c[2]-c[1])), 12), .84)
        elif k == 2:
            u = ramp(i, c[2]+round(.45*(c[3]-c[2])), 12)
            for q, p in enumerate(GAUGES):
                a, b = on(p)
                ring(f, a, b, 82, Y, u, 7)
                chip(f, a+(100 if q == 0 else -100), b, "기력", 38, Y, "l" if q == 0 else "r", u, .84)
            chip(f, 960, 830, "어디로   ·   지금 쓸까 말까", 44, WHITE, "c", ramp(i, c[2]+4, 10), .84)
        elif k == 3 and t >= 22.8:
            chip(f, 960, 830, "받지 못했다", 46, R, "c", ramp(t*60, 22.8*60, 12), .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    shot(f, src, TOP)
    if k <= 6:
        words = ("읽는다", "고른다", "통한다")
        spots = [(COL+230*sin(q*2*pi/3), 420-210*cos(q*2*pi/3)) for q in range(3)]
        step = ((i-c[4])//26) % 3 if k == 4 else 3
        for q in range(3):
            a, b = spots[q], spots[(q+1) % 3]
            traced(f, [(mix(a[0], b[0], .3), mix(a[1], b[1], .3)), (mix(a[0], b[0], .7), mix(a[1], b[1], .7))],
                   1, Y if step in (q, 3) else GRID, 8, True)
        for q, (a, b) in enumerate(spots):
            lit = step in (q, 3)
            f.d.ellipse((a-88, b-88, a+88, b+88), fill=tint(DEEP, Y, .22 if lit else 0), outline=Y if lit else GRID, width=5)
            f.text(a, b-2, words[q], 42, WHITE if lit else M)
        if k == 4:
            said(f, 496, 700, "내 궁리가 통했을 때", 44, WHITE, i, c[4]+10)
            said(f, 496, 770, "기쁘다", 56, G, i, c[4]+round(.6*(c[5]-c[4])))
        else:
            said(f, 496, 690, "게임성", 78, Y, i, c[5]+4)
            said(f, 496, 772, "Game Essence", 36, M, i, c[5]+4)
            if k == 6:
                said(f, COL, 700, "대체로 경쟁 쪽", 54, R, i, c[6]+4)
                part(f, 0, COL, 806, .72, i)
    else:
        u = [1.]+[ramp(i, c[7]+14+16*q, 12) for q in range(3)]
        quad(f, (1020, 170, 1720, 780), i, u)
        said(f, 496, 700, "경쟁 말고도", 44, WHITE, i, c[7]+4)
        said(f, 496, 772, "셋이 더 있다", 56, Y, i, c[7]+10)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 05 · two: chance ----------------------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    m, t, run = at("05", i)
    f = Frame("둘째, 우연", tagged(VSBY, run))
    src = grab(m, t)
    small = ramp(i, c[6], 16)
    if small < 1:
        shot(f, src)
        if k == 0:
            chip(f, 960, 830, "둘째   ·   우연", 60, Y, "c", ramp(i, 8, 12), .84)
        elif k == 1 and t < 62.7:
            chip(f, 960, 830, "뱀파이어 서바이버즈   ·   poncle", 36, Y, "c", ramp(i, c[1]+4, 10), .84)
        box = area(WINDOW)
        if k in (2, 3) and t >= OPENED:
            frame_box(f, box, Y, 5, 8)
        if k == 3 and t < STOPPED:
            chip(f, box[2]+24, 420, "무엇이 남을까?", 40, Y, "l", ramp(i, c[3]+4, 10), .84)
        if k == 4:
            chip(f, box[0]-24, 380, "내가 할 수 있는 일", 34, WHITE, "r", ramp(i, c[4]+4, 10), .84)
            chip(f, box[0]-24, 446, "기다리기", 46, R, "r", ramp(i, c[4]+round(.4*(c[5]-c[4])), 10), .84)
        if t >= STOPPED and k in (3, 4, 5):
            a, b = on(LEFTOVER)
            ring(f, a, b, 74, Y, ramp(t*60, STOPPED*60, 12), 7)
            chip(f, box[2]+24, 420, "하나가 남았다", 40, Y, "l", 1., .84)
    if small > 0:
        keep = f.im.copy() if small < 1 else None
        if keep is not None:
            f.d.rectangle((0, 150, 1920, 900), fill=BG)
        shot(f, src, TOP)
        f.text(496, 690, "운에 맡긴다", 56, Y)
        for q, (x, word) in enumerate(((1170, "복권"), (1590, "카지노"))):
            panel(f, (x-190, 180, x+190, 640), DEEP, Y, 5, 22)
            f.text(x, 586, word, 50, WHITE)
        f.d.ellipse((1170-130, 236, 1170+130, 496), fill=NIGHT, outline=M, width=6)
        for q in range(7):
            a, b = 1170+82*cos(q*.9+i/17*(1 if q % 2 else -1)), 366+82*sin(q*1.7+i/21)
            f.d.ellipse((a-27, b-27, a+27, b+27), fill=(R, Y, G, BLUE)[q % 4])
            f.text(a, b-1, str((7*q+3) % 45+1), 26, BG)
        die(f, 1540, 360+18*sin(i/9), 1., (2, 6, 1, 5, 3)[(i//22) % 5])
        die(f, 1650, 440-18*sin(i/9), 1., (4, 1, 3, 6, 2)[(i//22) % 5], CREAM)
        if keep is not None:
            blended(f, keep, small)
    named(f, i, c[5], c[6], "Alea", "우연 · 알레아", "솜씨와 상관없이 운에 맡기는 놀이", Y)
    return f.im


# ---- 06 · choosing among what luck brings -----------------------------------------------------------------------------

def token(f, q, x, y, k):
    """One of six small rewards."""
    if q == 0:
        blade(f, x-22*k, y+22*k, .62*k, .6)
    elif q == 1:
        shield(f, x, y, .62*k, G)
    elif q == 2:
        potion(f, x, y+10*k, .72*k)
    elif q == 3:
        coin(f, x, y, 44*k, 0.)
    elif q == 4:
        die(f, x, y, .8*k, 5)
    else:
        burst(f, x, y, .6*k, BLUE)


HANDS = ((0, 2, 5), (3, 1, 4), (5, 0, 1), (2, 4, 3), (1, 5, 0))   # what luck brings in the drawing, turn after turn
TAKEN = (1, 0, 2, 1, 2)                                            # and which one is taken


def s06(grab, i, n):
    c, k, v = cue("06", i)
    m, t, run = at("06", i)
    f = Frame("운이 건넨 것 중에서 고르기", tagged(VSBY, run))
    src = grab(m, t)
    small = ramp(i, c[3], 16)
    if small < 1:
        shot(f, src)
        if k == 0:
            chip(f, 960, 830, "운을 그냥 두지 않는다", 46, Y, "c", ramp(i, 8, 12), .84)
        shown = LEVEL <= t < CLOSED
        if k >= 1 and t >= LEVEL:
            for q, r in enumerate(ROWS if shown else ()):
                u = ramp(i, c[1]+70+8*q, 10)
                if u > 0:
                    keep = f.im.copy() if u < 1 else None
                    frame_box(f, area(r, grow=3), Y, 6, 6)
                    if keep is not None:
                        blended(f, keep, u)
            a, b = on((590, 520))
            if k == 1:
                chip(f, a-14, b, "후보 셋", 50, Y, "r", ramp(i, c[1]+70, 10), .84)
            else:
                chip(f, a-14, b-40, "운이 정한다", 40, Y, "r", ramp(i, c[2]+4, 10), .84)
                chip(f, a-14, b+34, "무엇이 뜰지", 32, WHITE, "r", ramp(i, c[2]+4, 10), .84)
                a, b = on((1330, 890))
                chip(f, a+14, b-34, "내가 정한다", 40, G, "l", ramp(i, c[2]+round(.45*(c[3]-c[2])), 10), .84)
                chip(f, a+14, b+40, "무엇을 고를지", 32, WHITE, "l", ramp(i, c[2]+round(.45*(c[3]-c[2])), 10), .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    shot(f, src, TOP)
    beat = 78
    j = ((i-c[3])//beat) % len(HANDS)
    u = ((i-c[3]) % beat)/beat
    f.text(COL, 196, f"{j+1}번째 판" if k == 3 else "운이 건넨 것", 40, M)
    for q in range(3):
        x = 1110+260*q
        drop = 28*(1-eased(clamp(u*5-.5*q)))
        got = u > .55 and q == TAKEN[j]
        y = 380-drop-(22 if got else 0)
        panel(f, (x-112, round(y-130), x+112, round(y+130)), tint(DEEP, G, .25) if got else DEEP, G if got else Y, 6, 20)
        token(f, HANDS[j][q], x, y, 1.25)
        if got:
            tick(f, x+78, y-96, 22, G, 10)
    f.text(1110+260*TAKEN[j], 566, "내가 고른 것" if u > .55 else " ", 34, G)
    if k == 3:
        said(f, 496, 690, "매번 다른 상황", 50, Y, i, c[3]+10)
        said(f, 496, 764, "새로 궁리한다", 50, G, i, c[3]+round(.55*(c[4]-c[3])))
    else:
        f.text(496, 690, "우연", 56, Y)
        traced(f, [(496, 726), (496, 778)], ramp(i, c[4]+4, 12), WHITE, 8, True)
        said(f, 496, 822, "고를 거리", 56, G, i, c[4]+12)
        said(f, COL, 700, "운이 고를 거리를 만든다", 48, WHITE, i, c[4]+8)
    chip(f, COL, 846, "카드는 우리 그림   ·   예시", 24, M, "c", 1., .6)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 07 · the same luck, one choice more -------------------------------------------------------------------------------

def lx(x):
    return LBOX[0]+(x-STRIP[0])*LK


def s07(grab, i, n):
    c, k, v = cue("07", i)
    m, t, run = at("07", i)
    f = Frame("운을 건드리는 선택", OURS)
    shot(f, grab(m, t), LBOX, STRIP)
    f.text(lx(480), 178, "좋은 물건이 나올 확률", 28, M)
    f.text(lx(1440), 178, "좋은 물건이 나올 확률", 28, M)
    paid = t >= PAID
    drawn = sum(1 for q in DRAWS if t >= q)
    good = sum(1 for q in GOOD if t >= q)
    x0, x1 = lx(480), lx(1440)
    if k == 0:
        said(f, 960, 740, "운은 똑같이   ·   선택 하나만 다르게", 50, Y, i, 8)
    if k == 1:
        said(f, x0, 716, "같은 확률", 46, WHITE, i, c[1]+round(.4*(c[2]-c[1])))
        said(f, x1, 716, "같은 확률", 46, WHITE, i, c[1]+round(.4*(c[2]-c[1])))
        said(f, 960, 716, "=", 60, Y, i, c[1]+round(.4*(c[2]-c[1])))
    if k >= 2:
        f.text(x0, 700, "그대로", 42, M)
        said(f, x1, 700, "동전 하나를 냈다" if paid else "동전 하나를 낸다", 42, Y, i, c[2]+4)
    if k == 2 and paid:
        a = lx(1190+500*.6)
        ring(f, a, 206+(375-STRIP[1])*LK, 40, Y, ramp(t*60, PAID*60, 12), 7)
    if k >= 3:
        f.text(x0, 772, f"{drawn}번 열어   좋은 물건 {0}번", 44, R if k >= 4 else WHITE)
        f.text(x1, 772, f"{drawn}번 열어   좋은 물건 {good}번", 44, G if k >= 5 else WHITE)
    if k == 3:
        said(f, 960, 700, "똑같은 운", 38, G, i, c[3]+8)
    if k == 4:
        frame_box(f, (LBOX[0]+4, LBOX[1]+4, 954, LBOX[3]-4), R, 6, 8)
    elif k == 5:
        frame_box(f, (966, LBOX[1]+4, LBOX[2]-4, LBOX[3]-4), G, 6, 8)
    elif k == 6:
        said(f, 960, 700, "운은 같다", 40, WHITE, i, c[6]+4)
        said(f, 960, 756, "≠", 60, Y, i, c[6]+round(.5*(c[7]-c[6])))
    elif k == 7:
        panel(f, (560, 300, 1360, 560), DEEP, Y, 6, 26)
        f.text(960, 376, "운   +   선택", 76, Y)
        said(f, 960, 484, "함께 쓸 때 힘이 세진다", 44, WHITE, i, c[7]+round(.4*(n-c[7])))
    chip(f, 960, 850, "보라 병은 보통 물건   ·   붉은 보석은 좋은 물건   ·   확률은 우리가 정한 값, 이번 여섯 번의 결과", 24, M, "c", 1., .6)
    return f.im


# ---- 08 · three: imitation -------------------------------------------------------------------------------------------

def tea(f, x, y, i):
    """Two children who play house."""
    lift = .5+.5*sin(i/14)
    person(f, x-120, y, .82, between("ready", "point", lift), 1, R, None, "#5a3a22")
    person(f, x+120, y, .82, between("point", "ready", lift), -1, Y, None, HAIR)
    f.d.rectangle((x-46, y-66, x+46, y-56), fill="#8a6a4a")
    f.d.rectangle((x-6, y-56, x+6, y), fill="#6b4f39")
    for a in (-26, 24):
        f.d.rounded_rectangle((x+a-13, y-86, x+a+13, y-66), radius=5, fill=CREAM)


def stage(f, x, y, i):
    """An actor in the light on a stage, between two curtains."""
    f.d.polygon([(x, y-330), (x-120, y), (x+120, y)], fill="#3a4a35")
    person(f, x, y, .95, between("cheer", "point", .5+.5*sin(i/18)), 1, "#c7a6f2", None, "#5a3a22")
    for s in (-1, 1):
        for q in range(3):
            a = x+s*(128+20*q)
            f.d.rectangle((a-11, y-330, a+11, y), fill="#8c3f3a" if q % 2 else "#a54c45")
    f.d.rectangle((x-180, y, x+180, y+16), fill="#8a6a4a")


def s08(grab, i, n):
    c, k, v = cue("08", i)
    m, t, run = at("08", i)
    f = Frame("셋째, 흉내", tagged(GOOSEBY, run))
    src = grab(m, t)
    small = ramp(i, c[4], 16)
    if small < 1:
        shot(f, src)
        if k == 0:
            chip(f, 960, 830, "셋째   ·   흉내", 60, G, "c", ramp(i, 8, 12), .84)
        if k == 1:
            chip(f, 960, 830, "다시 거위", 46, WHITE, "c", ramp(i, c[1]+4, 10), .84)
        if k == 2:
            for q, (a, b, word) in enumerate(((0., 14.9, "당근을 문다"), (HONK-.9, WINGS-.35, "꽥꽥 운다"), (WINGS-.35, 99., "날개를 편다"))):
                if a <= t < b:
                    chip(f, 960, 830, word, 50, G, "c", 1. if q else ramp(i, c[2]+4, 10), .84)
        if k == 3:
            chip(f, 960, 830, "거위인 척하기", 50, G, "c", ramp(i, c[3]+4, 10), .84)
    if small > 0:
        keep = f.im.copy() if small < 1 else None
        if keep is not None:
            f.d.rectangle((0, 150, 1920, 900), fill=BG)
        shot(f, src, TOP)
        if k <= 5:
            tea(f, 1160, 600, i)
            stage(f, 1610, 584, i)
            f.text(1160, 676, "소꿉놀이", 44, WHITE)
            f.text(1610, 676, "연극", 44, WHITE)
            f.text(496, 690, "다른 무엇이 되어 본다", 46, G)
        else:
            goose(f, 1330, 610, 1.6, 1, 0., .5+.5*sin(i/12), 1. if (i//24) % 2 else 0.)
            said(f, 496, 690, "처음 질문의 답", 44, Y, i, c[6]+4)
            said(f, 496, 764, "거위인 척하는 재미", 50, G, i, c[6]+round(.4*(n-c[6])))
        if keep is not None:
            blended(f, keep, small)
    named(f, i, c[5], c[6], "Mimicry", "흉내 · 미미크리", "다른 무엇이 되어 보는 놀이", G)
    return f.im


# ---- 09 · imitation explains without words ------------------------------------------------------------------------------

def block(f, box, u, kind, i):
    """A plain grey box that turns into stone or water as u goes to 1."""
    x0, y0, x1, y1 = box
    f.d.rectangle(box, fill="#66716f", outline=M, width=4)
    if u <= 0:
        return
    keep = f.im.copy()
    if kind == "stone":
        bricks(f, box, STONE, "#59636a", 46, 92)
    else:
        f.d.rectangle(box, fill=WATER)
        for q in range(3):
            y = y0+22+44*q
            pts = [(x, y+8*sin(x/18+i/9+q)) for x in range(x0+6, x1-4, 8)]
            f.d.line(pts, fill="#a9dcf0", width=5, joint="curve")
    blended(f, keep, u)


SMALLWIND = (14, -8, -14, -20, 60, 120, 18, 74, 0)
BIGWIND = (4, -16, -30, -40, -120, -160, 60, 80, -18)


def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("흉내는 말없이 알려 준다", MODEL)
    if k <= 2:
        gy = 600
        boxes = ((560, gy, 860, 760), (860, gy, 1160, 760), (1160, gy, 1460, 760))
        f.d.rectangle((86, gy, 560, 760), fill=DEEP)
        f.d.rectangle((1460, gy, 1834, 760), fill=DEEP)
        u = ramp(i, c[2]+4, 16) if k == 2 else 0.
        for q, box in enumerate(boxes):
            block(f, box, u, ("stone", "water", "stone")[q], i)
        if k < 2:
            person(f, 440, gy, 1., "think" if k == 1 else "stand", 1, G)
            if k == 1:
                for q in range(3):
                    said(f, 710+300*q, gy-90, "?", 110, Y, i, c[1]+10+8*q)
                said(f, 960, 250, "밟아도 될까?", 54, Y, i, c[1]+round(.5*(c[2]-c[1])))
            else:
                said(f, 960, 250, "흉내의 또 다른 쓸모", 54, G, i, 6)
        else:
            q = clamp((i-c[2]-26)/max(40, .72*(c[3]-c[2])))
            if q < .35:
                x, h = mix(440, 760, q/.35), 0.
            elif q < .72:
                p = (q-.35)/.37
                x, h = mix(760, 1270, p), 4*96*p*(1-p)
            else:
                x, h = mix(1270, 1610, (q-.72)/.28), 0.
            person(f, x, gy-h, 1., "cheer" if h > 6 else gait(i/22) if 0 < q < 1 else "stand", 1, G)
            f.text(710, 810, "돌   ·   단단하다", 38, WHITE)
            f.text(1010, 810, "물   ·   빠진다", 38, BLUE)
            f.text(1310, 810, "돌", 38, WHITE)
            f.text(960, 200, "그림만 보고 안다", 54, G)
        return f.im
    if k == 3:
        gy = 760
        f.line(100, gy, 1820, gy, GRID, 5)
        cycle = (i-c[3]) % 84
        for q, (x, wind, size, word, tone) in enumerate(((420, SMALLWIND, .7, "조금 젖혔다", M), (1300, BIGWIND, 1.5, "크게 젖혔다", R))):
            u = clamp(cycle/34) if cycle < 52 else 1-clamp((cycle-52)/7)
            pose = between("ready", wind, u) if cycle < 52 else between("strike", wind, u)
            person(f, x, gy, 1.35, pose, 1, tone if q else DULL, None, "#5a3a22")
            hit = 57 <= cycle < 76
            person(f, x+290, gy, 1.1, "back" if hit and q else "duck" if hit else "ready", -1, G)
            if hit:
                burst(f, x+190, gy-190, size, tone if q else Y, i/7)
            f.text(x+140, 330, word, 44, tone if q else WHITE)
        said(f, 1440, 250, "세게 올 것 같다", 54, R, i, c[3]+round(.5*(c[4]-c[3])))
        f.d.line((960, 230, 960, 740), fill=GRID, width=4)
        return f.im
    rows = (("돌", "stone", "밟아도 된다"), ("물", "water", "빠진다"), ("크게 젖힌 팔", None, "세게 온다"))
    f.text(560, 200, "현실에서 이미 아는 것", 42, Y)
    f.text(1400, 200, "게임에서 바로 아는 것", 42, G)
    for q, (word, kind, meaning) in enumerate(rows):
        y = 330+180*q
        u = ramp(i, c[4]+6+12*q, 12)
        if u <= 0:
            continue
        keep = f.im.copy()
        panel(f, (120, y-78, 940, y+78), DEEP, Y, 4, 20)
        if kind:
            block(f, (160, y-54, 340, y+54), 1., kind, i)
        else:
            person(f, 260, y+70, .55, BIGWIND, 1, R, None, "#5a3a22")
        f.text(620, y-2, word, 50, WHITE)
        panel(f, (1100, y-78, 1800, y+78), DEEP, G, 4, 20)
        f.text(1450, y-2, meaning, 50, G)
        blended(f, keep, u)
        traced(f, [(960, y), (1080, y)], ramp(i, c[4]+round(.45*(c[5]-c[4]))+10*q, 14), WHITE, 8, True)
    if k == 5:
        said(f, 960, 846, "설명 없이 전해지는 규칙", 50, Y, i, c[5]+4)
    return f.im


# ---- 10 · why it looks painful -------------------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    m, t, run = at("10", i)
    small = ramp(i, c[2], 14)
    f = Frame("아프다고 느끼게 하는 것", tagged(SIFUBY, run and small <= 0))
    if small < 1:
        shot(f, grab(m, t))
        if k == 0:
            chip(f, 960, 830, "시푸   ·   2022   ·   슬로클랩", 36, Y, "c", ramp(i, 6, 10), .84)
        elif LIFTED-.2 <= t < 4.6:
            chip(f, 960, 830, "몸이 떠오른다", 50, Y, "c", 1., .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    for q, (when, word, tone) in enumerate(((RAISED, "젖힌다", WHITE), (STRIKE, "맞는다", R), (LIFTED, "넘어간다", Y))):
        x = 86+594*q
        shown = k >= 2+q
        if not shown:
            dashed(f, (x, 176, x+560, 631), FAINT, 4)
            continue
        now = k == 2+q
        hold = f.im.copy()
        shot(f, grab("sifu", when), (x, 176, x+560, 631), CLOSE)
        if now or k >= 5:
            frame_box(f, (x, 176, x+560, 631), tone, 7, 6)
        f.text(x+280, 684, word, 48, tone)
        if q == 1:
            speaker(f, x+470, 684, .8, i, R)
        blended(f, hold, ramp(i, c[2+q], 10))
        if q:
            traced(f, [(x-30, 404), (x-6, 404)], 1, WHITE, 8, True)
    if k == 5:
        said(f, 760, 800, "그림", 60, WHITE, i, c[5]+round(.3*(c[6]-c[5])))
        said(f, 960, 800, "+", 60, M, i, c[5]+round(.4*(c[6]-c[5])))
        said(f, 1160, 800, "소리", 60, Y, i, c[5]+round(.5*(c[6]-c[5])))
        speaker(f, 1300, 800, .9, i, Y)
    elif k == 6:
        said(f, 960, 770, "현실에서 겪은 충격을 흉내 냈다", 50, G, i, c[6]+round(.35*(n-c[6])))
        said(f, 960, 842, "그래서 아파 보인다", 42, WHITE, i, c[6]+round(.5*(n-c[6])))
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 11 · four: vertigo --------------------------------------------------------------------------------------------------

def speed(t):
    """The number on the back of the car at the second t, between the readings."""
    for (a, p), (b, q) in zip(SPEED, SPEED[1:]):
        if a <= t <= b:
            return mix(p, q, (t-a)/(b-a))
    return SPEED[0][1] if t < SPEED[0][0] else SPEED[-1][1]


def s11(grab, i, n):
    c, k, v = cue("11", i)
    m, t, run = at("11", i)
    f = Frame("넷째, 현기증", tagged(TRACKBY, run))
    src = grab(m, t)
    small = ramp(i, c[6], 16)
    if small < 1:
        shot(f, src, B2)
        x, y0, y1 = 1610, 830, 230
        now = speed(t)
        f.text(x, 184, "차 뒤의 숫자", 34, M)
        f.d.rounded_rectangle((x-34, y1, x+34, y0), radius=18, fill=NIGHT, outline=GRID, width=5)
        top = mix(y0, y1, clamp(now/650))
        f.d.rounded_rectangle((x-26, top, x+26, y0-6), radius=14, fill=BLUE)
        for q in range(100, 601, 100):
            y = mix(y0, y1, q/650)
            lit = now >= q
            f.d.line((x+42, y, x+66, y), fill=BLUE if lit else GRID, width=5)
            f.text(x+80, y-1, str(q), 32, WHITE if lit else FAINT, "l")
        if k == 0:
            chip(f, 734, 830, "넷째   ·   현기증", 60, BLUE, "c", ramp(i, 8, 12), .84)
        if k == 1:
            chip(f, 734, 200, "트랙매니아   ·   2020   ·   유비소프트 나데오", 34, Y, "c", ramp(i, c[1]+4, 10), .84)
            if t >= 3.6:
                a, b = on(PLATE, B2)
                ring(f, a, b, 74, BLUE, ramp(t*60, 3.6*60, 12), 7)
        if k == 2:
            chip(f, 734, 200, "길이 더 빠르게 밀려온다", 42, WHITE, "c", ramp(i, c[2]+round(.45*(c[3]-c[2])), 12), .84)
        if k == 3:
            chip(f, 734, 200, "앉아 있는데 몸이 쏠린다", 42, WHITE, "c", ramp(i, c[3]+round(.3*(c[4]-c[3])), 12), .84)
        if k == 5:
            swirl(f, 300, 330, 100, i/12, BLUE, 11)
            chip(f, 300, 476, "그리스 말   ·   소용돌이", 34, BLUE, "c", ramp(i, c[5]+4, 10), .84)
    if small > 0:
        keep = f.im.copy() if small < 1 else None
        if keep is not None:
            f.d.rectangle((0, 150, 1920, 900), fill=BG)
        shot(f, src, TOP)
        f.text(496, 690, "몸이 아찔해지는 재미", 46, BLUE)
        swirl(f, 1170, 560, 120, i/9, tint(BG, BLUE, .5), 9)
        turn = cos(i/7)
        person(f, 1170, 600, 1.05, (8, 2, -8, -2, 92, 92, -92, -92, 0), 1 if turn >= 0 else -1, Y, None, "#5a3a22", 6*sin(i/7))
        f.text(1170, 716, "빙글빙글 돌기", 40, WHITE)
        drop = .5-.5*cos(clamp((i-c[6])/max(60, n-c[6]-20))*3*pi)
        x, hy = 1610, mix(262, 452, drop)          # where the rope holds the feet
        f.d.rectangle((1470, 190, 1750, 212), fill="#8a6a4a")
        f.d.line([(x+10*sin(q/2+i/6)*(1-drop)*(q % 18 != 0), mix(212, hy, q/18)) for q in range(19)], fill=R, width=6, joint="curve")
        tumbler(f, x, hy, .62, (8, 0, -6, -4, 150, 165, -150, -165, 0), 1, G, None, HAIR, 180)
        for q in range(4):
            f.d.line([(1480+a, 650+8*sin(a/16+i/9+q)+10*q) for a in range(0, 262, 8)], fill=WATER, width=4, joint="curve")
        f.text(x, 716, "번지점프", 40, WHITE)
        if keep is not None:
            blended(f, keep, small)
    named(f, i, c[4], c[5], "Ilinx", "현기증 · 일링크스", "몸이 아찔해지는 것을 즐기는 놀이", BLUE, 734)
    return f.im


# ---- 12 · small vertigo -------------------------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    f = Frame("작은 현기증", MODEL)
    la, ra = (86, 170, 940, 770), (980, 170, 1834, 770)
    live = (k in (0, 1, 3, 4), k in (0, 2, 3, 4))
    # left: a long exchange, then the last hit
    base = c[1] if k == 1 else 0
    cycle = (i-base) % 150
    hit = cycle >= 74
    fly = clamp((cycle-74)/46) if hit else 0.
    jolt = 9*sin(cycle*2.4)*(1-clamp((cycle-74)/16)) if hit else 0.
    x0, y0, x1, y1 = la
    panel(f, la, NIGHT, R if k == 1 else GRID, 5, 16)
    gy = 690+jolt
    f.line(x0+20, gy, x1-20, gy, GRID, 5)
    if hit:
        person(f, 330+jolt, gy, 1.15, "strike" if cycle < 104 else "cheer", 1, G)
        a, b = mix(480, 790, fly), gy-60-4*210*fly*(1-fly)+92*fly**3
        w = 80*fly*pi/180
        tumbler(f, a+118*sin(w), b-60+118*cos(w), .95, "fall", -1, R, None, "#5a3a22", 80*fly)
        if cycle < 92:
            burst(f, 470, gy-170, 1.5, Y, cycle/8)
        if .1 < fly < .95:
            traced(f, [(mix(480, 790, u), gy-110-4*210*u*(1-u)) for u in [fly*.9*q/10 for q in range(11)]], 1, tint(NIGHT, Y, .5), 6)
    else:
        push = 26*sin(cycle/9)
        person(f, 370+push, gy, 1.15, between("ready", "strike", .5+.5*sin(cycle/5)), 1, G)
        person(f, 570+push, gy, 1.15, between("strike", "ready", .5+.5*sin(cycle/5)), -1, R, None, "#5a3a22")
    # right: the edge of a cliff
    x0, y0, x1, y1 = ra
    panel(f, ra, NIGHT, BLUE if k == 2 else GRID, 5, 16)
    base = c[2] if k == 2 else 0
    u = eased(clamp(((i-base) % 240)/110))
    f.d.polygon([(x0+5, 462), (1390, 462), (1372, 540), (1396, 640), (1376, 765), (x0+5, 765)], fill="#4c5a55")
    f.d.line([(x0+5, 462), (1390, 462)], fill=G, width=7)
    for q in range(6):
        y = 506+46*q
        shift = 14*sin(i/16+q)
        f.d.line((1430+20*q+shift, y, 1810-shift, y), fill=tint(NIGHT, BLUE, .5-.07*q), width=5)
    walk = u < .98
    lean = 0. if walk else 9*sin(i/7)
    person(f, mix(1090, 1364, u), 462, 1., gait(i/26, 20) if walk else (14, 0, -14, -10, 100+18*sin(i/6), 96, -100-18*sin(i/6), -96, 0),
           1, Y, None, HAIR, lean)
    if not walk:
        traced(f, [(1450, 490), (1450, 720)], ramp((i-base) % 240, 110, 18), R, 8, True)
        chip(f, 1476, 640, "아래가 깊다", 34, R, "l", 1., .84)
    for q, box in enumerate((la, ra)):
        if not live[q]:
            shade(f, (box[0]+6, box[1]+6, box[2]-6, box[3]-6), .55, NIGHT)
    if k == 0:
        said(f, 960, 830, "아찔함은 빠른 차에만 있을까?", 48, Y, i, 6)
    elif k == 1:
        f.text(513, 830, "마지막 한 대에 멀리 날아간다", 42, R)
    elif k == 2:
        f.text(1407, 830, "벼랑 끝에 선다", 42, BLUE)
    if k >= 3:
        for q, x in enumerate((860, 1754)):
            swirl(f, x, 250, 52, i/11, BLUE, 7)
        if k == 3:
            said(f, 960, 830, "몸으로 먼저 온다   ·   설명이 필요 없다", 48, WHITE, i, c[3]+6)
        else:
            said(f, 720, 830, "시원하다", 56, G, i, c[4]+4)
            said(f, 1200, 830, "짜릿하다", 56, Y, i, c[4]+round(.25*(n-c[4])))
    return f.im


# ---- 13 · mixed together ------------------------------------------------------------------------------------------------

MIXES = (("포커", (1., 1., 0., 0.)), ("테니스", (1., .2, .6, .35)), ("상자와 후보", (.6, 1., .2, .35)),
         ("거위", (.15, 0., 1., .2)), ("자동차", (.8, 0., .35, 1.)))


def s13(grab, i, n):
    c, k, v = cue("13", i)
    f = Frame("섞어서 쓴다", MODEL)
    if k == 0:                                          # the four come together and turn round one another
        u = ramp(i, c[0]+20, 60)
        for e in range(4):
            t = e*pi/2+pi/4+.9*u+i/70*u
            r = mix(520, 215, u)
            x, y = 960+r*cos(t)*1.25, 480+r*sin(t)*.72
            f.d.ellipse((x-118, y-118, x+118, y+118), fill=tint(DEEP, PARTS[e][1], .2), outline=PARTS[e][1], width=6)
            part(f, e, x, y-14, .95, i)
            f.text(x, y+86, PARTS[e][0], 30, PARTS[e][1])
        said(f, 960, 830, "하나의 게임 안에 섞여 있다", 50, Y, i, c[0]+40)
        return f.im
    xs, ys = [700+260*e for e in range(4)], [330+112*q for q in range(5)]
    for e, (name, tone) in enumerate(PARTS):
        f.text(xs[e], 210, name, 46, tone)
    for q, (name, sizes) in enumerate(MIXES):
        u = ramp(i, c[1]+4, 12) if q == 0 else ramp(i, c[2]+4+10*q, 12)
        if u <= 0:
            continue
        keep = f.im.copy()
        panel(f, (120, ys[q]-48, 1640, ys[q]+48), DEEP, Y if q == 0 and k == 1 else GRID, 4, 16)
        f.text(330, ys[q]-2, name, 42, WHITE)
        for e, z in enumerate(sizes):
            if z > 0:
                r = 40*z**.5
                f.d.ellipse((xs[e]-r, ys[q]-r, xs[e]+r, ys[q]+r), fill=PARTS[e][1])
            else:
                f.d.ellipse((xs[e]-9, ys[q]-9, xs[e]+9, ys[q]+9), outline=FAINT, width=3)
        blended(f, keep, u)
    if k == 3:
        u = ramp(i, c[3]+round(.3*(c[4]-c[3])), 12)
        if u > 0:
            keep = f.im.copy()
            dashed(f, (1668, 270, 1834, 830), Y, 5)
            f.text(1751, 210, "그 밖", 40, Y)
            f.text(1751, 540, "?", 120, Y)
            blended(f, keep, u)
    if k == 4:
        r = 46+5*sin(i/8)
        for q, e in ((3, 1), (4, 1), (0, 2), (0, 3)):
            ring(f, xs[e], ys[q], r, Y, ramp(i, c[4]+round(.35*(n-c[4])), 14), 6)
        said(f, 1751, 500, "빈칸이", 40, Y, i, c[4]+round(.35*(n-c[4])))
        said(f, 1751, 560, "보인다", 40, Y, i, c[4]+round(.35*(n-c[4])))
    chip(f, 960, 868, "원의 크기는 우리가 읽은 인상   ·   잰 값 아님", 24, M, "c", 1., .6)
    return f.im


# ---- 14 · take one away ---------------------------------------------------------------------------------------------------

def rally(f, box, i, u):
    """The same rally in both pictures: bars and a dot; u adds the court, the players, the flash and the tail."""
    x0, y0, x1, y1 = box
    panel(f, box, NIGHT, GRID, 5, 14)
    half = 44
    p = (i/half) % 2
    going = p < 1
    q = p if going else p-1
    lx0, rx0, gy = x0+120, x1-120, y1-60
    pos = lambda q, g: (mix(lx0+34, rx0-34, q if g else 1-q), gy-150-4*130*q*(1-q))
    a, b = pos(q, going)
    if u > 0:
        keep = f.im.copy()
        f.d.rectangle((x0+6, gy, x1-6, y1-6), fill="#2f6b58")
        f.d.line((x0+40, gy+4, x1-40, gy+4), fill=WHITE, width=5)
        m = (x0+x1)/2
        f.d.line((m, gy-96, m, gy), fill=CREAM, width=7)
        f.d.rectangle((m-8, gy-100, m+8, gy-88), fill=WHITE)
        for s, x, tone, hair in ((1, lx0, R, "#5a3a22"), (-1, rx0, BLUE, HAIR)):
            near = q
            since = q if (s == 1) == going else 9.
            swing = max(clamp((near-.72)/.28) if (s == 1) != going else 0., 1-clamp(since/.25) if since < 9 else 0.)
            person(f, x-s*18, gy, 1.02, between("ready", "strike", swing), s, tone, None, hair)
            racket(f, x+s*30, gy-mix(108, 150, swing), .78, s*mix(-.5, .9, swing), Y)
        if q < .16:
            x, y = pos(0., going)
            burst(f, x, y, 1.1*(1-q/.2), Y, i/6)
        for z in range(1, 7):
            w = q-.035*z
            if w > 0:
                x, y = pos(w, going)
                r = 13-1.6*z
                f.d.ellipse((x-r, y-r, x+r, y+r), fill=tint(NIGHT, Y, .6-.08*z))
        blended(f, keep, u)
    if u < 1:
        keep = f.im.copy()
        for x in (lx0, rx0):
            f.d.rectangle((x-11, gy-210, x+11, gy-90), fill=WHITE)
        blended(f, keep, 1-u)
    f.d.ellipse((a-14, b-14, a+14, b+14), fill=Y if u > .5 else WHITE)
    f.text((x0+x1)/2, y0+44, "3   :   2", 46, WHITE)


def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("하나를 빼 보면", MODEL)
    la, ra = (86, 230, 940, 750), (980, 230, 1834, 750)
    full = 1.
    if k == 3:                                          # the trimmings go out and come back
        full = 1-ramp(i, c[3]+round(.25*(c[4]-c[3])), 16)+ramp(i, c[4]-24, 16)
    rally(f, la, i, 0.)
    rally(f, ra, i, clamp(full))
    f.text(513, 190, "막대 둘과 점 하나", 40, WHITE if k != 2 else M)
    f.text(1407, 190, "흉내   ·   맞는 느낌" if full > .5 else "똑같아진다", 40, G if full > .5 else Y)
    if k == 1:
        frame_box(f, la, Y, 7, 14)
    elif k == 2:
        frame_box(f, ra, G, 7, 14)
    if k == 0:
        said(f, 960, 820, "같은 테니스에서 재료만 뺀다", 48, Y, i, 6)
    elif k == 1:
        said(f, 513, 812, "흉내도 맞는 느낌도 없다", 42, WHITE, i, c[1]+6)
    elif k == 2:
        said(f, 1407, 812, "라켓을 든 사람   ·   번쩍임   ·   꼬리", 40, G, i, c[2]+6)
    elif k == 3:
        said(f, 960, 820, "공의 길도   ·   이기는 규칙도 같다", 50, Y, i, c[3]+6)
    elif k == 4:
        said(f, 960, 820, "규칙은 같아도   ·   하고 싶은 마음은 다르다", 46, WHITE, i, c[4]+6)
    elif k == 5:
        said(f, 960, 820, "심심하다   →   규칙이 문제일까?", 48, R, i, c[5]+6)
    elif k == 6:
        said(f, 960, 820, "빠진 재료는 없을까?", 54, Y, i, c[6]+6)
        for e, x in ((2, 560), (3, 1360)):
            part(f, e, x, 812, .55, i)
    return f.im


# ---- 15 · play is practice ----------------------------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    if k == 0:
        f = Frame("놀이는 연습이 된다", "우리가 그린 그림")
        gy = 730
        f.line(100, gy, 1820, gy, GRID, 5)
        a = mix(500, 1500, clamp(i/max(1, c[1])))
        dog(f, a, gy-34*abs(sin(i/5)), 1.5, sin(i/3), 1, "#e9d9b8", 1.)
        dog(f, a-330, gy-34*abs(sin(i/5+1.3)), 1.3, sin(i/3+1), 1, "#c99f73", 1.)
        said(f, 960, 260, "왜 놀까?", 66, Y, i, 4)
        said(f, 960, 350, "연습이 되니까", 58, G, i, round(.6*c[1]))
        return f.im
    m, t, run = at("15", i)
    f = Frame("놀이는 연습이 된다", tagged(RINGBY, run))
    src = grab(m, t)
    small = ramp(i, c[4]+round(.3*(c[5]-c[4])), 16)
    if small < 1:
        shot(f, src, B2)
        x = N2
        if k == 1:
            notes(f, i, c[1]+4, (("링 피트 어드벤처", 44, Y), ("2019   ·   닌텐도", 32, M), ("몸을 움직여 한다", 40, WHITE)), x, 360, 74)
        if k in (2, 3):
            frame_box(f, area(POINTS, B2, grow=2), Y, 6, 10)
            said(f, x, 220, "점수가 오른다", 46, Y, i, c[2]+round(.45*(c[3]-c[2])))
            traced(f, [(x, 330), (x, 266)], ramp(i, c[2]+round(.5*(c[3]-c[2])), 12), Y, 9, True)
        if k == 3:
            a, b = on(BURN, B2)
            ring(f, a, b, 92, R, ramp(i, c[3]+4, 12), 7)
            said(f, x, 660, "쓴 열량도", 44, R, i, c[3]+round(.3*(c[4]-c[3])))
            said(f, x, 720, "함께 늘어난다", 44, R, i, c[3]+round(.3*(c[4]-c[3])))
            chip(f, x, 790, "게임이 셈한 추정치", 26, M, "c", ramp(i, c[3]+30, 12), .6)
        if k == 4:
            said(f, x, 440, "운동만 하라면", 44, M, i, c[4]+4)
    if small > 0:
        keep = f.im.copy() if small < 1 else None
        if keep is not None:
            f.d.rectangle((0, 150, 1920, 900), fill=BG)
        shot(f, src, TOP)
        if k == 4:
            face(f, 1170, 430, .8, 0., .9, .8)
            face(f, 1590, 430, .8, 1., 0., 0.)
            f.text(1170, 660, "운동만", 46, M)
            f.text(1590, 660, "놀이라서", 46, G)
            said(f, 1590, 730, "한 번 더", 54, Y, i, c[4]+round(.65*(c[5]-c[4])))
            f.text(496, 690, "하는 일은 같아도", 44, WHITE)
        else:
            words = ("즐겁다", "되풀이한다", "익숙해진다")
            spots = [(COL+250*sin(q*2*pi/3), 420-200*cos(q*2*pi/3)) for q in range(3)]
            step = ((i-c[5])//30) % 3
            for q in range(3):
                a, b = spots[q], spots[(q+1) % 3]
                traced(f, [(mix(a[0], b[0], .37), mix(a[1], b[1], .37)), (mix(a[0], b[0], .63), mix(a[1], b[1], .63))],
                       1, G if step == q else GRID, 8, True)
            for q, (a, b) in enumerate(spots):
                lit = step == q
                panel(f, (round(a-150), round(b-54), round(a+150), round(b+54)), tint(DEEP, G, .25 if lit else 0), G if lit else GRID, 5, 26)
                f.text(a, b-2, words[q], 42, WHITE if lit else M)
            f.text(496, 690, "몸도 머리도", 44, WHITE)
            said(f, 496, 764, "놀면서 는다", 56, G, i, c[5]+round(.5*(n-c[5])))
        if keep is not None:
            blended(f, keep, small)
    return f.im


# ---- 16 · even without a use --------------------------------------------------------------------------------------------

def console(f, x, y, k=1., c=BLUE):
    """A small handheld console."""
    f.d.rounded_rectangle((x-34*k, y-18*k, x+34*k, y+18*k), radius=max(2, round(8*k)), fill=c)
    f.d.rectangle((x-18*k, y-12*k, x+18*k, y+12*k), fill=NIGHT)


def s16(grab, i, n):
    c, k, v = cue("16", i)
    f = Frame("쓸모가 없어도", "우리가 그린 그림   ·   잰 값 아님")
    gy = 740
    f.line(100, gy, 1820, gy, GRID, 5)
    if k == 0:
        for q, (word, tone) in enumerate((("연습이 된다", M), ("성적이 오른다", M), ("돈이 된다", M))):
            x = 460+500*q
            panel(f, (x-200, 330, x+200, 450), DEEP, GRID, 5, 20)
            f.text(x, 388, word, 44, tone)
            u = ramp(i, c[0]+round(.5*(c[1]-c[0]))+8*q, 12)
            if u > 0:
                f.d.line((x-150, 390, x-150+300*u, 390), fill=R, width=8)
        said(f, 960, 230, "쓸모가 있어야만 좋은 놀이일까?", 52, Y, i, 6)
        person(f, 960, gy, 1., "think", 1, G)
    elif k == 1:
        ages = ((480, .72, "아이", G, "#5a3a22"), (960, 1.1, "어른", BLUE, HAIR), (1440, 1.02, "노인", "#c7a6f2", "#d5dad8"))
        for q, (x, z, word, tone, hair) in enumerate(ages):
            u = ramp(i, c[1]+4+round(.28*(c[2]-c[1]))*q, 14)
            if u <= 0:
                continue
            keep = f.im.copy()
            bounce = abs(sin(i/12+q))
            person(f, x, gy, z, between("ready", "point", bounce) if q != 1 else "ready", 1, tone, None, hair, 0. if q < 2 else 4)
            if q == 0:
                b = gy-40-120*bounce
                f.d.ellipse((x+96-22, b-22, x+96+22, b+22), fill=R)
            elif q == 1:
                console(f, x+92, gy-142, 1.1)
            else:
                f.d.rectangle((x+92, gy-92, x+232, gy-80), fill="#8a6a4a")
                f.d.rectangle((x+156, gy-80, x+168, gy), fill="#6b4f39")
                pawn(f, x+128, gy-94, 1., WHITE, 1)
                pawn(f, x+194, gy-94, 1., "#b98f5f", 0)
            f.text(x+30, gy+52, word, 44, tone)
            blended(f, keep, u)
        said(f, 960, 240, "평생 논다", 60, Y, i, c[1]+round(.6*(c[2]-c[1])))
    elif k in (2, 3):
        u = eased(clamp((i-c[2]-round(.5*(c[3]-c[2])))/max(40, c[4]-c[2]-round(.7*(c[3]-c[2])))))
        x = 820
        f.d.rounded_rectangle((x-120, gy-170, x-86, gy), radius=10, fill="#6b4f39")
        f.d.rounded_rectangle((x-120, gy-96, x+60, gy-74), radius=10, fill="#8a6a4a")
        f.d.rectangle((x+34, gy-74, x+48, gy), fill="#6b4f39")
        if u < .75:
            person(f, x, gy-8, 1.05, (74, 4, 66, 0, mix(20, 52, u), mix(30, 104, u), 14, 84, mix(26, 2, u)), 1, G)
            if u > .05:
                console(f, x+96, gy-150, 1.1)
        else:
            person(f, x+130, gy, 1.05, between("stand", "cheer", ramp(u*100, 78, 18)), 1, G)
        f.text(1440, 400, "기운", 40, M)
        f.d.rounded_rectangle((1390, 440, 1490, 720), radius=22, fill=NIGHT, outline=GRID, width=6)
        top = mix(690, 470, u)
        f.d.rounded_rectangle((1402, top, 1478, 710), radius=14, fill=G if u > .5 else Y if u > .2 else R)
        said(f, 820, 240, "지친 하루 끝에 잠깐" if k == 2 else "다시 움직일 힘", 54, WHITE if k == 2 else G, i, c[k]+4)
    elif k == 4:
        for e, x in enumerate((420, 780, 1140, 1500)):
            part(f, e, x, 560, 1.5, i)
        said(f, 960, 270, "그저 재미있어서", 78, Y, i, c[4]+4)
        said(f, 960, 366, "그것만으로 충분하다", 48, WHITE, i, c[4]+round(.55*(c[5]-c[4])))
    else:
        person(f, 560, gy, 1.25, between("ready", "point", .5+.5*sin(i/9)), 1, G)
        f.d.rectangle((640, 610, 920, 628), fill="#8a6a4a")
        for x in (660, 900):
            f.d.rectangle((x-8, 628, x+8, gy), fill="#6b4f39")
        f.d.rounded_rectangle((720, 470, 900, 590), radius=10, fill=NIGHT, outline=M, width=6)
        f.d.rectangle((800, 590, 820, 612), fill=M)
        goose(f, 806, 582, .4, 1, 0., .5+.5*sin(i/10))
        traced(f, [(940, 530), (1130, 530)], ramp(i, c[5]+10, 16), Y, 10, True)
        for q, (x, tone, hair) in enumerate(((1280, Y, HAIR), (1470, BLUE, "#5a3a22"), (1650, "#c7a6f2", "#d5dad8"))):
            hop = 30*abs(sin(i/9+q))
            person(f, x, gy-hop, .95, "cheer", -1, tone, None, hair)
        said(f, 560, 330, "게임을 만드는 일", 46, WHITE, i, c[5]+4)
        said(f, 1465, 330, "즐거운 시간", 58, Y, i, c[5]+round(.45*(n-c[5])))
    return f.im


# ---- 17 · four questions ------------------------------------------------------------------------------------------------

ASK = (("무엇을 궁리해서", "이기나?"), ("무엇을 운에 맡기고", "무엇을 고르게 하나?"), ("누가 되어", "보게 하나?"), ("언제 몸이", "아찔해지나?"))


def s17(grab, i, n):
    c, k, v = cue("17", i)
    f = Frame("내 게임에 묻기", MODEL)
    for e, (name, tone) in enumerate(PARTS):
        x, y = 86+894*(e % 2), 176+330*(e//2)
        lit = k == e+1
        shown = 1. if k >= e+1 else 0.
        empty = k == 6 and e == 3
        if empty:
            dashed(f, (x, y, x+854, y+306), Y, 6)
            f.text(x+427, y+110, "비어 있는 칸", 48, Y)
            f.text(x+427, y+190, "알고 비워 둔다", 54, WHITE)
            continue
        panel(f, (x, y, x+854, y+306), tint(DEEP, tone, .22 if lit else .06*shown), tone if shown else GRID, 7 if lit else 4, 24)
        if not shown:
            f.text(x+427, y+150, "?", 110, FAINT)
            continue
        part(f, e, x+160, y+132, 1.15, i)
        f.text(x+160, y+262, name, 40, tone)
        said(f, x+560, y+112, ASK[e][0], 50, WHITE, i, c[e+1]+4)
        said(f, x+560, y+190, ASK[e][1], 50, WHITE, i, c[e+1]+4)
    if k == 0:
        said(f, 960, 860, "내 게임을 놓고 하나씩", 40, Y, i, 6)
    elif k == 5:
        said(f, 960, 860, "넷을 다 채울 필요는 없다", 46, Y, i, c[5]+4)
    elif k == 6:
        said(f, 960, 860, "무엇이 비었는지 알고 있기", 46, G, i, c[6]+4)
    return f.im


# ---- 18 · more than winning ---------------------------------------------------------------------------------------------

ANSWERS = ("이기는 재미", "운에 맡기는 재미", "되어 보는 재미", "아찔한 재미")


def s18(grab, i, n):
    c, k, v = cue("18", i)
    m, t, run = at("18", i)
    f = Frame("이기는 재미 말고도", tagged(GOOSEBY, run))
    box = (86, 160, 806, 565)
    shot(f, grab(m, t), box)
    chip(f, 446, 194, "다시 보기", 26, WHITE, "c", 1., .7)
    f.text(1330, 230, "처음 질문", 34, M)
    if k <= 4:
        said(f, 1330, 310, "이기는 재미 말고", 56, WHITE, i, c[1]+4)
        said(f, 1330, 390, "무엇이 더 있을까?", 56, Y, i, c[1]+4)
    lit = [ramp(i, c[1]+20, 12), ramp(i, c[2]+4, 12), ramp(i, c[2]+round(.5*(c[3]-c[2])), 12), ramp(i, c[3]+4, 12)]
    for e, (name, tone) in enumerate(PARTS):
        x = 86+444*e
        u = lit[e]
        now = (k == 4 and e == 2)
        panel(f, (x, 610, x+416, 886), tint(DEEP, tone, (.28 if now else .1)*u), tone if u > .5 else GRID, 7 if now else 5, 20)
        if u <= 0:
            f.text(x+208, 740, "?", 90, FAINT)
            continue
        keep = f.im.copy() if u < 1 else None
        part(f, e, x+110, 716, .95, i)
        f.text(x+290, 706, name, 44, tone)
        f.text(x+208, 836, ANSWERS[e], 36, WHITE)
        if keep is not None:
            blended(f, keep, u)
    if k == 4:
        said(f, 1420, 500, "거위에게는 이것", 44, G, i, c[4]+round(.5*(c[5]-c[4])))
        traced(f, [(812, 480), (1182, 480), (1182, 600)], ramp(i, c[4]+round(.45*(c[5]-c[4])), 20), G, 9, True)
    elif k == 5:
        said(f, 1330, 330, "재미를 나눠 보면", 52, WHITE, i, c[5]+4)
        said(f, 1330, 420, "다음에 넣을 재료가 보인다", 56, Y, i, c[5]+round(.45*(n-c[5])))
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 19)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
