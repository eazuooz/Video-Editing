"""GE18 · Why the Shoryuken is not one button.

Every recording plays at its own speed; where the picture stands still it says so. Marks follow positions and seconds read
from the recordings. The Street Fighter 6 recording is cut below its top bar and its two top corners are covered, and the
Super Street Fighter II Turbo recording is cut to the game picture, because those parts carry the names of players. Where a
scene has more room than its moment, the same match simply goes on. No recording on disk shows a Shoryuken:
the rising uppercut, the stick, the direction tiles, the time bars, the three strengths, the two inputs of one move and the
reward gap are our own drawings that run the rule, and their sizes belong to the drawing only. The stick directions under
the two stills are the rule drawn out, not a record of what was pressed. The two dodgers are our own Unity demonstration
with its own title and caption cut away.
"""
import json
from math import pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, DEEP, G, GRID, M, R, WHITE, Y, Frame, between, bow, burst, cabinet, chip, clamp, cross, dashed,
                 dimmed, frame_box, gait, gauge, glow, joints, mix, panel, person, pic, ramp, ring, shade, shield, tick,
                 tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
FULL = (0, 146, 1920, 1080)                             # Street Fighter 6 below the name bar; the corners get covered
MAIN, TOP = (280, 160, 1640, 822), (86, 160, 1102, 654)  # the whole width as the main picture, and as a strip
WIDE, WBOX, WK = (0, 246, 1920, 1080), (232, 160, 1688, 792), 1456/1920    # the same below the corners
STAND, CROUCH = 38.85, 39.1                             # the standing block and the crouching block
STAND_AT, CROUCH_AT = (1060, 740), (1150, 860)          # where the two blue sparks are
STAND_CROP, CROUCH_CROP = (740, 420, 1380, 1060), (830, 440, 1470, 1080)
THROWN, CAUGHT = 22.6, 22.95                            # the blue fireball leaves the hands; it bursts on the guard
GAME, SBOX, SK = (0, 0, 1508, 1080), (86, 200, 1050, 890), 690/1080        # Super Street Fighter II Turbo, game picture only
KEPT = (764, 600, 1244, 1080)                           # the crouching guard of that game, for a still
MEET, RISE, LANDED, LOW = 5.7, 20.13, 20.69, 20.86      # the kick lands; the rise; the landing; the low kick arrives
FBOX, FK = (86, 160, 1384, 890), 730/1080               # a whole recording in a box
FLASH, SECOND = 5.2, 11.58                              # Metroid Dread: the enemy flashes
OPENC = (0, 0, 1621, 912)                               # a later stretch of it without its message bar
BAR = (40, 925, 1880, 1075)                             # the game's own message
BIG = 28.84                                             # Smash: the big hit
TALLY = (740, 880, 1100, 1040)                          # the opponent's damage counter
STRIP, EBOX = (220, 215, 1700, 795), (220, 236, 1700, 816)   # the Unity capture without its own title and caption
BEGUN, TOUCHED = 160, 234                               # frames: the right one begins; the ball touches the left one

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

SF6BY = "스트리트 파이터 6   ·   Street Fighter Replay Corner   ·   CC BY   ·   CAPCOM"
SF2BY = "슈퍼 스트리트 파이터 II 터보   ·   대회 중계 녹화   ·   CAPCOM"
DREADBY = "메트로이드 드레드   ·   LongplayArchive   ·   Nintendo"
SMASHBY = "슈퍼 스매시브라더스 얼티밋   ·   LongplayArchive   ·   Nintendo"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
MODEL = "원리 도식   ·   잰 값 아님"
LIVE = "실제 플레이   ·   1배속"
QUIET = "실제 플레이   ·   1배속   ·   소리 없음"
STILL = "실제 플레이   ·   정지 화면"
FAINT = "#7f958c"
NIGHT = "#0c1714"
DULL = "#5f7a72"
BROWN = "#5a3a22"
COL = 1486                                             # the middle of the note column beside the strip
COL3 = 1450                                            # and beside the older fighting game
COL2 = 1609                                            # and beside a whole recording
UPPER = (52, -46, -8, -14, 168, 176, -24, 30, 6)       # the fist straight up, the front knee lifted
KICK = (64, 50, -30, -70, 40, 100, -30, 60, 14)        # a kick on the way down from a jump
LOWKICK = (82, 6, 30, -70, 30, 96, 10, 80, 16)         # a kick along the floor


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
    if s == "01":                                      # the standing block a moment into cue 2; both blocks again in cue 5
        one = lead("duel", c[2]+24, 33.6, 38.8, c[5], 49.9)
        cut = max(one[1]+1, min(c[5], one[1]+round((49.9-one[3])*60)))      # never past the end of the recording
        return [one[:2]+(cut,)+one[3:], ("duel", cut, n, 38.8-110/60, 49.9)]
    if s == "02":                                      # the fireball leaves the hands just before cue 2
        return [lead("duel", c[2]-40, 16.7, THROWN, n, 49.9)]
    if s == "03":                                      # the kick lands in cue 5
        return [lead("sf2", c[5]+70, 1.5, MEET, n, 12.9)]
    if s == "08":                                      # the whole run; then the right one; then the left one
        return [("flick", c[1], c[3]-10, 0., 8.), ("flick", c[3]-10, c[4], (BEGUN-40)/60, 8.),
                ("flick", c[4], n, (TOUCHED-30)/60, 8.)]
    if s == "09":                                      # the rise late in cue 2, held in the air; from cue 4 it goes on
        return [lead("sf2", c[2]+140, 13.75, RISE, c[4], 20.3), ("sf2", c[4], n, 20.3, 34.2)]
    if s == "11":                                      # a later stretch first; the flash late in cue 2; the second counter in cue 5
        one = lead("dread", c[2]+185, 2.1, FLASH, c[5], 7.6)
        return [("dread", 0, max(1, one[1]), 27., 33.9), one, ("dread", c[5], n, 10.4, 24.3)]
    if s == "12":                                      # the big hit in the middle of cue 3
        return [lead("smash", c[3]+110, 16.6, BIG, n, 33.9)]
    if s == "16":                                      # the match goes on; the two blocks again in cue 5
        cut = min(576, c[5])
        return [("duel", 0, cut, 23.9, 33.5), ("duel", cut, c[5], 40.4, 49.9), ("duel", c[5], n, 38.8-110/60, 49.9)]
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
    """The game's own sound of Super Smash Bros. Ultimate, at the same second as the picture."""
    n, out = length(s), []
    for m, a, b, x, end in spans(s):
        b = min(b, a+round((end-x)*60))
        if m == "smash" and b-a >= 84:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


# ---- pieces ---------------------------------------------------------------------------------------------------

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


def both(f, x, y, a, b, c, w=7, u=1.):
    """A line with a head at each end."""
    if u > 0:
        traced(f, [((x+a)/2, (y+b)/2), (a, b)], u, c, w, True)
        traced(f, [((x+a)/2, (y+b)/2), (x, y)], u, c, w, True)


def boxed(f, src, box, crop, on, quiet=True, where="in"):
    """A recording in a box, with a note that says whether it runs."""
    pic(f, src, box[0], box[1], box[2]-box[0], box[3]-box[1], crop)
    frame_box(f, box, GRID, 5, 6)
    word = (QUIET if quiet else LIVE) if on else STILL
    if where == "above":
        chip(f, box[2], box[1]-21, word, 24, WHITE, "r", 1., .62)
    elif where == "mid":
        chip(f, (box[0]+box[2])/2, box[1]+26, word, 25, WHITE, "c", 1., .62)
    else:
        chip(f, box[2]-12, box[1]+26, word, 25, WHITE, "r", 1., .62)


def match(f, src, box, on, note=""):
    """Street Fighter 6 at its whole width. Its two top corners carry the names of players: they are covered, and the
    covers hold our own labels."""
    k = (box[2]-box[0])/1920
    pic(f, src, box[0], box[1], box[2]-box[0], box[3]-box[1], FULL)
    w, h = round(322*k), round(108*k)
    f.d.rectangle((box[0], box[1], box[0]+w, box[1]+h), fill=BG)
    f.d.rectangle((box[2]-w, box[1], box[2], box[1]+h), fill=BG)
    frame_box(f, box, GRID, 5, 6)
    size = 24 if k > .6 else 22
    f.text(box[0]+w/2, box[1]+h/2-1, "실제 플레이", size, M)
    word = note or (("1배속   ·   소리 없음" if k > .6 else "1배속") if on else "정지 화면")
    f.text(box[2]-w/2, box[1]+h/2-1, word, size, WHITE if on and not note else Y)


