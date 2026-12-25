"""Shared drawing helpers for plates.py files written after the takeover (2026-12-24).

Finished episodes import this file, so only add to it. Changing how an existing helper draws
would change an already reviewed picture the next time that episode is rendered.
"""
from functools import wraps
from math import atan2, ceil, cos, floor, hypot, pi, sin

from PIL import Image, ImageDraw, ImageEnhance
from early import Frame, M, G, Y, R, GRID, BG, WHITE, ink

BLUE, CREAM, PURPLE, DEEP = "#97cdeb", "#efe7cf", "#c7a6f2", "#24352f"


# ---- time -------------------------------------------------------------------------------------

def clamp(u):
    return max(0., min(1., u))


def eased(u):
    u = clamp(u)
    return u*u*(3-2*u)


def ramp(i, start, frames):
    """0 before start, 1 after start+frames, smooth in between."""
    return eased((i-start)/frames)


def mix(a, b, u):
    return a+(b-a)*u


def pop(i, start, frames=12):
    """Size factor for something that appears: grows a little past 1, then settles."""
    u = clamp((i-start)/frames)
    return 0. if u <= 0 else 1+.16*sin(pi*u)*(1-u) if u >= .55 else u/.55*1.05


# ---- smooth edges -----------------------------------------------------------------------------

class Big:
    """A piece of a frame at ss times its size. Drawing there and shrinking it back gives smooth edges."""

    def __init__(self, f, x0, y0, x1, y1):
        self.x, self.y = max(0, floor(x0)-2), max(0, floor(y0)-2)
        self.w, self.h = min(1920, ceil(x1)+2)-self.x, min(1080, ceil(y1)+2)-self.y
        self.empty = self.w <= 0 or self.h <= 0
        if self.empty:
            return
        self.ss = 2 if self.w*self.h > 160000 else 3
        part = f.im.crop((self.x, self.y, self.x+self.w, self.y+self.h))
        self.im = part.resize((self.w*self.ss, self.h*self.ss), Image.Resampling.NEAREST)
        self.d = ImageDraw.Draw(self.im)

    def at(self, x, y):
        return (x-self.x)*self.ss, (y-self.y)*self.ss

    def back(self, f):
        f.im.paste(self.im.resize((self.w, self.h), Image.Resampling.BOX), (self.x, self.y))

    def line(self, x, y, a, b, c=GRID, w=5):
        self.d.line((x, y, a, b), fill=c, width=w)

    def dot(self, x, y, c=G, r=14, ring=False):
        self.d.ellipse((x-r, y-r, x+r, y+r), outline=c, fill=None if ring else c, width=6*self.ss)

    def text(self, x, y, s, size=39, color=WHITE, align='c'):
        glyph = ink(str(s), size, color)
        self.im.paste(glyph, (round(x-glyph.width*{'l': 0, 'c': .5, 'r': 1}[align]), round(y-glyph.height*.5)), glyph)


def smooth(left, top, right, bottom):
    """For fn(f, x, y, k, ...) whose drawing stays inside these limits, given in units of k."""
    def wrap(fn):
        @wraps(fn)
        def run(f, x, y, k=1., *a, **kw):
            if k <= 0:
                return None
            if isinstance(f, Big):
                return fn(f, x, y, k, *a, **kw)
            big = Big(f, x+left*k, y+top*k, x+right*k, y+bottom*k)
            if big.empty:
                return None
            fn(big, *big.at(x, y), k*big.ss, *a, **kw)
            big.back(f)
            return None
        return run
    return wrap


# ---- pictures ---------------------------------------------------------------------------------

def pic(f, img, x, y, w, h, crop=None):
    if crop:
        img = img.crop(crop)
    f.im.paste(img.resize((w, h), Image.Resampling.BILINEAR), (x, y))


def dimmed(img, u=.35):
    return ImageEnhance.Brightness(img).enhance(u)


def side(src, title, lines, by, sub="실제 플레이   ·   1배속", crop=None):
    """A wide recording at 1408x792 with a narrow note column on its right."""
    f = Frame("", "")
    pic(f, src, 0, 0, 1408, 792, crop)
    f.d.rectangle((1408, 0, 1920, 822), fill=BG)
    f.text(1664, 106, title, 42, Y)
    f.text(1664, 182, sub, 32, M)
    for j, line in enumerate(lines):
        f.text(1664, 351+j*77, line, 45, G if j == 0 else WHITE)
    f.text(960, 846, by, 34, M)
    return f


# ---- lines ------------------------------------------------------------------------------------

def traced(f, points, u, color, width=7, head=False):
    """Draw a polyline up to the fraction u of its length."""
    parts = [hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(points, points[1:])]
    left = clamp(u)*sum(parts)
    if left <= 0:
        return points[0]
    done = [points[0]]
    for (a, b), n in zip(zip(points, points[1:]), parts):
        k = min(1., left/n) if n else 1.
        done.append((a[0]+k*(b[0]-a[0]), a[1]+k*(b[1]-a[1])))
        left -= n
        if left <= 0:
            break
    edge = width+(30 if head else 2)
    big = Big(f, min(p[0] for p in done)-edge, min(p[1] for p in done)-edge,
              max(p[0] for p in done)+edge, max(p[1] for p in done)+edge)
    s = big.ss
    big.d.line([big.at(*p) for p in done], fill=color, width=round(width*s), joint="curve")
    for p in done:
        x, y = big.at(*p)
        big.d.ellipse((x-width*s/2, y-width*s/2, x+width*s/2, y+width*s/2), fill=color)
    if head and len(done) > 1:
        (x, y), (a, b) = done[-2:]
        if hypot(a-x, b-y) < 1 and len(done) > 2:
            x, y = done[-3]
        t = atan2(b-y, a-x)
        big.d.polygon([big.at(a+10*cos(t), b+10*sin(t))] +
                      [big.at(a-24*cos(t+q), b-24*sin(t+q)) for q in (-.55, .55)], fill=color)
    big.back(f)
    return done[-1]


def bow(a, b, lift, n=24):
    """Points of an arc from a to b that rises by lift in the middle."""
    return [(mix(a[0], b[0], k/n), mix(a[1], b[1], k/n)-4*lift*(k/n)*(1-k/n)) for k in range(n+1)]


def ring(f, x, y, r, color, u=1., width=7):
    if u > 0:
        big = Big(f, x-r, y-r, x+r, y+r)
        if big.empty:
            return
        a, b = big.at(x, y)
        big.d.arc((a-r*big.ss, b-r*big.ss, a+r*big.ss, b+r*big.ss), -90, -90+360*min(1., u), fill=color,
                  width=round(width*big.ss))
        big.back(f)


def frame_box(f, box, color, width=6, radius=12):
    f.d.rounded_rectangle(box, radius=radius, outline=color, width=width)


def dashed(f, box, color=GRID, width=4, step=26):
    """A dashed rectangle for something that is missing or not known yet."""
    x, y, a, b = box
    for x0 in range(round(x), round(a), step):
        for yy in (y, b):
            f.d.line((x0, yy, min(a, x0+step*.55), yy), fill=color, width=width)
    for y0 in range(round(y), round(b), step):
        for xx in (x, a):
            f.d.line((xx, y0, xx, min(b, y0+step*.55)), fill=color, width=width)


# ---- small objects, all drawn by us -------------------------------------------------------------

@smooth(-2, -1, 2, 2.6)
def heart(f, x, y, r, c=R):
    if r <= 0:
        return
    for d in (-1, 1):
        f.d.ellipse((x+d*r-r, y-r, x+d*r+r, y+r), fill=c)
    f.d.polygon([(x-1.99*r, y-.02*r), (x+1.99*r, y-.02*r), (x+1.97*r, y+.24*r), (x+1.70*r, y+.72*r), (x, y+2.55*r),
                 (x-1.70*r, y+.72*r), (x-1.97*r, y+.24*r)], fill=c)


def turned(points, x, y, k, angle):
    c, s = cos(angle)*k, sin(angle)*k
    return [(x+a*c-b*s, y+a*s+b*c) for a, b in points]


@smooth(-140, -140, 140, 140)
def blade(f, x, y, k=1., angle=.6, steel=CREAM, hilt=Y):
    """A sword, point up when the angle is zero."""
    if k <= 0:
        return
    t = lambda p: turned(p, x, y, k, angle)
    f.d.polygon(t([(-15, 34), (-15, -98), (0, -130), (15, -98), (15, 34)]), fill=steel)
    f.d.line(t([(0, -112), (0, 30)]), fill="#a9a488", width=max(1, round(5*k)))
    f.d.polygon(t([(-46, 34), (46, 34), (40, 50), (-40, 50)]), fill=hilt)
    f.d.polygon(t([(-9, 50), (9, 50), (9, 104), (-9, 104)]), fill="#8e7243")
    a, b = t([(0, 112)])[0]
    f.dot(a, b, hilt, max(3, round(13*k)))


@smooth(-96, -114, 96, 120)
def shield(f, x, y, k=1., c=G):
    p = [(0, -110), (92, -78), (84, 26), (0, 116), (-84, 26), (-92, -78)]
    f.d.polygon(turned(p, x, y, k, 0), fill=c)
    f.d.polygon(turned(p, x, y, k*.82, 0), fill=DEEP)
    f.d.line(turned([(-38, 4), (-8, 38), (44, -34)], x, y, k, 0), fill=c, width=max(3, round(16*k)), joint="curve")


@smooth(-78, -118, 78, 92)
def foe(f, x, y, k=1., c=R, step=0.):
    """A horned imp. step moves its feet."""
    if k <= 0:
        return
    d = f.d
    for s in (-1, 1):
        d.polygon(turned([(s*30, -58), (s*62, -112), (s*66, -40)], x, y, k, 0), fill=CREAM)
        d.ellipse((x+k*(s*30-20), y+k*(56-10*max(0, s*sin(step))), x+k*(s*30+20), y+k*(84-10*max(0, s*sin(step)))), fill=c)
    d.ellipse((x-72*k, y-76*k, x+72*k, y+70*k), fill=c)
    for s in (-1, 1):
        d.polygon(turned([(s*10, -22), (s*50, -38), (s*42, 4), (s*14, 6)], x, y, k, 0), fill=BG)
        d.ellipse((x+k*(s*27-8), y-16*k, x+k*(s*27+8), y), fill=Y)
    d.line(turned([(-26, 34), (-10, 24), (6, 36), (24, 26)], x, y, k, 0), fill=BG, width=max(2, round(7*k)), joint="curve")


