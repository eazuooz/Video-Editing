"""Shared drawing helpers for plates.py files written after the takeover (2026-12-24).

Finished episodes import this file, so only add to it. Changing how an existing helper draws
would change an already reviewed picture the next time that episode is rendered.
"""
from math import atan2, cos, hypot, pi, sin

from PIL import Image, ImageEnhance
from early import Frame, M, G, Y, R, GRID, BG, WHITE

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
    f.d.line(done, fill=color, width=width, joint="curve")
    if head and len(done) > 1:
        (x, y), (a, b) = done[-2:]
        if hypot(a-x, b-y) < 1 and len(done) > 2:
            x, y = done[-3]
        t = atan2(b-y, a-x)
        f.d.polygon([(a+10*cos(t), b+10*sin(t))] +
                    [(a-24*cos(t+q), b-24*sin(t+q)) for q in (-.55, .55)], fill=color)
    return done[-1]


def bow(a, b, lift, n=24):
    """Points of an arc from a to b that rises by lift in the middle."""
    return [(mix(a[0], b[0], k/n), mix(a[1], b[1], k/n)-4*lift*(k/n)*(1-k/n)) for k in range(n+1)]


def ring(f, x, y, r, color, u=1., width=7):
    if u > 0:
        f.d.arc((x-r, y-r, x+r, y+r), -90, -90+360*min(1., u), fill=color, width=width)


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

def heart(f, x, y, r, c=R):
    if r <= 0:
        return
    for d in (-1, 1):
        f.d.ellipse((x+d*r-r, y-r, x+d*r+r, y+r), fill=c)
    f.d.polygon([(x-1.97*r, y+.24*r), (x+1.97*r, y+.24*r), (x+1.70*r, y+.72*r), (x, y+2.55*r),
                 (x-1.70*r, y+.72*r)], fill=c)


def turned(points, x, y, k, angle):
    c, s = cos(angle)*k, sin(angle)*k
    return [(x+a*c-b*s, y+a*s+b*c) for a, b in points]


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


def shield(f, x, y, k=1., c=G):
    p = [(0, -110), (92, -78), (84, 26), (0, 116), (-84, 26), (-92, -78)]
    f.d.polygon(turned(p, x, y, k, 0), fill=c)
    f.d.polygon(turned(p, x, y, k*.82, 0), fill=DEEP)
    f.d.line(turned([(-38, 4), (-8, 38), (44, -34)], x, y, k, 0), fill=c, width=max(3, round(16*k)), joint="curve")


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
    f.d.polygon(turned([(0, 0), (0, 74), (18, 58), (31, 88), (46, 81), (33, 52), (56, 50)], x, y, k, 0),
                fill=WHITE, outline=BG)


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


def key(f, x, y, k=1., c=Y):
    r = round(30*k)
    if r <= 0:
        return
    f.dot(x-50*k, y, c, r, True)
    f.line(x-20*k, y, x+84*k, y, c, max(4, round(12*k)))
    for a in (54, 80):
        f.line(x+a*k, y, x+a*k, y+32*k, c, max(4, round(12*k)))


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
        d.line((*at(n, .80), *at(n, .73)), fill=M, width=3)
    if mark:
        v, text, c = mark
        d.line((*at(v, .74), *at(v, 1.10)), fill=c, width=8)
        x, y = at(v, 1.26)
        f.text(x, y, text, max(30, round(r*.22)), c)
    d.line((cx, cy, *at(value, .68)), fill=WHITE, width=max(5, round(r*.045)))
    f.dot(cx, cy, WHITE, max(8, round(r*.075)))
    if shown:
        f.text(cx, cy+r*.33, f"{value:.1f}", max(40, round(r*.36)), color)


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