def mx(p, box):
    k = (box[2]-box[0])/1920
    return box[0]+p[0]*k, box[1]+(p[1]-FULL[1])*k


def blocks(f, t, box, r=62, size=34):
    """A ring on each of the two blocks while it happens."""
    for when, long, spot, tone, word in ((38.78, .27, STAND_AT, Y, "서서 막기"), (39.06, .3, CROUCH_AT, G, "앉아 막기")):
        if 0 <= t-when < long:
            a, b = mx(spot, box)
            ring(f, a, b, r, tone, 1, 6)
            chip(f, a, b-r-34, word, size, tone, "c", 1., .84)


def kept(f, grab, x=86, y=672, side=200, gap=514):
    """The two blocks as stills under the strip."""
    for q, (when, crop, spot, tone, word) in enumerate(((STAND, STAND_CROP, STAND_AT, Y, "서서 막기"),
                                                       (CROUCH, CROUCH_CROP, CROUCH_AT, G, "앉아 막기"))):
        a = x+gap*q
        cell(f, grab("duel", when), crop, (a, y, a+side, y+side), tone)
        k = side/(crop[2]-crop[0])
        ring(f, a+(spot[0]-crop[0])*k, y+(spot[1]-crop[1])*k, 26, tone, 1, 4)
        f.text(a+side+24, y+side/2-22, word, 38, tone, "l")
        f.text(a+side+24, y+side/2+30, "정지 화면", 24, M, "l")


def wx(p):
    return WBOX[0]+p[0]*WK, WBOX[1]+(p[1]-WIDE[1])*WK


def sx(p):
    return SBOX[0]+p[0]*SK, SBOX[1]+p[1]*SK


def fx(p):
    return FBOX[0]+p[0]*FK, FBOX[1]+p[1]*FK


def ex(p):
    return EBOX[0]+p[0]-STRIP[0], EBOX[1]+p[1]-STRIP[1]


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


def card(f, en, ko, meaning, u):
    """A definition over the dimmed picture."""
    if u <= 0:
        return
    keep = f.im.copy()
    part = f.im.crop((0, 150, 1920, 900))
    f.im.paste(Image.blend(part, Image.new("RGB", part.size, BG), .74), (0, 150))
    panel(f, (430, 290, 1490, 650), DEEP, Y, 5, 26)
    f.text(960, 356, en, 40, M)
    f.text(960, 458, ko, 96, Y)
    f.text(960, 576, meaning, 40, WHITE)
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


def stick(f, x, y, r, ax, ay, c=Y, u=1.):
    """A stick seen from above: the gate, and the knob pushed towards (ax, ay)."""
    f.d.ellipse((x-r, y-r, x+r, y+r), fill=NIGHT, outline=GRID, width=5)
    f.d.line((x-r+14, y, x+r-14, y), fill=GRID, width=2)
    f.d.line((x, y-r+14, x, y+r-14), fill=GRID, width=2)
    n = max(1., (ax*ax+ay*ay)**.5)
    a, b = x+ax/n*r*.58*u, y+ay/n*r*.58*u
    f.d.line((x, y, a, b), fill=tint(BG, c, .6), width=max(4, round(r*.16)))
    k = r*.3
    f.d.ellipse((a-k, b-k, a+k, b+k), fill=c, outline=BG, width=3)


def tile(f, x, y, s, ax, ay, c=Y, on=1.):
    """A square with an arrow in it: one direction of a command."""
    h = s/2
    f.d.rounded_rectangle((x-h, y-h, x+h, y+h), radius=round(s*.18), fill=tint(DEEP, c, .2*on), outline=tint(GRID, c, on),
                          width=4)
    n = (ax*ax+ay*ay)**.5 or 1.
    a = s*.27
    traced(f, [(x-ax/n*a, y-ay/n*a), (x+ax/n*a*.55, y+ay/n*a*.55)], 1, tint(FAINT, c, on), max(5, round(s*.09)), True)


def button(f, x, y, r, c=R, on=1., label=""):
    """A round button."""
    f.d.ellipse((x-r, y-r, x+r, y+r), fill=tint(DEEP, c, .2+.8*on), outline=tint(GRID, c, on), width=4)
    if label:
        f.text(x, y-2, label, round(r*.72), BG if on > .5 else M)


def command(f, x, y, s, lit=4., face=1, c=Y, gap=1.28):
    """Forward, down, down-forward and a button, from x to the right. lit counts how many are on."""
    for q, (ax, ay) in enumerate(((face, 0), (0, 1), (face, 1))):
        tile(f, x+q*s*gap, y, s, ax, ay, c, clamp(lit-q))
    button(f, x+3*s*gap, y, s*.46, R, clamp(lit-3), "펀치" if s >= 80 else "")


def uppercut(f, x, gy, k, p, h, face=1, tone=G):
    """Our drawing of a rising uppercut: p from 0 (ready) over the top (.45) to landed (1). Returns where the fist is."""
    if p <= 0:
        pose, lift = "ready", 0.
    elif p < .12:
        pose, lift = between("ready", "duck", p/.12), 0.
    elif p < .45:
        v = (p-.12)/.33
        pose, lift = between("duck", UPPER, min(1., v*2.4)), h*sin(v*pi/2)
    elif p < 1:
        v = (p-.45)/.55
        pose, lift = between(UPPER, "stand", v), h*(1-v*v)
    else:
        pose, lift = "stand", 0.
    person(f, x, gy-lift, k, pose, face, tone, None, BROWN)
    return joints(x, gy-lift, k, pose, face)["hand"]


def notes(f, i, start, lines, x=COL, y=320, gap=74):
    """Lines of words in the note column: (words, size, colour)."""
    for q, (s, size, tone) in enumerate(lines):
        said(f, x, y+gap*q, s, size, tone, i, start+3*q)