def pointer(f, x, y, k=1., press=0.):
    """A mouse pointer; press draws the click ring."""
    if press > 0:
        ring(f, x, y, round(18+34*clamp(press)), WHITE, 1., 5)
    arrowhead(f, x, y, k)


@smooth(-2, -2, 60, 92)
def arrowhead(f, x, y, k=1.):
    f.d.polygon(turned([(0, 0), (0, 74), (18, 58), (31, 88), (46, 81), (33, 52), (56, 50)], x, y, k, 0),
                fill=WHITE, outline=BG, width=max(1, round(3*k)))


@smooth(-64, -132, 64, 80)
def lock(f, x, y, k=1., c=M, opened=0.):
    d = f.d
    lift = 34*k*clamp(opened)
    d.arc((x-38*k, y-92*k-lift, x+38*k, y-12*k-lift), 180, 360, fill=c, width=max(3, round(14*k)))
    for s in (-1, 1):
        if s < 0 or opened <= 0:
            d.line((x+s*31*k, y-54*k-lift, x+s*31*k, y-8*k), fill=c, width=max(3, round(14*k)))
    d.rounded_rectangle((x-60*k, y-18*k, x+60*k, y+76*k), radius=max(2, round(12*k)), fill=c)
    f.dot(x, y+20*k, BG, max(3, round(12*k)))
    d.line((x, y+20*k, x, y+48*k), fill=BG, width=max(2, round(9*k)))


@smooth(-104, -108, 104, 102)
def envelope(f, x, y, k=1., mark=None):
    """An opened letter: the flap is up and the sheet sticks out."""
    p = lambda *v: [(x+k*a, y+k*b) for a, b in v]
    f.d.polygon(p((-100, -30), (0, -104), (100, -30)), fill="#cbbf9d", outline=BG)
    f.d.rectangle(p((-76, -84), (76, 20)), fill=WHITE, outline=BG, width=3)
    if mark is None:
        for j in range(3):
            f.d.line(p((-54, -62+j*22), (54 if j < 2 else 8, -62+j*22)), fill="#8d9a92", width=max(2, round(5*k)))
    f.d.polygon(p((-100, -30), (0, 36), (100, -30), (100, 98), (-100, 98)), fill=CREAM, outline=BG)
    f.d.line(p((-100, 98), (-22, 22)), fill="#8e7243", width=max(2, round(4*k)))
    f.d.line(p((100, 98), (22, 22)), fill="#8e7243", width=max(2, round(4*k)))
    if mark is not None:
        f.text(x, y-44*k, mark, max(24, round(66*k)), "#1d5f52")


@smooth(-84, -34, 92, 38)
def key(f, x, y, k=1., c=Y):
    r = round(30*k)
    if r <= 0:
        return
    f.dot(x-50*k, y, c, r, True)
    f.line(x-20*k, y, x+84*k, y, c, max(4, round(12*k)))
    for a in (54, 80):
        f.line(x+a*k, y, x+a*k, y+32*k, c, max(4, round(12*k)))


@smooth(-1.42, -1.5, 1.42, .66)
def dial(f, cx, cy, r, value, color=Y, top=9, shown=True, mark=None, hide=None):
    """Half-circle gauge from 0 to top. mark=(value, label, colour) adds a target; hide=(a, b) shades a part."""
    d = f.d
    box = (cx-r, cy-r, cx+r, cy+r)
    w = max(10, round(r*.17))
    deg = lambda v: 180+180*v/top
    d.arc(box, 180, 360, fill=GRID, width=w)
    if value > 0:
        d.arc(box, 180, deg(value), fill=color, width=w)
    if hide:
        d.arc(box, deg(hide[0]), deg(hide[1]), fill=DEEP, width=w)
    at = lambda v, k: (cx-r*k*cos(pi*v/top), cy-r*k*sin(pi*v/top))
    for n in range(top+1):
        d.line((*at(n, .80), *at(n, .73)), fill=M, width=max(2, round(r*.014)))
    if mark:
        v, text, c = mark
        d.line((*at(v, .74), *at(v, 1.10)), fill=c, width=max(4, round(r*.03)))
        x, y = at(v, 1.26)
        f.text(x, y, text, max(30, round(r*.22)), c)
    d.line((cx, cy, *at(value, .68)), fill=WHITE, width=max(5, round(r*.045)))
    f.dot(cx, cy, WHITE, max(8, round(r*.075)))
    if shown:
        f.text(cx, cy+r*.33, f"{value:.1f}", max(40, round(r*.36)), color)


@smooth(-220, -110, 220, 304)
def pot(f, x, y, k=1., level=.5, beat=0):
    """A horned cauldron over a fire. (x, y) is the centre of the rim, level 0..1 is how full it is."""
    d = f.d
    for j, (dx, h) in enumerate(((-96, 62), (-46, 92), (8, 74), (58, 96), (104, 60))):
        h += 12*sin(beat/7+j*1.9)
        d.polygon([(x+k*(dx-30), y+k*300), (x+k*(dx-12), y+k*(300-h*.55)), (x+k*dx, y+k*(300-h)),
                   (x+k*(dx+12), y+k*(300-h*.5)), (x+k*(dx+30), y+k*300)], fill=(R, Y)[j % 2])
    for s in (-1, 1):
        d.polygon(turned([(s*120, 14), (s*206, -34), (s*214, -104), (s*166, -58), (s*112, -26)], x, y, k, 0), fill=CREAM)
    d.ellipse((x-178*k, y-46*k, x+178*k, y+262*k), fill=DEEP, outline=G, width=max(4, round(7*k)))
    for s in (-1, 1):
        d.polygon(turned([(s*26, 96), (s*98, 66), (s*86, 128), (s*38, 134)], x, y, k, 0), fill=Y)
        d.ellipse((x+k*(s*62-12), y+88*k, x+k*(s*62+12), y+122*k), fill=BG)
    d.line(turned([(-70, 178), (-42, 162), (-20, 184), (0, 164), (22, 184), (44, 162), (70, 178)], x, y, k, 0),
           fill=Y, width=max(3, round(8*k)), joint="curve")
    d.ellipse((x-158*k, y-40*k, x+158*k, y+40*k), fill=BG, outline=G, width=max(4, round(8*k)))
    if level > 0:
        u = .45+.5*clamp(level)
        d.ellipse((x-150*k*u, y-32*k*u, x+150*k*u, y+32*k*u), fill=R)
        d.ellipse((x-110*k*u, y-25*k*u, x+20*k*u, y-2*k*u), fill="#ffb3a6")


@smooth(-172, -254, 172, 214)
def portal(f, x, y, k=1., opened=0., number="5", lit=G):
    """An arched door with a number on it. opened slides the two leaves apart."""
    d = f.d
    u = clamp(opened)
    d.pieslice((x-168*k, y-250*k, x+168*k, y+86*k), 180, 360, fill="#b9a478")
    d.rectangle((x-168*k, y-82*k, x+168*k, y+210*k), fill="#b9a478")
    d.pieslice((x-132*k, y-214*k, x+132*k, y+50*k), 180, 360, fill=Y if u > 0 else BG)
    d.rectangle((x-132*k, y-82*k, x+132*k, y+210*k), fill=Y if u > 0 else BG)
    if u > 0:
        f.text(x, y+20*k, "?", max(40, round(170*k)), BG)
    for s in (-1, 1):
        a, b = sorted((x+s*132*k, x+s*132*k*u))
        if b-a > 2:
            d.rectangle((a, y-82*k, b, y+210*k), fill="#3a5149", outline=BG, width=3)
            n = 14
            top = [(mix(a, b, j/n), y-82*k-((max(0., 1-((mix(a, b, j/n)-x)/(132*k))**2))**.5)*132*k) for j in range(n+1)]
            d.polygon(top+[(b, y-82*k), (a, y-82*k)], fill="#3a5149")
    if u < .5:
        r = 84*k*(1-1.2*u)
        d.ellipse((x-r, y-r, x+r, y+r), fill=DEEP, outline=lit, width=max(3, round(8*k)))
        if r > 30:
            f.text(x, y, number, max(30, round(96*k*(1-1.2*u))), lit)


# ---- people and props, all drawn by us ------------------------------------------------------------

SKIN, HAIR, CLOTH, SHOE = "#f2c9a0", "#4a3428", "#3f5f56", "#e6ece4"
# Joint angles in degrees, 0 = straight down, positive = towards the side the person faces.
# (front thigh, front shin, back thigh, back shin, front arm, front forearm, back arm, back forearm, lean)
POSES = {
    "stand": (6, 2, -6, -2, 8, 16, -8, 4, 0),
    "ready": (24, -12, -20, -34, 34, 84, 18, 74, 6),
    "point": (6, 2, -6, -2, 84, 92, -10, 4, 0),
    "cheer": (10, 2, -10, -4, 158, 172, -158, -172, 0),
    "think": (6, 2, -6, -2, 30, 150, -8, 20, 0),
    "duck": (70, -34, 40, -58, 30, 96, 10, 80, 20),
    "strike": (34, 6, -30, -40, 98, 88, -40, -10, 14),
    "fall": (40, 8, -28, -60, 150, 130, -130, -150, -16),
    "back": (-10, -20, 22, 4, 60, 110, 40, 100, -14),
}


def gait(phase, reach=30., lean=5.):
    """Pose of a walking or running person. phase is in turns; reach 30 walks, 48 runs."""
    a, b = sin(2*pi*phase), cos(2*pi*phase)
    return (reach*a, reach*a-max(0., b)*reach*1.35, -reach*a, -reach*a-max(0., -b)*reach*1.35,
            -reach*.9*a, -reach*.9*a+26, reach*.9*a, reach*.9*a+26, lean)


