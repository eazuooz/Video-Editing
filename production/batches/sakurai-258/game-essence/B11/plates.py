"""GE11 · What makes falling-block puzzles fun.

Tetris and Puyo Pop Fever play at their own speed unless the picture says otherwise. Boxes and lines on them follow the
cells read from the recordings frame by frame. The jigsaw, the pentominoes, the two small wells, the launching blocks and the
one-time button are our own drawings; they show no speed or score of a real game.
"""
import json
from functools import lru_cache
from math import asin, cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, R, WHITE, Y, Big, Frame, blob, bubble, burst, chip, clamp, clock, dashed, dog, eased,
                 foe, frame_box, gauge, glow, heart, house, lock, mix, moon, panel, person, pic, pop, ramp, ring, shade, traced, tree,
                 turned)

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
TET = "테트리스   ·   TDC Lost   ·   CC BY"
PUY = "뿌요뿌요 피버   ·   KAGE-008 / LongplayArchive   ·   SEGA"
DRAWN = "우리가 그린 그림"

# ---- read from the recordings (cells: row 0 is the top of the board, column 0 the left) ---------------------------------
# the falling piece at level 8: second, then the cells it covers (top row, left column, row below, column after)
DROP8 = ((285.55, 0, 3, 2, 6), (285.633, 1, 3, 3, 6), (285.7, 1, 2, 3, 5), (285.767, 2, 2, 4, 5), (285.9, 3, 2, 5, 5), (285.983, 3, 1, 5, 4),
         (286.033, 4, 1, 6, 4), (286.167, 5, 1, 7, 4), (286.3, 6, 1, 8, 4), (286.317, 6, 2, 8, 5), (286.433, 7, 2, 9, 5),
         (286.483, 7, 3, 9, 6), (286.533, 7, 4, 9, 7), (286.567, 8, 4, 10, 7), (286.583, 8, 5, 10, 8), (286.617, 8, 6, 10, 9),
         (286.683, 8, 7, 10, 10), (286.717, 9, 8, 12, 10), (286.85, 10, 8, 13, 10), (286.867, 10, 7, 13, 9), (286.967, 11, 7, 14, 9),
         (287.117, 12, 7, 15, 9), (287.25, 13, 7, 16, 9), (287.283, None), (287.417, 0, 3, 2, 6), (287.517, 1, 3, 3, 6), (287.617, 1, 4, 3, 7),
         (287.65, 2, 4, 4, 7), (287.783, 3, 5, 5, 8), (287.833, 3, 6, 5, 9), (287.883, 3, 7, 5, 10), (287.917, 4, 7, 6, 10),
         (288.05, 5, 7, 7, 10), (288.183, 6, 7, 8, 10), (288.317, 7, 7, 9, 10), (288.417, 7, 6, 9, 9), (288.45, 8, 6, 10, 9), (288.567, None))
# top row of the pile while the right column stays empty
PILE = ((71.86, 7), (72.867, 6), (77.967, 5), (82.05, 5))
# the long bar of the opening: second and covered cells
BAR = ((220.25, 1, 3, 2, 7), (220.583, 2, 3, 3, 7), (220.8, 2, 4, 3, 8), (220.95, 3, 4, 4, 8), (220.983, 3, 5, 4, 9), (221.017, 3, 6, 4, 10),
       (221.067, 2, 9, 6, 10), (221.25, 16, 9, 20, 10), (221.35, None), (222.983, 1, 3, 2, 7), (223.217, 2, 3, 3, 7), (223.483, 3, 3, 4, 7),
       (223.767, 4, 3, 5, 7), (224., 5, 3, 6, 7), (224.117, 5, 4, 6, 8), (224.267, 6, 5, 7, 9), (224.317, 5, 8, 9, 9), (224.383, 5, 9, 9, 10),
       (224.517, 6, 9, 10, 10), (224.7, None))
FLASH1, FLASH2 = 221.36, 224.76                 # four rows light up
# the square piece: seconds after it appears, row of its upper edge, left column
SLOW = ((0., 0, 4), (.266, 0, 3), (.549, 0, 4))                                      # level 1
FAST = ((0., 0, 4), (.033, 1, 4), (.083, 3, 4), (.116, 4, 4), (.15, 5, 3), (.216, 6, 3), (.25, 7, 3), (.283, 8, 3), (.316, 8, 2),
        (.333, 9, 2), (.383, 10, 2), (.416, 11, 2), (.466, 12, 2), (.5, 13, 2), (.716, 13, 1))       # level 11
SPIN = 354.31                                   # the bar of the lock delay touches the pile
ENTER1, ENTER11 = 28.684, 350.168

# ---- where the recordings stand on the screen ------------------------------------------------------------------------------
CR, K = (620, 50, 1750, 1030), 823/1130
BOX = (60, 172, 883, 886)
NEXT = (1404, 192, 1700, 564)
PR, KP, PBOX = (60, 0, 1560, 1080), 992/1500, (60, 172, 1052, 886)


def gx(c, k=K, x0=60, cx=620):
    return x0+(664+59.9*c-cx)*k


def gy(r, k=K, y0=172, cy=50):
    return y0+(96+44*r-cy)*k


def px(x):
    return PBOX[0]+(x-PR[0])*KP


def py(y):
    return PBOX[1]+y*KP