# ---- 01 · block, or strike upward -------------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    m, t, on = at("01", i)
    f = Frame("막을까, 쳐 올릴까", SF6BY)
    src = grab(m, t)
    turn = c[2]+24+66                                  # a second after the two blocks the picture moves up into a strip
    small = ramp(i, turn, 14)
    x = COL
    if small < 1:
        match(f, src, MAIN, on)
        blocks(f, t, MAIN)
        q = min(k, 2)
        line = ("스트리트 파이터 6   ·   2023   ·   캡콤", "넘어진 류 위로 상대가 뛰어든다", "서서 막고   ·   앉아서 막는다")[q]
        said(f, 960, 858, line, 40, Y if q == 0 else WHITE, i, c[q]+4)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    match(f, src, TOP, on, "다시 보기" if i >= spans("01")[1][1] else "")
    blocks(f, t, TOP, 40, 28)
    kept(f, grab)
    if k <= 2:
        said(f, x, 380, "두 번 모두", 50, WHITE, i, turn+6)
        said(f, x, 456, "막았다", 68, G, i, turn+6)
    elif k in (3, 4):
        f.text(x, 232, "류의 기술", 32, M)
        f.text(x, 304, "승룡권", 80, Y)
        f.line(1160, 800, 1440, 800, GRID, 5)
        uppercut(f, 1290, 800, .85, ((i-c[3]) % 120)/120, 170)
        chip(f, 1300, 846, DRAWN, 24, M, "c", 1., .7)
        if k == 4:
            u = ramp(i, c[4]+2, 12)
            hold = f.im.copy()
            for q, (ax, ay) in enumerate(((1, 0), (0, 1), (1, 1))):
                tile(f, 1540+116*q, 500, 96, ax, ay, Y, ramp(i, c[4]+8+18*q, 10))
            f.text(1656, 586, "방향 세 번", 30, M)
            button(f, 1656, 680, 50, R, ramp(i, c[4]+round(.62*(c[5]-c[4])), 10), "버튼")
            blended(f, hold, u)
    elif k in (5, 6):
        said(f, x, 300, "왜 버튼 하나가", 58, Y, i, c[5]+2)
        said(f, x, 380, "아닐까?", 70, Y, i, c[5]+2)
        if k == 5:
            f.text(x, 484, "방향 세 번과 버튼", 30, M)
            command(f, x-160, 566, 84, 4.)
            f.text(x-70, 714, "버튼 하나라면?", 34, M)
            button(f, x+130, 716, 44, R, 1.)
        else:
            said(f, x, 580, "그 입력 모양 안에", 46, WHITE, i, c[6]+4)
            said(f, x, 656, "위험과 보상이 들어 있다", 52, G, i, c[6]+4)
    else:
        f.text(x, 236, "오늘 볼 것", 34, M)
        for q, word in enumerate(("입력의 모양", "막기와의 충돌", "쉬운 입력의 문제")):
            u = ramp(i, c[7]+6+round(.28*(n-c[7]))*q, 12)
            if u <= 0:
                continue
            hold = f.im.copy()
            badge(f, 1220, 360+130*q, q+1, Y, 32)
            f.text(1280, 358+130*q, word, 50, WHITE, "l")
            blended(f, hold, u)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 02 · the two moves of Ryu ------------------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    m, t, on = at("02", i)
    src = grab(m, t)
    f = Frame("류의 두 기술", SF6BY)
    boxed(f, src if k < 3 else dimmed(src, .3), WBOX, WIDE, on)
    if k < 3:
        line = ("류의 이름난 기술 둘", "파동권   ·   앞으로 날아간다", "상대는 받아낸다")[k]
        said(f, 960, 842, line, 46, Y if k == 1 else WHITE, i, c[k]+4)
        if THROWN <= t < THROWN+.5:
            traced(f, [wx((1330, 880)), wx((720, 880))], clamp((t-THROWN)/.35), BLUE, 9, True)
        if CAUGHT <= t < CAUGHT+1.1:
            a, b = wx((430, 620))
            chip(f, a, b, "받아낸다", 36, G, "c", 1., .84)
    else:
        u = ramp(i, c[3]+2, 12)
        keep = f.im.copy()
        panel(f, (380, 222, 1540, 872), DEEP, GRID, 5, 26)
        f.text(960, 290, "승룡권", 76, Y)
        f.text(960, 366, "위로 솟구치며 올려 친다", 40, WHITE)
        chip(f, 1516, 252, DRAWN, 24, M, "r", 1., .6)
        f.line(470, 836, 930, 836, GRID, 5)
        p = ((i-c[3]) % 130)/130
        uppercut(f, 650, 836, 1., p, 150)
        traced(f, [(810, 816), (810, 536)], clamp(p/.45), Y, 9, True)
        if k >= 4:
            w = ramp(i, c[4]+2, 12)
            hold = f.im.copy()
            for q in range(3):
                dashed(f, (1010+110*q, 520, 1094+110*q, 604), FAINT, 4, 20)
                f.text(1052+110*q, 560, "?", 44, FAINT)
            button(f, 1420, 562, 40, R, 1.)
            f.text(1162, 650, "방향 몇 개", 32, M)
            f.text(1420, 650, "버튼", 32, M)
            f.text(1236, 740, "차례로 넣어야 나간다", 36, WHITE)
            blended(f, hold, w)
        blended(f, keep, u)
    named(f, i, c[5], n-1, "Command", "커맨드", "방향과 버튼을 정해진 차례로 넣는 입력", 250)
    return f.im


# ---- 03 · a move that had to be found ------------------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    if k < 4:
        f = Frame("찾아내야 했던 기술", DRAWN)
        late = k == 3
        f.text(330, 204, "1991   ·   후속작" if late else "1987   ·   첫 작품", 40, Y)
        cabinet(f, 330, 866, 1.4, BLUE, 1., .5+.5*sin(i/13))
        panel(f, (640, 226, 1500, 800), DEEP, GRID, 5, 22)
        f.text(1070, 284, "안내 카드", 44, WHITE)
        for q, word in enumerate(("스틱   ·   움직이기", "펀치 버튼   ·   주먹", "킥 버튼   ·   발차기")):
            y = 384+84*q
            tick(f, 730, y, 16, G, 7)
            f.text(790, y-2, word, 36, M, "l")
        box = (700, 640, 1440, 740)
        if late:
            u = ramp(i, c[3]+round(.45*(c[4]-c[3])), 12)
            dashed(f, box, FAINT, 4)
            if u > 0:
                keep = f.im.copy()
                panel(f, box, DEEP, G, 5, 14)
                f.text(760, 688, "필살기 커맨드", 38, WHITE, "l")
                command(f, 1090, 690, 62, 4., 1, G)
                blended(f, keep, u)
            else:
                f.text(760, 688, "필살기 커맨드", 38, FAINT, "l")
                f.text(1380, 688, "?", 50, FAINT)
            said(f, 1070, 846, "커맨드 입력을 크게 다듬었다", 38, G, i, c[3]+round(.45*(c[4]-c[3])))
        else:
            dashed(f, box, R if k >= 1 else FAINT, 4)
            f.text(760, 688, "필살기 커맨드", 38, WHITE if k >= 1 else FAINT, "l")
            f.text(1380, 688, "?", 50, R if k >= 1 else FAINT)
            if k >= 1:
                said(f, 1070, 846, "카드에 적혀 있지 않았다", 38, R, i, c[1]+8)
            else:
                chip(f, 1070, 846, "안내 카드는 우리 그림   ·   실제 카드의 모양이 아님", 26, M, "c", 1., .6)
        if k == 2:
            u = ramp(i, c[2]+2, 12)
            keep = f.im.copy()
            person(f, 1680, 800, .8, "cheer", -1, G, None, BROWN)
            command(f, 1576, 500, 50, 4., 1, Y, 1.24)
            f.text(1680, 420, "찾아낸 사람만", 34, Y)
            blended(f, keep, u)
        return f.im
    m, t, on = at("03", i)
    f = Frame("찾아내야 했던 기술", SF2BY)
    boxed(f, grab(m, t), SBOX, GAME, on, True, "above")
    x = COL3
    if k == 4:
        notes(f, i, c[4]+4, (("슈퍼 스트리트 파이터 II 터보", 42, Y), ("1994   ·   1991년 후속작의 나중 판", 32, M)), x, 310, 80)
    elif k == 5:
        notes(f, i, c[5]+4, (("내려오는 상대를 기다렸다가", 44, WHITE), ("발로 받아친다", 56, G)), x, 320, 84)
    else:
        notes(f, i, c[6]+4, (("커맨드는 지금도", 46, WHITE), ("기술을 내는 기본 방식", 52, G)), x, 330, 80)
    if 5.3 <= t < 5.66:
        a, b = sx((1130, 470))
        chip(f, a, b-86, "내려오는 상대", 30, R, "c", 1., .84)
    if MEET-.02 <= t < 6.02:
        a, b = sx((1074, 730))
        ring(f, a, b, 46, Y, 1, 6)
        chip(f, a, b+80, "발차기가 맞는다", 30, Y, "c", 1., .84)
    return f.im


# ---- 04 · forward, down, down-forward -------------------------------------------------------------------------------------