def between(a, b, u):
    """Mix two poses given as names or tuples."""
    a, b = (POSES[p] if isinstance(p, str) else p for p in (a, b))
    return tuple(mix(p, q, eased(u)) for p, q in zip(a, b))


@smooth(-190, -300, 190, 24)
def person(f, x, y, k=1., pose="stand", face=1, tone=G, hold=None, hair=HAIR, tilt=0.):
    """A jointed flat figure about 262k high. (x, y) is the ground between the feet; tilt leans the whole body."""
    p = POSES[pose] if isinstance(pose, str) else pose
    d = f.d
    turn = tilt*pi/180

    def put(a, b):
        a, b = a*cos(turn)-b*sin(turn), a*sin(turn)+b*cos(turn)
        return x+face*a*k, y+b*k

    def step(o, angle, n):
        t = angle*pi/180
        return o[0]+n*sin(t), o[1]+n*cos(t)

    def limb(points, w, c):
        q = [put(*o) for o in points]
        w = max(2, round(w*k))
        d.line(q, fill=c, width=w, joint="curve")
        for a, b in q:
            d.ellipse((a-w/2, b-w/2, a+w/2, b+w/2), fill=c)

    def leg(hip, a, b, c):
        knee = step(hip, a, 56)
        foot = step(knee, b, 54)
        return [hip, knee, foot]

    legs = [leg((-4, 0), p[2], p[3], 0), leg((4, 0), p[0], p[1], 0)]
    drop = max(q[-1][1] for q in legs)+7
    legs = [[(a, b-drop) for a, b in q] for q in legs]
    lean = p[8]*pi/180
    neck = (86*sin(lean), -drop-86*cos(lean))
    chest = (72*sin(lean), -drop-72*cos(lean))

    def arm(side):
        a, b = (p[4], p[5]) if side else (p[6], p[7])
        elbow = step(chest, a, 42)
        return [chest, elbow, step(elbow, b, 38)]

    def limb_leg(q, c, shoe):
        limb(q, 21, c)
        a, b = q[-1]
        limb([(a-2, b), (a+15, b+1)], 15, shoe)

    arm_back, arm_front = arm(0), arm(1)
    limb(arm_back[:2], 17, "#3d8f80" if tone == G else CLOTH)
    limb(arm_back[1:], 14, "#d9ae86")
    limb_leg(legs[0], "#2f4841", "#b9c4bb")
    limb_leg(legs[1], CLOTH, SHOE)
    limb([(0, -drop), chest], 44, tone)
    limb([chest, neck], 17, SKIN)
    head = (neck[0]+6+10*sin(lean), neck[1]-30)
    a, b = put(*head)
    r = 29*k
    d.ellipse((a-r, b-r, a+r, b+r), fill=SKIN)
    # hair covers the back and the top of the head
    cap = [put(head[0]+31*cos(q*pi/180), head[1]-31*sin(q*pi/180)) for q in range(34, 236, 8)]
    d.polygon(cap+[put(head[0]-8, head[1]+2), put(head[0]-2, head[1]-12), put(head[0]+20, head[1]-15)], fill=hair)
    eye = put(head[0]+14, head[1]-3)
    e = max(1.5, 3.6*k)
    d.ellipse((eye[0]-e, eye[1]-e, eye[0]+e, eye[1]+e), fill="#2a1d16")
    limb(arm_front[:2], 18, tone if tone != G else "#58c4b1")
    limb(arm_front[1:], 15, SKIN)
    hand = put(*arm_front[-1])
    if hold == "sword":
        t = (p[5]-turn*180/pi)*pi/180
        out = (sin(t), cos(t))
        side = (out[1], -out[0])
        q = lambda along, across: (hand[0]+face*k*(out[0]*along+side[0]*across), hand[1]+k*(out[1]*along+side[1]*across))
        d.polygon([q(12, -6), q(96, -6), q(110, 0), q(96, 6), q(12, 6)], fill=CREAM)
        d.polygon([q(8, -19), q(15, -19), q(15, 19), q(8, 19)], fill=Y)
        d.line([q(-14, 0), q(10, 0)], fill="#8e7243", width=max(2, round(8*k)))
    elif hold == "potion":
        potion(f, hand[0], hand[1]+4*k, .42*k)


@smooth(-1.06, -1.06, 1.06, 1.06)
def coin(f, x, y, r, turn=0.):
    """A gold coin. turn 0 faces us, .5 is edge-on."""
    w = max(.12, abs(cos(pi*turn)))
    f.d.ellipse((x-r*w, y-r, x+r*w, y+r), fill="#c9962f")
    f.d.ellipse((x-r*.9*w, y-r*.9, x+r*.9*w, y+r*.9), fill=Y)
    f.d.ellipse((x-r*.66*w, y-r*.66, x+r*.66*w, y+r*.66), outline="#c9962f", width=max(1, round(r*.1)))
    f.d.rounded_rectangle((x-r*.13*w, y-r*.4, x+r*.13*w, y+r*.4), radius=max(1, round(r*.1*w)), fill="#c9962f")


@smooth(-62, -112, 62, 72)
def potion(f, x, y, k=1., c=PURPLE, level=.72):
    d = f.d
    d.rectangle((x-15*k, y-84*k, x+15*k, y-40*k), fill="#dfe9e6")
    d.ellipse((x-56*k, y-46*k, x+56*k, y+66*k), fill="#dfe9e6")
    if level > 0:
        top = y+58*k-104*k*clamp(level)
        big = [(x+48*k*cos(q*pi/30), y+10*k+48*k*sin(q*pi/30)) for q in range(60)]
        d.polygon([(a, max(b, top)) for a, b in big], fill=c)
    d.ellipse((x-34*k, y-22*k, x-16*k, y+8*k), fill=WHITE)
    d.rounded_rectangle((x-22*k, y-104*k, x+22*k, y-78*k), radius=max(1, round(6*k)), fill="#a7774c")


@smooth(-128, -196, 128, 92)
def chest(f, x, y, k=1., opened=0., lit=Y):
    """A treasure chest; the lid turns up as opened goes to 1."""
    d = f.d
    u = clamp(opened)
    lift = 92*u
    if u > 0:
        d.polygon([(x-104*k, y-12*k), (x+104*k, y-12*k), (x+96*k, y-(18+74*u)*k), (x-96*k, y-(18+74*u)*k)], fill="#2a1c12")
        d.ellipse((x-84*k, y-26*k, x+84*k, y+12*k), fill=lit)
    h = 74*(1-.45*u)
    top = y-12*k-lift*k
    d.pieslice((x-112*k, top-h*k, x+112*k, top+h*k), 180, 360, fill="#9a6338")
    d.arc((x-112*k, top-h*k, x+112*k, top+h*k), 180, 360, fill=Y, width=max(2, round(9*k)))
    d.line((x-112*k, top, x+112*k, top), fill=Y, width=max(2, round(9*k)))
    d.rounded_rectangle((x-112*k, y-10*k, x+112*k, y+86*k), radius=max(1, round(9*k)), fill="#7f4f2b")
    for q in (-78, 78):
        d.rectangle((x+(q-9)*k, y-10*k, x+(q+9)*k, y+86*k), fill=Y)
    d.rounded_rectangle((x-112*k, y-10*k, x+112*k, y+86*k), radius=max(1, round(9*k)), outline=Y, width=max(2, round(7*k)))
    d.rounded_rectangle((x-22*k, y-2*k, x+22*k, y+42*k), radius=max(1, round(6*k)), fill=CREAM)
    d.ellipse((x-7*k, y+8*k, x+7*k, y+22*k), fill=BG)
    d.line((x, y+16*k, x, y+32*k), fill=BG, width=max(2, round(6*k)))


@smooth(-1.06, -1.06, 1.06, 1.06)
def clock(f, x, y, r, u=0., c=R):
    """A clock face; the sector from 12 o'clock to u turns shows time that has been spent."""
    d = f.d
    d.ellipse((x-r, y-r, x+r, y+r), fill=DEEP, outline=WHITE, width=max(3, round(r*.09)))
    if u > 0:
        d.pieslice((x-r*.8, y-r*.8, x+r*.8, y+r*.8), -90, -90+360*min(.999, u), fill=c)
    for n in range(12):
        t = n*pi/6
        d.line((x+r*.82*sin(t), y-r*.82*cos(t), x+r*.7*sin(t), y-r*.7*cos(t)), fill=M, width=max(2, round(r*.05)))
    t = 2*pi*u
    d.line((x, y, x+r*.64*sin(t), y-r*.64*cos(t)), fill=WHITE, width=max(3, round(r*.08)))
    d.ellipse((x-r*.09, y-r*.09, x+r*.09, y+r*.09), fill=WHITE)


@smooth(-112, -168, 112, 8)
def house(f, x, y, k=1., roof=R):
    d = f.d
    d.rectangle((x-78*k, y-88*k, x+78*k, y), fill=CREAM)
    d.polygon([(x-108*k, y-84*k), (x, y-164*k), (x+108*k, y-84*k)], fill=roof)
    d.rounded_rectangle((x-20*k, y-56*k, x+20*k, y), radius=max(1, round(8*k)), fill="#8e6340")
    for s in (-1, 1):
        d.rectangle((x+s*48*k-15*k, y-66*k, x+s*48*k+15*k, y-36*k), fill="#7fb7c9", outline="#8e6340", width=max(1, round(4*k)))


@smooth(-54, -54, 54, 54)
def die(f, x, y, k=1., n=5, c=WHITE):
    d = f.d
    d.rounded_rectangle((x-50*k, y-50*k, x+50*k, y+50*k), radius=round(16*k), fill=c)
    spots = {1: "c", 2: "ai", 3: "aci", 4: "agdi", 5: "agdic", 6: "agdibh"}[n]
    at = {"a": (-26, -26), "b": (-26, 0), "g": (-26, 26), "c": (0, 0), "d": (26, -26), "h": (26, 0), "i": (26, 26)}
    for s in spots:
        a, b = at[s]
        d.ellipse((x+(a-9)*k, y+(b-9)*k, x+(a+9)*k, y+(b+9)*k), fill=BG)


