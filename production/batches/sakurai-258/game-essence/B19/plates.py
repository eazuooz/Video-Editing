"""GE19 · Why some games show how many players you are ahead of instead of your place.

Every recording plays at its own speed; where the picture stands still the heading says so. Marks follow positions and
seconds read from the recordings. The two walkers are our own Unity demonstration with its own title and captions cut
away; the seconds beside them come from that demonstration's own state record. The long lists, the people, the skill axis,
the column of players, the three hidden things, the stray record, the separate room and the three questions are our own
drawings that run the rule; their sizes and counts belong to the drawing only. Other people's rows beside the Sonic record
are drawn, not real records. The names on the Mario Kart result table are character names.
"""
import json
from math import cos, floor, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, DEEP, G, GRID, M, R, WHITE, Y, Frame, between, bow, chip, clamp, clock, cross, dashed, dimmed,
                 eased, face, frame_box, gauge, glow, ink, mix, panel, person, pic, ramp, ring, shade, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT, SK = (312, 156, 1608, 885), 1296/1920             # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
TOP = (86, 160, 906, 621)                               # and as a smaller picture at the top left
BADGE = (1735, 945)                                     # Mario Kart: the place at the bottom right
RANKS = ((33.4, 2), (37.8, 3), (44.4, 4), (48.4, 3), (51.4, 2), (59.9, 1), (60.4, 2), (61.1, 1), (83.7, 2), (95.8, 1))
LINE, BOARD, DONE = 162.3, 165.5, 168.4                 # the finish line; the table appears; its totals are filled in
TABLE, ROW = (808, 56, 1862, 1025), (828, 76, 1842, 148)   # the table of twelve rows with a margin; its top row
HIT, SLIP = 81.7, 83.7                                  # the shell hits; the place turns to second
HUD, TALLY = (60, 46, 520, 266), (590, 514, 1340, 734)  # Sonic: score and time; the result lines
GOAL, BONUS = 42.6, 46.5                                # the signpost is passed at 0:38; the result lines appear
PBOX, PK = (86, 156, 1180, 885), 729/1080               # Puyo Pop Fever, 1620×1080
LEFTB, RIGHTB = (86, 164, 614, 1054), (1006, 164, 1534, 1054)
CHAINS, LOST = (56.85, 62.2, 67.2, 68.6), 69.9          # a chain word appears on the left; the right side loses
PANEL = (1112, 684, 1912, 1050)                         # Smash: the score panel of the fighter select screen
SCORE, POWER = (1640, 698, 1880, 748), (1500, 756, 1880, 800)   # this fighter's high score; the number under it
PILLS, BAR = (522, 24, 1390, 75), (500, 8, 1460, 92)    # the two boxes at the top of a battle; the strip to enlarge
ZERO, FIRST, SECOND = 36.6, 38.0, 43.8                  # score 0; 1890 and 8185; 8910 and 38,585
STRIP, LBOX, LK = (40, 330, 1880, 738), (86, 200, 1834, 588), .95   # the Unity capture without its own words
STARTS, ENDS = (344, 1180), (738, 1574)                 # white start lines and green finish lines, left and right
GO, RIGHT, LEFT = 2.0, 5.82, 8.67                       # both begin; the right one arrives; the left one arrives

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

KARTBY = "마리오 카트 8 디럭스   ·   LongplayArchive   ·   Nintendo"
SONICBY = "소닉 더 헤지혹   ·   LongplayArchive   ·   SEGA"
PUYOBY = "뿌요뿌요 피버   ·   LongplayArchive   ·   SEGA"
SMASHBY = "슈퍼 스매시브라더스 얼티밋   ·   LongplayArchive   ·   Nintendo"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
MODEL = "원리 도식   ·   잰 값 아님"
FAINT = "#7f958c"
NIGHT = "#0c1714"
DULL = "#5f7a72"
BROWN = "#5a3a22"
COL = 1370                                              # the middle of the note column beside a smaller picture
NX = 1507                                               # and beside the puzzle game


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
    if s == "01":                                      # the table appears a moment into cue 2; it stands once it is filled
        return [lead("kart", c[2]+24, 150., BOARD, n, DONE)]
    if s == "02":                                      # third in the first half of cue 5, second from its middle
        return [lead("kart", c[5]+round(.5*(c[6]-c[5])), 34., 51.4, n, 66.)]
    if s == "03":                                      # the result lines appear two seconds into cue 3
        return [lead("sonic", c[3]+110, 28., BONUS, n, 46.95)]
    if s == "04":                                      # both begin a moment into cue 2
        return [lead("line", c[2]+40, 0., GO, n, 12.)]
    if s == "05":                                      # a chain on the left half a second into cue 2
        return [lead("puyo", c[2]+30, 44., CHAINS[1], n, 71.9)]
    if s == "08":                                      # the shell hits early in cue 2; the picture stands from cue 4
        return [lead("kart", c[2]+36, 74., HIT, c[4], 92.5)]
    if s == "11":                                      # the select screen from the moment the fighter is chosen
        return [("smash", 0, n, 3., 19.3)]
    if s == "12":                                      # up to score 0 as cue 2 begins; it waits there; the first hit in
        first = min(40.9, ZERO+(c[4]-c[3]-6)/60)       # cue 3; then a later piece, so that 38,585 arrives inside cue 4
        later = max(first, SECOND-.55*(c[5]-c[4])/60)
        return [lead("smash", c[2], 30.6, ZERO, c[3]+6, ZERO), ("smash", c[3]+6, c[4], ZERO, first),
                ("smash", c[4], n, later, 44.95)]
    if s == "18":                                      # the finish once more
        return [("kart", 0, n, 159., DONE)]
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
    """The game's own sound, at the same second as the picture, where a recording runs."""
    n, out = length(s), []
    for m, a, b, x, end in spans(s):
        b = min(b, a+round((end-x)*60))
        if m != "line" and b-a >= 84:
            out.append((m, max(0, a)/n, b/n, x+(max(0, a)-a)/60, x+(b-a)/60))
    return out


def rank(t):
    """The place shown at the bottom right of the Mario Kart recording at the second t (read from the picture)."""
    r = 3
    for a, v in RANKS:
        if t >= a:
            r = v
    return r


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


def badge(f, x, y, n, c=Y, r=30):
    """A number on a disc."""
    f.d.ellipse((x-r, y-r, x+r, y+r), fill=c)
    f.text(x, y-2, str(n), round(r*1.25), BG)


def both(f, x, y, a, b, c, w=7, u=1.):
    """A line with a head at each end."""
    if u > 0:
        traced(f, [((x+a)/2, (y+b)/2), (a, b)], u, c, w, True)
        traced(f, [((x+a)/2, (y+b)/2), (x, y)], u, c, w, True)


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


def card(f, en, ko, meaning, u):
    """A definition over the dimmed picture."""
    if u <= 0:
        return
    keep = f.im.copy()
    part = f.im.crop((0, 150, 1920, 900))
    f.im.paste(Image.blend(part, Image.new("RGB", part.size, BG), .74), (0, 150))
    panel(f, (380, 290, 1540, 650), DEEP, Y, 5, 26)
    f.text(960, 356, en, 40, M)
    f.text(960, 458, ko, 96, Y)
    f.text(960, 576, meaning, 40, WHITE)
    blended(f, keep, u)


def named(f, i, start, end, en, ko, meaning, x=960, y=196, align="c"):
    """The card of a term during its cue; near the end it shrinks into a chip that stays."""
    card(f, en, ko, meaning, ramp(i, start+2, 10)*(1-ramp(i, end-18, 12)) if i < end else 0.)
    chip(f, x, y, f"{ko} ({en})   ·   {meaning}", 28, Y, align, ramp(i, end-12, 12), .8)


def notes(f, i, start, lines, x=COL, y=320, gap=74):
    """Lines of words in the note column: (words, size, colour)."""
    for q, (s, size, tone) in enumerate(lines):
        said(f, x, y+gap*q, s, size, tone, i, start+3*q)