def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("앞, 아래, 앞아래", DRAWN)
    gy, size, rise = 800, .75, 170
    f.line(140, gy, 1310, gy, GRID, 5)
    f.line(1370, 200, 1370, 840, GRID, 3)
    sw = ramp(i, c[3]+round(.5*(c[4]-c[3])), 16)*(1-ramp(i, c[4]-10, 10)) if k == 3 else 0.
    face = -1 if sw > .5 else 1
    px, ox = mix(480, 1100, sw), mix(1100, 480, sw)
    lit = 0. if k == 0 else (1 if v < .3 else 2 if v < .6 else 3) if k == 1 else 3+ramp(i, c[2]+6, 10)
    now = ((0, 0), (face, 0), (0, 1), (face, 1), (face, 1))[int(lit)] if k in (1, 2) else (0, 0)
    cx = 1600
    stick(f, cx, 290, 84, *now)
    f.text(cx, 402, "스틱", 28, M)
    for q, ((ax, ay), word) in enumerate((((face, 0), "앞"), ((0, 1), "아래"), ((face, 1), "앞아래"))):
        tile(f, cx-120+120*q, 520, 100, ax, ay, Y, 1. if k >= 2 else clamp(lit-q) if k == 1 else .15)
        f.text(cx-120+120*q, 602, word, 30, WHITE if lit > q or k >= 2 else FAINT)
    button(f, cx, 706, 50, R, clamp(lit-3) if k <= 2 else 1., "펀치")
    f.text(cx, 792, "버튼", 30, WHITE if k >= 2 else FAINT)
    if k < 4:
        person(f, px, gy, size, "ready", face, G, None, BROWN)
        person(f, ox, gy, size, "ready", -face, R)
        if k == 3:
            u = ramp(i, c[3]+4, 12)
            traced(f, [(px+face*70, 500), (px+face*300, 500)], u, Y, 9, True)
            chip(f, px+face*185, 446, "앞   =   상대를 보는 쪽", 34, Y, "c", u, .8)
            if sw > .5:
                chip(f, 720, 250, "자리가 바뀌면 좌우가 뒤집힌다", 34, WHITE, "c", ramp(i, c[3]+round(.5*(c[4]-c[3]))+10, 12), .8)
    elif k == 4:
        uppercut(f, px, gy, size, clamp(v*1.25), rise)
        person(f, ox, gy, size, "ready", -1, R)
        if .2 < v:
            traced(f, [(px+110, gy-40), (px+110, gy-300)], clamp((v-.2)/.3), Y, 9, True)
            chip(f, px+330, 420, "몸을 띄우며 올려 친다", 34, Y, "c", ramp(i, c[4]+round(.3*(c[5]-c[4])), 12), .8)
    elif k == 5:
        top = joints(px, gy-rise, size, UPPER, 1)["hand"]
        goal = (top[0]+30, top[1]+8)
        uppercut(f, px, gy, size, clamp((v-.2)/.62), rise)
        if v < .49:
            u = v/.49
            a, b = mix(ox, goal[0], u), mix(gy, goal[1], u)-4*150*u*(1-u)
            person(f, a, b, size, between("ready", KICK, u*2.2), -1, R)
            chip(f, a+10, max(196, b-250), "뛰어드는 상대", 32, R, "c", ramp(i, c[5]+4, 10), .8)
        else:
            u = clamp((v-.49)/.4)
            a, b = mix(goal[0], 1180, u), mix(goal[1], gy, u)-4*120*u*(1-u)
            person(f, a, b, size, "fall", -1, R, None, "#4a3428", 62*min(1., u*1.6))
            if v < .64:
                burst(f, goal[0]+10, goal[1]-30, .75, Y, v*9)
            chip(f, 1000, 250, "공중에서 떨어뜨린다", 36, G, "c", ramp(i, c[5]+round(.52*(c[6]-c[5])), 10), .8)
    else:
        person(f, px, gy, size, "stand", 1, G, None, BROWN)
        person(f, 1180, gy, size, "fall", -1, R, None, "#4a3428", 62)
    named(f, i, c[6], n-1, "Anti-Air", "대공", "뛰어드는 상대를 떨어뜨리는 기술")
    return f.im


# ---- 05 · blocking is pulling the stick back -------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    f = Frame("막기는 스틱을 뒤로", SF6BY)
    gy, cx = 780, 960
    left, right = (110, 250, 540, 680), (1380, 250, 1810, 680)
    if k == 0:
        said(f, cx, 330, "막는 법", 84, Y, i, 6)
        shield(f, cx, 580, 1.3, G)
        return f.im
    if k == 1:
        for q, (tone, word) in enumerate(((Y, "펀치"), (BLUE, "킥"))):
            button(f, 800+150*q, 360, 54, tone, 1., word)
        dashed(f, (1046, 306, 1154, 414), R, 4, 20)
        f.text(1100, 358, "막기", 34, FAINT)
        cross(f, 1100, 360, 50, R, 9)
        said(f, cx, 520, "막기 버튼이 따로 없다", 52, WHITE, i, c[1]+round(.3*(c[2]-c[1])))
        chip(f, cx, 846, "버튼과 스틱은 우리 그림", 26, M, "c", 1., .6)
        return f.im
    low = k == 4 or (k == 5 and v > .5)
    f.line(600, gy, 1320, gy, GRID, 5)
    stick(f, cx, 300, 78, 1, 1 if low else 0, G)
    chip(f, cx, 424, "뒤아래   =   앉아 막기" if low else "뒤   =   서서 막기", 36, G, "c", 1., .8)
    if low:
        person(f, 1080, gy, .8, "duck", -1, G, None, BROWN)
        shield(f, 1010, gy-60, .5, G)
        person(f, 850, gy, .8, LOWKICK, 1, R)
    else:
        person(f, 1080, gy, .8, "back", -1, G, None, BROWN)
        shield(f, 1010, gy-150, .5, G)
        if k == 3 or k == 5:
            person(f, 900, gy-150, .8, KICK, 1, R)
        else:
            person(f, 860, gy, .8, "strike", 1, R)
    if k == 2:
        traced(f, [(1130, 540), (1270, 540)], ramp(i, c[2]+6, 14), G, 8, True)
        chip(f, 1210, 492, "상대 반대쪽", 30, G, "c", ramp(i, c[2]+6, 14), .8)
    if k >= 3:
        u = ramp(i, c[3]+2, 12)
        cell(f, grab("duel", STAND), STAND_CROP, left, Y, u)
        if u > .5:
            a, b = 110+(STAND_AT[0]-740)*430/640, 250+(STAND_AT[1]-420)*430/640
            ring(f, a, b, 44, Y, 1, 5)
            chip(f, 528, 276, STILL, 22, WHITE, "r", 1., .62)
            f.text(325, 728, "서서 막기", 44, Y)
            stick(f, 196, 818, 44, 1, 0, Y)
            f.text(262, 816, "스틱은 뒤", 32, WHITE, "l")
    if k >= 4:
        u = ramp(i, c[4]+2, 12)
        cell(f, grab("duel", CROUCH), CROUCH_CROP, right, G, u)
        if u > .5:
            a, b = 1380+(CROUCH_AT[0]-830)*430/640, 250+(CROUCH_AT[1]-440)*430/640
            ring(f, a, b, 44, G, 1, 5)
            chip(f, 1798, 276, STILL, 22, WHITE, "r", 1., .62)
            f.text(1595, 728, "앉아 막기", 44, G)
            stick(f, 1466, 818, 44, 1, 1, G)
            f.text(1532, 816, "스틱은 뒤아래", 32, WHITE, "l")
    if k >= 3:
        chip(f, cx, 846, "스틱 방향은 규칙을 옮긴 그림   ·   류에게 뒤는 화면 오른쪽", 24, M, "c", 1., .6)
    return f.im


# ---- 06 · the moment the stick goes forward ----------------------------------------------------------------------------------

def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("앞으로 미는 순간", DRAWN)
    gy = 800
    f.line(140, gy, 1780, gy, GRID, 5)
    f.text(330, 213, "막기", 40, G, "r")
    tile(f, 420, 215, 96, -1, 0, G)
    f.text(500, 213, "뒤로 당기고 있기", 32, M, "l")
    f.text(330, 343, "승룡권", 40, Y, "r")
    command(f, 420, 345, 96, 4., 1, Y, 1.25)
    if k == 1:
        u = ramp(i, c[1]+4, 12)
        ring(f, 420, 215, 66, R, u, 6)
        ring(f, 420, 345, 66, R, u, 6)
        chip(f, 190, 280, "뒤 ↔ 앞   서로 반대", 32, R, "c", u, .8)
    go = c[2]+10
    if i < go:
        now = (-1., 0.)
    elif k == 2:
        now = (mix(-1, 1, ramp(i, go, 18)), 0.)
    elif k == 3:
        now = (1., 0.) if v < .34 else (mix(1, 0, ramp(i, c[3]+round(.34*(c[4]-c[3])), 10)), 1.) if v < .67 else \
              (ramp(i, c[3]+round(.67*(c[4]-c[3])), 10), 1.)
    else:
        now = (1., 1.)
    opened = ramp(i, go, 14)
    stick(f, 1500, 330, 100, now[0], now[1], tint(G, R, opened))
    f.text(1500, 462, "스틱", 30, M)
    reach = clamp((i-go)/max(1, c[4]-go))
    ox = mix(1480, 1010, reach)
    pose = "back" if i < go else between("back", "ready", ramp(i, go, 14)) if k == 2 else "ready"
    person(f, 620, gy, .8, pose, 1, G, None, BROWN)
    if opened < 1:
        keep = f.im.copy()
        shield(f, 706, gy-140, .55, G)
        blended(f, keep, 1-opened)
    else:
        dashed(f, (520, gy-240, 730, gy+14), R, 4, 22)
    person(f, ox, gy, .8, gait(reach*5, 26, 4) if 0 < reach < 1 else "strike" if reach >= 1 else "ready", -1, R)
    if i >= go:
        f.text(404, 858, "열린 시간", 30, R, "r")
        gauge(f, 424, 846, 760, 24, reach, R, DEEP)
    if k == 2:
        chip(f, 1500, 196, "앞으로 가는 순간 막기가 풀린다", 32, R, "c", ramp(i, go+6, 12), .8)
    if k >= 4:
        said(f, 880, 436, "승룡권을 쓴다   =   막기를 내려놓는다", 44, WHITE, i, c[4]+4)
    if k >= 5:
        chip(f, 880, 506, "커맨드의 모양이 곧 위험", 44, R, "c", ramp(i, c[5]+4, 12), .84)
    return f.im