# ---- time ------------------------------------------------------------------------------------------------------------------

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
    if s in ("01", "10"):                # the first four rows go at the start of a cue, the next four a little later
        hit = c[3] if s == "01" else c[4]-4
        late = c[4] if s == "01" else part(c, 4, .62)
        lead = 221.55 if s == "01" else 221.48
        cut = min(late-24, hit+84)
        return [("tetris", 0, cut, max(211.85, lead-hit/60), 222.95),
                ("tetris", cut, c[6], max(223., FLASH2-.06-(late-cut)/60), 224.92)]
    if s == "04":
        a = c[2]+30
        return [("tetris", 0, c[2], max(282.47, 285.6-c[1]/60), 291.8), ("tetris", a, c[3], 253.34, 255.44),
                ("tetris", c[3], c[4], 74.3, 78.4), ("tetris", c[4], c[5], 402.2, 403.)]
    if s == "06":
        return [("puyo", 0, c[5], max(55., 69.2-c[4]/60), 72.)]
    if s == "07":
        return [("puyo", 0, c[3], max(48.4, 55.35-c[2]/60), 58.6)]
    if s == "08":
        return [("tetris", c[2]+14, c[3], 46.31, 47.29)]
    if s == "09":
        return [("tetris", c[1], c[5], 71.87, 82.03)]
    if s == "11":
        v = .74/max(1.2, (c[5]-c[4]-30)/60)
        return [("tetris", c[4]+6, c[5], ENTER1, ENTER1+.74, v), ("tetris", c[4]+6, c[5], ENTER11, ENTER11+.74, v)]
    if s == "12":
        return [("tetris", c[3], c[4], 353.95, 356.92), ("tetris", c[4], c[5], SPIN, 356.92)]
    if s == "13":
        return [("tetris", 0, c[3], max(388.1, 402.7-c[2]/60), 405.2)]
    if s == "18":
        x = max(214.32, 221.42-(part(c, 4, .55)-c[2])/60)
        return [("tetris", c[2], c[6], x, 224.92)]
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
    """The recordings' own sound, at the same second as the picture. Very short cuts stay silent."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m == "puyo" and (not speed or speed[0] == 1.) and b-a >= 108:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


def beat(i, start, period=46):
    return max(0., sin(2*pi*((i-start) % period)/period))**2


def seen(table, t):
    """The last row of a table of steps that has begun; None between two pieces."""
    now = None
    for row in table:
        if row[0] <= t+1e-6:
            now = row[1:]
    return None if now is None or now[0] is None else now


# ---- blocks, wells and pieces, drawn by us -------------------------------------------------------------------------------------

TONE = {"G": "#58c4b2", "Y": "#eec25c", "R": "#ee7f6e", "B": "#7db9e0", "P": "#b394e8", "C": "#ddd0a8", "O": "#e59f61", "T": "#74bf7c",
        "K": "#d88fb6", "V": "#8f9fe6", "L": "#b7c86f", "S": "#7f958c", "D": "#3a4f47", "X": "#e4553f"}


def blend(a, b, u):
    p, q = (tuple(int(c[k:k+2], 16) for k in (1, 3, 5)) for c in (a, b))
    return tuple(round(mix(m, n, u)) for m, n in zip(p, q))


@lru_cache(maxsize=900)
def tile(s, key):
    """One block: a rounded square with a lighter upper edge."""
    k, c = 3, TONE.get(key, key)
    im = Image.new("RGBA", (s*k, s*k), (0, 0, 0, 0))
    d, n = ImageDraw.Draw(im), s*k-1
    d.rounded_rectangle((k, k, n-k, n-k), radius=max(2, round(.16*s*k)), fill=(*blend(c, "#000000", .34), 255))
    d.rounded_rectangle((k, k, n-k, n-round(.13*s*k)), radius=max(2, round(.16*s*k)), fill=(*blend(c, "#ffffff", .3), 255))
    d.rounded_rectangle((round(.12*s*k), round(.14*s*k), n-round(.12*s*k), n-round(.14*s*k)), radius=max(2, round(.09*s*k)),
                        fill=(*blend(c, "#000000", 0.), 255))
    return im.resize((s, s), Image.Resampling.LANCZOS)


def block(f, x, y, s, key):
    t = tile(round(s), key)
    f.im.paste(t, (round(x), round(y)), t)


SHAPES = {"O": ((0, 0), (1, 0), (0, 1), (1, 1)), "T": ((1, 0), (0, 1), (1, 1), (2, 1)), "I": ((0, 0), (0, 1), (0, 2), (0, 3)),
          "H": ((0, 0), (1, 0), (2, 0), (3, 0)), "L": ((0, 0), (0, 1), (0, 2), (1, 2)), "J": ((1, 0), (1, 1), (0, 2), (1, 2)),
          "S": ((1, 0), (2, 0), (0, 1), (1, 1)), "Z": ((0, 0), (1, 0), (1, 1), (2, 1))}


def piece(f, x, y, s, name, key):
    for a, b in SHAPES[name]:
        block(f, x+a*s, y+b*s, s, key)


def well(f, x, y, s, rows, cols, pile=(), edge=GRID, shift=0.):
    """A board that is open at the top. pile holds its lowest rows, the upper one first; shift lifts them (in cells)."""
    w, h = cols*s, rows*s
    f.d.rounded_rectangle((x-14, y-14, x+w+14, y+h+14), radius=16, fill="#0c1713", outline=edge, width=6)
    for k in range(1, cols):
        f.d.line((x+k*s, y, x+k*s, y+h), fill="#182822", width=2)
    for k in range(1, rows):
        f.d.line((x, y+k*s, x+w, y+k*s), fill="#182822", width=2)
    for r, line in enumerate(pile):
        for c, key in enumerate(line):
            if key != "." and rows-len(pile)+r-shift > -.99:
                block(f, x+c*s, y+(rows-len(pile)+r-shift)*s, s, key)


LOW = ("..G....R", "YYGG.PRR", "YYGPPPR.")
HIGH = ("...B....", "GG.B.RR.", ".GGBBRR.", "YY.PPP.C", "YYOOP..C", "RROOGG.C", "RRBBBGGC", "PPPBYY.L", ".PLLYYLL", "GGGLL.LT")


@lru_cache(maxsize=1)
def picture():
    """The picture on our jigsaw puzzle."""
    f = Frame("", "")
    d = f.d
    d.rectangle((0, 0, 760, 570), fill="#2f5470")
    for x, y in ((70, 70), (170, 130), (300, 60), (420, 120), (520, 50), (700, 210), (350, 180), (60, 210)):
        d.ellipse((x-4, y-4, x+4, y+4), fill=CREAM)
    moon(f, 625, 112, 66, Y)
    d.ellipse((-220, 330, 520, 900), fill="#2c6a55")
    d.ellipse((300, 360, 1000, 960), fill="#24584a")
    d.polygon([(215, 440), (285, 440), (420, 570), (200, 570)], fill="#c9a36b")
    house(f, 250, 446, 1.75)
    tree(f, 86, 470, 1.1)
    tree(f, 476, 470, 1.45, "#3a8a6d")
    dog(f, 612, 512, 1.25, .4, -1)
    return f.im.crop((0, 0, 760, 570))


PIECE, MARGIN = 190, 50


def knob(p, q, sign):
    """Points of a jigsaw edge from p to q; the knob stands out for 1, goes in for -1, and 0 keeps the edge straight."""
    if not sign:
        return [p]
    ux, uy = (q[0]-p[0])/PIECE, (q[1]-p[1])/PIECE
    put = lambda a, b: (p[0]+(a*ux+b*sign*uy)*PIECE, p[1]+(a*uy-b*sign*ux)*PIECE)
    r, h = .118, .098
    cut = asin(h/r)
    around = [pi+cut-(pi+2*cut)*k/20 for k in range(21)]
    return [p]+[put(.5+r*cos(t), h+r*sin(t)) for t in around]


@lru_cache(maxsize=12)
def jig(c, r):
    """One piece of the jigsaw as a picture with a cut-out outline."""
    side_ = lambda a, b: 1 if (a*7+b*3) % 2 else -1
    top = 0 if r == 0 else side_(c, 10+r-1)
    low = 0 if r == 2 else side_(c, 10+r)
    left = 0 if c == 0 else side_(20+c-1, r)
    right = 0 if c == 3 else side_(20+c, r)
    p = [(0, 0), (PIECE, 0), (PIECE, PIECE), (0, PIECE)]
    path = knob(p[0], p[1], top)+knob(p[1], p[2], -right)+knob(p[2], p[3], -low)+knob(p[3], p[0], left)
    n, k = PIECE+2*MARGIN, 3
    pts = [((x+MARGIN)*k, (y+MARGIN)*k) for x, y in path]
    mask, line = Image.new("L", (n*k, n*k)), Image.new("L", (n*k, n*k))
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    ImageDraw.Draw(line).line(pts+pts[:1], fill=230, width=5*k, joint="curve")
    mask, line = (q.resize((n, n), Image.Resampling.LANCZOS) for q in (mask, line))
    src = Image.new("RGB", (760+2*MARGIN, 570+2*MARGIN))
    src.paste(picture(), (MARGIN, MARGIN))
    im = src.crop((c*PIECE, r*PIECE, c*PIECE+n, r*PIECE+n))
    im = Image.composite(Image.new("RGB", (n, n), "#13211c"), im, line).convert("RGBA")
    im.putalpha(mask)
    return im


def lay(f, c, r, x, y):
    """Put a piece with the corner of its square at (x, y)."""
    im = jig(c, r)
    f.im.paste(im, (round(x-MARGIN), round(y-MARGIN)), im)


# twelve different shapes of five squares fill ten by six
ANSWER = ("ABDDDHEJJJ", "ABDGDHEEEJ", "ABGGHHHKEJ", "ABBGGLKKKF", "ACIIILLKFF", "CCCCIILLFF")
PENTO = {k: tuple((c, r) for r, line in enumerate(ANSWER) for c, q in enumerate(line) if q == k) for k in "ABCDEFGHIJKL"}
INK = dict(zip("ABCDEFGHIJKL", "BYROGPTCKVLO"))
INK["L"] = "#5fa9a0"


def middle(k):
    q = PENTO[k]
    a, b = zip(*q)
    return (min(a)+max(a)+1)/2, (min(b)+max(b)+1)/2


def pento(f, k, cx, cy, s, angle=0., flip=1., key=None):
    """A shape of five squares around its middle. angle in degrees; flip runs from 1 to -1."""
    a, b = middle(k)
    key = key or INK[k]
    if not angle % 360 and flip == 1.:
        for c, r in PENTO[k]:
            block(f, cx+(c-a)*s, cy+(r-b)*s, s, key)
        return
    reach = 3.6*s
    big = Big(f, cx-reach, cy-reach, cx+reach, cy+reach)
    if big.empty:
        return
    x, y = big.at(cx, cy)
    fill, dark = TONE.get(key, key), "#%02x%02x%02x" % blend(TONE.get(key, key), "#000000", .42)
    for c, r in PENTO[k]:
        q = [((c-a+dx)*flip, r-b+dy) for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))]
        big.d.polygon(turned(q, x, y, s*big.ss, angle*pi/180), fill=fill, outline=dark, width=max(2, round(.07*s*big.ss)))
    big.back(f)


def tray(f, x, y, s, edge=GRID, lit=()):
    """The empty box for the twelve shapes."""
    f.d.rounded_rectangle((x-14, y-14, x+10*s+14, y+6*s+14), radius=16, fill="#0c1713", outline=edge, width=7)
    for k in range(1, 10):
        f.d.line((x+k*s, y, x+k*s, y+6*s), fill="#21352d", width=2)
    for k in range(1, 6):
        f.d.line((x, y+k*s, x+10*s, y+k*s), fill="#21352d", width=2)


# ---- pieces for recordings -------------------------------------------------------------------------------------------------------

def play(title, img, sub, crop=CR, box=BOX, by=TET):
    f = Frame(title, by+"   ·   "+sub)
    pic(f, img, box[0], box[1], box[2]-box[0], box[3]-box[1], crop)
    frame_box(f, (box[0]-3, box[1]-3, box[2]+3, box[3]+3), GRID, 6, 6)
    return f


def cells(f, r0, c0, r1, c1, color, w=7, grow=4):
    """An outline around cells of the recorded board."""
    frame_box(f, (gx(c0)-grow, gy(r0)-grow, gx(c1)+grow, gy(r1)+grow), color, w, 8)


def inset(f, img, crop, cx, y, w, edge=Y, u=1.):
    """A small part of the recording, enlarged; its height follows from its width."""
    h = w*(crop[3]-crop[1])/(crop[2]-crop[0])
    if u > 0:
        a, b, p, q = round(cx-w/2), round(y), round(cx+w/2), round(y+h)
        keep = f.im.crop((a-4, b-4, p+4, q+4))
        pic(f, img, a, b, p-a, q-b, crop)
        frame_box(f, (a, b, p, q), edge, 6, 4)
        if u < 1:
            f.im.paste(Image.blend(keep, f.im.crop((a-4, b-4, p+4, q+4)), u), (a-4, b-4))
    return y+h


def struck(f, x, y, word, size, u=1.):
    """A word with a red line through it."""
    box = chip(f, x, y, word, size, M, "c", 1., 0.)
    traced(f, [(box[0]+6, y+4), (box[2]-6, y+4)], u, R, 10)


def running(on, speed="1배속"):
    return speed if on else "정지 화면"


# ---- 01 · the right side stays empty ------------------------------------------------------------------------------------------------

def strips(f, n, u=1., x=1130, w=540, low=800):
    """Eight rows that light up when rows disappear on the board."""
    for k in range(8):
        y = low-62*k
        on = k < n
        q = 1. if k < n-4 else u
        f.d.rounded_rectangle((x, y-52, x+w, y), radius=10, fill=DEEP, outline=GRID, width=4)
        if on and q > .05:
            c = Y if k < 4 else G
            f.d.rounded_rectangle((x, y-52, x+w*min(1., q), y), radius=10, fill=c)


def before_after(f, i, c5):
    """One row at a time beside four rows at once, both in our own small wells."""
    s = 44
    for j, (x, name) in enumerate(((330, "한 줄씩"), (1250, "네 줄 한꺼번에"))):
        q = (i-c5) % 96
        f.text(x+4*s, 214, name, 56, WHITE)
        if j == 0:
            pile = ["GGBB.YYY", "RRBBPPPY"][:] if q < 26 else ["GGBB.YYY"]
            well(f, x, 270, s, 12, 8, ["GGBB.YYY"] if q >= 44 else ["GGBB.YYY", "RRBBPPPY"])
            if 26 <= q < 44:
                f.d.rectangle((x, 270+11*s, x+8*s, 270+12*s), fill=WHITE if q < 35 else "#0c1713")
        else:
            full = ["GGBBYYR.", "OOBBPYR.", "OPPPPYRR"[:7]+".", "TTTGGGG."]
            fall = clamp((q-6)/26)
            if q < 44:
                well(f, x, 270, s, 12, 8, full)
                piece(f, x+7*s, 270+mix(0, 8, fall**1.6)*s, s, "I", "B")
                if q >= 34:
                    f.d.rectangle((x, 270+8*s, x+8*s, 270+12*s), fill=WHITE)
            else:
                well(f, x, 270, s, 12, 8)


def s01(grab, i, n):
    c = starts("01")
    if i >= c[5]:
        f = Frame("한 줄씩 지워도 되는데?", DRAWN)
        before_after(f, i, c[5])
        q = pop(i, part(c, 5, .4), 16)
        if q > .1:
            chip(f, 976, 510, "왜?", 170*min(1.06, q), Y, "c", 1., 0.)
        return f.im
    m, t, on = at("01", i)
    f = play("비워 둔 오른쪽 끝", grab(m, t), running(on))
    if i < c[1]:
        u = ramp(i, 10, 16)
        traced(f, [(gx(0), gy(10)), (gx(10), gy(10))], u, WHITE, 7)
        chip(f, gx(10)+14, gy(10), "절반", 44, WHITE, "l", ramp(i, 20, 10), .85)
        traced(f, [(gx(0)-13, gy(20)), (gx(0)-13, gy(8))], ramp(i, 22, 26), Y, 12, True)
        chip(f, 1400, 430, "벌써", 72, WHITE, "c", ramp(i, 24, 12), 0.)
        chip(f, 1400, 560, "절반 넘게 찼다", 96, Y, "c", ramp(i, 32, 12), 0.)
        return f.im
    if i < c[2]:
        cells(f, 0, 9, 20, 10, Y, 7+round(3*beat(i, c[1])))
        u = ramp(i, c[1]+8, 18)
        traced(f, [(1080, 500), (gx(10)+22, 620)], u, Y, 12, True)
        chip(f, 1430, 430, "여기만", 72, WHITE, "c", u, 0.)
        chip(f, 1430, 560, "텅 비어 있다", 96, Y, "c", ramp(i, c[1]+20, 12), 0.)
        return f.im
    q = seen(BAR, t)
    if q is not None:
        cells(f, *q, WHITE, 8, 7)
    first, second = ramp(t, FLASH1, .16), ramp(t, FLASH2, .16)
    if i < c[3] and first < .5:
        chip(f, 1400, 430, "드디어", 80, WHITE, "c", ramp(i, c[2]+4, 10), 0.)
        chip(f, 1400, 570, "긴 막대!", 140, Y, "c", ramp(i, part(c, 2, .3), 10), 0.)
        cells(f, 0, 9, 20, 10, Y, 5)
        return f.im
    strips(f, 8 if second > 0 else 4 if first > 0 else 0, second if second > 0 else first)
    if first > .5:
        word = "여덟 줄" if second > .4 else "네 줄"
        chip(f, 1400, 236, word, 120, G if second > .4 else Y, "c", 1., 0.)
    return f.im


# ---- 02 · a puzzle that waits --------------------------------------------------------------------------------------------------------------

JX, JY, LAST = 118, 226, (2, 1)
ORDER = ((0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (3, 1), (0, 2), (1, 2), (2, 2), (3, 2))
REST = (1000, 560)


def table(f, i, done, gap=True):
    """The jigsaw on its board; done counts the pieces that lie in place (they arrive one by one)."""
    panel(f, (JX-24, JY-24, JX+760+24, JY+570+24), "#182721", GRID, 6, 18)
    for k, (c, r) in enumerate(ORDER):
        u = eased(clamp((done-k*8)/22))
        if u <= 0:
            continue
        x0, y0 = 980+((k*271) % 640), 250+((k*157) % 400)
        lay(f, c, r, mix(x0, JX+c*PIECE, u), mix(y0, JY+r*PIECE, u)-90*sin(pi*u))


def s02(grab, i, n):
    c = starts("02")
    slot = (JX+LAST[0]*PIECE, JY+LAST[1]*PIECE)
    title = "조각 그림 맞추기" if i < c[2] else "완성하는 재미" if i < c[3] else "아무리 오래 고민해도"
    f = Frame(title, DRAWN)
    if i < c[3]:
        table(f, i, i-4 if i < c[1] else 999)
        go = clamp((i-part(c, 1, .12))/max(1, part(c, 1, .52)-part(c, 1, .12)))
        u = eased(go)
        if i >= part(c, 0, .55):
            x, y = mix(1330, slot[0], u), mix(330, slot[1], u)-70*sin(pi*u)
            lay(f, *LAST, x, y)
        hit = part(c, 1, .52)
        if i >= hit:
            ring(f, slot[0]+95, slot[1]+95, 110+70*clamp((i-hit)/16), Y, 1-clamp((i-hit-6)/16) if i < hit+22 else 0, 9)
        happy = i >= hit+4
        hop = 14*abs(sin((i-hit)*.16)) if i >= c[2] else 0
        person(f, 1260, 818-hop, 1.75, "cheer" if i >= c[2] else "point" if not happy else "stand", -1, G)
        if c[1] <= i < c[2] and happy:
            chip(f, 1560, 430, "딱!", 130, Y, "c", ramp(i, hit+2, 8), 0.)
        if i >= c[2]:
            chip(f, 1580, 330, "완성!", 120, Y, "c", ramp(i, c[2]+2, 10), 0.)
            for k in range(3):
                u = ((i-c[2])*.012+k/3) % 1
                heart(f, 1450+130*k, 640-150*u, 22*(1-.5*u), R)
        return f.im
    table(f, i, 999)
    dashed(f, (slot[0]+6, slot[1]+6, slot[0]+PIECE-6, slot[1]+PIECE-6), Y, 5)
    x, y = REST
    u = eased(clamp((i-c[3])/20))
    f.d.rectangle((930, 818, 1850, 828), fill="#567365")
    lay(f, *LAST, mix(slot[0], x, u), mix(slot[1], y, u)-60*sin(pi*u))
    day = (i-c[3]-14)/72
    if day > 0:                             # days go by over the table
        k, q = int(day), day % 1
        a, b = mix(960, 1830, q), 292-76*sin(pi*q)
        if k % 2 == 0:
            glow(f, a, b, 96, Y, .5)
            f.d.ellipse((a-40, b-40, a+40, b+40), fill=Y)
        else:
            moon(f, a, b, 44, CREAM)
        chip(f, 1470, 368, f"{k//2+1}일째", 54, WHITE, "c", 1., 0.)
    person(f, 1470, 820, 1.55, "think", -1, G)
    if i < c[4]:
        chip(f, x+95, y-44, "그대로 기다린다", 46, Y, "c", ramp(i, part(c, 3, .45), 12), .7)
        return f.im
    for k, word in enumerate(("제한 시간", "떨어지는 조각")):
        if i >= c[4]+4+16*k:
            struck(f, 1712, 520+110*k, word, 48, ramp(i, c[4]+16+16*k, 12))
    chip(f, x+95, y-44, "그대로 기다린다", 46, Y, "c", 1., .7)
    return f.im


# ---- 03 · twelve pieces in a box ---------------------------------------------------------------------------------------------------------------

TX, TY, TS = 92, 300, 74
NAMES = "ABCDEFGHIJKL"


def shelf(k):
    return 1010+232*(k % 4), 300+196*(k//4)


def s03(grab, i, n):
    c = starts("03")
    title = "펜토미노   ·   Pentomino" if i < c[4] else "테트리스는 무엇을 바꿨을까?"
    f = Frame(title, DRAWN)
    if i < c[3]:
        tray(f, TX, TY, TS, Y if i >= c[2] else GRID)
        chip(f, TX+5*TS, 838, "빈틈없이 채우기", 50, Y, "c", ramp(i, part(c, 2, .3), 12), 0.)
        for k, name in enumerate(NAMES):
            q = pop(i, 6+5*k, 14)
            if q <= .1:
                continue
            a, b = middle(name)
            x, y = shelf(k)
            go = eased(clamp((i-c[2]-6-7*k)/24))
            s = mix(38, TS, go) if q >= 1 or go else 38*min(1., q)
            cx, cy = mix(x, TX+a*TS, go), mix(y, TY+b*TS, go)-120*sin(pi*go)
            hot = c[1] <= i < c[2] and k == min(11, int((i-c[1]-10)/max(1, (c[2]-c[1]-24)/12)))
            if hot:
                f.d.rounded_rectangle((x-104, y-88, x+104, y+88), radius=18, outline=Y, width=6)
            pento(f, name, cx, cy, round(s) if go in (0., 1.) else s)
        if c[1] <= i < c[2]:
            k = max(1, min(12, 1+int((i-c[1]-10)/max(1, (c[2]-c[1]-24)/12))))
            chip(f, 1358, 838, f"조각 {k}개   ·   네모 다섯 개씩", 50, WHITE, "c", 1., 0.)
        return f.im
    if i < c[4]:
        tray(f, TX, TY, TS)
        loose = "C"
        a, b = middle(loose)
        home = (TX+a*TS, TY+b*TS)
        out = eased(clamp((i-c[3]-2)/24))*(1-eased(clamp((i-c[4]+34)/26)))
        for name in NAMES:
            if name != loose:
                x, y = middle(name)
                pento(f, name, TX+x*TS, TY+y*TS, TS)
        t1, t2, t3 = c[3]+26, part(c, 3, .38), part(c, 3, .62)
        angle = 180*eased(clamp((i-t1)/26))+180*eased(clamp((i-t3)/26))
        flip = 1-2*eased(clamp((i-t2)/22))+2*eased(clamp((i-t3)/26))
        pento(f, loose, mix(home[0], 1320, out), mix(home[1], 470, out), TS*mix(1, 1.25, out), angle, flip)
        for k, (word, t) in enumerate((("돌려 보고", t1), ("뒤집어 보고", t2), ("다시 놓고", t3))):
            chip(f, 1030+310*k, 760, word, 54, (Y, BLUE, G)[k], "c", ramp(i, t, 10), 0.)
        return f.im
    tray(f, TX, TY, TS)
    for name in NAMES:
        x, y = middle(name)
        pento(f, name, TX+x*TS, TY+y*TS, TS)
    shade(f, (TX-20, TY-20, TX+10*TS+20, TY+6*TS+20), .55*ramp(i, c[4], 16))
    well(f, 1230, 200, 46, 14, 8, edge=Y)
    sway = 10*sin((i-c[4])*.09)
    pento(f, "E", 1230+4*46, 268+sway, 46)
    for k in range(3):
        y = 392+46*k+sway
        f.d.polygon([(1414-26, y), (1414+26, y), (1414, y+28)], fill=blend("#0c1713", M, .9-.25*k))
    q = pop(i, part(c, 4, .35), 14)
    if q > .1:
        chip(f, 1414, 660, "?", 190*min(1.06, q), Y, "c", 1., 0.)
    return f.im


# ---- 04 · pieces that fall by themselves -------------------------------------------------------------------------------------------------------------

def s04(grab, i, n):
    c = starts("04")
    if i < c[5]:
        k = 0 if i < c[2] else 1 if i < c[3] else 2 if i < c[4] else 3
        m, t, on = at("04", i, k)
        img = grab(m, t)
        f = play("테트리스가 바꾼 것", img, running(on))
    if i < c[1]:
        for j, (name, s, n0, word, col) in enumerate((("L", 60, 5, "다섯 개", M), ("O", 60, 4, "네 개", Y))):
            x, u = 1130+480*j, ramp(i, 8+34*j, 12)
            if u > .4:
                if j == 0:
                    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2)):
                        block(f, x-60+60*a, 330+60*b, 60, "S")
                else:
                    for q, shape in enumerate("TLSO"):
                        piece(f, x-150+170*(q % 2), 300+170*(q//2)-(30 if shape == "L" else 0), 46, shape, "PYGB"[q])
                chip(f, x, 660, word, 72, col, "c", u, 0.)
        traced(f, [(1300, 420), (1420, 420)], ramp(i, 30, 14), Y, 14, True)
        chip(f, 1130, 750, "펜토미노", 44, M, "c", ramp(i, 8, 12), 0.)
        chip(f, 1610, 750, "테트리스", 44, WHITE, "c", ramp(i, 42, 12), 0.)
        return f.im
    if i < c[2]:
        q = seen(DROP8, t)
        if q is not None:
            cells(f, *q, WHITE, 6, 6)
        u = ramp(i, c[1]+4, 20)
        traced(f, [(gx(10)+44, gy(1)), (gx(10)+44, gy(1)+u*(gy(12)-gy(1)))], 1 if u > .05 else 0, Y, 14, True)
        chip(f, 1400, 430, "가만히 있어도", 76, WHITE, "c", ramp(i, c[1]+4, 12), 0.)
        chip(f, 1400, 570, "내려온다", 130, Y, "c", ramp(i, part(c, 1, .4), 12), 0.)
        return f.im
    if i < c[3]:
        flash = ramp(t, 253.93, .05)
        if t < 254.3:
            cells(f, 12, 0, 13, 10, Y, 7+round(3*beat(i, c[2], 30)))
        if t < 253.6:
            cells(f, 12, 9, 13, 10, R, 6, -2)
            chip(f, 1400, 430, "한 칸만 채우면", 76, WHITE, "c", ramp(i, c[2]+4, 10), 0.)
        elif flash > 0:
            chip(f, 1400, 430, "꽉 찼다", 100, Y, "c", 1., 0.)
            chip(f, 1400, 580, "한 줄이 사라진다", 88, G, "c", ramp(t, 254.05, .2), 0.)
        return f.im
    if i < c[4]:
        cells(f, 6, 0, 20, 9, R, 6)
        chip(f, 1400, 430, "못 채우면", 80, WHITE, "c", ramp(i, c[3]+2, 10), 0.)
        chip(f, 1400, 570, "계속 쌓인다", 116, R, "c", ramp(i, c[3]+20, 10), 0.)
        traced(f, [(gx(10)+44, gy(20)), (gx(10)+44, gy(6))], ramp(i, c[3]+4, 30), R, 14, True)
        return f.im
    if i < c[5]:
        traced(f, [(gx(0)-14, gy(0)), (gx(10)+14, gy(0))], ramp(i, c[4]+4, 12), R, 12)
        chip(f, 1400, 430, "맨 위까지 차면", 80, WHITE, "c", ramp(i, c[4]+4, 10), 0.)
        chip(f, 1400, 580, "끝", 170, R, "c", ramp(i, c[4]+22, 10), 0.)
        return f.im
    f = Frame("고민하는 동안에도", DRAWN)
    for x, name in ((490, "조각 그림 맞추기"), (1430, "테트리스")):
        panel(f, (x-410, 186, x+410, 866), "#0e1a16", GRID)
        f.text(x, 238, name, 50, M)
    f.d.rectangle((150, 770, 830, 780), fill="#567365")
    lay(f, *LAST, 210, 560)
    person(f, 640, 772, 1.42, "think", -1, G)
    chip(f, 490, 826, "기다려 준다", 58, G, "c", 1., 0.)
    pile = ("..G....R", "YYGG.PRR", "YYGPPPR.", "BBOO.RYY", "LLOOTRYP")
    q = i-c[5]
    well(f, 1130, 296, 38, 12, 8, pile)
    drop = min(6., q/26)
    piece(f, 1130+3*38, 296+int(drop)*38, 38, "T", "P")
    if drop < 6:
        for r in range(int(drop)+2, 9):
            if r % 2:
                f.d.polygon([(1130+4.5*38-9, 300+r*38), (1130+4.5*38+9, 300+r*38), (1130+4.5*38, 312+r*38)], fill=R)
    person(f, 1640, 772, 1.42, "think" if drop < 4 else "back", -1, G)
    f.d.rectangle((1480, 770, 1800, 780), fill="#567365")
    chip(f, 1430, 826, "계속 내려온다", 58, R, "c", ramp(i, c[5]+8, 12), 0.)
    return f.im


# ---- 05 · a high pile takes the time away ----------------------------------------------------------------------------------------------------------------

WS, WROWS, WTOP = 42, 14, 200


def race(c):
    """First frame and speed of the fall: the piece over the high pile lands when the third line begins."""
    begin = part(c, 0, .5)
    return begin, 3./(c[2]-4-begin)          # three rows down to the high pile


def two_wells(f, i, begin, rate, high=HIGH, low=LOW):
    """The same piece over a low and a high pile. Returns how many rows are left on each side."""
    left = []
    for x, pile in ((150, low), (1300, high)):
        well(f, x, WTOP, WS, WROWS, 8, pile)
        room = WROWS-len(pile)-2
        gone = min(room, max(0., (i-begin)*rate))
        # both pieces stand in the same column over a flat part of the pile
        piece(f, x+5*WS, WTOP+gone*WS, WS, "O", "Y")
        left.append(room-gone)
    return left


def s05(grab, i, n):
    c = starts("05")
    f = Frame("높이 쌓이면 무엇이 달라질까?" if i < c[2] else "쌓인 만큼 줄어드는 시간", DRAWN)
    begin, rate = race(c)
    low, high = ("GG..RR..", "GGPP.RR.", "BBPPYYLL"), ("..B..KK.", "GGB.KKRR", ".GBB.RR.", "YY.PPP.C", "YYOOP..C", "RROOGG.C", "RRBBBGGC",
                                                       "PPPBYY.L", ".PLLYYLL")
    left = two_wells(f, i, begin, rate, high, low)
    for (x, name, col), room in zip(((150, "낮게 쌓인 판", G), (1300, "높게 쌓인 판", R)), left):
        cx = x+4*WS
        chip(f, cx, 846, name, 48, col if i >= c[1] else M, "c", 1., 0.)
        if room > .15:
            y0 = WTOP+(WROWS-len(low if x == 150 else high)-room)*WS
            traced(f, [(x+6*WS, y0+8), (x+6*WS, y0+room*WS-6)], 1., WHITE, 7, room > .9)
    for k, (room, col, y) in enumerate(((left[0], G, 520), (left[1], R, 700))):
        name = ("왼쪽", "오른쪽")[k]
        f.text(560, y-52, name, 42, col, "l")
        gauge(f, 560, y, 660, 46, room/9, col)
    f.text(890, 400, "남은 시간", 60, WHITE)
    if c[2] <= i:
        q = pop(i, c[2], 12)
        chip(f, 1300+4*WS, WTOP+118, "먼저 닿았다", 58, R, "c", min(1., q), .86)
    if i >= c[3]:
        chip(f, 890, 268, "높이 쌓일수록 짧아진다", 64, Y, "c", ramp(i, c[3]+6, 14), 0.)
    if i >= c[4]:
        u = ramp(i, c[4], 14)
        x, y = 1300, WTOP+(WROWS-len(high))*WS
        shade(f, (x, y, x+8*WS, WTOP+WROWS*WS), .46*u*(.7+.3*beat(i, c[4], 50)), TONE["X"])
        frame_box(f, (x-6, y-6, x+8*WS+6, WTOP+WROWS*WS+6), R, 8, 8)
        chip(f, x+4*WS, y+4.5*WS, "위험", 96, WHITE, "c", u, .5)
    return f.im


# ---- 06 · a real match ------------------------------------------------------------------------------------------------------------------------------------------

LBOARD, RBOARD = (88, 162, 614, 1053), (1006, 162, 1532, 1053)


def board_box(f, b, color, w=8):
    frame_box(f, (px(b[0])-3, py(b[1])-3, px(b[2])+3, py(b[3])+3), color, w, 8)


def rooms(f, i, begin, right):
    """Empty cells above the pile in the two middle columns, where the pieces come in. Twelve rows; counted at 60.8 to 67 seconds."""
    f.text(1470, 260, "가운데에 남은 높이", 56, WHITE)
    for k, (name, rows, word, col) in enumerate((("왼쪽", 9, "9칸 넘게", G), ("오른쪽", 2, "2칸", R))):
        if k and not right:
            continue
        y = 380+165*k
        f.text(1130, y, name, 54, col, "l")
        f.text(1810, y, word, 60, col, "r")
        gauge(f, 1130, y+44, 680, 54, rows/12*ramp(i, begin if k == 0 else right, 24), col)


def s06(grab, i, n):
    c = starts("06")
    m, t, on = at("06", i)
    f = play("여유가 있는 판, 없는 판", grab(m, t), running(on), PR, PBOX, PUY)
    if i < c[1]:
        chip(f, 1470, 430, "왼쪽   대   오른쪽", 72, WHITE, "c", ramp(i, 14, 12), 0.)
        chip(f, 1470, 560, "누가 더 여유로울까?", 64, Y, "c", ramp(i, 34, 12), 0.)
        return f.im
    if i < c[4]:
        rooms(f, i, c[1], c[2] if i >= c[2] else 0)
    if i < c[2]:
        board_box(f, LBOARD, G)
        x = px(88)-2
        traced(f, [(px(351), py(300)), (px(351), py(800))], ramp(i, c[1]+8, 22), G, 12, True)
        chip(f, px(351), py(250), "텅 빈 자리", 46, G, "c", ramp(i, c[1]+8, 12), .8)
        return f.im
    if i < c[4]:
        board_box(f, RBOARD, R)
        if i < c[3]:
            chip(f, 1470, 760, "들어오자마자 닿는다", 66, R, "c", ramp(i, part(c, 2, .45), 12), 0.)
        else:
            for x in (1236, 1314):
                ring(f, px(x)+2, py(204), 40, Y, ramp(i, c[3]+2, 10), 7)
            chip(f, 1470, 760, "고를 자리가 없다", 74, R, "c", 1., 0.)
        return f.im
    u = ramp(t, 69.9, .2)
    if u < .5:
        board_box(f, RBOARD, R)
    chip(f, 1470, 470, "넘쳤다", 150, R, "c", u, 0.)
    chip(f, 1470, 640, "생각할 시간이 바닥났다", 58, WHITE, "c", ramp(t, 70.5, .2), 0.)
    return f.im


# ---- 07 · the danger lets go --------------------------------------------------------------------------------------------------------------------------------------

BLUES, GREENS = (343, 902, 595, 1055), (343, 832, 595, 1057)      # the groups on the left board, read from the frames


def danger(u):
    """Height of the pile while danger builds up and lets go: 0 to 1 over two rounds."""
    v = (u*2) % 1 if u < 1 else 1.
    return .18+.74*(v/.72)**1.15 if v < .72 else mix(.92, .18, eased((v-.72)/.1)) if v < .82 else .18


def s07(grab, i, n):
    c = starts("07")
    if i < c[3]:
        m, t, on = at("07", i)
        f = play("위험을 줄이는 방법", grab(m, t), running(on), PR, PBOX, PUY)
        if i < c[1]:
            chip(f, 1480, 430, "위험을", 80, WHITE, "c", ramp(i, 8, 12), 0.)
            chip(f, 1480, 560, "어떻게 줄일까?", 92, Y, "c", ramp(i, 20, 12), 0.)
            return f.im
        if i < c[2]:
            if 52.02 <= t < 52.62:
                board_box(f, BLUES, WHITE, 7)
            chip(f, 1480, 300, "같은 색이 이어지면", 62, WHITE, "c", ramp(i, c[1]+4, 12), 0.)
            hit = part(c, 1, .66)
            for k in range(4):
                u = pop(i, c[1]+10+18*k, 10)
                x = 1231+166*k
                if i < hit and u > .1:
                    blob(f, x, 560, .98*min(1.05, u), 0., "#6aa8ff")
                    f.text(x, 640, str(k+1), 56, BLUE)
                elif i >= hit:
                    burst(f, x, 520, .62+.2*ramp(i, hit, 14), BLUE, .3*k)
            chip(f, 1480, 730, "네 개부터 터진다", 76, BLUE, "c", ramp(i, hit, 8), 0.)
            return f.im
        if 56.12 <= t < 56.72:
            board_box(f, GREENS, WHITE, 7)
        k = min(7, 1+int(max(0., t-56.12)/.07)) if t >= 56.12 else 0
        if k:
            chip(f, 1480, 400, f"초록 {k}개", 120, G, "c", 1., 0.)
        chip(f, 1480, 570, "한꺼번에 사라졌다", 76, WHITE, "c", ramp(t, 56.86, .15), 0.)
        return f.im
    f = Frame("위험이 풀리는 순간", DRAWN)
    whole = c[5]-c[3]
    u = (i-c[3])/whole
    share = (c[4]-c[3])/whole
    # the pile is high when the scene opens, clears in the first line, and goes round once more in the last one
    v = mix(.30, .5, min(1., u/share)) if u < share else mix(.5, 1., (u-share)/(1-share))
    h = danger(v)
    rows = max(2, round(h*13))
    well(f, 158, 206, 42, 14, 8, HIGHER[-rows:], R if h > .6 else GRID)
    chip(f, 326, 850, "쌓인 높이", 46, M, "c", 1., 0.)
    if i < c[4]:
        f.text(1230, 330, "생각할 시간", 68, WHITE)
        gauge(f, 720, 410, 1020, 84, 1-h, G if h < .6 else R)
        word, col = ("거의 없다", R) if h > .6 else ("돌아왔다!", G)
        chip(f, 1230, 610, word, 110, col, "c", 1., 0.)
        return f.im
    x0, x1, y0, y1 = 700, 1800, 760, 260
    traced(f, [(x0, y0), (x1+30, y0)], 1, "#7f958c", 5, True)
    traced(f, [(x0, y0), (x0, y1-20)], 1, "#7f958c", 5, True)
    f.text(x0+20, y1-30, "위험", 48, R, "l")
    f.text(x1, y0+46, "시간", 48, M, "r")
    now = v
    pts = [(mix(x0+20, x1-20, (q/160)), mix(y0-6, y1+40, danger(q/160))) for q in range(161) if q/160 <= now]
    for a, b in zip(pts, pts[1:]):
        f.d.line((*a, *b), fill=G if b[1] > a[1]+4 else R, width=12)
    if pts:
        f.dot(*pts[-1], WHITE, 15)
    chip(f, 850, 384, "조여 온다", 60, R, "c", ramp(i, c[4]+4, 10), .7)
    chip(f, 1304, 400, "확 풀린다", 60, G, "c", ramp(i, part(c, 4, .3), 10), .7)
    chip(f, 1230, 206, "밀고 당기기", 72, Y, "c", ramp(i, part(c, 4, .5), 12), 0.)
    return f.im


HIGHER = ("...R....", "..RR.K..", "O.R.KKK.", "OOPPBBK.")+HIGH


# ---- 08 · what four rows are worth ----------------------------------------------------------------------------------------------------------------------------------------

CLEAR = (("한 줄", "Single", 100), ("두 줄", "Double", 300), ("세 줄", "Triple", 500), ("네 줄", "Tetris", 800))


def prices(f, i, shown, lit, points, x=950, y=232, gap=112):
    """The four ways to clear rows. points is how many of the scores are printed."""
    for k, (ko, en, value) in enumerate(CLEAR):
        u = ramp(i, shown[k], 10)
        if u <= 0:
            continue
        yy = y+gap*k
        on = k in lit
        for r in range(k+1):
            top = yy+38-19*r
            f.d.rounded_rectangle((x, top-16, x+132, top), radius=5, fill=(Y if on else "#7f958c"))
        f.text(x+166, yy+8, ko, 54, WHITE if on else M, "l")
        f.text(x+322, yy+10, en, 44, Y if on else "#7f958c", "l")
        if value in points:
            f.text(1850, yy+8, f"{value}점", 62 if on else 50, Y if on else M, "r")


def s08(grab, i, n):
    c = starts("08")
    s = 46
    if i < c[2]:
        f = Frame("한 번에 몇 줄까지 지울까?", DRAWN)
        q = i-6
        full = ("GGBBYYR.", "OOBBPYR.", "OPPPPYR.", "TTTGGGG.")
        land = max(20, round((c[1]-c[0])*.42))
        if q < land+30:
            fall = clamp(q/land)**1.7
            well(f, 230, 236, s, 12, 8, full)
            piece(f, 230+7*s, 236+mix(0, 8, fall)*s, s, "I", "B")
            if q >= land:
                for r in range(4):
                    if (q-land)//6 >= r:
                        f.d.rectangle((230, 236+(11-r)*s, 230+8*s, 236+(12-r)*s), fill=WHITE)
        else:
            one = i-c[1]                     # a single row goes while the narrator names its price
            well(f, 230, 236, s, 12, 8, () if one < 0 else ("GG.BB.YY", "RRBBPPPY") if one < 34 else ("GG.BB.YY",))
            if 18 <= one < 34:
                f.d.rectangle((230, 236+11*s, 230+8*s, 236+12*s), fill=WHITE)
        shown = [6+round(land*.3)*k for k in range(3)]+[land+8]
        prices(f, i, shown, {3} if i < c[1] and i >= land+8 else {0} if i >= c[1] else set(), {100} if i >= c[1]+16 else set(), y=270, gap=126)
        if i >= c[1]:
            chip(f, 1400, 800, "요즘 규칙   ·   1레벨일 때", 46, M, "c", ramp(i, c[1]+6, 12), 0.)
        return f.im
    if i < c[3]:
        m, t, on = at("08", i)
        img = grab(m, t)
        f = play("네 줄을 한꺼번에", img, running(on))
        prices(f, i, [0]*4, {0, 3}, {100, 300, 500, 800} if i >= part(c, 2, .52) else {100}, y=218, gap=104)
        done = t >= 47.27
        cells(f, 16, 0, 20, 10, Y, 7) if t < 47.08 else None
        f.text(950, 690, "화면의 점수", 46, M, "l")
        inset(f, img, (240, 668, 510, 722), 1420, 716, 500, Y if done else "#7f958c")
        if done:
            chip(f, 1690, 780, "+800", 64, Y, "l", 1., 0.)
            f.text(1400, 860, "나머지 28점은 조각을 빨리 내린 점수", 40, M)
        return f.im
    f = Frame("똑같이 네 줄인데", DRAWN)
    x0, k = 560, 1.42
    for j, (name, y) in enumerate((("한 줄씩 네 번", 330), ("네 줄 한꺼번에", 590))):
        if j and i < c[4]:
            f.text(x0-40, y, name, 52, "#7f958c", "r")
            dashed(f, (x0, y-62, x0+800*k, y+62), "#7f958c", 4)
            continue
        f.text(x0-40, y, name, 52, WHITE, "r")
        if j == 0:
            for r in range(4):
                u = ramp(i, c[3]+4+max(8, round((c[4]-c[3])*.16))*r, 10)
                if u > 0:
                    f.d.rounded_rectangle((x0+100*k*r+3, y-62, x0+100*k*r+max(16, 100*k*u)-3, y+62), radius=12, fill=G)
                    if u > .7:
                        f.text(x0+100*k*(r+.5), y, "100", 50, BG)
            total = sum(ramp(i, c[3]+4+max(8, round((c[4]-c[3])*.16))*r, 10) > .7 for r in range(4))*100
            f.text(x0+400*k+34, y, f"{total}점", 84, G, "l")
        else:
            u = eased(ramp(i, c[4], 22))
            f.d.rounded_rectangle((x0, y-62, x0+max(30, 800*k*u), y+62), radius=12, fill=Y)
            f.text(x0+max(90, 800*k*u*.5), y, "800점", 84, BG)
    q = pop(i, part(c, 4, .42), 14)
    if q > .1:
        traced(f, [(x0+400*k, 424), (x0+400*k, 500)], 1, WHITE, 6)
        chip(f, 1400, 466, "두 배!", 100*min(1.05, q), Y, "c", 1., 0.)
    f.text(960, 780, "요즘 규칙   ·   1레벨일 때", 46, M)
    return f.im


# ---- 09 · what piles up while waiting ----------------------------------------------------------------------------------------------------------------------------------------

def s09(grab, i, n):
    c = starts("09")
    m, t, on = at("09", i)
    img = grab(m, t)
    f = play("버티려면 필요한 것", img, running(on))
    top = seen(PILE, t)[0]
    if i < c[1]:
        chip(f, 1400, 430, "네 줄을 한꺼번에 지우려면", 62, WHITE, "c", ramp(i, 4, 10), 0.)
        chip(f, 1400, 570, "조건이 있다", 120, Y, "c", ramp(i, 18, 12), 0.)
        return f.im
    cells(f, 0, 9, 20, 10, Y, 6+round(3*beat(i, c[1])))
    if i < c[2]:
        for r in range(16, 20):
            dashed(f, (gx(9)+5, gy(r)+4, gx(10)-5, gy(r+1)-4), WHITE, 3, 12)
        traced(f, [(1100, 640), (gx(10)+20, 780)], ramp(i, c[1]+8, 16), Y, 12, True)
        chip(f, 1400, 470, "긴 막대 자리", 92, Y, "c", ramp(i, c[1]+6, 12), 0.)
        chip(f, 1400, 600, "끝까지 비워 둔다", 70, WHITE, "c", ramp(i, part(c, 1, .5), 12), 0.)
        return f.im
    traced(f, [(gx(0), gy(top)), (gx(9), gy(top))], 1., R, 9)
    if i < c[3]:
        chip(f, 1400, 360, "쌓인 높이", 70, WHITE, "c", ramp(i, c[2]+2, 10), 0.)
        chip(f, 1400, 540, f"{20-top}칸", 190, R, "c", ramp(i, c[2]+8, 10), 0.)
        traced(f, [(gx(0)-13, gy(20)), (gx(0)-13, gy(top))], ramp(i, c[2], 20), R, 12, True)
        return f.im
    if i < c[4]:
        f.text(1400, 216, "예고 칸   ·   Next", 54, WHITE)
        low = inset(f, img, NEXT, 1400, 262, 372, WHITE, ramp(i, c[3], 8))
        chip(f, 1400, low+72, "긴 막대가 없다", 72, R, "c", ramp(i, part(c, 3, .42), 12), 0.)
        return f.im
    room = top
    traced(f, [(gx(4.5), gy(top)-6), (gx(4.5), gy(0)+6)], ramp(i, c[4], 16), WHITE, 9, True)
    chip(f, gx(4.5)+26, gy(top/2), f"{room}칸 남음", 46, WHITE, "l", ramp(i, c[4]+6, 10), .8)
    for name, y, col, k in (("보상", 330, Y, 4), ("위험", 600, R, 5)):
        if i < c[k]:
            continue
        f.text(1000, y-62, name, 72, col, "l")
        u = .16+.8*eased(ramp(i, c[k]+2, max(30, c[k+1]-c[k]-20)))
        gauge(f, 1000, y, 800, 92, u, col)
    return f.im


# ---- 10 · two more pieces ----------------------------------------------------------------------------------------------------------------------------------------------------------------

def columns(f, i, a, b, begin):
    """Height of the pile before and after, counted on the recording."""
    s, y0 = 24, 800
    for k, (x, high, name, col, t0) in enumerate(((1120, a, "지우기 전", R, begin), (1440, b, "지운 뒤", G, begin+22))):
        u = ramp(i, t0, 14)
        if u <= 0:
            continue
        f.d.rounded_rectangle((x-92, y0-20*s-8, x+92, y0+8), radius=10, outline="#7f958c", width=5)
        for r in range(round(high*u)):
            f.d.rounded_rectangle((x-80, y0-(r+1)*s+2, x+80, y0-r*s-2), radius=5, fill=TONE["R"] if k == 0 else TONE["G"])
        f.text(x, y0+48, name, 46, WHITE)
        chip(f, x, y0-20*s-54, f"{high}칸", 76, col, "c", u, 0.)


def s10(grab, i, n):
    c = starts("10")
    m, t, on = at("10", i)
    img = grab(m, t)
    f = play("조각 두 개만 더", img, running(on))
    if i < c[1]:
        cells(f, 0, 9, 20, 10, Y, 6)
        chip(f, 1400, 430, "다시", 72, WHITE, "c", ramp(i, 4, 10), 0.)
        chip(f, 1400, 560, "처음 장면", 120, Y, "c", ramp(i, 12, 12), 0.)
        return f.im
    slot = 2 if t < 218.32 else 1 if t < 219.38 else 0 if t < 220.22 else None
    if i < c[3] or slot is not None:
        f.text(1180, 216, "예고 칸", 54, WHITE)
        inset(f, img, NEXT, 1180, 262, 372, WHITE, ramp(i, c[1], 8))
        if slot is not None and i >= c[1]+10:
            y = 262+((262, 378, 494)[slot]-192)*372/296
            frame_box(f, (1180-164, y-64, 1180+164, y+64), Y, 9, 14)
            if i < c[2]:
                chip(f, 1180, 806, "긴 막대!", 80, Y, "c", ramp(i, c[1]+20, 10), 0.)
            elif slot:
                f.text(1640, 340, "막대까지", 62, WHITE)
                f.text(1640, 520, "2개", 190, Y)
            else:
                f.text(1640, 340, "막대까지", 62, WHITE)
                f.text(1640, 520, "1개", 190, Y)
        elif slot is None:
            f.text(1640, 520, "왔다!", 130, G)
        if i < c[3]:
            return f.im
    q = seen(BAR, t)
    if q is not None:
        cells(f, *q, WHITE, 8, 7)
    gone = 8 if t >= FLASH2 else 4 if t >= FLASH1 else 0
    if i < c[4]:
        if slot is None and t < FLASH1:
            shade(f, (900, 180, 1910, 880), 1.)
            chip(f, 1400, 480, "지금!", 200, Y, "c", ramp(i, c[3], 8), 0.)
        elif t >= FLASH1:
            chip(f, 1400, 480, "네 줄!", 200, Y, "c", 1., 0.)
        return f.im
    if gone < 8:
        chip(f, 1400, 480, "네 줄!", 200, Y, "c", 1., 0.)
        return f.im
    began = spans("10")[1][1]+round((FLASH2-spans("10")[1][3])*60)
    columns(f, i, 15, 8, began)
    chip(f, 1690, 300, "여덟 줄", 84, G, "c", ramp(i, began, 8), 0.)
    if i >= c[5]:
        person(f, 1700, 816, 1.42, "cheer", -1, G)
        for k in range(3):
            u = ((i-c[5])*.013+k/3) % 1
            heart(f, 1620+80*k, 440-70*u, 17*(1-.5*u), R)
    return f.im


# ---- 11 · speed takes the time away as well --------------------------------------------------------------------------------------------------------------------------------------------------

CELL11 = (640, 60, 1290, 1010)


def s11(grab, i, n):
    c = starts("11")
    if i < c[2]:
        f = Frame("위험을 키우는 두 가지", DRAWN)
        for k, x in enumerate((490, 1430)):
            panel(f, (x-400, 190, x+400, 866), "#0e1a16", (G, Y)[k] if k == 0 or i >= c[1] else GRID, 6)
        f.text(490, 250, "높이", 72, G)
        rows = 3+round(6*eased(ramp(i, 6, max(40, c[1]-30))))
        well(f, 490-4*40, 312, 40, 12, 8, HIGHER[-rows:])
        traced(f, [(490+4*40+50, 312+12*40), (490+4*40+50, 312+(12-rows)*40)], 1, R, 11, True)
        if i < c[1]:
            f.text(1430, 540, "?", 260, Y)
            return f.im
        f.text(1430, 250, "빠르기", 72, Y)
        well(f, 1430-4*40, 312, 40, 12, 8, HIGHER[-3:])
        q = ((i-c[1]) % 34)/34
        y = 312+mix(0, 7, min(1., q*1.25))*40
        for a in range(4):
            f.d.line((1430-60+40*a, max(316, y-150+20*(a % 2)), 1430-60+40*a, max(316, y-16)), fill="#7f958c", width=5)
        piece(f, 1430-2*40, y, 40, "O", "Y")
        return f.im
    speed = spans("11")[0][5]
    f = Frame("똑같은 네모 조각인데", TET+"   ·   "+(f"{speed:.2f}배속" if i >= c[4]+6 else "정지 화면"))
    e = clamp((i-c[4]-6)/60*speed/.74)*.74
    for k, (x, base, name, level, col) in enumerate(((330, ENTER1, "막 시작했을 때", "1레벨", G), (1180, ENTER11, "한참 뒤", "11레벨", R))):
        if k and i < c[3]:
            dashed(f, (x, 250, x+410, 850), "#7f958c", 5)
            continue
        img = grab("tetris", base+min(.74, e))
        pic(f, img, x, 250, 410, 600, CELL11)
        frame_box(f, (x-3, 247, x+413, 853), col, 7, 6)
        f.text(x+205, 204, f"{name}   ·   {level}", 50, col)
        g = 410/650
        row, left = seen(FAST if k else SLOW, e+1e-4)
        yy = 250+(96+44*row-60)*g
        xx = x+(664+59.9*left-640)*g
        if i >= c[4]:
            frame_box(f, (xx-5, yy-5, xx+2*59.9*g+5, yy+2*44*g+5), WHITE, 6, 6)
            cx = 180 if k == 0 else 1740
            f.text(cx, 480, f"{row}칸", 110, col)
            f.text(cx, 580, "내려옴", 48, M)
    if i >= c[4]:
        clock(f, 960, 400, 92, e, Y)
        f.text(960, 560, f"{e:.2f}초", 78, WHITE)
        if i >= c[5]:
            chip(f, 960, 690, "고민할 시간이", 52, WHITE, "c", ramp(i, c[5]+4, 10), 0.)
            chip(f, 960, 770, "거의 없다", 74, R, "c", ramp(i, c[5]+12, 10), 0.)
    return f.im


# ---- 12 · a touch is not the end yet --------------------------------------------------------------------------------------------------------------------------------------------------------

ZOOM = (836, 352, 1272, 866)


def grace(f, i, c):
    """Two wells with the same piece: one freezes at the touch, the other waits a moment."""
    s, rows = 46, 10
    pile = ("...GGG..", "OO.GBB.R", "OOBBKKRR", "PPPYYKKR")
    land = c[1]+16
    fall = clamp((i-6)/max(1, land-6))
    for k, (x, name, col) in enumerate(((150, "닿자마자 굳는다", R), (1400, "잠깐 기다린다", G))):
        well(f, x, 256, s, rows, 8, pile)
        y = 256+mix(0, rows-len(pile)-2, fall)*s
        dx = 0
        if k and i >= land:
            q = (i-land) % 88
            dx = (0, 1, 2, 1)[q//22]
        frozen = k == 0 and i >= land
        piece(f, x+(3+dx)*s, y, s, "O", "S" if frozen else "Y")
        f.text(x+4*s, 200, name, 48, col)
        if i >= land:
            lock(f, x+4*s, 818, .62, R if k == 0 else G, 0. if k == 0 else 1.)
    return land


def s12(grab, i, n):
    c = starts("12")
    if i < c[3]:
        f = Frame("닿으면 바로 끝일까?" if i < c[2] else "고정 지연   ·   Lock Delay", DRAWN)
        land = grace(f, i, c)
        if i < c[1]:
            chip(f, 960, 430, "조금", 66, WHITE, "c", ramp(i, part(c, 0, .35), 12), 0.)
            chip(f, 960, 550, "봐준다", 110, Y, "c", ramp(i, part(c, 0, .5), 12), 0.)
        elif i < c[2]:
            chip(f, 960, 430, "닿아도", 66, WHITE, "c", ramp(i, land, 10), 0.)
            chip(f, 960, 550, "아직 움직인다", 88, G, "c", ramp(i, land+12, 12), 0.)
        else:
            u = ramp(i, c[2]+2, 14)
            if u > .4:
                panel(f, (610, 330, 1310, 700), "#13241d", Y, 7)
                f.text(960, 416, "고정 지연", 100, Y)
                f.text(960, 506, "Lock Delay", 56, WHITE)
                f.text(960, 594, "닿은 조각이 굳을 때까지", 46, WHITE)
                f.text(960, 652, "잠깐 기다려 주는 시간", 46, WHITE)
        return f.im
    m, t, on = at("12", i)
    img = grab(m, t)
    since = max(0., t-SPIN)
    if i < c[4]:
        f = play("닿고 나서도 돌아가는 막대", img, running(on))
        if t >= SPIN:
            cells(f, 9, 4, 15, 10, Y, 7)
        f.text(1400, 300, "닿은 뒤 지난 시간", 64, WHITE)
        clock(f, 1130, 540, 140, min(.999, since/3), Y)
        f.text(1360, 540, f"{since:.1f}초", 170, Y, "l")
        return f.im
    if i < c[5]:
        f = Frame("더 좋은 자리 찾기", TET+"   ·   "+running(on)+"   ·   확대")
        w = 714*(ZOOM[2]-ZOOM[0])/(ZOOM[3]-ZOOM[1])
        pic(f, img, 60, 172, round(w), 714, ZOOM)
        frame_box(f, (57, 169, 63+round(w), 889), GRID, 6, 6)
        for k, (word, shape) in enumerate((("눕혀 볼까?", "H"), ("세워 볼까?", "I"))):
            u = ramp(i, c[4]+6+max(24, round((c[5]-c[4])*.3))*k, 10)
            if u > .4:
                x = 1040+470*k
                piece(f, x-(112 if shape == "H" else 28), 330 if shape == "I" else 414, 56, shape, "B")
                f.text(x, 640, word, 64, (Y, G)[k])
        return f.im
    f = Frame("한 번 더 욕심내 보라고", DRAWN)
    s = 46
    pile = ("...GGG..", "OO.GBB.R", "OOBBKKRR", "PPPYYKKR")
    well(f, 220, 236, s, 12, 8, pile, Y)
    q = (i-c[5]) % 88
    piece(f, 220+(3+(0, 1, 2, 1)[q//22])*s, 236+6*s, s, "O", "Y")
    person(f, 1120, 836, 1.9, "think", -1, G)
    bob = 8*sin((i-c[5])*.13)
    foe(f, 1530, 560+bob, 1.15, R, i*.2)
    u = ramp(i, c[5]+6, 10)
    if u > .5:
        bubble(f, (1290, 190, 1760, 340), (1560, 428), ["조금만 더!"], 72, Y, R)
    chip(f, 1530, 770, "부추기는 규칙", 60, WHITE, "c", ramp(i, part(c, 5, .45), 12), 0.)
    return f.im


# ---- 13 · too late ------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def drop(f, x, y, k, c=BLUE):
    """A drop of sweat."""
    f.d.polygon([(x, y-26*k), (x-13*k, y+2*k), (x+13*k, y+2*k)], fill=c)
    f.d.ellipse((x-14*k, y-10*k, x+14*k, y+18*k), fill=c)


def s13(grab, i, n):
    c = starts("13")
    if i < c[3]:
        m, t, on = at("13", i)
        f = play("제때 못 지우면", grab(m, t), running(on))
        over = t >= 403.02
        if i < c[1]:
            chip(f, 1400, 430, "빈칸이 많이 남은 채", 66, WHITE, "c", ramp(i, 8, 12), 0.)
            chip(f, 1400, 570, "계속 쌓인다", 116, R, "c", ramp(i, 26, 12), 0.)
            return f.im
        traced(f, [(gx(0)-16, gy(0)), (gx(10)+16, gy(0))], ramp(i, c[1], 14), R, 12)
        chip(f, 1400, 430, "맨 위까지 찼다", 92, R, "c", ramp(i, c[1]+4, 12), 0.)
        chip(f, 1400, 570, "들어올 자리가 없다", 76, WHITE, "c", ramp(i, c[2]+4, 12), 0.)
        if over:
            chip(f, 1400, 710, "게임 끝", 92, R, "c", ramp(t, 403.4, .3), 0.)
        return f.im
    f = Frame("언제 지울까?", DRAWN)
    d, road = f.d, "#33493f"
    for a, b in (((960, 846), (960, 640)), ((960, 640), (360, 410)), ((960, 640), (1560, 410))):
        d.line((*a, *b), fill=road, width=104)
    d.ellipse((908, 588, 1012, 692), fill=road)
    d.ellipse((880, 820, 1040, 880), fill=road)
    q = (i-c[3])*.06
    for sgn, col, name, sub in ((-1, Y, "더 참기", "큰 점수   ·   큰 위험"), (1, G, "지금 지우기", "작은 점수   ·   안전")):
        x = 960+sgn*500
        lit = sin(q)*sgn < 0
        panel(f, (x-370, 196, x+370, 424), "#13241d", col, 9 if lit else 5)
        f.text(x, 270, name, 82, col)
        f.text(x, 366, sub, 48, WHITE)
        traced(f, [(960+sgn*60, 622), (960+sgn*400, 494)], 1, col if lit else "#5d7469", 13, True)
    person(f, 960, 868, 1.25, "think", -1 if sin(q) < 0 else 1, G)
    if i >= c[4]:
        for k in range(3):
            u = ((i-c[4])*.014+k/3) % 1
            drop(f, 960+(-118, 122, -150)[k], 610+(0, 24, 70)[k]+90*u, 1.15*min(1., 2.5*(1-u)))
        chip(f, 420, 690, "참을지", 62, Y, "c", ramp(i, c[4]+4, 10), 0.)
        chip(f, 1500, 690, "지울지", 62, G, "c", ramp(i, c[4]+16, 10), 0.)
        chip(f, 420, 790, "내가 고른다", 62, WHITE, "c", ramp(i, part(c, 4, .4), 10), 0.)
        chip(f, 1500, 790, "내가 고른다", 62, WHITE, "c", ramp(i, part(c, 4, .4), 10), 0.)
    return f.im


# ---- 14 · pentominoes as a race ---------------------------------------------------------------------------------------------------------------------------------------------------------------

LEFT, RIGHT = "ABCIDJ", "FJKLEHGDBACI"


def s14(grab, i, n):
    c = starts("14")
    f = Frame("펜토미노로 겨룬다면?" if i < c[3] else "대신, 언제든 뺄 수 있게", DRAWN)
    s, y0 = 58, 214
    if i < c[1]:
        tray(f, 960-5*s, y0, s)
        for name in NAMES:
            a, b = middle(name)
            pento(f, name, 960+(a-5)*s, y0+b*s, s)
        chip(f, 960, 690, "여기에도", 60, WHITE, "c", ramp(i, 8, 12), 0.)
        chip(f, 960, 790, "아슬아슬한 맛을?", 92, Y, "c", ramp(i, 22, 12), 0.)
        return f.im
    go = eased(ramp(i, c[1], 20))
    xl, xr = mix(960-5*s, 130, go), mix(960-5*s, 1210, go)
    ahead = i >= c[2]
    tray(f, xr, y0, s, R if ahead else GRID)
    tray(f, xl, y0, s, Y)
    a1, a2 = c[1]+24, c[2]
    left = clamp((i-a1)/max(1, a2-a1))*3+clamp((i-a2)/max(1, c[3]-a2-14))*3
    right = clamp((i-a1)/max(1, a2-a1))*4+clamp((i-a2)/max(1, c[3]-a2))*6+clamp((i-c[3])/max(1, c[5]-c[3]))*1
    for names, count, x in ((RIGHT, right, xr), (LEFT, left, xl)):
        for k, name in enumerate(names):
            u = eased(clamp((count-k)/.8))
            if u <= 0:
                continue
            a, b = middle(name)
            cx, cy, ang = x+a*s, y0+b*s, 0.
            if x == xl and name == "J":
                out = eased(clamp((i-c[3]-10)/26))*(1-eased(clamp((i-part(c, 4, .55))/26)))
                ang = 180. if i < c[4] else 180+180*eased(clamp((i-c[4])/max(1, part(c, 4, .5)-c[4])))
                cx, cy = mix(cx, 960, out), mix(cy, 420, out)
            pento(f, name, cx, cy, s if u >= 1 else max(8, round(s*mix(.3, 1, u))), ang)
    if i < c[3]:
        chip(f, 960, 390, "누가 먼저?", 70, Y, "c", ramp(i, c[1]+16, 12), 0.)
    hurry = ahead and i < c[3]
    person(f, xl+5*s, 862, 1.0, "think" if hurry else "stand", 1, G)
    person(f, xr+5*s, 862, 1.0, "cheer" if ahead else "stand", -1, BLUE)
    if hurry:
        for k in range(2):
            u = (i*.02+k/2) % 1
            drop(f, xl+5*s+(-84, 86)[k], 640+80*u, .95*min(1., 2.5*(1-u)))
        chip(f, xl+5*s+330, 720, "마음이 급하다", 52, R, "c", ramp(i, c[2]+14, 10), 0.)
    if ahead:
        f.text(xr+5*s-250, 700, f"{min(12, int(right+.25))}개", 72, BLUE)
        f.text(xl+5*s-250, 700, f"{min(6, int(left+.25))-(1 if part(c, 3, .2) < i < part(c, 4, .8) else 0)}개", 72, G)
    if i >= c[3]:
        chip(f, 960, 640, "언제든 뺀다" if i < c[4] else "이리저리 놓아 본다", 56 if i < c[4] else 50, Y, "c", ramp(i, c[3]+20, 10), 0.)
    return f.im


# ---- 15 · the question to ask first ----------------------------------------------------------------------------------------------------------------------------------------------------------------

PAPER, EDGE = "#efe6c8", "#c4b27e"


def memo(f, x, y, w, h, lines, size, lit=1., head=None):
    """A sheet of paper with a question."""
    fill, edge, ink_ = (("#%02x%02x%02x" % blend("#1c2b25", q, lit)) for q in (PAPER, EDGE, "#0b1512"))
    f.d.rounded_rectangle((x-w/2, y-h/2, x+w/2, y+h/2), radius=16, fill=fill, outline=edge, width=7)
    f.d.ellipse((x-17, y-h/2-17, x+17, y-h/2+17), fill="#%02x%02x%02x" % blend("#1c2b25", TONE["X"], lit))
    dark = "#0b1512" if lit > .5 else "#7f958c"
    if head:
        f.text(x, y-h/2+62, head, 40, "#7a6a3a" if lit > .5 else "#7f958c")
    for k, line in enumerate(lines):
        f.text(x, y+(28 if head else 0)+(k-(len(lines)-1)/2)*size*1.42, line, size, dark)


def s15(grab, i, n):
    c = starts("15")
    s = 44
    if i < c[1]:
        f = Frame("단순해서 잘 보인다", DRAWN)
        w = 6*s
        third = max(20, round((c[1]-10)/3.4))
        for k, (x, name, col) in enumerate(((390, "떨어진다", WHITE), (960, "쌓인다", R), (1530, "지운다", G))):
            u = ramp(i, 4+third*k, 10)
            if u < .5:
                continue
            left = x-w/2
            if k == 0:
                well(f, left, 260, s, 10, 6, ("GG..RR", "BBPPRR"))
                piece(f, left+2*s, 260+(i % 60)/60*5*s, s, "O", "Y")
            elif k == 1:
                rows = 2+min(6, int((i-4-third)/7))
                well(f, left, 260, s, 10, 6, ("..OO..", ".KKOO.", "GGKKBB", "PPGGBB", "RR.CCC", "RRCYYY", "GG..RR", "BBPPRR")[-rows:], R)
            else:
                q = (i-4-third*2) % 70
                well(f, left, 260, s, 10, 6, ("GG..RR",) if q > 34 else ("GG..RR", "BBPPRR"), G)
                if 16 < q <= 34:
                    f.d.rectangle((left, 260+9*s, left+w, 260+10*s), fill=WHITE)
            f.text(x, 772, name, 72, col)
            if k:
                traced(f, [(x-400, 480), (x-180, 480)], ramp(i, 4+third*k-6, 12), Y, 12, True)
        return f.im
    if i < c[5]:
        f = Frame("새 퍼즐을 만들 때", DRAWN)
        aside = eased(ramp(i, c[3], 22))
        xa, ya = mix(1200, 590, aside), mix(500, 560, aside)
        w, h = mix(1000, 700, aside), mix(500, 360, aside)
        size = round(mix(82, 56, aside))
        lit = 1-.86*aside
        head = "흔히 하는 생각" if i < c[3] else None
        memo(f, xa, ya, w, h, ["무엇을 맞추면", "지워지게 할까?"] if i >= c[2] else ["?"], size if i >= c[2] else 190, lit, head)
        if i >= c[3]:
            u = eased(ramp(i, c[3]+8, 14))
            if u > 0:
                memo(f, 1290, mix(590, 500, u), 960, 500, ["지우는 게", "왜 재미있었을까?"] if i >= c[4] else ["?"],
                     90 if i >= c[4] else 190, 1., "먼저 물어볼 것")
        person(f, 250, 860, 1.45, "think" if i < c[4] else "point", 1, G)
        return f.im
    if i < c[6]:
        f = Frame("왜 재미있었을까?", DRAWN)
        go = ramp(i, part(c, 5, .4), 14)
        well(f, 378, 214, 44, 13, 8, HIGHER[-12:], R)
        piece(f, 378+3*44, 214-6, 44, "O", "S")
        f.text(378+4*44, 848, "꽉 막힌 자리", 56, R)
        traced(f, [(830, 510), (1090, 510)], ramp(i, part(c, 5, .3), 16), Y, 16, True)
        if go > 0:
            well(f, 1188, 214, 44, 13, 8, HIGHER[-3:], G)
            y = 214+((i-part(c, 5, .4))*2.4 % (8*44))
            piece(f, 1188+3*44, y, 44, "O", "Y")
            f.text(1188+4*44, 848, "다시 넓어진 자리", 56, G)
        return f.im
    f = Frame("그렇다면 꼭 지우지 않아도", DRAWN)
    for x, name, col, k in ((500, "지우기", M, 0), (1420, "다른 방법", Y, 1)):
        panel(f, (x-330, 250, x+330, 450), "#13241d", col, 6)
        f.text(x, 350, name if k == 0 else "?", 96 if k == 0 else 140, col)
    traced(f, [(500, 470), (870, 670)], 1, "#7f958c", 11, True)
    traced(f, [(1420, 470), (1050, 670)], ramp(i, c[6]+10, 18), Y, 13, True)
    panel(f, (560, 690, 1360, 860), "#13241d", G, 8)
    f.text(960, 776, "자리가 다시 넓어진다", 72, G)
    return f.im


# ---- 16 · shoot them into the sky -----------------------------------------------------------------------------------------------------------------------------------------------------------------------

STARS = tuple(((k*379+60) % 1000/1000, (k*211+30) % 700/700, 2+k % 3) for k in range(34))
METEO = ("...B....", "..GB.R..", "O.GR.RP.", "OPYBBYPG", "GPRYYYBG", "GOBRGOBR")      # row 4 holds the three yellow ones


def sky(f, box, planet=True):
    x0, y0, x1, y1 = box
    f.d.rectangle(box, fill="#0e1430")
    for a, b, r in STARS:
        x, y = mix(x0+6, x1-6, a), mix(y0+6, y1-6, b)
        f.d.ellipse((x-r, y-r, x+r, y+r), fill="#cfd8ff")


def flames(f, x, y, s, i, k=1.):
    """Fire under one block."""
    h = s*(1.1+.28*sin(i*.9+x))*k
    f.d.polygon([(x+.12*s, y), (x+.88*s, y), (x+.5*s, y+h)], fill="#f08a3c")
    f.d.polygon([(x+.3*s, y), (x+.7*s, y), (x+.5*s, y+h*.6)], fill="#ffe08a")


def s16(grab, i, n):
    c = starts("16")
    if i < c[1]:
        f = Frame("지우지 않는 퍼즐", DRAWN)
        d = f.d
        for y0, y1 in ((196, 504), (540, 862)):
            d.rounded_rectangle((250, y0, 850, y1), radius=34, fill="#3b4a5c", outline="#64788f", width=6)
        d.rounded_rectangle((300, 498, 800, 546), radius=12, fill="#2a3542")
        sky(f, (350, 226, 750, 478))
        d.ellipse((640, 250, 710, 320), fill="#7fd6c4")
        sky(f, (350, 572, 750, 832))
        rows = METEO[-4:]
        for r, line in enumerate(rows):
            for q, key in enumerate(line):
                if key != ".":
                    block(f, 394+q*39, 832-(len(rows)-r)*39, 39, key)
        for x, y in ((300, 700), (800, 700)):
            d.ellipse((x-22, y-22, x+22, y+22), fill="#64788f")
        f.text(1370, 400, "메테오스", 150, Y)
        f.text(1370, 530, "Meteos", 76, WHITE)
        f.text(1370, 640, "닌텐도 DS", 60, M)
        return f.im
    if i < c[3]:
        f = Frame("하늘로 쏘아 올리기", DRAWN)
        s, x0, y0 = 58, 190, 178
        w, h = 8*s, 12*s
        sky(f, (x0, y0, x0+w, y0+h))
        f.d.ellipse((x0+w-120, y0+18, x0+w-30, y0+108), fill="#7fd6c4")
        lift = max(0., (i-c[2]-4)/60)
        up = (lift**1.7)*7.5
        for r, line in enumerate(METEO):
            for q, key in enumerate(line):
                if key == ".":
                    continue
                y = y0+h-(len(METEO)-r)*s
                x = x0+q*s
                hot = r == 4 and 3 <= q <= 5
                rise = up*s if 3 <= q <= 5 and r <= 4 else 0
                y -= rise
                if y < y0-s*.2:
                    continue
                if hot and i >= c[2]:
                    flames(f, x, y+s, s, i, ramp(i, c[2], 8))
                block(f, x, max(y0, y), s, key)
        frame_box(f, (x0-10, y0-10, x0+w+10, y0+h+10), "#64788f", 7, 14)
        yy = y0+h-2*s-up*s
        if i < c[2] or up < 1.2:
            u = ramp(i, c[1]+8, 10)
            if u > .4:
                frame_box(f, (x0+3*s-5, yy-5, x0+6*s+5, yy+s+5), WHITE, 7, 8)
        if i < c[2]:
            chip(f, 1330, 340, "같은 블록 셋", 92, Y, "c", ramp(i, c[1]+8, 10), 0.)
            if i >= part(c, 1, .5):
                struck(f, 1330, 560, "지우기", 100, ramp(i, part(c, 1, .68), 12))
        else:
            chip(f, 1330, 340, "같은 블록 셋", 92, Y, "c", 1., 0.)
            traced(f, [(1330, 760), (1330, 610)], ramp(i, c[2]+4, 14), G, 16, True)
            chip(f, 1330, 520, "쏘아 올리기!", 116, G, "c", ramp(i, c[2]+2, 8), 0.)
        return f.im
    if i < c[4]:
        f = Frame("떠올리는 데 걸린 시간", DRAWN)
        u = eased(ramp(i, c[3]+8, max(30, round((c[4]-c[3])*.5))))
        clock(f, 520, 520, 270, 5/60*u, Y)
        f.text(1330, 330, "지우지 말고 쏘아 올리자", 70, WHITE)
        f.text(1330, 560, "약 5분", 220, Y)
        return f.im
    f = Frame("어떻게 금방 떠올렸을까?", DRAWN)
    rows = ((960, 270, "왜 재미있지?", WHITE, GRID), (960, 510, "꽉 막힌 자리가 넓어져서", G, G), (960, 750, "그럼 쏘아 올려도 되겠네!", Y, Y))
    gap = max(16, round((c[5]-c[4])*.24))
    for k, (x, y, s, col, edge) in enumerate(rows):
        u = ramp(i, c[4]+2+gap*k, 10)
        if k and u > 0:
            traced(f, [(x, y-162), (x, y-92)], u, WHITE, 11, True)
        if u > .4:
            panel(f, (x-560, y-78, x+560, y+78), "#13241d", edge, 7)
            f.text(x, y+2, s, 74, col)
    return f.im


# ---- 17 · a button that works once ------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def knobs(f, x, y, k, pressed=0., alive=True):
    """A big round button on its base."""
    d, off = f.d, 34*k*(1-.8*pressed)
    d.ellipse((x-120*k, y-34*k, x+120*k, y+58*k), fill="#3c4b55")
    c1, c2 = ("#b83a2c", TONE["X"]) if alive else ("#4a5a55", "#7f958c")
    d.ellipse((x-92*k, y-36*k, x+92*k, y+36*k), fill=c1)
    d.rectangle((x-92*k, y-off, x+92*k, y), fill=c1)
    d.ellipse((x-92*k, y-off-36*k, x+92*k, y-off+36*k), fill=c2)


def pressed_pile(f, x, y, s, rows, pile, u, keep, edge=GRID):
    """The pile is pressed down to its lower half. u runs from 0 to 1."""
    if u >= 1:
        well(f, x, y, s, rows, 8, pile[-keep:], edge)
        return
    well(f, x, y, s, rows, 8, pile, edge)
    if u > 0:
        h = len(pile)*s
        top = y+rows*s-h
        part_ = f.im.crop((round(x), round(top), round(x+8*s), round(y+rows*s)))
        now = round(mix(h, keep*s, eased(u)))
        f.d.rectangle((x, top, x+8*s, y+rows*s), fill="#0c1713")
        f.im.paste(part_.resize((part_.width, now), Image.Resampling.LANCZOS), (round(x), round(y+rows*s-now)))
        f.d.rounded_rectangle((x-8, y+rows*s-now-26, x+8*s+8, y+rows*s-now-2), radius=8, fill=M)


def s17(grab, i, n):
    c = starts("17")
    if i < c[3]:
        f = Frame("새 규칙을 떠올려 보자", DRAWN)
        hit = part(c, 1, .56)
        pile = HIGHER[-10:]
        u = clamp((i-hit)/18)
        pressed_pile(f, 270, 206, 46, 14, pile, u, 5, Y if i >= c[1] else GRID)
        if i < c[1]:
            person(f, 1300, 850, 2.0, "think", -1, G)
            f.text(1560, 330, "?", 190, Y)
            return f.im
        press = clamp((i-hit+8)/8)*(1-clamp((i-hit-12)/10))
        used = i >= c[2]
        knobs(f, 1290, 560, 1.7, press if not used else .9, not used)
        if not used:
            chip(f, 1290, 300, "꾹!" if i >= hit else "누르면?", 110, Y, "c", 1., 0.)
            chip(f, 1290, 790, "높이가 절반으로", 74, WHITE, "c", ramp(i, hit+16, 10), 0.)
        else:
            chip(f, 1290, 300, "딱 한 번", 130, Y, "c", ramp(i, c[2], 8), 0.)
            chip(f, 1290, 790, "이제 못 누른다", 74, M, "c", ramp(i, part(c, 2, .5), 10), 0.)
        return f.im
    f = Frame("언제 누를까?", DRAWN)
    s = 38
    for k, (x, name, high, col) in enumerate(((190, "일찍 누름", 4, G), (808, "늦게 누름", 12, Y), (1426, "그 전에 넘침", 14, R))):
        cue = 3+k
        dim = i >= c[6]
        if i < c[cue]:
            well(f, x, 232, s, 14, 8)
            f.text(x+4*s, 818, name, 54, "#7f958c")
            continue
        q = i-c[cue]
        pile = (("..B.....", "R.BBK..Y")+HIGHER)[-high:]
        if k < 2:
            u = clamp((q-14)/16)
            pressed_pile(f, x, 232, s, 14, pile, u, high//2, col)
            if u >= 1:
                y1, y0 = 232+(14-high)*s, 232+(14-high//2)*s
                traced(f, [(x+8*s+36, y1), (x+8*s+36, y0)], 1, col, 10, True)
                chip(f, x+4*s, y0-52, f"{high//2}칸 줄었다", 44, col, "c", ramp(q, 30, 8), .8)
        else:
            well(f, x, 232, s, 14, 8, pile, R)
            piece(f, x+3*s, 232-1.7*s, s, "O", "X")
            if q > 10:
                chip(f, x+4*s, 232+7*s, "끝", 130, R, "c", 1., .72)
        f.text(x+4*s, 818, name, 54, col)
    if i >= c[6]:
        shade(f, (120, 160, 1900, 890), .74*ramp(i, c[6], 12))
        knobs(f, 960, 600, 1.9, .5*beat(i, c[6], 60), True)
        chip(f, 960, 310, "언제 누르시겠어요?", 104, Y, "c", ramp(i, c[6]+6, 10), 0.)
    return f.im


# ---- 18 · three things to look for -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------

POINTS = (("무엇이 조여 오는가", R), ("어떻게 한 번에 풀리는가", G), ("그때를 누가 고르는가", Y))


def s18(grab, i, n):
    c = starts("18")
    m, t, on = at("18", i)
    f = play("비워 둔 이유", grab(m, t), running(on))
    if t < FLASH1:
        cells(f, 0, 9, 20, 10, Y, 6+round(3*beat(i, 0)))
    if i < c[1]:
        chip(f, 1400, 430, "왜 비워 뒀을까?", 90, WHITE, "c", ramp(i, 6, 10), 0.)
        chip(f, 1400, 570, "일부러!", 130, Y, "c", ramp(i, part(c, 0, .6), 12), 0.)
        return f.im
    if i < c[2]:
        x0, x1, y0, y1 = 1000, 1800, 720, 290
        traced(f, [(x0, y0), (x1+30, y0)], 1, "#7f958c", 5, True)
        traced(f, [(x0, y0), (x0, y1-30)], 1, "#7f958c", 5, True)
        f.text(x0+20, y1-40, "위험", 48, R, "l")
        q = eased(ramp(i, c[1]+4, max(40, c[2]-c[1]-30)))
        pts = [(mix(x0+10, x1, k/120), mix(y0-6, y1+20, danger(k/240))) for k in range(121) if k/120 <= q]
        for a, b in zip(pts, pts[1:]):
            f.d.line((*a, *b), fill=G if b[1] > a[1]+3 else R, width=13)
        if pts:
            f.dot(*pts[-1], WHITE, 15)
        chip(f, 1170, 372, "일부러 키운다", 54, R, "c", ramp(i, c[1]+8, 10), .7)
        chip(f, 1590, 800, "한꺼번에 푼다", 60, G, "c", ramp(i, part(c, 1, .6), 10), 0.)
        return f.im
    f.text(1400, 232, "퍼즐을 만들 때", 62, WHITE)
    for k, (word, col) in enumerate(POINTS):
        u = ramp(i, c[3+k], 10)
        y = 390+170*k
        if u <= 0:
            f.d.ellipse((960, y-46, 1052, y+46), outline="#5d7469", width=5)
            f.text(1006, y, str(k+1), 54, "#7f958c")
            continue
        f.d.ellipse((960, y-46, 1052, y+46), fill=col)
        f.text(1006, y, str(k+1), 58, BG)
        chip(f, 1068, y, word, 62, col, "l", u, 0.)
    return f.im


SCENES = {"01": s01, "02": s02, "03": s03, "04": s04, "05": s05, "06": s06, "07": s07, "08": s08, "09": s09, "10": s10, "11": s11,
          "12": s12, "13": s13, "14": s14, "15": s15, "16": s16, "17": s17, "18": s18}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
