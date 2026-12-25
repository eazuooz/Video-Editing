"""Drawn node graphs for lessons 3.1 to 5.x: boxes with pins, wires that grow, values that travel along them.

node() returns the pin positions, wire() draws a cable between two of them. After changing this file, touch the
lesson's early_X.py: only that file and early.py are part of the render key.
"""
from early import *

ROW = 62


def node(im, x, y, w, title, left=(), right=(), head='#3F5A3A', lit=(), swatch=None, edge=LINE, size=34):
    """Draw a node; left and right are pin names, a name may be (name, color). Returns {name: (x, y)} for the pins."""
    plain = lambda p: p if isinstance(p, tuple) else (p, ivory)
    n = max(len(left), len(right), 1)
    h = 66 + ROW * n + 14 + (104 if swatch else 0)
    box(im, (x, y, x + w, y + h), '#191B1D', 14, edge, 4 if edge != LINE else 2)
    box(im, (x + 3, y + 3, x + w - 3, y + 58), head, 12)
    base.fit_text(im, x + 22, y + 31, title, size, w - 44, ivory)
    pins = {}
    for side, names in ((0, left), (1, right)):
        for i, (name, color) in enumerate(map(plain, names)):
            cy, cx = y + 66 + ROW * i + ROW // 2 + 4, x + 28 if side == 0 else x + w - 28
            on = name in lit
            circle(im, cx, cy, 13 if on else 11, color if on else '#191B1D', GOLD if on else color, 5 if on else 4)
            if name.strip():
                tx(im, (cx + 28 if side == 0 else cx - 28, cy), name, 31, GOLD if on else ivory, 'lm' if side == 0 else 'rm')
            pins[name] = cx, cy
    if swatch:
        box(im, (x + 28, y + h - 104, x + w - 28, y + h - 20), swatch, 8)
    pins['box'] = x, y, x + w, y + h
    return pins


def along(a, b, q):
    """A point on the cable from pin a to pin b."""
    bend = max(60, abs(b[0] - a[0]) * .45)
    p = (a, (a[0] + bend, a[1]), (b[0] - bend, b[1]), b)
    r = 1 - q
    return tuple(r ** 3 * p[0][k] + 3 * r * r * q * p[1][k] + 3 * r * q * q * p[2][k] + q ** 3 * p[3][k] for k in (0, 1))


def wire(im, a, b, q=1., color=ivory, width=6, dot=None, text=None):
    """The first q of the cable; dot = place of a value on it (0..1), text = what the value is."""
    if q > 0:
        ln(im, [along(a, b, q * i / 40) for i in range(41)], color, width)
    if dot is not None:
        x, y = along(a, b, dot)
        circle(im, x, y, 17, GOLD, INK, 4)
        if text and dot < .8:          # further on it would cover the title of the next node
            w = font(30).getlength(text) + 30
            box(im, (x - w / 2, y - 74, x + w / 2, y - 28), INK, 9, GOLD, 2)
            tx(im, (x, y - 51), text, 30, ivory, 'mm')


def paste_at(im, stem, x, y, s, crop=None, edge=LINE):
    """A capture at (x, y), s times its size. Returns the function from capture pixels to screen pixels."""
    pic = pic_of(stem)
    a, b, c, d = crop or (0, 0, *pic.size)
    im.paste(pic.resize((round((c - a) * s), round((d - b) * s)), LANCZOS, box=(a, b, c, d)), (round(x), round(y)))
    ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + (c - a) * s + 2, y + (d - b) * s + 2), outline=edge, width=3)
    return lambda px, py: (x + (px - a) * s, y + (py - b) * s)


def corners(im, at, rect):
    """The course's gold corner mark around a rect given in capture pixels."""
    (a, b), (c, d) = at(rect[0], rect[1]), at(rect[2], rect[3])
    base.marker(im, (a, b, c, d))