# ---- 07 · the reward tied to the risk ---------------------------------------------------------------------------------------

def phases(f, at_, u=1.):
    """The three parts of the move as a bar under the floor; at_ from 0 to 1 is where the move is."""
    if u <= 0:
        return
    keep = f.im.copy()
    parts = ((300, 520, Y, "무적"), (520, 900, G, "솟는 중"), (900, 1620, R, "내려오는 중"))
    for a, b, tone, word in parts:
        f.d.rounded_rectangle((a+3, 802, b-3, 834), radius=8, fill=tint(DEEP, tone, .55))
        f.text((a+b)/2, 862, word, 28, tone)
    x = mix(300, 1620, clamp(at_))
    f.d.polygon([(x, 800), (x-13, 778), (x+13, 778)], fill=WHITE)
    f.d.line((x, 800, x, 838), fill=WHITE, width=4)
    blended(f, keep, u)


def s07(grab, i, n):
    c, k, v = cue("07", i)
    f = Frame("위험에 붙은 보상", MODEL)
    gy, size, rise = 760, .75, 160
    f.line(140, gy, 1780, gy, GRID, 5)
    px = 700
    if k == 0:
        person(f, px, gy, size, "ready", 1, G, None, BROWN)
        person(f, 1100, gy, size, "ready", -1, R)
        said(f, 900, 330, "막기를 내려놓는 대가로", 46, WHITE, i, 6)
        said(f, 900, 404, "무엇을 얻을까?", 56, Y, i, 6)
    elif k in (1, 2):
        p = .12+.1*clamp(v*2) if k == 1 else .22
        phases(f, (p-.12)/.88*.55, ramp(i, c[1]+2, 12))
        glow(f, px, gy-120-rise*sin((p-.12)/.33*pi/2), 150, Y, 1.)
        uppercut(f, px, gy, size, p, rise)
        hit = clamp((v-.45)/.3) if k == 1 else 1.
        person(f, mix(1100, 850, hit), gy, size, between("ready", "strike", hit), -1, R)
        if hit >= 1:
            chip(f, 1120, 440, "닿아도 맞지 않는다", 36, Y, "c", 1., .8)
    elif k == 3:
        p = clamp((v-.15)/.7)
        phases(f, max(0., (p-.12)/.88))
        top = joints(px, gy-rise, size, UPPER, 1)["hand"]
        goal = (top[0]+30, top[1]+8)
        if p < .2:
            glow(f, px, gy-120, 150, Y, 1.)
        uppercut(f, px, gy, size, p, rise)
        if v < .47:
            u = v/.47
            person(f, mix(1300, goal[0], u), mix(gy, goal[1], u)-4*130*u*(1-u), size, between("ready", KICK, u*2.2), -1, R)
        else:
            u = clamp((v-.47)/.4)
            person(f, mix(goal[0], 1400, u), mix(goal[1], gy, u)-4*120*u*(1-u), size, "fall", -1, R, None, "#4a3428",
                   62*min(1., u*1.6))
            if v < .62:
                burst(f, goal[0], goal[1]-20, 1.1, Y, v*9)
            chip(f, 1200, 320, "뚫고 올라가 맞힌다", 36, G, "c", 1., .8)
    else:
        d = clamp((i-c[4]-6)/max(40, c[6]-c[4]-30))
        f.text(736, 272, "맞히기 쉬움", 32, G, "r")
        gauge(f, 760, 258, 560, 30, .2+.7*d, G, DEEP)
        if k >= 5:
            keep = f.im.copy()
            f.text(736, 342, "맞을 위험", 32, R, "r")
            gauge(f, 760, 328, 560, 30, .2+.7*d, R, DEEP)
            blended(f, keep, ramp(i, c[5]+2, 12))
        person(f, px, gy, size, "ready", 1, G, None, BROWN)
        dashed(f, (px-95, gy-215, px+100, gy+12), R, 4, 22)
        ox = mix(1420, 1010, d)
        person(f, ox, gy, size, gait(d*5, 26, 4) if 0 < d < 1 else "ready", -1, R)
        both(f, px+120, 808, ox-90, 808, WHITE, 5)
        chip(f, (px+ox)/2+12, 850, "거리", 26, WHITE, "c", 1., .8)
        if k == 6:
            chip(f, 960, 426, "위험과 보상 (Risk and Reward)", 50, Y, "c", ramp(i, c[6]+4, 12), .84)
            said(f, 960, 500, "큰 보상에는 큰 위험이 붙는다", 38, WHITE, i, c[6]+16)
    named(f, i, c[2], c[3], "Invincibility", "무적 시간", "상대의 공격이 닿아도 맞지 않는 시간", 1834, "r")
    return f.im


# ---- 08 · an input takes time -------------------------------------------------------------------------------------------------

def axis(f, i, start, late):
    """One button against a command on a line of time: both end at the touch, the command has to begin earlier."""
    u = ramp(i, start+2, 12)
    if u <= 0:
        return
    keep = f.im.copy()
    panel(f, (300, 286, 1620, 796), DEEP, GRID, 5, 22)
    chip(f, 324, 766, MODEL, 22, M, "l", 1., .6)
    hit, one, first = 1400, 1280, 900
    p = ((i-start) % 170)/170
    head = mix(first-90, hit+50, p)
    f.d.line((hit, 356, hit, 700), fill=WHITE, width=4)
    f.text(hit, 328, "닿는 순간", 30, WHITE)
    f.text(560, 430, "버튼 하나", 36, WHITE, "r")
    f.d.rounded_rectangle((one, 414, hit-3, 446), radius=8, fill=tint(DEEP, R, .35+.65*(head >= one)))
    button(f, one-34, 430, 22, R, 1. if head >= one else .2)
    f.text(560, 580, "커맨드", 36, WHITE, "r")
    for q in range(4):
        a = first+125*q
        on = clamp((head-a)/40)
        f.d.rounded_rectangle((a+3, 564, a+122, 596), radius=8, fill=tint(DEEP, R if q == 3 else Y, .35+.65*on))
        if q < 3:
            tile(f, a+62, 516, 50, *((1, 0), (0, 1), (1, 1))[q], Y, on)
        else:
            button(f, a+62, 516, 22, R, on)
    f.d.line((head, 380, head, 620), fill=tint(BG, WHITE, .7), width=3)
    both(f, first+4, 664, one-4, 664, Y, 5)
    f.text((first+one)/2, 716, "이만큼 일찍 시작해야 한다", 32, Y)
    if late > 0:
        hold = f.im.copy()
        x = first-44
        for y in range(372, 700, 26):
            f.d.line((x, y, x, y+14), fill=R, width=4)
        f.text(x-16, 396, "상대가 뛴다", 30, R, "r")
        f.text(x-16, 664, "빠듯하다", 30, R, "r")
        blended(f, hold, late)
    blended(f, keep, u)