@smooth(-92, -84, 92, 8)
def blob(f, x, y, k=1., squash=0., c="#bcc9d1", look=1):
    """A shiny lump of metal with two eyes, our own creature. squash widens and lowers it."""
    d = f.d
    w, h = 74*(1+.18*squash), 76*(1-.24*squash)
    dome = [(x+w*k*cos(pi*q/40), y-h*k*sin(pi*q/40)**.72) for q in range(41)]
    d.polygon(dome, fill="#7f909c")
    d.polygon([(x+(a-x)*.9-5*k, y-4*k+(b-y)*.9) for a, b in dome], fill=c)
    d.ellipse((x-46*k, y-(h-12)*k, x-14*k, y-(h-30)*k), fill=WHITE)
    for s in (-1, 1):
        a = x+(look*13+s*19)*k
        d.ellipse((a-8*k, y-44*k, a+8*k, y-20*k), fill=BG)


@smooth(-66, -40, 66, 40)
def puff(f, x, y, k=1., c=M):
    for a, b, r in ((-36, 8, 22), (-8, -8, 28), (26, 4, 24), (48, 14, 14)):
        f.d.ellipse((x+(a-r)*k, y+(b-r)*k, x+(a+r)*k, y+(b+r)*k), fill=c)


@smooth(-44, -64, 44, 64)
def bookmark(f, x, y, k=1., c=G):
    """The mark of a saved moment."""
    f.d.polygon([(x-38*k, y-58*k), (x+38*k, y-58*k), (x+38*k, y+58*k), (x, y+28*k), (x-38*k, y+58*k)], fill=c)
    f.d.ellipse((x-14*k, y-34*k, x+14*k, y-6*k), fill=BG)