def table(f, box, s, fast, mine=None, word=None, numbers=True):
    """Our drawing of a ranked list seen through a window: s is the row at the top edge, fast draws rows as streaks."""
    x0, y0, x1, y1 = box
    w, hgt, h = x1-x0, y1-y0, 58
    im = Image.new("RGB", (w, hgt), NIGHT)
    d = ImageDraw.Draw(im)
    first = int(floor(s))
    for j in range(first, first+hgt//h+2):
        y = round((j-s)*h)
        me = mine is not None and j == mine
        d.rounded_rectangle((6, y+4, w-6, y+h-4), radius=10, fill=tint(DEEP, Y, .3) if me else DEEP,
                            outline=Y if me else GRID, width=4 if me else 2)
        if fast and not me:
            d.line((24, y+h/2, w-24, y+h/2), fill=GRID, width=6)
            continue
        label = word if me and word else f"{j+1:,}" if numbers or j < 12 else "…"
        g = ink(label, 30, Y if me else WHITE if j < 12 else M)
        im.paste(g, (22, y+h//2-g.height//2), g)
        if not me:
            a = round(w*.44)
            d.rounded_rectangle((a, y+h/2-7, a+90+(j*37) % 110, y+h/2+7), radius=7, fill=GRID)
        d.rounded_rectangle((w-90, y+h/2-7, w-28, y+h/2+7), radius=7, fill=Y if me else GRID)
    f.im.paste(im, (x0, y0))
    frame_box(f, (x0-4, y0-4, x1+4, y1+4), GRID, 5, 14)


def kart(f, x, y, k=1., c=G):
    """A small kart from the side, with its driver. (x, y) is the ground under its middle."""
    r = 15*k
    f.d.rounded_rectangle((x-52*k, y-44*k, x+52*k, y-14*k), radius=round(12*k), fill=c)
    f.d.polygon([(x+52*k, y-40*k), (x+70*k, y-22*k), (x+52*k, y-16*k)], fill=c)
    f.d.ellipse((x-12*k, y-78*k, x+18*k, y-48*k), fill="#f1c9a0")
    f.d.pieslice((x-14*k, y-82*k, x+20*k, y-46*k), 180, 360, fill=tint(c, BG, .35))
    for a in (-32, 34):
        f.d.ellipse((x+a*k-r, y-2*r, x+a*k+r, y), fill=NIGHT, outline=FAINT, width=max(2, round(3*k)))


def stack(f, x0, x1, y0, y1, count, mine, above=FAINT, below=FAINT, tone=Y):
    """A column of count thin rows from the top; the row mine is the player. Returns the middle height of that row."""
    step = (y1-y0)/count
    for j in range(count):
        y = y0+step*j
        c = tone if j == mine else above if j < mine else below
        f.d.rounded_rectangle((x0, y+1, x1, y+step-2), radius=4, fill=c)
    y = y0+step*(mine+.5)
    f.d.polygon([(x0-34, y-13), (x0-10, y), (x0-34, y+13)], fill=tone)
    return y


def brace(f, x, y0, y1, c, side=1, u=1.):
    """A bracket beside a group of rows."""
    if u > 0 and y1-y0 > 8:
        traced(f, [(x, y0), (x+16*side, y0), (x+16*side, y1), (x, y1)], u, c, 6)


def starmark(f, x, y, r, c=Y):
    """A five-pointed star."""
    p = [(x+(r if n % 2 == 0 else r*.42)*sin(n*pi/5), y-(r if n % 2 == 0 else r*.42)*cos(n*pi/5)) for n in range(10)]
    f.d.polygon(p, fill=c)


def globe(f, x, y, r, c=BLUE):
    """A globe: a disc with a few lines of latitude and longitude."""
    f.d.ellipse((x-r, y-r, x+r, y+r), fill=tint(DEEP, c, .35), outline=c, width=5)
    f.d.ellipse((x-r*.45, y-r, x+r*.45, y+r), outline=c, width=3)
    f.d.line((x-r, y, x+r, y), fill=c, width=3)
    for q in (-.5, .5):
        w = r*(1-q*q)**.5
        f.d.line((x-w, y+r*q, x+w, y+r*q), fill=c, width=3)


# ---- 01 · a table of twelve rows -------------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    m, t, run = at("01", i)
    f = Frame("열두 줄짜리 표", tagged(KARTBY, run))
    src = grab(m, t)
    small = ramp(i, c[4], 16)
    if small < 1:
        shot(f, src)
        if k == 0:
            chip(f, 960, 212, "마리오 카트 8 디럭스   ·   2017   ·   닌텐도", 36, Y, "c", ramp(i, 6, 12), .8)
        if t < 164.6:
            a, b = on(BADGE)
            ring(f, a, b, 70, Y, 1 if k >= 1 else ramp(i, c[1]-20, 14), 6)
            if k == 1:
                chip(f, a, b-104, "1등", 40, Y, "c", ramp(i, c[1]+4, 10), .84)
        if LINE-.15 <= t < LINE+1.6:
            chip(f, 960, 800, "결승선", 44, WHITE, "c", 1., .8)
        if t >= BOARD+.2:
            frame_box(f, area(TABLE), Y if k == 2 else GRID, 5, 10)
            if k == 2:
                a, b = on((TABLE[0], 540))
                chip(f, a-18, b, "열두 줄", 44, Y, "r", ramp(i, c[2]+40, 10), .84)
            if k == 3:
                frame_box(f, area(ROW, grow=4), Y, 6, 8)
                a, b = on((ROW[0], 112))
                chip(f, a-18, b, "내 캐릭터", 40, Y, "r", ramp(i, c[3]+4, 10), .84)
                chip(f, a-18, b+150, "순위표", 54, WHITE, "r", ramp(i, c[3]+round(.55*(c[4]-c[3])), 10), .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    lb = (86, 170, 613, 655)
    shot(f, src, lb, TABLE)
    f.text(350, 690, "열두 줄", 36, M)
    stop = c[5]+round(.45*(c[6]-c[5]))
    def far(j):
        return 500*eased(clamp((j-(c[4]+24))/max(60, stop-(c[4]+24))))
    s = far(i)
    fast = abs(s-far(i-1)) > .45
    table(f, (680, 170, 1340, 866), s, fast, 506, "몇백만 번째" if k >= 5 else None, False)
    traced(f, [(626, 412), (668, 412)], ramp(i, c[4]+6, 12), Y, 7, True)
    # how long the list is: the handle of a scroll bar shrinks as the list grows, and slides down
    grown = eased(clamp((i-(c[4]+24))/70))
    f.d.rounded_rectangle((1362, 170, 1382, 866), radius=10, fill=GRID)
    size = mix(696, 16, grown)
    top = 170+(696-size)*.62*eased(clamp(s/500))
    f.d.rounded_rectangle((1362, top, 1382, top+size), radius=10, fill=Y)
    x = 1620
    if k == 4:
        said(f, x, 300, "열두 줄이 아니라", 40, M, i, c[4]+10)
        said(f, x, 380, "몇백만 줄", 70, Y, i, c[4]+30)
    elif k == 5:
        said(f, x, 300, "최선을 다한 기록", 40, WHITE, i, c[5]+4)
        said(f, x, 390, "몇백만 번째", 60, R, i, stop-10)
    elif k == 6:
        f.text(x, 300, "몇 등?", 56, FAINT)
        f.d.line((x-110, 302, x+110, 302), fill=R, width=6)
        traced(f, [(x, 350), (x, 440)], ramp(i, c[6]+10, 14), G, 8, True)
        said(f, x, 510, "앞선 사람 수", 60, G, i, c[6]+22)
    elif k == 7:
        f.text(x, 236, "왜 그럴까?", 44, Y)
        for q, word in enumerate(("주는 것", "뺏는 것", "뒤집는 법")):
            u = ramp(i, c[7]+round((.3+.2*q)*(n-c[7])), 12)
            if u <= 0:
                continue
            hold = f.im.copy()
            badge(f, 1480, 360+120*q, q+1, Y, 30)
            f.text(1536, 358+120*q, word, 50, WHITE, "l")
            blended(f, hold, u)
    chip(f, x, 846, "긴 표는 우리 그림   ·   가정", 24, M, "c", 1., .6)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 02 · a place gives a goal --------------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    m, t, run = at("02", i)
    f = Frame("순위가 만드는 목표", tagged(KARTBY, run))
    shot(f, grab(m, t), B2)
    r = rank(t)
    a, b = on(BADGE, B2)
    if k == 0:
        said(f, N2, 420, "같은 레이스의 앞부분", 40, WHITE, i, 6)
    if k >= 1:
        ring(f, a, b, 72, Y, ramp(i, c[1]+2, 14), 7)
        said(f, N2, 250, "지금 내 순위", 34, M, i, c[1]+8)
        said(f, N2, 350, f"{r}등", 110, G if r == 1 else Y, i, c[1]+8)
    if k >= 2:
        word = f"앞에 {r-1}명" if r > 1 else "앞에 아무도 없다"
        said(f, N2, 470, word, 46, WHITE, i, c[2]+round(.6*(c[3]-c[2])))
    if k in (4, 5):
        said(f, N2, 600, "숫자가 바뀔 때마다", 34, M, i, c[4]+4)
        said(f, N2, 660, "다음 목표", 54, Y, i, c[4]+4)
    if k == 5:
        word = {1: "목표를 이뤘다", 2: "맨 앞의 한 명"}.get(r, "바로 앞의 한 명")
        said(f, N2, 760, word, 42, WHITE, i, c[5]+4)
    if k >= 6:
        said(f, N2, 620, "순위표의 장점 ①", 38, G, i, c[6]+4)
        said(f, N2, 700, "더 올라갈 이유", 54, G, i, c[6]+4)
    return f.im


# ---- 03 · a record of one's own ------------------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    m, t, run = at("03", i)
    f = Frame("혼자서도 남는 기록", tagged(SONICBY, run))
    src = grab(m, t)
    small = ramp(i, c[4], 16)
    if small < 1:
        shot(f, src)
        if k == 1:
            chip(f, 960, 846, "소닉 더 헤지혹   ·   세가   ·   소닉 오리진스 수록판", 34, Y, "c", ramp(i, c[1]+4, 10), .82)
        if k >= 2:
            frame_box(f, area(HUD), Y, 6, 10)
            a, b = on((HUD[2], 156))
            word = "0:38에 골인" if k == 3 and t >= GOAL else "점수   ·   걸린 시간"
            chip(f, a+16, b, word, 36, Y, "l", ramp(i, c[2]+4, 10), .84)
        if t >= BONUS:
            frame_box(f, area(TALLY), G, 6, 10)
            chip(f, 960, 846, "시간 보너스   ·   TIME BONUS 10000", 38, G, "c", 1., .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    lb = (86, 170, 966, 665)
    shot(f, src, lb)
    frame_box(f, area(HUD, lb), Y, 5, 8)
    frame_box(f, area(TALLY, lb), G, 5, 8)
    f.text(526, 716, "걸린 시간 0:38   ·   시간 보너스 10000", 38, WHITE)
    f.text(526, 776, "혼자 한 기록 하나", 32, M)
    # rows of a drawn list; the other rows are bars only
    place = ramp(i, c[4]+40, 16)
    ranked = ramp(i, c[5]+10, 12)
    f.text(1420, 196, "기록을 나란히 세우면", 36, M)
    for q, w in enumerate((250, 330, 410, 500, 600)):
        y = 280+100*q
        mine = q == 2
        if mine and place <= 0:
            dashed(f, (1010, y-38, 1834, y+38), FAINT, 4)
            continue
        hold = f.im.copy() if mine and place < 1 else None
        panel(f, (1010, y-38, 1834, y+38), tint(DEEP, Y, .25) if mine else DEEP, Y if mine else GRID, 4, 14)
        f.d.rounded_rectangle((1130, y-10, 1130+w, y+10), radius=10, fill=Y if mine else FAINT)
        if mine:
            f.text(1130+w+24, y-2, "0:38   ·   내 기록", 32, Y, "l")
        if ranked > 0:
            again = f.im.copy()
            f.text(1066, y-2, str(q+1), 44, Y if mine else M)
            blended(f, again, ranked)
        if hold is not None:
            blended(f, hold, place)
    if k == 5:
        said(f, 1420, 800, "기록 하나   →   남과 견준 자리", 40, Y, i, c[5]+16)
    chip(f, 1420, 866, "다른 줄과 순위는 우리 그림   ·   예시", 24, M, "c", 1., .6)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 04 · the same conditions ------------------------------------------------------------------------------------------

def lx(x):
    return LBOX[0]+(x-STRIP[0])*LK


def s04(grab, i, n):
    c, k, v = cue("04", i)
    m, t, run = at("04", i)
    f = Frame("같은 조건에서 재기", OURS)
    shot(f, grab(m, t), LBOX, STRIP)
    for a, b in zip(STARTS, ENDS):
        f.text(lx(a), 616, "출발선", 28, WHITE)
        f.text(lx(b), 616, "도착선", 28, G)
        if k >= 3:
            both(f, lx(a)+52, 660, lx(b)-52, 660, Y, 6, ramp(i, c[3]+4, 14))
            said(f, (lx(a)+lx(b))/2, 696, "같은 거리", 32, Y, i, c[3]+10)
    if t >= GO and i >= spans("04")[0][1]:
        past = min(t, LEFT)-GO
        chip(f, 960, 172, f"같은 순간에 출발   ·   출발 뒤 {past:.1f}초", 26, WHITE, "c", 1., .7)
    for when, x, word, tone in ((RIGHT, ENDS[1], "3.8초", G), (LEFT, ENDS[0], "6.7초", M)):
        if t >= when:
            first = when == RIGHT
            badge(f, lx(x)+70, 252, 1 if first else 2, Y if first else FAINT, 30)
            f.text(lx(x)+70, 304, word, 28, tone)
            if k == 5:
                cross(f, lx(x)+70, 252, 30, R, 9)
    if k == 0:
        said(f, 960, 790, "기록을 나란히 세우려면   ·   조건 하나", 44, Y, i, 6)
    elif k == 1:
        said(f, 960, 790, "조건을 직접 맞춘 시연", 42, WHITE, i, c[1]+4)
    elif k == 2:
        said(f, 960, 790, "같은 순간에 출발", 50, Y, i, c[2]+4)
    elif k == 3:
        said(f, 960, 800, "같은 순간   ·   같은 거리", 46, WHITE, i, c[3]+20)
    elif k == 4:
        said(f, 960, 790, "먼저 닿은 쪽이 1등", 50, G, i, c[4]+round(.45*(c[5]-c[4])))
    elif k == 5:
        u = ramp(i, c[5]+6, 12)
        x = lx(1380)
        if u > 0:
            keep = f.im.copy()
            for y in range(430, 530, 22):
                f.d.line((x, y, x, y+12), fill=R, width=6)
            chip(f, x, 400, "출발선이 여기였다면?", 30, R, "c", 1., .84)
            blended(f, keep, u)
        said(f, 960, 790, "조건이 다르면   ·   이 순서는 뜻이 없다", 44, R, i, c[5]+round(.4*(c[6]-c[5])))
    named(f, i, c[6], n-1, "Leaderboard", "순위표", "같은 조건에서 잰 기록을 차례로 세운 표", 960, 790)
    return f.im


# ---- 05 · pairing similar players -------------------------------------------------------------------------------------

def pm(p):
    return PBOX[0]+p[0]*PK, PBOX[1]+p[1]*PK


def s05(grab, i, n):
    c, k, v = cue("05", i)
    m, t, run = at("05", i)
    f = Frame("비슷한 상대 붙이기", tagged(PUYOBY, run))
    src = grab(m, t)
    over = ramp(i, c[5], 16)
    pic(f, src, PBOX[0], PBOX[1], PBOX[2]-PBOX[0], PBOX[3]-PBOX[1])
    frame_box(f, PBOX, GRID, 5, 6)
    x = NX
    if k >= 1:
        f.text(x, 200, "왼쪽 판   ·   플레이어", 30, G)
        f.text(x, 244, "오른쪽 판   ·   컴퓨터", 30, R)
    if k == 0:
        said(f, x, 380, "순위표의 장점 ②", 46, G, i, 6)
        said(f, x, 456, "상대를 고를 때", 44, WHITE, i, 6)
    elif k == 1:
        notes(f, i, c[1]+4, (("뿌요뿌요 피버", 50, Y), ("컴퓨터 대전   ·   연습 코스", 32, M)), x, 380, 76)
    elif k == 2:
        notes(f, i, c[2]+4, (("왼쪽이 지울 때마다", 42, WHITE), ("오른쪽으로 방해 뿌요", 46, R)), x, 380, 76)
    elif k == 3:
        notes(f, i, c[3]+4, (("오른쪽 판", 36, M), ("꼭대기까지 찼다", 52, R), ("왼쪽 판   ·   거의 비었다", 36, G)), x, 360, 80)
        frame_box(f, tuple(round(q) for q in pm(RIGHTB[:2])+pm(RIGHTB[2:])), R, 6, 8)
        frame_box(f, tuple(round(q) for q in pm(LEFTB[:2])+pm(LEFTB[2:])), G, 6, 8)
    elif k == 4:
        notes(f, i, c[4]+4, (("한쪽으로 기운 판", 46, WHITE), ("양쪽 모두 금방 시들해진다", 38, R)), x, 380, 80)
    if k in (2, 3) and over <= 0:
        for when in CHAINS:                             # the word stays about 0.6 s; a ball of light reaches the tray in 0.5 s
            if 0 <= t-when < 1.7:
                a, b = pm((350, 815))
                if t-when < .6:
                    ring(f, a, b, 104, Y, 1, 6)
                u = clamp((t-when)/.5)
                x, y = pm((1180, 118))
                traced(f, bow((a+50, b-96), (x, y+22), 110), u, Y, 7, True)
                if u >= 1:
                    chip(f, x, y-32, "방해 뿌요 예고", 28, Y, "c", 1., .84)
    if over > 0:
        keep = f.im.copy()
        shade(f, (PBOX[0]+3, PBOX[1]+3, PBOX[2]-3, PBOX[3]-3), .9)
        gy = 600
        xs = [190+126*q for q in range(8)]
        for q, a in enumerate(xs):
            person(f, a, gy, .5, "stand", 1 if q % 2 == 0 else -1, G if q < 4 else BLUE)
            f.text(a, gy+38, f"{q+1}등", 30, M)
        for q in range(4):
            u = ramp(i, c[5]+20+14*q, 14)
            traced(f, bow((xs[2*q], gy-150), (xs[2*q+1], gy-150), 46), u, G, 7)
        u = ramp(i, c[5]+round(.6*(c[6]-c[5])), 14)
        if u > 0:
            hold = f.im.copy()
            pts = bow((xs[0], gy+70), (xs[7], gy+70), -90)
            for a, b in zip(pts[::2], pts[1::2]):
                f.d.line((*a, *b), fill=R, width=6)
            cross(f, (xs[0]+xs[7])/2, gy+162, 22, R, 8)
            f.text((xs[0]+xs[7])/2, gy+214, "차이가 큰 판", 32, R)
            blended(f, hold, u)
        f.text(633, 250, "순위가 비슷한 사람끼리", 44, G)
        chip(f, 633, 850, "사람과 순위는 우리 그림", 24, M, "c", 1., .6)
        blended(f, keep, over)
        if k == 5:
            notes(f, i, c[5]+4, (("온라인 게임", 40, M), ("비슷한 사람끼리", 48, G), ("붙여 준다", 48, G)), x, 380, 76)
    named(f, i, c[6], n-1, "Matchmaking", "매치메이킹", "실력이 비슷한 상대를 찾아 붙여 주는 일", x, 420)
    return f.im


# ---- 06 · three things at once -----------------------------------------------------------------------------------------

SKILL = {j for j in range(30) if j % 5 in (0, 2)}        # in the drawing: the ones of similar skill,
STABLE = {j for j in range(30) if j % 2 == 0}            # the ones with a stable connection,
ONLINE = {j for j in range(30) if j % 3 == 1}            # and the ones who are playing now
FEW = (3, 8, 14, 17, 25, 28)                             # a region with few players


def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("세 가지가 겹쳐야", MODEL)
    few = k == 5
    live = [j for j in range(30) if not few or j in FEW]
    if few:
        steps = [c[5]+round(q*(n-c[5])) for q in (.3, .5, .7)]
    else:
        steps = [c[1], c[2], c[3]]
    gone = [ramp(i, q+6, 14) for q in steps]
    tests = (SKILL, STABLE, ONLINE)
    passed = sum(1 for q in steps if i >= q+6)
    left = [j for j in live if all(j in tests[q] for q in range(passed))]
    person(f, 170, 590, .55, "think" if k == 0 else "stand", 1, Y, None, BROWN)
    f.text(170, 636, "나", 34, Y)
    for j in range(30):
        x, y = 360+140*(j % 6), 336+118*(j//6)
        if j not in live:
            f.d.ellipse((x-7, y-50, x+7, y-36), fill=GRID)
            continue
        fade = 0.
        for q in range(3):
            if j not in tests[q]:
                fade = max(fade, gone[q])
                break
        person(f, x, y, .4, "stand", 1, tint(G, DULL, fade))
        if fade > 0:
            shade(f, (x-40, y-110, x+40, y+6), .6*fade)
    x = 1500
    for q, word in enumerate(("비슷한 실력", "안정된 연결", "지금 접속 중")):
        y = 290+120*q
        lit = i >= steps[q]
        panel(f, (1240, y-44, 1790, y+44), tint(DEEP, Y, .22) if lit else DEEP, Y if lit else GRID, 4, 18)
        badge(f, 1292, y, q+1, Y if lit else FAINT, 26)
        f.text(1340, y-2, word, 40, WHITE if lit else FAINT, "l")
    f.text(x, 690, "사람이 적은 지역   ·   남은 사람" if few else "남은 사람", 34, M)
    f.text(x, 780, f"{len(left)}명", 90, R if len(left) == 0 else Y if passed == 3 else WHITE)
    if k == 0:
        said(f, 710, 190, "좋은 상대   ·   찾기 어렵다", 40, WHITE, i, 6)
    elif k == 4:
        said(f, 710, 190, "셋이 한꺼번에 맞는 사람은 많지 않다", 40, Y, i, c[4]+4)
    elif few:
        said(f, 710, 190, "사람이 적은 지역이라면", 40, Y, i, c[5]+4)
    chip(f, 1500, 866, "사람 수는 그림의 값", 24, M, "c", 1., .6)
    return f.im


# ---- 07 · how wide is close --------------------------------------------------------------------------------------------

OTHERS = (.07, .16, .25, .36, .70, .78, .87, .94)        # where the others stand on the drawn axis of skill


def s07(grab, i, n):
    c, k, v = cue("07", i)
    f = Frame("폭을 얼마나 넓힐까", MODEL)
    x0, x1, gy = 200, 1720, 610
    px = lambda u: x0+(x1-x0)*u
    wait, far, pick = 0., 0., None
    if k == 0:
        w = .1+.02*sin(i/9)
    elif k == 1:
        w = mix(.1, .06, ramp(i, c[1]+4, 20))
        wait = .92*clamp((i-c[1]-20)/max(1, c[2]-c[1]-30))
    elif k == 2:
        w = mix(.06, .46, ramp(i, c[2]+6, 22))
        wait = .06
        pick = .94 if i >= c[2]+30 else None
    elif k == 3:
        u = clamp((i-c[3]-10)/max(1, .7*(c[4]-c[3])))
        w = mix(.06, .17, u)
        wait = .5*u
        pick = .36 if w >= .165 else None
    elif k == 4:
        w = .26+.2*sin((i-c[4])/26)
        far = (w-.06)/.4
        wait = .92*(1-far)
    else:
        w = .17
        pick = .36
        wait = .3
    f.d.rounded_rectangle((px(.5-w), 300, px(.5+w), gy+8), radius=18, fill=tint(BG, Y, .16), outline=Y, width=4)
    f.line(x0, gy, x1, gy, GRID, 5)
    f.text(x0, gy+44, "실력 낮음", 28, M, "l")
    f.text(x1, gy+44, "실력 높음", 28, M, "r")
    for u in OTHERS:
        inside = abs(u-.5) <= w
        person(f, px(u), gy, .34, "stand", -1 if u > .5 else 1, G if inside else DULL)
    person(f, px(.5), gy, .46, "stand", 1, Y, None, BROWN)
    f.text(px(.5), gy+44, "나", 32, Y)
    both(f, px(.5-w)+8, 276, px(.5+w)-8, 276, Y, 5)
    f.text(px(.5), 240, "비슷하다고 보는 폭", 30, Y)
    if pick is not None:
        tone = R if pick > .9 else G
        traced(f, bow((px(.5), gy-150), (px(pick), gy-110), 70), 1, tone, 7, True)
        if pick > .9:
            chip(f, px(pick)+24, gy-262, "실력이 한참 다르다", 30, tone, "r", 1., .84)
        else:
            chip(f, px(pick), gy-238, "가까운 상대", 30, tone, "c", 1., .84)
    if k in (1, 2, 3, 4):
        clock(f, 250, 760, 54, wait, R if wait > .6 else G)
        f.text(250, 842, "기다린 시간", 28, M)
    if k == 0:
        said(f, 960, 760, "얼마나 가까워야   ·   비슷한 상대인가", 44, Y, i, 6)
    elif k == 1:
        said(f, 960, 760, "폭이 좁으면   ·   기다리기만 한다", 44, R, i, c[1]+round(.4*(c[2]-c[1])))
    elif k == 2:
        said(f, 960, 760, "폭이 넓으면   ·   금방 잡히지만 실력이 멀다", 42, R, i, c[2]+34)
    elif k == 3:
        said(f, 960, 750, "좁게 시작해서   ·   기다릴수록 넓힌다", 44, WHITE, i, c[3]+6)
        chip(f, 960, 826, "일반적인 매치메이킹 도구에 있는 방식", 26, M, "c", ramp(i, c[3]+20, 12), .6)
    elif k == 4:
        f.text(700, 730, "기다림", 32, M, "r")
        gauge(f, 720, 716, 500, 28, wait/.92, R)
        f.text(700, 790, "실력 차이", 32, M, "r")
        gauge(f, 720, 776, 500, 28, far, R)
        said(f, 960, 850, "딱 맞는 값은 없다", 44, Y, i, c[4]+10)
    else:
        said(f, 960, 760, "순위가 있어도   ·   좋은 상대가 저절로 오지는 않는다", 40, WHITE, i, c[5]+4)
    chip(f, 1700, 196, "눈금과 사람은 그림의 값", 24, M, "c", 1., .6)
    return f.im


# ---- 08 · anything but first ---------------------------------------------------------------------------------------------

def s08(grab, i, n):
    c, k, v = cue("08", i)
    m, t, run = at("08", i)
    f = Frame("1등이 아니면", tagged(KARTBY, run))
    src = grab(m, t)
    small = ramp(i, c[3], 16)
    if small < 1:
        shot(f, src)
        a, b = on(BADGE)
        if k == 0:
            chip(f, 960, 212, "순위표가 뺏는 것", 46, R, "c", ramp(i, 6, 12), .84)
        if k >= 1:
            ring(f, a, b, 72, Y, ramp(i, c[1]+2, 14), 7)
        if k == 1:
            chip(f, a, b-108, "지금 1등", 38, Y, "c", ramp(i, c[1]+round(.45*(c[2]-c[1])), 10), .84)
        if HIT-.15 <= t < HIT+.9:
            x, y = on((960, 650))
            ring(f, x, y, 96, R, 1, 7)
            chip(f, x, y-136, "등껍질에 맞는다", 38, R, "c", 1., .84)
        if t >= SLIP:
            chip(f, a, b-108, "2등", 46, R, "c", 1., .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    shot(f, src, TOP)
    a, b = on(BADGE, TOP)
    ring(f, a, b, 46, R, 1, 6)
    x = COL
    if k == 3:
        notes(f, i, c[3]+8, (("열두 명 가운데 둘째", 48, WHITE), ("그런데도 진 기분", 58, R)), x, 330, 96)
    elif k == 4:
        notes(f, i, c[4]+4, (("목표가 1등이라면", 46, WHITE), ("1등이 아닌 동안은", 46, R), ("계속 지는 중", 60, R)), x, 290, 90)
    elif k == 5:
        notes(f, i, c[5]+4, (("뒤의 열 명을", 46, WHITE), ("이기는 중이기도 하다", 54, G)), x, 330, 96)
    else:
        notes(f, i, c[6]+4, (("순위표에 적히는 것", 38, M), ("2등", 100, WHITE), ("뒤의 열 명은 보이지 않는다", 38, R)), x, 280, 120)
    gy = 810
    f.line(120, gy, 1800, gy, GRID, 5)
    for q in range(12):
        a = 1726-140*q
        tone = Y if q == 1 else (R if k >= 4 else FAINT) if q == 0 else (G if k == 5 else DULL if k == 6 else FAINT)
        kart(f, a, gy, .62, tone)
    f.text(1726, gy+40, "1등", 30, R if k >= 4 else M)
    f.text(1586, gy+40, "나   ·   2등", 30, Y)
    if k == 5:
        u = ramp(i, c[5]+10, 14)
        traced(f, [(130, gy-78), (130, gy-94), (1500, gy-94), (1500, gy-78)], u, G, 6)
        said(f, 815, gy+40, "뒤의 열 명", 34, G, i, c[5]+16)
    if k == 6:
        shade(f, (110, gy-70, 1510, gy+4), .5)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 09 · 400th, 10,000th --------------------------------------------------------------------------------------------

def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("400등, 10,000등", tagged(KARTBY, False))
    lb = (86, 170, 566, 611)
    shot(f, grab("kart", DONE), lb, TABLE)
    f.text(326, 646, "열두 줄", 34, M)
    def far(j):
        one = eased(clamp((j-c[1]-10)/max(30, .7*(c[2]-c[1]))))
        two = eased(clamp((j-c[2]-6)/max(20, .8*(c[3]-c[2]))))
        return 394*one+9600*two
    s = far(i)
    fast = abs(s-far(i-1)) > .45
    mine = 399 if i < c[2]+6 else 9999
    table(f, (640, 170, 1300, 866), s, fast, mine if k >= 1 else None, f"{mine+1:,}등   ·   나")
    traced(f, [(582, 390), (626, 390)], 1, FAINT, 7, True)
    x = 1586
    if k == 0:
        said(f, x, 300, "사람이 많아지면?", 48, Y, i, 6)
        said(f, 326, 730, "이 표가 길어진다면", 36, WHITE, i, 10)
    elif k == 1:
        said(f, x, 280, "힘껏 한 결과", 36, M, i, c[1]+4)
        said(f, x, 390, "400등", 110, WHITE, i, c[1]+round(.55*(c[2]-c[1])))
    elif k == 2:
        said(f, x, 280, "어쩌면", 36, M, i, c[2]+4)
        said(f, x, 390, "10,000등", 90, WHITE, i, c[2]+round(.6*(c[3]-c[2])))
    elif k == 3:
        f.text(x, 200, "맨 위부터 보여 준다", 34, M)
        traced(f, [(x, 240), (x, 640)], ramp(i, c[3]+6, max(20, round(.5*(c[4]-c[3])))), R, 9, True)
        said(f, x, 700, "내 줄은 한참 아래", 44, R, i, c[3]+round(.5*(c[4]-c[3])))
    elif k == 4:
        said(f, x, 280, "위에 있는 사람", 38, M, i, c[4]+4)
        said(f, x, 390, "9,999명", 96, R, i, c[4]+10)
        said(f, x, 500, "= 졌다는 숫자", 44, R, i, c[4]+round(.5*(c[5]-c[4])))
    else:
        down = ramp(i, c[6]+6, 40) if k == 6 else 0.
        face(f, x, 330, .62, 0., .7+.3*down, .6*down)
        if k == 5:
            said(f, x, 520, "성공했다는 느낌이", 36, WHITE, i, c[5]+6)
            said(f, x, 572, "들지 않는다", 44, R, i, c[5]+6)
        else:
            f.text(x-170, 560, "의욕", 34, M, "r")
            gauge(f, x-150, 546, 320, 28, 1-.8*down, G if down < .5 else R)
            said(f, x, 640, "애쓴 만큼 꺾인다", 44, R, i, c[6]+30)
    chip(f, x, 846, "긴 표와 숫자는 우리 그림   ·   예시", 24, M, "c", 1., .6)
    return f.im


# ---- 10 · counting from the other end -----------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("거꾸로 세기", MODEL)
    count, top, bottom = 40, 196, 866
    mine = 29
    if k == 6:
        mine = round(mix(29, 11, ramp(i, c[6]+10, max(30, n-c[6]-40))))
    up, down = mine, count-1-mine
    red = ramp(i, c[2], 12) if k >= 2 else 0.
    green = ramp(i, c[3], 12) if k >= 3 else 0.
    y = stack(f, 830, 1090, top, bottom, count, mine, tint(FAINT, R, red*(.45 if k >= 5 else 1)), tint(FAINT, G, green))
    f.text(770, y-2, "나", 36, Y, "r")
    lx0, rx0 = 440, 1480
    if k == 0:
        said(f, lx0, 400, "한 가지만 바꾼다", 48, Y, i, 6)
        said(f, rx0, 400, "줄 선 사람들", 36, M, i, 6)
    elif k == 1:
        u = ramp(i, c[1]+round(.45*(c[2]-c[1])), 16)
        if u < 1:
            traced(f, [(770, top+4), (770, y-40)], 1-u, R, 9, True)
        traced(f, [(1150, bottom-4), (1150, y+26)], u, G, 9, True)
        said(f, lx0, 360, "내 자리는 그대로", 44, WHITE, i, c[1]+4)
        said(f, lx0, 440, "세는 방향만 뒤집는다", 44, Y, i, c[1]+round(.45*(c[2]-c[1])))
    if k >= 2:
        brace(f, 800, top+2, y-16, tint(BG, R, .5 if k >= 5 else 1), -1, red)
        tone = tint(BG, R, .5) if k >= 5 else R
        said(f, lx0, 330, "위에서 세면", 36, M, i, c[2]+4)
        said(f, lx0, 400, "나를 이긴 사람", 50, tone, i, c[2]+4)
        said(f, lx0, 500, f"{up}명", 90, tone, i, c[2]+10)
    if k >= 3:
        brace(f, 1120, y+16, bottom-2, G, 1, green)
        said(f, rx0, 560, "아래에서 세면", 36, M, i, c[3]+4)
        said(f, rx0, 630, "내가 이긴 사람", 50, G, i, c[3]+4)
        said(f, rx0, 730, f"{down}명", 90 if k < 5 else 110, G, i, c[3]+10)
    if k == 4:
        said(f, rx0, 320, "기록은 그대로", 48, WHITE, i, c[4]+4)
    elif k == 5:
        said(f, rx0, 300, "클수록 좋다", 60, G, i, c[5]+4)
        traced(f, [(rx0+250, 480), (rx0+250, 240)], ramp(i, c[5]+10, 16), G, 10, True)
    elif k == 6:
        said(f, rx0, 300, "올라갈수록 커진다", 50, G, i, c[6]+4)
        said(f, rx0, 380, "쌓이는 숫자", 40, WHITE, i, c[6]+20)
    chip(f, 440, 846, "사람 수는 그림의 값", 24, M, "c", 1., .6)
    return f.im


# ---- 11 · Global Smash Power ------------------------------------------------------------------------------------------

EP, EK = (874, 170, 1834, 609), 1.2                      # the score panel, enlarged
SP = (86, 170, 846, 598)                                 # the whole screen beside it


def ep(q, grow=0):
    return (round(EP[0]+(q[0]-PANEL[0])*EK-grow), round(EP[1]+(q[1]-PANEL[1])*EK-grow),
            round(EP[0]+(q[2]-PANEL[0])*EK+grow), round(EP[1]+(q[3]-PANEL[1])*EK+grow))


def s11(grab, i, n):
    c, k, v = cue("11", i)
    m, t, run = at("11", i)
    f = Frame("세계 전투력", tagged(SMASHBY, run))
    src = grab(m, t)
    small = ramp(i, c[3], 16)
    if small < 1:
        shot(f, src)
        if k == 1:
            chip(f, 1240, 187, "슈퍼 스매시브라더스 얼티밋   ·   닌텐도", 34, Y, "c", ramp(i, c[1]+4, 10), .84)
        if k == 2:
            box = area(PANEL)
            frame_box(f, box, Y, 6, 10)
            said(f, 1721, 700, "Classic Mode", 32, Y, i, c[2]+4)
            said(f, 1721, 750, "캐릭터 선택", 34, Y, i, c[2]+4)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    shot(f, src, SP)
    frame_box(f, area(PANEL, SP), Y, 5, 8)
    f.text(466, 626, "가운데 줄과 아래 줄   ·   점수가 가장 높은 캐릭터, 전 캐릭터 합계로 읽힌다", 22, M)
    shot(f, src, EP, PANEL)
    shade(f, ep((PANEL[0], 812, PANEL[2], PANEL[3]), -4), .5)
    frame_box(f, ep(SCORE, 8), WHITE, 5, 10)
    second = ramp(i, c[3]+round(.5*(c[4]-c[3])), 12) if k == 3 else 1.
    if second > 0:
        hold = f.im.copy()
        frame_box(f, ep(POWER, 8), Y, 6, 10)
        blended(f, hold, second)
    if k == 3:
        said(f, 960, 700, "이 캐릭터의 최고 점수   1,015,370", 40, WHITE, i, c[3]+10)
        said(f, 960, 780, "그 아래에 숫자 하나 더   ·   GSP 9,084,218", 44, Y, i, c[3]+round(.5*(c[4]-c[3])))
    elif k == 4:
        f.text(960, 740, "GSP   =   세계 전투력", 54, Y)
    elif k == 5:
        said(f, 960, 690, "같은 모드를 한 전 세계 사람 가운데", 40, WHITE, i, c[5]+4)
        said(f, 960, 780, "내가 앞선 사람 수", 70, G, i, c[5]+round(.45*(c[6]-c[5])))
    else:
        said(f, 960, 690, "최고 점수 1,015,370   →   세계 전투력 9,084,218", 38, WHITE, i, c[6]+4)
        said(f, 960, 780, "900만 명쯤을 앞섰다", 68, G, i, c[6]+round(.4*(n-c[6])))
    if keep is not None:
        blended(f, keep, small)
    if k == 4:
        card(f, "Global Smash Power (GSP)", "세계 전투력", "같은 모드의 전 세계 플레이어 가운데 내가 앞선 사람 수",
             ramp(i, c[4]+2, 10)*(1-ramp(i, c[5]-16, 12)))
    return f.im


# ---- 12 · the number rises with the score ---------------------------------------------------------------------------------

S2 = (392, 156, 1528, 795)                               # a battle, with room under it for the enlarged strip
INSET = (480, 806, 1440, 890)


def s12(grab, i, n):
    c, k, v = cue("12", i)
    m, t, run = at("12", i)
    f = Frame("점수가 오르면", tagged(SMASHBY, run))
    src = grab(m, t)
    shot(f, src, S2)
    seen = t >= 33.8
    if seen:
        shot(f, src, INSET, BAR)
        frame_box(f, area(PILLS, S2, grow=6), Y, 4, 8)
        f.text(278, 832, "화면 위의 두 칸", 30, M)
        f.text(278, 870, "크게 본 것", 26, M)
        if t <= ZERO+.25:
            lines = ("점수 0", "세계 전투력 1")
        elif FIRST <= t <= 40.9:
            lines = ("점수 1,890", "세계 전투력 8,185")
        elif t >= SECOND:
            lines = ("점수 8,910", "세계 전투력 38,585")
        else:
            lines = ("오르는 중", "")
        f.text(1640, 830, lines[0], 30, WHITE)
        if lines[1]:
            f.text(1640, 870, lines[1], 30, Y)
    x, y = 960, 250
    if k == 0:
        chip(f, x, y, "대전 시작", 44, WHITE, "c", ramp(i, 6, 12), .84)
    elif k == 1 and seen:
        chip(f, x, y, "점수   ·   세계 전투력", 40, Y, "c", 1., .84)
    elif k == 2:
        chip(f, x, y, "점수 0   ·   세계 전투력 1", 42, Y, "c", ramp(i, c[2]+4, 10), .84)
    elif k == 3:
        if FIRST <= t <= 40.9:
            chip(f, x, y, "점수 1,890   ·   세계 전투력 8,185", 42, Y, "c", 1., .84)
        elif t > ZERO+.25:
            chip(f, x, y, "한 대 맞히자 오른다", 40, WHITE, "c", 1., .84)
    elif k == 4:
        if t >= SECOND:
            chip(f, x, y, "점수 8,910   ·   세계 전투력 38,585", 42, Y, "c", 1., .84)
        else:
            chip(f, x, y, "조금 뒤   ·   계속 오른다", 40, WHITE, "c", 1., .84)
    elif k == 5:
        chip(f, x, y, "세계 전투력 38,585", 42, Y, "c", 1., .84)
        chip(f, x, y+72, "3만 8천 명쯤을 앞질렀다", 44, G, "c", ramp(i, c[5]+10, 10), .84)
    else:
        chip(f, x, y, "순위표   ·   잘할수록 숫자가 작아진다", 38, M, "c", ramp(i, c[6]+4, 10), .84)
        chip(f, x, y+72, "세계 전투력   ·   잘할수록 숫자가 커진다", 40, G, "c", ramp(i, c[6]+round(.45*(n-c[6])), 10), .84)
    return f.im


# ---- 13 · what the number hides -----------------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    f = Frame("이 숫자가 감추는 것", MODEL)
    base = 850
    high = mix(260, 600, ramp(i, 10, max(30, c[1]-30))) if k == 0 else 600
    count = round(high/15)
    part = .45 if k == 0 else mix(.45, .55, ramp(i, c[1]+10, 30))
    mine = round(count*(1-part))
    y = stack(f, 190, 400, base-high, base, count, mine, FAINT, G)
    f.text(140, y-2, "나", 36, Y, "r")
    brace(f, 420, y+12, base-2, G, 1)
    f.text(470, (y+base)/2-24, "내가 앞선 사람", 34, G, "l")
    f.text(470, (y+base)/2+28, "보이는 것은 이 숫자뿐" if k >= 2 else "이 숫자가 커진다", 30, M if k >= 2 else WHITE, "l")
    x = 1250
    if k == 0:
        said(f, x, 400, "하는 사람이 많을수록", 50, WHITE, i, 6)
        said(f, x, 500, "숫자가 커진다", 72, G, i, round(.45*c[1]))
    elif k == 1:
        said(f, x, 400, "조금만 올라가도", 50, WHITE, i, c[1]+10)
        said(f, x, 500, "숫자가 크다", 72, G, i, c[1]+round(.45*(c[2]-c[1])))
    if k >= 2:
        f.text(x, 196, "감추는 것", 46, Y)
        cards = (("몇백만 번째", "라는 말", c[3]), ("세계 1등이", "누구인지", c[4]),
                 ("꼭대기까지", "얼마나 먼지", c[4]+round(.5*(c[5]-c[4]))))
        for q, (a, b, when) in enumerate(cards):
            cx = 900+350*q
            gone = ramp(i, when+4, 12) if i >= when else 0.
            panel(f, (cx-160, 240, cx+160, 470), DEEP, tint(GRID, R, gone), 4, 18)
            f.text(cx, 292, a, 38, WHITE)
            f.text(cx, 342, b, 30, M)
            if q == 0:
                f.text(cx, 418, "#?,???,???", 34, FAINT)
            elif q == 1:
                starmark(f, cx, 416, 30, Y)
            else:
                traced(f, [(cx-40, 448), (cx-40, 388)], 1, FAINT, 7, True)
                f.text(cx+24, 418, "?", 44, FAINT)
            if gone > 0:
                hold = f.im.copy()
                cross(f, cx, 418, 30, R, 9)
                f.text(cx, 506, "적히지 않는다", 30, R)
                blended(f, hold, gone)
    if k >= 5:
        gy = 850
        u = ramp(i, c[5]+4, 14)
        hold = f.im.copy()
        f.line(760, gy, 1800, gy, GRID, 5)
        f.d.rounded_rectangle((800, 600, 832, gy), radius=8, fill=FAINT)
        f.d.rounded_rectangle((800, gy-34, 832, gy-22), radius=4, fill=Y)
        traced(f, [(864, gy-28), (864, 612)], 1, R, 7, True)
        f.text(900, 574, "꼭대기까지의 거리", 32, R, "l")
        away = ramp(i, c[6]+6, 24) if k == 6 else 0.
        person(f, 1150+60*away, gy, .7, between("think", "back", away), 1 if away < .5 else -1, tint(G, DULL, away), None, BROWN)
        if k == 5:
            said(f, 900, 628, "대부분에게 쓸모없다", 36, WHITE, i, c[5]+10, "l")
        else:
            chip(f, 1030, 628, "그만두고 싶다", 36, R, "c", ramp(i, c[6]+24, 12), .7)
        f.d.rounded_rectangle((1420, gy-150, 1452, gy), radius=8, fill=G)
        f.text(1480, 574, "앞선 사람 수", 32, G, "l")
        f.text(1480, 628, "이쪽만 보여 준다", 32, WHITE, "l")
        person(f, 1640, gy, .7, "stand", -1, G, None, BROWN)
        blended(f, hold, u)
    chip(f, 295, 874, "수와 길이는 그림의 값", 22, M, "c", 1., .6)
    return f.im


# ---- 14 · a record that does not belong ----------------------------------------------------------------------------------

def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("섞여 든 기록", MODEL)
    lp, rp = (110, 220, 900, 840), (1020, 220, 1810, 840)
    panel(f, lp, DEEP, GRID, 4, 22)
    panel(f, rp, DEEP, GRID, 4, 22)
    f.text(505, 266, "줄 세운 표", 40, WHITE)
    f.text(1415, 266, "사람 수로 세기", 40, WHITE)
    here = ramp(i, c[1]+10, 16) if k >= 1 else 0.
    top = ramp(i, c[2]+6, 20) if k >= 2 else 0.
    for q, w in enumerate((420, 380, 330, 290)):
        y = 400+84*q+84*top
        mine = q == 2
        f.text(170, y-2, str(q+1+(1 if top > .5 else 0)), 36, Y if mine else M)
        f.d.rounded_rectangle((230, y-14, 230+w, y+14), radius=12, fill=Y if mine else FAINT)
        if mine:
            f.text(230+w+20, y-2, "나", 32, Y, "l")
    if here > 0:
        hold = f.im.copy()
        x, y = (mix(660, 230, top), mix(196, 400, top)) if k <= 2 else (230, 400)
        f.d.rounded_rectangle((x, y-16, x+600, y+16), radius=14, fill=R)
        f.text(x+300, y-2, "말이 안 되는 기록", 26, BG)
        if top > .5:
            f.text(170, 398, "1", 36, R)
        blended(f, hold, here)
    if k == 2:
        said(f, 505, 790, "맨 위에 걸려 모두가 본다", 38, R, i, c[2]+26)
    # the column of players on the right
    out = ramp(i, c[3]+round(.3*(n-c[3])), 24) if k >= 3 else 0.
    y = stack(f, 1330, 1500, 380, 800, 28, 16, FAINT, G)
    f.text(1290, y-2, "나", 32, Y, "r")
    brace(f, 1520, y+12, 798, G, 1)
    f.text(1560, (y+800)/2, "내가 앞선 사람", 30, G, "l")
    if k >= 3:
        hold = f.im.copy()
        x = 1330+260*out
        f.d.rounded_rectangle((x, 344, x+170, 368), radius=8, fill=R)
        if out > .5:
            cross(f, x+85, 356, 22, WHITE, 7)
        blended(f, hold, ramp(i, c[3]+6, 12)*(1-.6*out))
        said(f, 1415, 316, "그런 기록은 빼고 센다", 34, G, i, c[3]+round(.3*(n-c[3]))+10)
        said(f, 1560, (y+800)/2+48, "숫자는 그대로", 30, WHITE, i, c[3]+round(.5*(n-c[3])), "l")
    if k == 0:
        said(f, 960, 180, "덤 하나", 34, Y, i, 6)
    chip(f, 960, 868, "실제 게임이 기록을 어떻게 걸러 내는지는 확인하지 못함", 24, M, "c", 1., .6)
    return f.im


# ---- 15 · a place for the top --------------------------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    f = Frame("위쪽을 위한 자리", MODEL)
    top, bottom, cut = 210, 840, 300
    climb = ramp(i, c[1]+10, max(30, round(.6*(c[2]-c[1])))) if k >= 1 else 0.
    f.d.rounded_rectangle((196, top-6, 424, cut), radius=10, fill=tint(BG, Y, .22))
    mine = round(mix(9, 2, climb))
    stack(f, 210, 410, top, bottom, 42, mine, tint(FAINT, Y, .5), FAINT)
    f.d.line((150, cut, 470, cut), fill=Y, width=5)
    f.text(480, cut-2, "아주 높은 쪽", 30, Y, "l")
    f.text(310, 866, "세계 전투력", 26, M)
    room = ramp(i, c[1]+round(.6*(c[2]-c[1])), 14) if k >= 1 else 0.
    if k == 0:
        said(f, 1240, 420, "위쪽 사람들을 위한 자리", 50, WHITE, i, 6)
    if room > 0:
        hold = f.im.copy()
        panel(f, (700, 230, 1780, 520), tint(DEEP, Y, .12), Y, 5, 22)
        chip(f, 1240, 230, "VIP 매치 (Elite Smash)", 36, Y, "c", 1., .9)
        happy = k == 2
        person(f, 1040, 500, .62, "cheer" if happy else "ready", 1, Y, None, BROWN)
        person(f, 1440, 500, .62, "ready", -1, Y)
        if k >= 2:
            u = ramp(i, c[2]+6, 12)
            if u > 0:
                again = f.im.copy()
                starmark(f, 870, 340, 28, Y)
                f.text(870, 410, "뽑힌 사람", 38, Y)
                blended(f, again, u)
        blended(f, hold, room)
    if k >= 3:
        u = ramp(i, c[3]+6, 14)
        hold = f.im.copy()
        panel(f, (700, 590, 1780, 838), DEEP, GRID, 5, 22)
        chip(f, 1240, 590, "그 밖의 대전", 32, M, "c", 1., .9)
        person(f, 1040, 822, .62, "ready", 1, G, None, BROWN)
        person(f, 1440, 822, .62, "ready", -1, G)
        traced(f, bow((1080, 348), (1400, 348), 30), 1, Y, 6)
        f.text(1240, 292, "상위권끼리", 32, Y)
        blended(f, hold, u)
        w = ramp(i, c[3]+round(.5*(c[4]-c[3])), 14) if k == 3 else 1.
        if w > 0:
            hold = f.im.copy()
            for q in range(0, 8, 2):
                f.d.line((1560, 524+8*q, 1560, 532+8*q), fill=R, width=6)
            cross(f, 1560, 555, 18, R, 8)
            f.text(1590, 553, "만나지 않는다", 28, R, "l")
            blended(f, hold, w)
    if k == 4:
        said(f, 440, 600, "줄 세우지 않아도", 34, WHITE, i, c[4]+4, "l")
        said(f, 440, 660, "위쪽의 보람", 44, Y, i, c[4]+4, "l")
    chip(f, 960, 872, "선의 높이는 그림의 값   ·   실제 기준 수치는 확인하지 못함", 22, M, "c", 1., .6)
    return f.im


# ---- 16 · not perfect, but better -----------------------------------------------------------------------------------------

LINE1 = (1112, 686, 1912, 810)                           # the first row of the score panel
RB, RK = (360, 176, 1560, 362), 1.5


def s16(grab, i, n):
    c, k, v = cue("16", i)
    f = Frame("완벽하진 않지만", tagged(SMASHBY, False))
    shot(f, grab("smash", 12.), RB, LINE1)
    if k == 0:
        said(f, 960, 470, "이 방식도 완벽하지는 않다", 48, WHITE, i, 6)
    if k == 1:
        u = ramp(i, c[1]+6, 12)
        if u > 0:
            hold = f.im.copy()
            dashed(f, (1580, 272, 1834, 352), R, 4, 18)
            f.text(1707, 310, "전체 ?명", 40, R)
            f.text(1707, 386, "우리가 덧그림", 24, M)
            dashed(f, (360, 470, 1560, 530), FAINT, 4)
            cutx = 1000+160*sin(i/20)
            f.d.rounded_rectangle((364, 474, cutx, 526), radius=10, fill=G)
            f.text(1280 if cutx < 1100 else 1360, 498, "?", 44, R)
            f.text(660, 580, "내가 앞선 9,084,218명", 34, G)
            f.text(1300, 580, "나머지는 몇 명?", 34, R)
            blended(f, hold, u)
        said(f, 960, 720, "전체를 모르면   ·   내가 어디쯤인지 알기 어렵다", 42, WHITE, i, c[1]+round(.45*(c[2]-c[1])))
    if k >= 2:
        f.text(960, 420, "같은 기록", 36, Y)
        for q, (a, b, tone) in enumerate((("줄 세운 순위표", "위에서 세기   ·   진 숫자", R), ("앞선 사람 수", "아래에서 세기   ·   이긴 숫자", G))):
            x = 510+900*q
            traced(f, [(960+(-90 if q == 0 else 90), 446), (x, 486)], ramp(i, c[2]+4, 12), FAINT, 5, True)
            panel(f, (x-370, 500, x+370, 730), DEEP, tone if q == 1 or k == 2 else GRID, 5, 22)
            f.text(x, 560, a, 36, M)
            f.text(x, 650, b, 44, tone)
        tick(f, 1700, 540, 22, G, 9, ramp(i, c[2]+round(.4*(c[3]-c[2])), 12))
        if k == 2:
            said(f, 960, 810, "그래도 한결 낫다", 50, G, i, c[2]+round(.4*(c[3]-c[2])))
        else:
            said(f, 960, 810, "진 숫자가 아니라   ·   이긴 숫자로 돌려준다", 44, G, i, c[3]+6)
    return f.im


# ---- 17 · ask your own game ---------------------------------------------------------------------------------------------

def s17(grab, i, n):
    c, k, v = cue("17", i)
    f = Frame("내 게임에 묻기", DRAWN)
    asked = ("맨 위가 아닌 사람은 무엇을 보나", "클수록 좋게 뒤집을 수 있나", "누구와 견주게 할 것인가")
    for q in range(3):
        y = 300+160*q
        if i < c[q+1]:
            dashed(f, (100, y-60, 900, y+60), GRID, 4)
            f.text(162, y, str(q+1), 50, GRID)
            continue
        keep = f.im.copy()
        now = k == q+1 or (q == 2 and k == 4)
        panel(f, (100, y-60, 900, y+60), DEEP, Y if now else GRID, 4, 18)
        badge(f, 164, y, q+1, Y if now else M, 30)
        f.text(218, y-2, asked[q], 40, WHITE if now or k == 5 else M, "l")
        blended(f, keep, ramp(i, c[q+1]+2, 12))
    x = 1390
    if k == 0:
        said(f, x, 400, "내 게임에 기록을 넣는다면", 46, WHITE, i, 6)
        said(f, x, 500, "세 가지 질문", 66, Y, i, 6)
    elif k in (1, 5):
        for q in range(6):
            y = 220+84*q
            lit = q == 4 and k == 1
            f.d.rounded_rectangle((x-200, y, x+260, y+66), radius=12, fill=tint(DEEP, Y, .3) if lit else DEEP,
                                  outline=Y if lit or (q == 0 and k == 5) else GRID, width=4 if lit else 2)
            f.text(x-170, y+31, str(q+1) if q < 3 else "…", 32, WHITE if q == 0 else M, "l")
            f.d.rounded_rectangle((x-80, y+24, x+70+(q*41) % 110, y+42), radius=9, fill=GRID)
        if k == 1:
            person(f, x-310, 690, .7, "think", 1, Y, None, BROWN)
            said(f, x+30, 790, "이 줄에서는 무엇이 보이나?", 42, Y, i, c[1]+10)
        else:
            said(f, x+350, 420, "?", 160, Y, i, c[5]+6)
            said(f, x+30, 770, "당연해 보이는 순위표", 40, WHITE, i, c[5]+4)
            said(f, x+30, 840, "늘 정답은 아니다", 56, Y, i, c[5]+round(.4*(n-c[5])))
    elif k == 2:
        turn = ramp(i, c[2]+round(.45*(c[3]-c[2])), 20)
        f.text(x, 270, "숫자의 방향", 40, M)
        tone = tint(FAINT, G, turn)
        a = pi*(1-turn)                                # the arrow turns from pointing down to pointing up
        traced(f, [(x-150*sin(a), 510+150*cos(a)), (x+150*sin(a), 510-150*cos(a))], 1, tone, 16, True)
        f.text(x, 760, "클수록 좋다" if turn > .5 else "작을수록 좋다", 64, tone)
    else:
        for q, word in enumerate(("전 세계", "비슷한 사람", "어제의 나")):
            a = x-290+290*q
            lit = k == 4 and i >= c[4]+round((.05+.3*q)*(c[5]-c[4]))
            tone = (BLUE, G, Y)[q] if lit else FAINT
            if q == 0:
                globe(f, a, 440, 90, tone)
            elif q == 1:
                person(f, a-48, 540, .66, "stand", 1, tone)
                person(f, a+48, 540, .66, "stand", -1, tone)
            else:
                keep = f.im.copy()
                person(f, a-52, 540, .66, "stand", 1, tone)
                blended(f, keep, .45)
                person(f, a+40, 540, .66, "cheer" if lit else "stand", 1, tone, None, BROWN)
            f.text(a, 604, word, 40, WHITE if lit else FAINT)
        if k == 3:
            said(f, x, 750, "누구와 견줄 것인가", 54, Y, i, c[3]+6)
    return f.im


# ---- 18 · how many you are ahead of ------------------------------------------------------------------------------------------

def s18(grab, i, n):
    c, k, v = cue("18", i)
    m, t, run = at("18", i)
    f = Frame("몇 등 대신 앞선 사람 수", tagged(KARTBY, run))
    box = (86, 160, 966, 655)
    shot(f, grab(m, t), box)
    chip(f, 100, 186, "다시 보기", 26, Y, "l", 1., .7)
    x = 1400
    if k == 0:
        said(f, x, 380, "처음 질문으로", 50, WHITE, i, 6)
    else:
        said(f, x, 300, "왜 몇 등이 아니라", 46, Y, i, c[1]+4)
        said(f, x, 380, "앞선 사람 수를 보여 줄까?", 52, Y, i, c[1]+4)
    if k == 5:
        said(f, x, 500, "기록은 그대로", 48, WHITE, i, c[5]+4)
        said(f, x, 580, "다음 판을 누르고 싶어진다", 42, G, i, c[5]+round(.4*(n-c[5])))
    lines = (("순위는", "목표와 비슷한 상대를 준다", G), ("1등이 아닌 모두에게", "진 숫자를 건넨다", R),
             ("세는 방향을 뒤집으면", "같은 자리가 이긴 숫자", G))
    for q, (a, b, tone) in enumerate(lines):
        u = ramp(i, c[q+2]+4, 12)
        x0 = 86+588*q
        if u <= 0:
            dashed(f, (x0, 676, x0+564, 876), GRID, 4)
            continue
        keep = f.im.copy()
        panel(f, (x0, 676, x0+564, 876), DEEP, tone if k == q+2 else GRID, 4, 18)
        badge(f, x0+48, 724, q+1, tone, 26)
        f.text(x0+92, 722, a, 30, M, "l")
        f.text(x0+282, 812, b, 40, tone)
        blended(f, keep, u)
    return f.im


SCENES = {f"{k:02}": fn for k, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                 s16, s17, s18), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