def s08(grab, i, n):
    c, k, v = cue("08", i)
    if k == 0:                                         # the command lights up piece by piece while a bar of time fills
        f = Frame("입력에는 시간이 든다", DRAWN)
        f.text(960, 250, "위험 하나 더", 44, M)
        said(f, 960, 336, "입력에 드는 시간", 72, Y, i, round(.45*c[1]))
        u = clamp((i-16)/max(1, c[1]-46))
        command(f, 730, 530, 120, u*4.4)
        gauge(f, 660, 652, 600, 28, u, Y, DEEP)
        f.text(960, 730, "방향 세 번   +   버튼", 34, M)
        return f.im
    m, t, on = at("08", i)
    src = grab(m, t)
    f = Frame("입력에는 시간이 든다", OURS)
    dim = ramp(i, c[5], 12)
    pic(f, dimmed(src, 1-.82*dim) if dim > 0 else src, EBOX[0], EBOX[1], EBOX[2]-EBOX[0], EBOX[3]-EBOX[1], STRIP)
    frame_box(f, EBOX, GRID, 5, 6)
    chip(f, 960, EBOX[1]+26, "1배속" if on else "정지 화면", 25, WHITE, "c", 1., .62)
    chip(f, 960, 852, "피하는 동작의 시연   ·   격투 게임의 판정을 옮긴 것이 아님", 24, M, "c", 1., .6)
    left, right = ex((563, 0))[0], ex((1355, 0))[0]
    if k == 1:
        said(f, 960, 196, "같은 공이 두 사람에게 날아온다", 42, WHITE, i, c[1]+4)
    elif k == 2:
        said(f, 960, 196, "바뀐 것은 하나   ·   피하는 입력을 시작한 때", 42, Y, i, c[2]+4)
    elif k == 3:
        said(f, right, 196, "닿기 전에 입력   →   피했다", 40, G, i, c[3]+4)
        if t >= BEGUN/60:
            a, b = ex((1440, 322))
            ring(f, a, b, 76, G, clamp((t-BEGUN/60)/.2), 6)
    elif k == 4:
        said(f, left, 196, "닿은 뒤에 입력   →   맞았다", 40, R, i, c[4]+4)
        if t >= TOUCHED/60:
            a, b = ex((563, 600))
            ring(f, a, b, 96, R, clamp((t-TOUCHED/60)/.2), 6)
    elif k == 5:
        said(f, 960, 196, "방향 세 번과 버튼은   버튼 하나보다 일찍 시작해야 한다", 40, Y, i, c[5]+4)
    else:
        said(f, 960, 196, "보고 넣기에는 빠듯하다   →   미리 읽어 둔다", 40, Y, i, c[6]+4)
    if k >= 5:
        axis(f, i, c[5], ramp(i, c[6]+4, 12))
    return f.im


# ---- 09 · as long to come down as it was high ---------------------------------------------------------------------------------

def s09(grab, i, n):
    c, k, v = cue("09", i)
    m, t, on = at("09", i)
    f = Frame("솟은 만큼 내려오는 시간", SF2BY)
    boxed(f, grab(m, t), SBOX, GAME, on, True, "above")
    x = COL3
    if RISE <= t and i < c[3]:                         # the way up, until the next sentence
        traced(f, [sx((620, 760)), sx((760, 330))], clamp((t-RISE)/.15), Y, 8, True)
    if not on and i < c[4]:                            # held in the air
        a, b = sx((770, 340))
        ring(f, a, b, 140, R, ramp(i, c[3]+4, 14), 6)
    if LOW-.02 <= t < LOW+.5:
        a, b = sx((1004, 920))
        ring(f, a, b, 42, G, 1, 6)
        chip(f, a, b-80, "앉아 막기", 28, G, "c", 1., .84)
    if k == 0:
        notes(f, i, 6, (("쓰고 난 뒤에 드는", 46, WHITE), ("시간", 76, Y)), x, 320, 96)
    elif k == 1:
        notes(f, i, c[1]+4, (("슈퍼 스트리트 파이터 II 터보", 42, Y), ("1994   ·   캡콤", 32, M)), x, 310, 80)
    elif k == 2:
        notes(f, i, c[2]+4, (("공격에 이어", 46, WHITE), ("높이 솟아오른다", 56, Y)), x, 320, 84)
    elif k == 3:
        notes(f, i, c[3]+4, (("떠 있는 동안에는", 46, WHITE), ("막을 수 없다", 60, R)), x, 320, 88)
    elif k == 4:
        notes(f, i, c[4]+4, (("내려서자마자", 46, WHITE), ("상대의 발이 들어온다", 52, R)), x, 320, 84)
    elif k == 5:
        notes(f, i, c[5]+4, (("한발 먼저 내려서", 44, WHITE), ("앉아 막았다", 58, G)), x, 250, 76)
        u = ramp(i, c[5]+6, 12)
        box = (x-180, 400, x+180, 760)
        cell(f, grab("sf2", LOW+.04), KEPT, box, G, u)
        if u > .5:
            z = 360/(KEPT[2]-KEPT[0])
            ring(f, box[0]+(1004-KEPT[0])*z, box[1]+(920-KEPT[1])*z, 40, G, 1, 5)
            f.text(x, 800, "정지 화면", 24, M)
    else:
        chip(f, 1822, 196, DRAWN, 24, M, "r", 1., .6)
        f.text(x, 262, "승룡권은 높이 솟는 만큼", 40, WHITE)
        f.text(x, 326, "내려오는 시간도 길다", 46, R)
        gy, rise = 760, 200
        f.line(1100, gy, 1820, gy, GRID, 5)
        p = ((i-c[6]) % 170)/170
        if p < .3:
            u = p/.3
            a, b, pose = mix(1240, 1290, u), gy-rise*sin(u*pi/2), between("duck", UPPER, min(1., u*2.4))
        else:
            u = (p-.3)/.7
            a, b, pose = mix(1290, 1360, u), gy-rise*(1-u*u), between(UPPER, "stand", u)
        person(f, a, b, .62, pose, 1, G, None, BROWN)
        late = k == 7 and p > .86
        person(f, 1480 if late else 1620, gy, .62, "strike" if late else "ready", -1, R)
        if late:
            burst(f, 1410, gy-90, .7, R, p*9)
        f.d.rounded_rectangle((1110, 806, 1320, 830), radius=8, fill=tint(DEEP, Y, .6))
        f.d.rounded_rectangle((1324, 806, 1810, 830), radius=8, fill=tint(DEEP, R, .6))
        f.text(1215, 860, "솟는다", 26, Y)
        f.text(1567, 860, "내려온다   ·   막을 수 없다", 26, R)
        q = 1110+700*p
        f.d.line((q, 798, q, 838), fill=WHITE, width=4)
        if k == 7:
            said(f, 1650, 440, "빗나가면", 40, R, i, c[7]+4)
            said(f, 1650, 500, "통째로 빈틈", 40, R, i, c[7]+4)
    return f.im


# ---- 10 · light, medium, heavy ---------------------------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("약, 중, 강", MODEL)
    gy = 600
    xs, hs = (480, 1000, 1520), (100, 165, 230)
    f.line(200, gy, 1780, gy, GRID, 5)
    pick = int(v*6) % 3 if k == 5 else -1
    for q, (x, h, word) in enumerate(zip(xs, hs, "약중강")):
        button(f, x, 656, 30+5*q, R, 1., word)
        if q == pick:
            ring(f, x, 656, 48+5*q, Y, 1, 6)
        p = ((i-c[1]-12*q) % 140)/140 if k >= 1 else 0.
        uppercut(f, x, gy, .62, p, h)
        if k >= 1:
            traced(f, [(x+120, gy-8), (x+120, gy-8-h)], ramp(i, c[1]+4+8*q, 14), Y, 7, True)
        for row, (tone, vals, start) in enumerate(((Y, (.3, .56, .86), c[2]), (R, (.3, .6, .95), c[3]))):
            if k < 2+row:
                continue
            gauge(f, x-160, 730+52*row, 320, 26, vals[q]*ramp(i, start+4+6*q, 16), tone, DEEP)
    if k >= 1:
        f.text(300, 500, "솟는 거리", 28, Y, "r")
    if k >= 2:
        f.text(300, 742, "무적 시간", 28, Y, "r")
    if k >= 3:
        f.text(300, 794, "빈틈", 28, R, "r")
    if k == 4:
        said(f, 960, 856, "보상을 키우면 위험도 따라 커진다", 40, WHITE, i, c[4]+4)
    elif k == 5:
        said(f, 960, 856, "어느 버튼으로 낼지는 플레이어가 고른다", 40, Y, i, c[5]+4)
    return f.im