def bricks(f, box, c="#8a5a44", mortar="#5d3b2d", h=34, w=74):
    """A brick wall that fills the box."""
    x0, y0, x1, y1 = (round(v) for v in box)
    f.d.rectangle((x0, y0, x1, y1), fill=c)
    for n, y in enumerate(range(y0, y1, h)):
        f.d.line((x0, y, x1, y), fill=mortar, width=4)
        for x in range(x0+(w//2 if n % 2 else 0), x1, w):
            f.d.line((x, y, x, min(y1, y+h)), fill=mortar, width=4)
    f.d.rectangle((x0, y0, x1, y1), outline=mortar, width=4)


def gauge(f, x, y, w, h, u, c, back=GRID):
    """A plain level bar from the left."""
    f.d.rounded_rectangle((x, y, x+w, y+h), radius=h//2, fill=back)
    if u > 0:
        f.d.rounded_rectangle((x, y, x+max(h, w*clamp(u)), y+h), radius=h//2, fill=c)


# ---- places and things seen from above ------------------------------------------------------------

@smooth(-72, -72, 72, 72)
def soldier(f, x, y, k=1., angle=0., c=G):
    """A soldier seen from above. angle 0 looks right, pi/2 looks down the screen."""
    d = f.d
    a, b = cos(angle), sin(angle)
    at = lambda p, q: (x+(p*a-q*b)*k, y+(p*b+q*a)*k)
    oval = lambda p, q, w, h: [at(p+w*cos(n*pi/14), q+h*sin(n*pi/14)) for n in range(28)]
    w = lambda n: max(2, round(n*k))
    d.line([at(6, 27), at(33, 15)], fill="#d9ae86", width=w(13))
    d.line([at(4, -27), at(48, 9)], fill="#d9ae86", width=w(13))
    d.line([at(14, 11), at(68, 11)], fill=M, width=w(8))
    d.line([at(16, 11), at(40, 11)], fill="#5b6a64", width=w(14))
    d.polygon(oval(-3, 0, 21, 38), fill=c)
    d.polygon(oval(-20, 0, 11, 21), fill="#3f5f56")
    d.polygon(oval(4, 0, 20, 19), fill="#26352f")
    d.polygon(oval(3, 0, 16, 15), fill="#4c635a")
    d.line([at(18, -9), at(21, 0), at(18, 9)], fill=CREAM, width=w(5))


@smooth(-112, -172, 112, 8)
def factory(f, x, y, k=1., c=G, build=1.):
    """A works with a saw-tooth roof. build below 1 shows it going up inside scaffolding."""
    d = f.d
    d.rectangle((x+54*k, y-166*k, x+82*k, y-80*k), fill="#7b8a84")
    d.rectangle((x+50*k, y-168*k, x+86*k, y-154*k), fill=c)
    d.rectangle((x-100*k, y-84*k, x+100*k, y), fill="#8c9a94")
    for n in range(3):
        a = x+(-100+66.7*n)*k
        d.polygon([(a, y-82*k), (a, y-126*k), (a+66.7*k, y-82*k)], fill=c)
    for n in range(3):
        a = x+(-86+44*n)*k
        d.rectangle((a, y-64*k, a+28*k, y-38*k), fill=Y)
    d.rectangle((x+46*k, y-58*k, x+86*k, y), fill="#3b4a44")
    for n in range(3):
        d.line((x+46*k, y-(14+15*n)*k, x+86*k, y-(14+15*n)*k), fill="#5b6a64", width=max(1, round(3*k)))
    if build < 1:
        top = y-168*k*clamp(build)
        d.rectangle((x-112*k, y-172*k, x+112*k, top), fill=BG)
        for n in range(5):
            a = x+(-104+52*n)*k
            d.line((a, y-150*k, a, y), fill=Y, width=max(2, round(4*k)))
        for n in range(4):
            b = y-(146-46*n)*k
            d.line((x-104*k, b, x+104*k, b), fill=Y, width=max(2, round(4*k)))


@smooth(-92, -240, 92, 8)
def tree(f, x, y, k=1., leaf="#2f6b58", trunk="#6b4f39"):
    d = f.d
    d.polygon([(x-13*k, y), (x-8*k, y-110*k), (x+8*k, y-110*k), (x+13*k, y)], fill=trunk)
    for a, b, r in ((-38, -104, 44), (38, -108, 46), (0, -150, 58), (-26, -178, 40), (28, -186, 38)):
        d.ellipse((x+(a-r)*k, y+(b-r)*k, x+(a+r)*k, y+(b+r)*k), fill=leaf)


@smooth(-150, -210, 150, 8)
def cave(f, x, y, k=1.):
    d = f.d
    d.polygon([(x-146*k, y), (x-128*k, y-96*k), (x-86*k, y-160*k), (x-20*k, y-204*k), (x+52*k, y-192*k),
               (x+112*k, y-138*k), (x+140*k, y-60*k), (x+146*k, y)], fill="#5e6c66")
    d.polygon([(x-128*k, y-96*k), (x-86*k, y-160*k), (x-20*k, y-204*k), (x-34*k, y-150*k), (x-92*k, y-88*k)], fill="#74827c")
    d.pieslice((x-74*k, y-124*k, x+74*k, y+124*k), 180, 360, fill="#060b09")


@smooth(-40, -64, 40, 40)
def wisp(f, x, y, k=1., c="#d8fff6"):
    """A drifting soul-like light."""
    d = f.d
    d.polygon([(x-22*k, y), (x-10*k, y-34*k), (x+4*k, y-58*k), (x+6*k, y-32*k), (x+22*k, y)], fill="#5fb9a8")
    d.ellipse((x-26*k, y-24*k, x+26*k, y+30*k), fill="#5fb9a8")
    d.ellipse((x-15*k, y-12*k, x+15*k, y+20*k), fill=c)


def bubble(f, box, tail, lines, size=46, color=WHITE, edge=M):
    """A speech or thought box with a pointed tail."""
    x0, y0, x1, y1 = box
    cx = max(x0+50, min(x1-50, tail[0]))
    side_y = y1 if tail[1] > y1 else y0
    f.d.polygon([(cx-24, side_y), (cx+24, side_y), tail], fill=edge)
    f.d.rounded_rectangle(box, radius=26, fill=DEEP, outline=edge, width=5)
    s = 1 if side_y == y1 else -1
    f.d.polygon([(cx-17, side_y-6*s), (cx+17, side_y-6*s), (mix(cx, tail[0], .74), mix(side_y, tail[1], .74))], fill=DEEP)
    for n, line in enumerate(lines):
        f.text((x0+x1)/2, (y0+y1)/2+(n-(len(lines)-1)/2)*size*1.45, line, size, color)


def panel(f, box, fill=DEEP, edge=GRID, width=5, radius=22):
    f.d.rounded_rectangle(box, radius=radius, fill=fill, outline=edge, width=width)


def cross(f, x, y, r, c=R, width=12):
    traced(f, [(x-r, y-r), (x+r, y+r)], 1, c, width)
    traced(f, [(x-r, y+r), (x+r, y-r)], 1, c, width)


def tick(f, x, y, r, c=G, width=12, u=1.):
    traced(f, [(x-r, y), (x-.25*r, y+.7*r), (x+r, y-.8*r)], u, c, width)


# ---- marks on full-screen recordings ----------------------------------------------------------------

def shade(f, box, u=.6, color=BG):
    """Blend a rectangle towards a colour so that words on a bright recording stay readable."""
    x0, y0, x1, y1 = max(0, round(box[0])), max(0, round(box[1])), min(1920, round(box[2])), min(1080, round(box[3]))
    if x1 > x0 and y1 > y0 and u > 0:
        part = f.im.crop((x0, y0, x1, y1))
        f.im.paste(Image.blend(part, Image.new("RGB", part.size, color), clamp(u)), (x0, y0))


def chip(f, x, y, s, size=40, color=WHITE, align="c", u=1., back=.78, edge=None):
    """A word on a dark plate, for use on top of footage. u fades it in."""
    if u <= 0:
        return None
    glyph = ink(str(s), size, color)
    w, h = glyph.width+40, round(size*1.62)
    left = round({"l": x, "c": x-w/2, "r": x-w}[align])
    box = (left, round(y-h/2), left+w, round(y-h/2)+h)
    keep = f.im.crop(box) if u < 1 else None
    shade(f, box, back)
    if edge:
        f.d.rectangle(box, outline=edge, width=4)
    f.im.paste(glyph, (left+20, round(y-glyph.height/2)), glyph)
    if keep is not None:
        f.im.paste(Image.blend(keep, f.im.crop(box), clamp(u)), box[:2])
    return box


def wide(src, title="", by="", sub="실제 플레이   ·   1배속"):
    """A recording that fills the picture. The words sit on a dark band that fades out downwards."""
    f = Frame("", "")
    f.im.paste(src if src.size == (1920, 1080) else src.resize((1920, 1080), Image.Resampling.BILINEAR), (0, 0))
    if title:
        band = Image.linear_gradient("L").resize((1920, 190)).point(lambda v: round((255-v)*.86))
        f.im.paste(Image.new("RGB", (1920, 190), BG), (0, 0), band)
        f.text(64, 62, title, 50, Y, "l")
        f.text(1856, 46, sub, 30, WHITE, "r")
        f.text(1856, 92, by, 28, M, "r")
    return f


# ---- things that fly or drive ------------------------------------------------------------------------

@smooth(-118, -92, 92, 92)
def glider(f, x, y, k=1., angle=0., tone=G, spread=.62, suit="#e5b34a"):
    """A person in a wingsuit flying to the right, seen from a little above. A positive angle tips the head down."""
    d = f.d
    t = lambda *p: turned([(a, b*spread) for a, b in p], x, y, k, angle)
    w = lambda n: max(2, round(n*k))
    dark = {G: "#3f9c8b", Y: "#b8924a", R: "#b9604f", WHITE: "#9fb0a8", M: "#6d8279"}.get(tone, "#5b6a64")
    d.polygon(t((34, -8), (30, -78), (8, -54), (-24, -12)), fill=dark)
    d.polygon(t((-18, -10), (-94, -40), (-76, 0), (-94, 40), (-18, 10)), fill=dark)
    d.polygon(t((36, 8), (30, 82), (6, 56), (-24, 12)), fill=tone)
    for s in (-1, 1):
        d.line(t((-20, s*8), (-58, s*22), (-96, s*40)), fill=suit, width=w(15), joint="curve")
        d.line(t((32, s*10), (40, s*44), (30, s*82)), fill=suit, width=w(13), joint="curve")
        a, b = t((30, s*84))[0]
        d.ellipse((a-7*k, b-6*k, a+7*k, b+6*k), fill="#2a3a34")
        a, b = t((-100, s*42))[0]
        d.ellipse((a-9*k, b-7*k, a+9*k, b+7*k), fill=SHOE)
    d.polygon(t((-30, -12), (6, -22), (40, -20), (46, 0), (40, 20), (6, 22), (-30, 12)), fill=suit)
    d.polygon(t((-10, -13), (24, -14), (24, 14), (-10, 13)), fill=R)
    a, b = turned([(60, -2)], x, y, k, angle)[0]
    d.ellipse((a-18*k, b-17*k, a+18*k, b+17*k), fill="#dfe8e4")
    d.polygon(turned([(64, -13), (78, -6), (78, 6), (66, 10)], x, y, k, angle), fill="#3a6f86")


@smooth(-200, -200, 200, 200)
def airplane(f, x, y, k=1., bank=0., c=G, spin=0.):
    """A small twin-engined aeroplane seen from behind. bank turns it clockwise, in radians."""
    d = f.d
    t = lambda *p: turned(p, x, y, k, bank)
    w = lambda n: max(2, round(n*k))
    d.polygon(t((-178, -8), (-32, 8), (32, 8), (178, -8), (176, 4), (32, 26), (-32, 26), (-176, 4)), fill="#dfe8e4")
    d.polygon(t((-178, -8), (-126, -2), (-126, 11), (-176, 4)), fill=c)
    d.polygon(t((178, -8), (126, -2), (126, 11), (176, 4)), fill=c)
    for s in (-1, 1):
        a, b = t((s*76, 6))[0]
        d.ellipse((a-40*k, b-40*k, a+40*k, b+40*k), outline="#5f7a72", width=w(3))
        q = spin+s*.8
        d.line((a-38*k*cos(q), b-38*k*sin(q), a+38*k*cos(q), b+38*k*sin(q)), fill="#8fa79f", width=w(5))
        d.ellipse((a-15*k, b-15*k, a+15*k, b+15*k), fill="#4c635a")
    a, b = t((0, 0))[0]
    d.ellipse((a-33*k, b-35*k, a+33*k, b+35*k), fill="#f3f6ed", outline="#9fb0a8", width=w(3))
    d.pieslice((a-25*k, b-31*k, a+25*k, b+20*k), 200+bank*180/pi, 340+bank*180/pi, fill="#4d8ba3")
    d.polygon(t((-66, -20), (66, -20), (62, -9), (-62, -9)), fill="#c9d6d0")
    d.polygon(t((-6, -16), (6, -16), (5, -92), (-5, -92)), fill=c)
    a, b = t((0, 8))[0]
    d.ellipse((a-9*k, b-9*k, a+9*k, b+9*k), fill="#5f7a72")


@smooth(-200, -200, 200, 200)
def starship(f, x, y, k=1., bank=0., c=G, burn=0.):
    """A small spaceship seen from behind; its wings are as wide as the aeroplane's."""
    d = f.d
    t = lambda *p: turned(p, x, y, k, bank)
    w = lambda n: max(2, round(n*k))
    d.polygon(t((-178, 40), (-58, -8), (58, -8), (178, 40), (166, 52), (52, 28), (-52, 28), (-166, 52)), fill="#7f918b")
    for s in (-1, 1):
        d.polygon(t((s*178, 40), (s*166, 52), (s*160, -18), (s*172, -22)), fill=c)
    d.polygon(t((-54, 6), (-34, -34), (34, -34), (54, 6), (36, 40), (-36, 40)), fill="#c9d6d0", outline="#6d8279")
    d.polygon(t((-17, -34), (17, -34), (9, -58), (-9, -58)), fill="#4d8ba3")
    for s in (-1, 1):
        a, b = t((s*22, 6))[0]
        r = (17+2.5*sin(burn))*k
        d.ellipse((a-22*k, b-22*k, a+22*k, b+22*k), fill="#2a3a34", outline="#6d8279", width=w(3))
        d.ellipse((a-r, b-r, a+r, b+r), fill=Y)
        d.ellipse((a-r*.5, b-r*.5, a+r*.5, b+r*.5), fill=WHITE)


@smooth(-132, -118, 150, 60)
def racer(f, x, y, k=1., wings=0., c=G, angle=0., big=False, roll=0.):
    """A racing car seen from the side, going right. (x, y) is the ground below its middle.
    wings 0..1 folds out a wing; big gives it large off-road wheels."""
    d = f.d
    r = 38 if big else 25
    lift = -r-6
    t = lambda *p: turned(p, x, y, k, angle)
    w = lambda n: max(2, round(n*k))
    d.polygon(t((-104, lift-4), (-112, lift-34), (-92, lift-36), (-60, lift-22), (72, lift-16), (116, lift-2),
                (112, lift+10), (-96, lift+10)), fill=c)
    d.polygon(t((-34, lift-22), (-18, lift-48), (18, lift-46), (48, lift-19)), fill="#4d8ba3")
    a, b = t((-2, lift-40))[0]
    d.ellipse((a-15*k, b-15*k, a+15*k, b+15*k), fill="#dfe8e4")
    d.line(t((-108, lift-34), (-108, lift-54)), fill="#5b6a64", width=w(7))
    d.line(t((-128, lift-54), (-86, lift-54)), fill=c, width=w(9))
    if wings > 0:
        u = eased(wings)
        d.polygon(t((30, lift-10), (-34, lift-10), (-34-52*u, lift-10+44*u), (-6-40*u, lift-10+48*u)), fill="#dfe8e4")
        d.polygon(t((22, lift-24), (-28, lift-24), (-28-40*u, lift-24-58*u), (-6-34*u, lift-24-62*u)), fill="#a9bab2")
    for s in (-66, 66):
        a, b = t((s, -r))[0]
        d.ellipse((a-r*k, b-r*k, a+r*k, b+r*k), fill="#1b2622", outline="#8fa79f", width=w(5))
        d.ellipse((a-r*.45*k, b-r*.45*k, a+r*.45*k, b+r*.45*k), fill="#8fa79f")
        for n in range(4 if big else 3):
            q = roll+n*pi/(4 if big else 3)
            d.line((a-r*.42*k*cos(q), b-r*.42*k*sin(q), a+r*.42*k*cos(q), b+r*.42*k*sin(q)), fill="#2a3a34", width=w(4))


@smooth(-12, -190, 112, 8)
def flag(f, x, y, k=1., c=R, wave=0., lit=True):
    """A goal flag on a pole. An unlit one is only a grey outline."""
    d = f.d
    d.line((x, y, x, y-178*k), fill=WHITE if lit else GRID, width=max(3, round(8*k)))
    top = [(x+k*(4+98*n/12), y+k*(-174+7*sin(wave+n*.6)*n/12)) for n in range(13)]
    low = [(a, b+62*k) for a, b in reversed(top)]
    if lit:
        d.polygon(top+low, fill=c)
    else:
        d.line(top+low+[top[0]], fill=GRID, width=max(2, round(4*k)))


@smooth(-90, -90, 90, 90)
def burst(f, x, y, k=1., c=R, turn=0.):
    """A star that marks an impact."""
    p = [(cos(turn+n*pi/9)*(84 if n % 2 else 44), sin(turn+n*pi/9)*(84 if n % 2 else 44)) for n in range(18)]
    f.d.polygon(turned(p, x, y, k, 0), fill=c)
    f.d.polygon(turned(p, x, y, k*.55, .2), fill=Y)


@smooth(-190, -230, 190, 40)
def splash(f, x, y, k=1., u=.5):
    """Water thrown up where something fell in; u runs from 0 to 1."""
    if u <= 0 or u >= 1:
        return
    d = f.d
    h = 4*u*(1-u)
    for n in range(-6, 7):
        a = x+n*(12+16*u)*k
        t = h*(150-abs(n)*13)*k
        r = (13-abs(n)*.8)*k*(1-.4*u)
        d.polygon([(a-r, y), (a+r, y), (a+n*5*u*k, y-t)], fill="#7fc4d8")
        d.ellipse((a+n*9*u*k-r*.6, y-t*1.18-r*.6, a+n*9*u*k+r*.6, y-t*1.18+r*.6), fill="#c9edf5")
    d.ellipse((x-(60+110*u)*k, y-14*k, x+(60+110*u)*k, y+18*k), outline="#c9edf5", width=max(2, round(6*k)))


# ---- animals, weather and mine tools -------------------------------------------------------------------

@smooth(-150, -170, 150, 10)
def dog(f, x, y, k=1., wag=0., face=1, coat="#e9d9b8", happy=0.):
    """A standing dog about 145k high. (x, y) is the ground under its middle; wag from -1 to 1 moves the tail."""
    d = f.d
    dark = "#b98f5f"
    p = lambda a, b: (x+face*a*k, y+b*k)
    w = lambda n: max(2, round(n*k))

    def oval(a, b, r, q, c):
        u, v = p(a, b)
        d.ellipse((u-r*k, v-q*k, u+r*k, v+q*k), fill=c)

    def stroke(points, n, c):
        q = [p(*o) for o in points]
        d.line(q, fill=c, width=w(n), joint="curve")
        for a, b in q:
            d.ellipse((a-n*k/2, b-n*k/2, a+n*k/2, b+n*k/2), fill=c)

    stroke([(-74, -78), (-98, -104), (-112-16*wag, -138)], 15, dark)
    for a in (-58, 38):
        stroke([(a, -48), (a+4, -8)], 17, dark)
    oval(-10, -72, 76, 34, coat)
    for a in (-42, 54):
        stroke([(a, -50), (a+3, -8)], 18, coat)
        oval(a+8, -6, 13, 7, "#f7efdc")
    stroke([(48, -84), (66, -108)], 40, coat)
    oval(74, -116, 35, 32, coat)
    oval(104, -106, 24, 16, "#f7efdc")
    oval(124, -112, 8, 6, "#2a1d16")
    d.polygon([p(50, -142), p(78, -146), p(60, -96), p(42, -102)], fill=dark)
    if happy > .5:
        q = [p(84+8*cos(t*pi/8), -122-7*sin(t*pi/8)) for t in range(9)]
        d.line(q, fill="#2a1d16", width=w(5), joint="curve")
        d.polygon([p(100, -96), p(114, -97), p(109, -80), p(102, -82)], fill="#e8788a")
    else:
        oval(86, -122, 5, 5, "#2a1d16")
    stroke([(50, -92), (72, -80)], 9, R)


@smooth(-1.1, -1.1, 1.1, 1.1)
def snowflake(f, x, y, r, c="#d7ecff", turn=0.):
    w = max(1, round(r*.11))
    for n in range(6):
        t = turn+n*pi/3
        f.d.line((x, y, x+r*cos(t), y+r*sin(t)), fill=c, width=w)
        a, b = x+.62*r*cos(t), y+.62*r*sin(t)
        for s in (-.8, .8):
            f.d.line((a, b, a+.32*r*cos(t+s), b+.32*r*sin(t+s)), fill=c, width=w)


@smooth(-74, -70, 74, 52)
def ore(f, x, y, k=1., c="#7fd6c4"):
    """A lump of rock with crystals in it."""
    d = f.d
    d.polygon(turned([(-70, 34), (-58, -18), (-26, -46), (22, -50), (58, -20), (70, 32), (30, 48), (-34, 48)], x, y, k, 0), fill="#5e6c66")
    d.polygon(turned([(-58, -18), (-26, -46), (22, -50), (8, -14), (-34, -4)], x, y, k, 0), fill="#7b8a84")
    for a, b, q in ((-24, 6, 1.), (22, -10, 1.15), (8, 26, .8)):
        d.polygon(turned([(a, b-24*q), (a+15*q, b-4*q), (a+7*q, b+16*q), (a-9*q, b+14*q), (a-14*q, b-6*q)], x, y, k, 0), fill=c)
        d.polygon(turned([(a, b-24*q), (a+15*q, b-4*q), (a, b)], x, y, k, 0), fill=WHITE)


@smooth(-150, -150, 150, 150)
def pickaxe(f, x, y, k=1., angle=0.):
    """A pickaxe held at (x, y); its head points up when the angle is zero."""
    t = lambda p: turned(p, x, y, k, angle)
    f.d.line(t([(0, 34), (0, -112)]), fill="#a7774c", width=max(3, round(13*k)))
    f.d.polygon(t([(-74, -84), (-40, -112), (0, -122), (40, -112), (74, -84), (38, -96), (0, -102), (-38, -96)]), fill="#c3ccd0")


@smooth(-1.3, -1.3, 1.3, 1.3)
def valve(f, x, y, r, turn=0., c=R):
    """A hand wheel; turn is in turns."""
    d = f.d
    w = max(3, round(r*.2))
    d.ellipse((x-r, y-r, x+r, y+r), outline=c, width=w)
    for n in range(5):
        t = 2*pi*(turn+n/5)
        d.line((x, y, x+(r-w/2)*cos(t), y+(r-w/2)*sin(t)), fill=c, width=max(2, round(r*.15)))
        a, b = x+r*1.02*cos(t), y+r*1.02*sin(t)
        d.ellipse((a-r*.17, b-r*.17, a+r*.17, b+r*.17), fill=c)
    d.ellipse((x-r*.24, y-r*.24, x+r*.24, y+r*.24), fill=CREAM)


@smooth(-48, -150, 48, 84)
def radio(f, x, y, k=1., c=Y):
    """A hand-held radio."""
    d = f.d
    d.line((x-22*k, y-60*k, x-22*k, y-142*k), fill=M, width=max(2, round(8*k)))
    d.rounded_rectangle((x-40*k, y-66*k, x+40*k, y+76*k), radius=max(2, round(12*k)), fill=c)
    d.rounded_rectangle((x-28*k, y-52*k, x+28*k, y-18*k), radius=max(1, round(5*k)), fill=BG)
    for n in range(4):
        d.line((x-26*k, y+(4+15*n)*k, x+26*k, y+(4+15*n)*k), fill="#8e7243", width=max(2, round(6*k)))


def plank_bridge(f, x0, x1, y, gap=None, fall=1., c="#8a6a4a", posts=True):
    """A wooden deck on posts. gap = (a, b) is missing; fall from 0 to 1 lets those planks drop."""
    for a in range(round(x0), round(x1)-20, 46):
        mid = a+23
        out = gap and gap[0] <= mid <= gap[1]
        drop = 0
        if out:
            late = .25*(mid-gap[0])/max(1, gap[1]-gap[0])
            u = clamp((fall-late)/.75)
            if u >= 1:
                continue
            drop = 330*u*u
        elif posts and (a-round(x0)) % 184 == 138:
            f.d.rectangle((mid-9, y+18, mid+9, y+150), fill="#6b4f39")
        f.d.rounded_rectangle((a+2, y+drop, a+44, y+26+drop), radius=5, fill=c)
        f.d.line((a+8, y+7+drop, a+38, y+7+drop), fill="#a98560", width=3)


# ---- light, tools and a shop (B09) ---------------------------------------------------------------------

def glow(f, x, y, r, color=Y, u=1.):
    """A soft round light behind something that shines."""
    if u <= 0 or r < 2:
        return
    x0, y0, x1, y1 = max(0, round(x-r)), max(0, round(y-r)), min(1920, round(x+r)), min(1080, round(y+r))
    if x1 <= x0 or y1 <= y0:
        return
    n = round(2*r)
    lamp = Image.radial_gradient("L").resize((n, n)).point([round(max(0, 181-v)/181*255*clamp(u)) for v in range(256)])
    a, b = round(x-r), round(y-r)
    f.im.paste(Image.new("RGB", (x1-x0, y1-y0), color), (x0, y0), lamp.crop((x0-a, y0-b, x1-a, y1-b)))


@smooth(-1.1, -1.1, 1.1, 1.1)
def moon(f, x, y, r, c=Y, turn=-.5):
    """A crescent; turn tips it, in radians."""
    edge = [(cos(q)*r, sin(q)*r) for q in (.761+4.761*n/60 for n in range(61))]
    inner = [(.36*r+cos(q)*.78*r, sin(q)*.78*r) for q in (5.198-4.113*n/60 for n in range(61))]
    pts = [(x+a*cos(turn)-b*sin(turn), y+a*sin(turn)+b*cos(turn)) for a, b in edge+inner]
    f.d.polygon(pts, fill=c)


@smooth(-56, -150, 56, 66)
def lantern(f, x, y, k=1., lit=0.):
    """A hand lantern; lit from 0 to 1."""
    d = f.d
    w = max(2, round(8*k))
    d.arc((x-34*k, y-146*k, x+34*k, y-62*k), 180, 360, fill="#c3ccd0", width=w)
    d.polygon([(x-22*k, y-104*k), (x+22*k, y-104*k), (x+44*k, y-66*k), (x-44*k, y-66*k)], fill="#a7774c")
    flame = tuple(round(mix(a, b, clamp(lit))) for a, b in zip((28, 44, 39), (255, 226, 138)))
    d.rounded_rectangle((x-38*k, y-66*k, x+38*k, y+42*k), radius=max(2, round(9*k)), fill=flame, outline="#a7774c", width=w)
    if lit > .05:
        d.polygon([(x-15*k, y+20*k), (x-13*k, y-12*k), (x, y-44*k), (x+13*k, y-12*k), (x+15*k, y+20*k)], fill="#f08a3c")
        d.ellipse((x-9*k, y-6*k, x+9*k, y+22*k), fill=WHITE)
    for a in (-13, 13):
        d.line((x+a*k*1.5, y-62*k, x+a*k*1.5, y+38*k), fill="#a7774c", width=max(2, round(5*k)))
    d.rounded_rectangle((x-48*k, y+38*k, x+48*k, y+58*k), radius=max(1, round(6*k)), fill="#a7774c")


@smooth(-150, -230, 150, 8)
def stall(f, x, y, k=1., c=R):
    """A small shop with an awning; the middle shelf is free for a drawing."""
    d = f.d
    for a in (-122, 112):
        d.rectangle((x+a*k, y-170*k, x+(a+10)*k, y), fill="#6b4f39")
    d.rectangle((x-112*k, y-150*k, x+112*k, y-70*k), fill="#22352f")
    d.rectangle((x-136*k, y-74*k, x+136*k, y-54*k), fill="#a7774c")
    d.rectangle((x-128*k, y-54*k, x+128*k, y), fill="#7f5c40")
    for n in range(3):
        d.line((x+(-64+64*n)*k, y-52*k, x+(-64+64*n)*k, y), fill="#6b4f39", width=max(2, round(5*k)))
    for n in range(6):
        a = x+(-144+48*n)*k
        col = c if n % 2 == 0 else CREAM
        d.polygon([(a+(14 if n == 0 else 0)*k, y-222*k), (a+(48-(14 if n == 5 else 0))*k, y-222*k), (a+48*k, y-168*k), (a, y-168*k)], fill=col)
        d.pieslice((a, y-190*k, a+48*k, y-152*k), 0, 180, fill=col)


@smooth(-92, -196, 92, 10)
def backpack(f, x, y, k=1., c="#8e6340"):
    """A stuffed bag, open at the top."""
    d = f.d
    d.rounded_rectangle((x-82*k, y-134*k, x+82*k, y), radius=max(2, round(30*k)), fill=c)
    d.rounded_rectangle((x-82*k, y-148*k, x+82*k, y-112*k), radius=max(2, round(16*k)), fill="#6b4a30")
    d.rounded_rectangle((x-50*k, y-78*k, x+50*k, y-14*k), radius=max(2, round(14*k)), fill="#a7774c", outline="#6b4a30", width=max(2, round(6*k)))
    d.rounded_rectangle((x-12*k, y-88*k, x+12*k, y-58*k), radius=max(1, round(5*k)), fill=Y)


@smooth(-112, -196, 112, 8)
def signboard(f, x, y, k=1., c="#a7774c"):
    """A wooden sign on a post; the board is free for a drawing."""
    d = f.d
    d.rectangle((x-9*k, y-80*k, x+9*k, y), fill="#6b4f39")
    d.rounded_rectangle((x-104*k, y-188*k, x+104*k, y-72*k), radius=max(2, round(10*k)), fill=c, outline="#6b4f39", width=max(2, round(8*k)))


@smooth(-96, -96, 96, 110)
def hammer(f, x, y, k=1., angle=0.):
    """A hammer held at (x, y)."""
    t = lambda p: turned(p, x, y, k, angle)
    f.d.line(t([(0, 26), (0, -70)]), fill="#a7774c", width=max(3, round(12*k)))
    f.d.polygon(t([(-34, -88), (30, -88), (40, -78), (40, -62), (30, -54), (-34, -54)]), fill="#c3ccd0")


@smooth(-120, -100, 120, 90)
def firefly(f, x, y, k=1., flap=0., lit=1.):
    """A round friend whose tail shines. flap in turns."""
    d = f.d
    up = 16*sin(2*pi*flap)
    for s in (-1, 1):
        d.polygon([(x+s*14*k, y-22*k), (x+s*66*k, y+(-74+up)*k), (x+s*104*k, y+(-46+up)*k), (x+s*76*k, y+(-12+up*.4)*k)], fill="#cfe8e0")
    tail = tuple(round(mix(a, b, clamp(lit))) for a, b in zip((92, 104, 78), (255, 230, 128)))
    d.ellipse((x-40*k, y+2*k, x+40*k, y+78*k), fill=tail)
    d.ellipse((x-46*k, y-52*k, x+46*k, y+34*k), fill="#3f5d53")
    for s in (-1, 1):
        d.line((x+s*14*k, y-46*k, x+s*30*k, y-82*k), fill="#3f5d53", width=max(2, round(6*k)))
        d.ellipse((x+s*30*k-8*k, y-92*k, x+s*30*k+8*k, y-76*k), fill=Y)
        d.ellipse((x+s*17*k-13*k, y-30*k, x+s*17*k+13*k, y-2*k), fill=WHITE)
        d.ellipse((x+s*17*k-6*k, y-22*k, x+s*17*k+6*k, y-8*k), fill="#1a231f")
    d.arc((x-14*k, y-8*k, x+14*k, y+14*k), 20, 160, fill=WHITE, width=max(2, round(5*k)))


# ---- hands, an arcade and a tennis court --------------------------------------------------------------

@smooth(-84, -116, 84, 102)
def hand(f, x, y, k=1., sign="rock", c=SKIN):
    """A raised hand: rock, paper or scissors."""
    d, edge = f.d, "#c08f68"

    def limb(a, b, w, col=c):
        q = [(x+a[0]*k, y+a[1]*k), (x+b[0]*k, y+b[1]*k)]
        d.line(q, fill=col, width=max(2, round(w*k)))
        for m, n in q:
            d.ellipse((m-w*k/2, n-w*k/2, m+w*k/2, n+w*k/2), fill=col)

    limb((0, 78), (0, 40), 42)
    d.rounded_rectangle((x-38*k, y-28*k, x+38*k, y+46*k), radius=round(20*k), fill=c)
    up = {"rock": (), "scissors": (1, 2), "paper": (0, 1, 2, 3)}[sign]
    for n, (a, t, r) in enumerate(((-28, -.2, 56), (-10, -.06, 70), (10, .06, 68), (28, .2, 54))):
        if n in up:
            t = (0, -.24, .24, 0)[n] if sign == "scissors" else t
            limb((a, -18), (a+r*sin(t), -18-r*cos(t)), 17)
        else:
            d.rounded_rectangle((x+(a-10)*k, y-40*k, x+(a+10)*k, y-2*k), radius=round(9*k), fill=c, outline=edge,
                                width=max(1, round(2.5*k)))
    if sign == "paper":
        limb((32, 22), (64, -12), 17)
    else:
        limb((36, 18), (-6, 14), 20, edge)
        limb((36, 18), (-6, 14), 15)


@smooth(-142, -440, 142, 12)
def cabinet(f, x, y, k=1., c=BLUE, lit=1., move=0.):
    """An arcade cabinet from the front. (x, y) is the middle of its base; move shifts the two tiny fighters."""
    d = f.d
    b = lambda p, q, r, s: (x+p*k, y+q*k, x+r*k, y+s*k)
    d.rounded_rectangle(b(-118, -432, 118, 0), radius=round(16*k), fill="#2b3a44")
    d.rounded_rectangle(b(-104, -420, 104, -364), radius=round(10*k), fill=c if lit > .5 else "#46565f")
    d.rectangle(b(-98, -348, 98, -196), fill="#121c1a")
    d.rectangle(b(-86, -336, 86, -208), fill="#20466b" if lit > .5 else "#1b2a30")
    if lit > .5:
        d.rectangle(b(-86, -228, 86, -208), fill="#6f5a3c")
        for s, tone in ((-1, G), (1, R)):
            a = s*(34-10*move)
            d.ellipse(b(a-8, -288, a+8, -272), fill=SKIN)
            d.line((x+a*k, y-272*k, x+a*k, y-248*k), fill=tone, width=max(2, round(11*k)))
            d.line((x+a*k, y-264*k, x+(a-s*24*move-s*6)*k, y-262*k), fill=SKIN, width=max(1, round(5*k)))
            for q in (-1, 1):
                d.line((x+a*k, y-250*k, x+(a+q*9)*k, y-228*k), fill=CLOTH, width=max(1, round(6*k)))
    d.polygon([(x-118*k, y-186*k), (x+118*k, y-186*k), (x+136*k, y-140*k), (x-136*k, y-140*k)], fill="#46565f")
    d.line((x-54*k, y-160*k, x-54*k, y-192*k), fill=WHITE, width=max(2, round(6*k)))
    d.ellipse(b(-64, -208, -44, -188), fill=R)
    for a, tone in ((10, Y), (42, G), (74, BLUE)):
        d.ellipse(b(a-11, -172, a+11, -154), fill=tone)
    d.rounded_rectangle(b(-46, -108, 46, -24), radius=round(8*k), fill="#1f2c34", outline="#5a6c76", width=max(1, round(4*k)))
    d.rectangle(b(-6, -86, 6, -56), fill=Y)


@smooth(-120, -210, 120, 62)
def lever(f, x, y, k=1., ax=0., ay=0., c=R):
    """A joystick from the front. ax and ay, from -1 to 1, tilt it sideways and away or towards us."""
    d = f.d
    d.ellipse((x-86*k, y-34*k, x+86*k, y+44*k), fill="#101a17", outline="#7f958c", width=max(2, round(6*k)))
    d.ellipse((x-34*k, y-14*k, x+34*k, y+18*k), fill="#26352f")
    top = (x+58*ax*k, y-(128+26*ay)*k)
    d.line((x, y, *top), fill="#dfe6e2", width=max(3, round(16*k)))
    r = (34-4*ay)*k
    d.ellipse((top[0]-r, top[1]-r, top[0]+r, top[1]+r), fill=c)
    d.ellipse((top[0]-.5*r, top[1]-.62*r, top[0]-.08*r, top[1]-.2*r), fill="#ffd9d0")


@smooth(-126, -126, 126, 126)
def racket(f, x, y, k=1., angle=0., c=Y):
    """A tennis racket held at (x, y); it points up when the angle is zero."""
    d = f.d
    t = lambda p: turned(p, x, y, k, angle)
    d.line(t([(0, 14), (0, -40)]), fill="#8e7243", width=max(3, round(11*k)))
    rim = [(27*cos(q*pi/12), -76+37*sin(q*pi/12)) for q in range(25)]
    d.polygon(t(rim), fill="#2a3b35")
    for a in (-14, 0, 14):
        d.line(t([(a, -108), (a, -44)]), fill="#cfe8e0", width=max(1, round(2*k)))
    for b in (-94, -76, -58):
        d.line(t([(-24, b), (24, b)]), fill="#cfe8e0", width=max(1, round(2*k)))
    d.line(t(rim), fill=c, width=max(2, round(7*k)), joint="curve")


@smooth(-80, -50, 80, 50)
def movecard(f, x, y, k=1., seed=0, c=CREAM):
    """A small card with an invented button order: three directions and a button."""
    d = f.d
    d.rounded_rectangle((x-76*k, y-44*k, x+76*k, y+44*k), radius=round(12*k), fill=c, outline="#8a7f60", width=max(1, round(4*k)))
    for n in range(3):
        q = ((seed*7+n*(3+seed % 3)) % 8)*pi/4
        a = x+(-50+32*n)*k
        d.polygon(turned([(-11, -13), (13, 0), (-11, 13)], a, y, k, q), fill="#3a4a44")
    tone = (R, "#4f8fc0", "#c9992e", "#3f9d86")[seed % 4]
    d.ellipse((x+34*k, y-18*k, x+70*k, y+18*k), fill=tone)


# ---- faces and soldiers --------------------------------------------------------------------------------

def tint(a, b, u):
    """A colour between two #rrggbb colours."""
    p, q = (tuple(int(s[j:j+2], 16) for j in (1, 3, 5)) for s in (a, b))
    return "#"+"".join(f"{round(mix(m, n, clamp(u))):02x}" for m, n in zip(p, q))


def joints(x, y, k, pose, face=1, tilt=0.):
    """Where the hands, the toe, the head, the hip and the chest of a person() with the same arguments are."""
    p = POSES[pose] if isinstance(pose, str) else pose
    c, s = cos(tilt*pi/180), sin(tilt*pi/180)

    def step(o, a, n):
        return o[0]+n*sin(a*pi/180), o[1]+n*cos(a*pi/180)

    front, back = step(step((4, 0), p[0], 56), p[1], 54), step(step((-4, 0), p[2], 56), p[3], 54)
    drop, lean = max(front[1], back[1])+7, p[8]*pi/180
    chest, neck = (72*sin(lean), -drop-72*cos(lean)), (86*sin(lean), -drop-86*cos(lean))
    put = lambda a, b: (x+face*(a*c-b*s)*k, y+(a*s+b*c)*k)
    return {"hand": put(*step(step(chest, p[4], 42), p[5], 38)), "hand2": put(*step(step(chest, p[6], 42), p[7], 38)),
            "toe": put(front[0]+15, front[1]-drop), "head": put(neck[0]+6+10*sin(lean), neck[1]-30),
            "hip": put(0, -drop), "chest": put(*chest)}


def _trooper(f, x, y, k=1., pose="stand", face=1, tone=G, gun=True, tilt=0., hat="#6d8a6b"):
    p = POSES[pose] if isinstance(pose, str) else pose
    person.__wrapped__(f, x, y, k, p, face, tone, None, HAIR, tilt)
    j = joints(x, y, k, p, face, tilt)
    c, s = cos(tilt*pi/180), sin(tilt*pi/180)
    near = lambda o, a, b: (o[0]+face*(a*c-b*s)*k, o[1]+(a*s+b*c)*k)
    h = j["head"]
    f.d.polygon([near(h, 37*cos(q*pi/12), -3-36*sin(q*pi/12)) for q in range(13)], fill=hat)
    f.d.polygon([near(h, a, b) for a, b in ((-38, -7), (47, -7), (50, 3), (-38, 3))], fill="#4c6650")
    if gun:
        t = p[5]*pi/180
        q = lambda a, b: near(j["hand"], sin(t)*a+cos(t)*b, cos(t)*a-sin(t)*b)      # along the arm, and upwards
        f.d.polygon([q(*v) for v in ((8, -8), (22, -8), (27, -30), (14, -32))], fill="#7f958c")
        f.d.polygon([q(*v) for v in ((-42, -14), (-8, -8), (-8, 9), (-42, 4))], fill="#7f958c")
        f.d.polygon([q(*v) for v in ((-10, -9), (38, -9), (38, 10), (-10, 10))], fill=M)
        f.d.polygon([q(*v) for v in ((38, -2), (86, -2), (86, 5), (38, 5))], fill=M)


_soldier_up = smooth(-215, -305, 215, 30)(_trooper)
_soldier_turning = smooth(-335, -335, 335, 90)(_trooper)
_soldier_down = smooth(-335, -120, 335, 90)(_trooper)


def trooper(f, x, y, k=1., pose="stand", face=1, tone=G, gun=True, tilt=0., hat="#6d8a6b"):
    """person() with a helmet and a rifle, seen from the side. tilt -88 lies on the back."""
    (_soldier_up if abs(tilt) < 3 else _soldier_down if abs(tilt) > 80 else _soldier_turning)(
        f, x, y, k, pose, face, tone, gun, tilt, hat)


def _drop(d, x, y, r, c):
    d.ellipse((x-r, y-r, x+r, y+r), fill=c)
    d.polygon([(x-.92*r, y-.36*r), (x, y-2.1*r), (x+.92*r, y-.36*r)], fill=c)


@smooth(-1.1, -2.2, 1.1, 1.1)
def drop(f, x, y, r, c=BLUE):
    """A drop of water."""
    _drop(f.d, x, y, r, c)


@smooth(-160, -172, 160, 200)
def face(f, x, y, k=1., smile=0., worry=0., sweat=0., tears=0., hair=HAIR, skin=SKIN, shirt=G):
    """A head seen from the front. smile lifts the cheeks and closes the eyes, worry lifts the inner brows, sweat adds drops
    (each 0..1); tears is a running phase, 0 for none."""
    d = f.d
    w = lambda n: max(2, round(n*k))
    at = lambda a, b: (x+a*k, y+b*k)
    oval = lambda a, b, rx, ry, c: d.ellipse((*at(a-rx, b-ry), *at(a+rx, b+ry)), fill=c)
    d.polygon([at(-150, 196), at(-126, 170), at(-46, 150), at(46, 150), at(126, 170), at(150, 196)], fill=shirt)
    d.rectangle((*at(-38, 106), *at(38, 166)), fill="#dfb083")
    for s in (-1, 1):
        oval(s*112, 10, 18, 30, "#e4b78c")
    oval(0, -6, 112, 138, skin)
    cap = [at(120*cos(q*pi/180), -14-142*sin(q*pi/180)) for q in range(-6, 187, 8)]
    d.polygon(cap+[at(-104, -36), at(-84, -80), at(-22, -64), at(30, -86), at(84, -60), at(106, -30)], fill=hair)
    lid = clamp((smile-.5)/.5)
    for s in (-1, 1):
        if lid < .8:
            h = mix(17, 5, lid)
            oval(s*44, -6, 21, h, WHITE)
            oval(s*44+2, -4, 10, min(10, h), "#2a1d16")
        else:
            d.line([at(s*44+20*t/5, -14+16*(t/5)**2) for t in range(-5, 6)], fill="#2a1d16", width=w(8), joint="curve")
        d.line([at(s*19, -42-13*worry-4*smile), at(s*48, -51-3*worry-7*smile), at(s*74, -43+10*worry-7*smile)],
               fill=hair, width=w(9), joint="curve")
        if smile > .1:
            oval(s*68, 36-5*smile, 21*min(1., smile*2), 12*min(1., smile*2), "#f0a98d")
    d.line([at(0, 2), at(-9, 30), at(5, 34)], fill="#cf9b70", width=w(5), joint="curve")
    m, c, wide_open = 30+20*smile, 26*smile-15*worry, clamp((smile-.6)/.4)
    lip = [at(m*t/6, 68+c*(1-(t/6)**2)-c*.4) for t in range(-6, 7)]
    if wide_open > 0:
        d.polygon(lip+[at(m*t/6, 68+(c+34*wide_open)*(1-(t/6)**2)-c*.4) for t in range(6, -7, -1)], fill="#7c2f2a")
    d.line(lip, fill="#8a4a3a", width=w(6), joint="curve")
    for n, (a, b) in enumerate(((94, -66), (-100, -40), (106, -14))):
        q = clamp(sweat*3-n)
        if q > .1:
            _drop(d, *at(a, b), 13*k*q, BLUE)
    if tears > 0:
        for n, s in enumerate((-1, 1, -1, 1)):
            q = (tears+n*.27) % 1
            _drop(d, *at(s*50, 22+74*q), 11*k*(1-.35*q), BLUE)


@smooth(-78, -112, 78, 92)
def bulb(f, x, y, k=1., lit=0.):
    """A light bulb."""
    d = f.d
    c = tint("#33463f", Y, lit)
    d.ellipse((x-58*k, y-104*k, x+58*k, y+12*k), fill=c, outline=M, width=max(2, round(5*k)))
    d.polygon([(x-34*k, y), (x+34*k, y), (x+23*k, y+36*k), (x-23*k, y+36*k)], fill=c)
    d.line([(x-15*k, y+34*k), (x-15*k, y-34*k), (x-5*k, y-52*k), (x, y-34*k), (x+5*k, y-52*k), (x+15*k, y-34*k), (x+15*k, y+34*k)],
           fill=WHITE if lit > .3 else M, width=max(2, round(4*k)), joint="curve")
    d.rounded_rectangle((x-25*k, y+34*k, x+25*k, y+80*k), radius=max(2, round(8*k)), fill="#8b9a93")
    for n in range(3):
        d.line((x-25*k, y+(46+12*n)*k, x+25*k, y+(41+12*n)*k), fill="#5b6a64", width=max(1, round(4*k)))