# ---- 11 · it has to come close before it can be countered --------------------------------------------------------------------------

def told(f, i, start, words):
    """The game's own message, framed, with our reading of it above."""
    u = ramp(i, start+2, 12)
    a, b = fx(BAR[:2])
    p, q = fx(BAR[2:])
    if u > 0:
        keep = f.im.copy()
        frame_box(f, (a, b, p, q), Y, 5, 8)
        blended(f, keep, u)
    chip(f, (a+p)/2, b-40, words, 30, Y, "c", u, .9)
    chip(f, (a+p)/2, b-88, "게임 안내문의 우리말 풀이", 24, M, "c", u, .8)


def s11(grab, i, n):
    c, k, v = cue("11", i)
    m, t, on = at("11", i)
    first = i < spans("11")[1][1]                      # a later stretch of the same recording, cut above its message
    f = Frame("다가오게 둬야 받아친다", DREADBY)
    boxed(f, grab(m, t), FBOX, OPENC if first else None, on, True, "mid")
    if not first and FLASH-.12 <= t < FLASH+.25:
        a, b = fx((1040, 570))
        chip(f, a, b-130, "번쩍이는 순간", 30, Y, "c", 1., .84)
    if not first and SECOND-.1 <= t < SECOND+.6:
        a, b = fx((1340, 252))
        chip(f, a, b+120, "기다렸다가 받아친다", 30, Y, "c", 1., .84)
    x = COL2
    if k == 0:
        notes(f, i, 6, (("격투 게임", 50, WHITE), ("밖에서도", 50, WHITE)), x, 330, 72)
    elif k == 1:
        notes(f, i, c[1]+4, (("메트로이드", 56, Y), ("드레드", 56, Y), ("2021   ·   닌텐도", 30, M)), x, 310, 76)
    elif k == 2:
        notes(f, i, c[2]+4, (("적이 달려드는", 42, WHITE), ("순간에 맞춰", 42, WHITE), ("버튼을 누른다", 50, Y)), x, 300, 70)
    elif k == 3:
        notes(f, i, c[3]+4, (("받아친 적은", 42, WHITE), ("멈춘다", 56, G), ("곧바로 큰 한 방", 44, Y)), x, 300, 78)
    elif k == 4:
        notes(f, i, c[4]+4, (("화면 아래의", 40, WHITE), ("게임 안내문", 48, Y)), x, 320, 72)
        told(f, i, c[4], "알맞은 순간에 X를 누르면 근접 반격으로 적의 공격을 받아친다")
    elif k == 5:
        notes(f, i, c[5]+4, (("멀리서 쏘지 않고", 42, WHITE), ("다가오게 둔다", 50, R)), x, 320, 76)
    elif k == 6:
        notes(f, i, c[6]+4, (("안내문에 적힌", 40, WHITE), ("보상", 64, Y)), x, 320, 84)
        told(f, i, c[6], "반격으로 멈춘 적을 쓰러뜨리면 아이템을 더 떨어뜨린다")
    else:
        notes(f, i, c[7]+4, (("위험을 받아들인", 40, WHITE), ("쪽에 얹은", 40, WHITE), ("보상", 72, Y)), x, 300, 76)
    return f.im


# ---- 12 · one button and a direction -------------------------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    m, t, on = at("12", i)
    src = grab(m, t)
    f = Frame("버튼 하나와 방향", SMASHBY)
    boxed(f, src, FBOX, None, on, False)
    x = COL2
    if k == 0:
        notes(f, i, 6, (("커맨드를", 50, WHITE), ("없애면?", 64, Y)), x, 330, 84)
    elif k == 1:
        notes(f, i, c[1]+4, (("슈퍼 스매시브라더스", 38, Y), ("얼티밋", 58, Y), ("2018   ·   닌텐도", 30, M)), x, 310, 76)
    elif k == 2:
        said(f, x, 290, "기술 하나의 입력", 36, WHITE, i, c[2]+4)
        u = ramp(i, c[2]+8, 12)
        keep = f.im.copy()
        button(f, x-110, 440, 56, R, 1.)
        f.text(x, 436, "+", 60, WHITE)
        ax, ay = ((0, -1), (1, 0), (0, 1), (-1, 0))[((i-c[2])//24) % 4]
        tile(f, x+110, 440, 112, ax, ay, Y)
        f.text(x-110, 540, "버튼 하나", 30, M)
        f.text(x+110, 540, "방향", 30, M)
        blended(f, keep, u)
        f.text(x, 640, "복잡한 커맨드가", 34, M)
        f.text(x, 690, "거의 없다", 40, G)
    elif k == 3:
        notes(f, i, c[3]+4, (("큰 공격 한 번", 50, Y), ("멀리 날아간다", 40, WHITE)), x, 300, 72)
        f.text(x, 520, "상대의 누적 수치", 30, M)
        cell(f, src, TALLY, (1409, 556, 1809, 734), Y if t >= BIG else GRID)
        if BIG-.04 <= t < BIG+.3:
            a, b = fx((1150, 560))
            ring(f, a, b, 80, Y, 1, 6)
    else:
        notes(f, i, c[4]+4, (("처음 잡은 사람도", 42, WHITE), ("큰 기술을 쓴다", 50, G)), x, 320, 78)
    return f.im


# ---- 13 · when Ryu came over -------------------------------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    f = Frame("류가 건너왔을 때", DRAWN)
    gy = 800
    f.line(120, gy, 560, gy, GRID, 5)
    px = mix(150, 330, clamp(v/.6)) if k == 0 else 330
    person(f, px, gy, 1., gait(v*4, 26, 4) if k == 0 and v < .6 else "ready", 1, G, None, BROWN)
    chip(f, 330, 846, "류를 나타낸 우리 그림", 26, M, "c", 1., .6)
    top = ("버튼 하나와 방향의 게임에 류가 들어온다", "버튼 하나로 승룡권이 나간다면?", "두 가지 입력을 모두 받는다", "쉬운 입력   ·   위와 버튼",
           "원래 커맨드   ·   위력 1.2배", "원래 커맨드   ·   무적 시간도 조금 더", "1대1에서는 늘 상대를 바라본다", "앞이 헷갈리지 않는다",
           "쉬운 길은 열어 두고   어려운 길에 보상을 얹었다")[k]
    said(f, 1180, 205, top, 40, Y if k in (2, 8) else WHITE, i, c[k]+4)
    ya, yb = 340, 520
    if k >= 1:
        u = ramp(i, c[1]+4, 12)
        keep = f.im.copy()
        f.text(620, ya-2, "쉬운 입력", 36, WHITE if k != 4 else M, "l")
        tile(f, 900, ya, 92, 0, -1, Y)
        button(f, 1016, ya, 42, R, 1.)
        blended(f, keep, u)
        if k == 1:
            w = ramp(i, c[1]+round(.45*(c[2]-c[1])), 12)
            chip(f, 1480, ya, "입력에 실린 위험", 36, R, "c", w, .8)
            if w > .9:
                cross(f, 1480, ya, 44, R, 8)
    if k >= 2:
        u = ramp(i, c[2]+4, 12)
        keep = f.im.copy()
        f.text(620, yb-2, "원래 커맨드", 36, WHITE if k != 3 else M, "l")
        command(f, 900, yb, 92, 4., 1, Y, 1.26)
        blended(f, keep, u)
    if k in (3, 4, 5):
        frame_box(f, (596, (ya if k == 3 else yb)-70, 1834, (ya if k == 3 else yb)+70), Y, 4, 16)
    if k >= 3:
        f.text(1436, ya-22, "위력", 26, M, "r")
        gauge(f, 1450, ya-36, 300, 26, 1., WHITE, DEEP)
    if k >= 4:
        w = ramp(i, c[4]+8, 20)
        f.text(1436, yb-22, "위력", 26, M, "r")
        f.d.rounded_rectangle((1450, yb-36, 1450+round(300*mix(1., 1.2, w)), yb-10), radius=8, fill=Y)
        f.d.line((1750, yb-44, 1750, yb-2), fill=BG, width=3)
        chip(f, 1640, yb-92, "1.2배   ·   게임 속 도움말의 값", 26, Y, "c", w, .8)
    if k >= 5:
        w = ramp(i, c[5]+4, 16)
        f.text(1436, ya+24, "무적", 26, M, "r")
        gauge(f, 1450, ya+12, 90, 20, w, tint(Y, BG, .2), DEEP)
        f.text(1436, yb+24, "무적", 26, M, "r")
        gauge(f, 1450, yb+12, 132, 20, w, tint(Y, BG, .2), DEEP)
    if k in (6, 7):
        y = 846
        f.line(700, y, 1700, y, GRID, 5)
        s = clamp(v*1.1) if k == 6 else 1.
        ox = mix(1500, 900, s)
        me = 1200
        face = 1 if ox > me else -1
        person(f, me, y, .45, "ready", face, G, None, BROWN)
        person(f, ox, y-4*60*s*(1-s), .45, KICK if 0 < s < 1 else "ready", -1 if ox > me else 1, R)
        traced(f, [(me+face*40, y-140), (me+face*150, y-140)], 1, Y, 7, True)
        chip(f, me+face*96, y-184, "앞", 30, Y, "c", 1., .8)
    return f.im


# ---- 14 · how big a gap ---------------------------------------------------------------------------------------------------------------

def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("차이를 얼마나 둘까", MODEL)
    g = .5
    if k == 1:
        g = mix(.5, 0., ramp(i, c[1]+6, max(30, c[2]-c[1]-30)))
    elif k == 2:
        g = mix(0., 1., ramp(i, c[2]+6, max(30, c[3]-c[2]-30)))
    elif k == 3:
        g = mix(1., .5, ramp(i, c[3]+6, 50))
    f.text(960, 205, "두 입력의 보상 차이", 40, WHITE)
    knob(f, 600, 1320, 280, g, Y, "차이 없음", "차이 큼", 30)
    f.text(836, 400, "쉬운 입력", 30, M, "r")
    f.d.rounded_rectangle((856, 386, 1056, 414), radius=8, fill=G)
    f.text(836, 460, "커맨드", 30, M, "r")
    f.d.rounded_rectangle((856, 446, 1056+round(300*g), 474), radius=8, fill=Y)
    gy = 760
    f.line(140, gy, 1780, gy, GRID, 5)
    easy = 6 if g <= .6 else max(1, round(6-5*(g-.6)/.4))
    hard = 6 if g >= .4 else max(1, round(6-5*(.4-g)/.4))
    f.text(480, 560, "쉬운 입력을 쓰는 사람", 34, G)
    crowd(f, 280, gy, 6, easy, .42, 80, G)
    f.text(1440, 560, "커맨드를 익힌 사람", 34, Y)
    crowd(f, 1240, gy, 6, hard, .42, 80, Y)
    if k == 1:
        said(f, 1440, 814, "익힐 까닭이 없다", 36, R, i, c[1]+round(.5*(c[2]-c[1])))
    elif k == 2:
        said(f, 480, 814, "쉬운 입력은 장식이 된다", 36, R, i, c[2]+round(.5*(c[3]-c[2])))
    elif k == 3:
        chip(f, 960, 846, "스트리트 파이터 6   ·   버튼 하나와 방향으로 기술을 내는 조작이 따로 있다", 32, WHITE, "c",
             ramp(i, c[3]+4, 12), .8)
    elif k == 4:
        said(f, 960, 840, "더 많은 사람이 들어오고   ·   익힌 사람의 몫도 남는다", 38, WHITE, i, c[4]+4)
    elif k == 5:
        said(f, 960, 840, "이 균형이 설계의 몫", 46, Y, i, c[5]+4)
    return f.im


# ---- 15 · ask your own game ---------------------------------------------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    f = Frame("내 게임에 묻기", DRAWN)
    asked = ("무엇을 내려놓아야 하는가", "얼마나 오래 무방비인가", "쉬운 입력과의 차이는 얼마인가")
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
    gy = 720
    if k == 0:
        said(f, 1355, 400, "내 게임의 강한 행동", 50, WHITE, i, 6)
        said(f, 1355, 480, "거기에 실린 위험은?", 50, Y, i, 6)
    elif k == 1:
        f.line(960, gy, 1760, gy, GRID, 5)
        down = clamp((v-.45)/.25)
        person(f, 1220, gy, .9, between("back", "strike", down), 1, G, None, BROWN)
        keep = f.im.copy()
        shield(f, 1320, gy-150+150*down, .6, G)
        blended(f, keep, 1-.75*down)
        person(f, 1560, gy, .9, "ready", -1, R)
        chip(f, 1355, 330, "막기를 내려놓아야 칠 수 있다", 36, Y, "c", ramp(i, c[1]+round(.5*(c[2]-c[1])), 12), .8)
    elif k == 2:
        f.line(960, gy, 1760, gy, GRID, 5)
        p = ((i-c[2]) % 150)/150
        uppercut(f, 1220, gy, .8, p, 170)
        for a, b, tone, word in ((980, 1200, R, "입력"), (1200, 1380, Y, "솟는다"), (1380, 1740, R, "내려온다")):
            f.d.rounded_rectangle((a+3, 780, b-3, 808), radius=8, fill=tint(DEEP, tone, .6))
            f.text((a+b)/2, 842, word, 28, tone)
        q = mix(1200, 1740, p)
        f.d.line((q, 772, q, 816), fill=WHITE, width=4)
        chip(f, 1355, 300, "입력하는 동안   ·   쓴 뒤", 36, R, "c", 1., .8)
    elif k == 3:
        f.text(1130, 400, "쉬운 입력", 34, M, "r")
        f.d.rounded_rectangle((1150, 384, 1400, 416), radius=8, fill=G)
        f.text(1130, 480, "커맨드", 34, M, "r")
        f.d.rounded_rectangle((1150, 464, 1400+round(220*ramp(i, c[3]+10, 30)), 496), radius=8, fill=Y)
        both(f, 1404, 560, 1400+round(220*ramp(i, c[3]+10, 30)), 560, WHITE, 5)
        f.text(1510, 612, "차이", 34, WHITE)
    else:
        seq = ((1, 0), (0, 1), (1, 1))
        stick(f, 1355, 400, 120, *seq[((i-c[4])//26) % 3])
        chip(f, 1355, 600, "입력의 모양   =   위험", 46, Y, "c", ramp(i, c[4]+6, 12), .84)
        said(f, 1355, 690, "버튼을 늘리지 않아도 된다", 36, WHITE, i, c[4]+20)
    return f.im


# ---- 16 · why it is not one button ----------------------------------------------------------------------------------------------------------

def s16(grab, i, n):
    c, k, v = cue("16", i)
    m, t, on = at("16", i)
    f = Frame("버튼 하나가 아닌 이유", SF6BY)
    again = i >= c[5]
    match(f, grab(m, t), TOP, on, "다시 보기" if again else "")
    if again:
        blocks(f, t, TOP, 40, 28)
    x = COL
    if k == 0:
        said(f, x, 340, "처음 질문으로", 50, WHITE, i, 6)
    else:
        said(f, x, 300, "승룡권은 왜", 44, Y, i, c[1]+4)
        said(f, x, 372, "버튼 하나가 아닐까?", 58, Y, i, c[1]+4)
    if k == 5:
        said(f, x, 500, "막을까, 쳐 올릴까", 50, WHITE, i, c[5]+4)
        said(f, x, 570, "그 한순간의 선택", 42, G, i, c[5]+4)
    if k == 6:
        said(f, x, 530, "입력의 모양   =   위험과 보상", 44, Y, i, c[6]+4)
    lines = (("앞으로 미는 첫 입력", "막기를 내려놓는다", R), ("입력과 솟구침에 드는 시간", "빗나가면 빈틈", R),
             ("그 위험만큼", "무적 시간이라는 보상", G))
    for q, (a, b, tone) in enumerate(lines):
        u = ramp(i, c[q+2]+4, 12)
        if u <= 0:
            dashed(f, (86+588*q, 676, 650+588*q, 876), GRID, 4)
            continue
        keep = f.im.copy()
        x0 = 86+588*q
        panel(f, (x0, 676, x0+564, 876), DEEP, tone if k == q+2 else GRID, 4, 18)
        badge(f, x0+48, 724, q+1, tone, 26)
        f.text(x0+92, 722, a, 30, M, "l")
        f.text(x0+282, 812, b, 42, tone)
        blended(f, keep, u)
    return f.im


SCENES = {f"{k:02}": fn for k, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                 s16), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
