"""Boards for the scenes added to the later lessons (early_6_1.py and so on).

A board is a list of parts laid over each other: board(part, part, ...). Every part takes the step it appears with;
a step is the number of an S() in the scene. All coordinates are screen pixels, the lesson area is 1920 x 914.

  film(step, rect, take, plays, crop)     a UE take in a window; plays = {step: (first frame, last frame)}, held after the last
  shot(step, xy, scale, picture, marks)   a capture; marks = {step: rect in the capture's own pixels}
  graph(nodes, wires)                     a drawn node graph; see there
  stage(plays, over)                      a UE take over the whole lesson area; over = {steps: [follow(...), ring(...), force(...)]}
  text, tag, dart, mark, press            one word, one label, one arrow, one gold mark, one keyboard key
  list_(rect, items)                      name and value under each other, beside a picture
  cards_(items), rows_(items)             the course's picture cards and name/value rows

After changing this file, touch the lesson's early_X.py: only that file and early.py are part of the render key.
"""
import bisect
import math

from early import *
from early_4_1 import film as whole
from early_4_3 import plate
import nodes as g

COLORS.setdefault('line', LINE)
HEAD = dict(event='#8E2B2B', call='#2E5F86', pure='#3F6B45', flow='#555B60', value='#5A3C66', comment='#2F4D5C')
EXEC, OBJECT, NUMBER, VECTOR, BOOL, STRING = ivory, '#4AA8F0', '#7BE36B', '#F2C230', '#E0534A', '#F06BD0'


def board(*parts):
    def draw(im, t, starts, j, dt):
        for part in parts:
            part(im, t, starts, j)
    return draw


def _show(im, t, starts, step, paint, until=None, fade=.35):
    """Blend one part in at its step (and out at step until)."""
    if step >= len(starts):
        raise IndexError(('step', step, 'of', len(starts)))
    q = ramp(t, starts[step], starts[step] + fade)
    if until is not None and until < len(starts):
        q *= 1 - ramp(t, starts[until], starts[until] + .25)
    if q <= 0:
        return
    if q >= 1:
        paint(im)
        return
    layer = im.copy()
    paint(layer)
    im.paste(Image.blend(im, layer, q))


def film(step, rect, take, plays, crop=(0., 0., 1., 1.), color=LINE, until=None, title=None, below=None):
    def part(im, t, starts, j):
        def paint(to):
            now_at = max(k for k in plays if k <= max(j, min(plays)))
            a, b = plays[now_at]
            n = min(b, a + max(0, round((t - starts[now_at]) * 60)))
            play(to, rect, take, n, crop, color)
            if title:
                base.fit_text(to, (rect[0] + rect[2]) / 2, rect[3] + 42, title, 38, rect[2] - rect[0], ivory, 'mm')
            if below:
                base.fit_text(to, (rect[0] + rect[2]) / 2, rect[3] + 92, below, 30, rect[2] - rect[0], SUB, 'mm')
        _show(im, t, starts, step, paint, until)
    return part


def stage(take, plays, over=None, step=0, until=None, loop=None):
    """plays as in film(); over = {step or (steps): [f(im, at, values), ...]}, drawn in those steps."""
    def part(im, t, starts, j):
        if j < step or until is not None and j >= until:
            return
        now_at = max(k for k in plays if k <= max(j, min(plays)))
        a, b = plays[now_at]
        gone = max(0, round((t - starts[now_at]) * 60))
        n = a + gone % (b - a) if loop else min(b, a + gone)
        at, values = whole(im, take, n), states_of(take)[n]['values']
        for k, things in (over or {}).items():
            if j in (k if isinstance(k, tuple) else (k,)):
                for f in things:
                    f(im, at, values)
    return part


def follow(who, words, color=GOLD, up=95., size=42, when=None):
    """A plate that stays over an actor (or over a point of the level)."""
    def draw(im, at, values):
        if when and not when(values):
            return
        x, y, z = values[who]['loc'] if isinstance(who, str) else who
        p = at((x, y, z + up))
        if p and -80 < p[0] < W + 80:
            plate(im, p[0], p[1], words, color, size)
    return draw


def ring(who, radius=60., color='#8DE9FF', when=None):
    """The unseen shell of a ball (or of a point of the level), drawn as a broken circle."""
    def draw(im, at, values):
        if when and not when(values):
            return
        x, y, z = values[who]['loc'] if isinstance(who, str) else who
        c, top = at((x, y, z)), at((x, y, z + radius))
        r = round(abs(c[1] - top[1]))
        for k in range(0, 360, 24):
            ImageDraw.Draw(im).arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), k, k + 15, color, 6)
    return draw


def force(who, way=(150., 0., 0.), color=GOLD, when=None, words=None, gap=58.):
    """An arrow that pushes: it ends at the ball."""
    def draw(im, at, values):
        if when and not when(values):
            return
        x, y, z = values[who]['loc']
        n = math.hypot(*way)
        end = [p - w / n * gap for p, w in zip((x, y, z), way)]
        a, b = at([p - w for p, w in zip(end, way)]), at(end)
        base.shaft(im, a, b, COLORS.get(color, color), 1., 13)
        if words:
            plate(im, a[0], a[1] - 62, words, color, 36)
    return draw


def list_(rect, items, size=42):
    """items: (step, name, value); the one of the current step is outlined."""
    x0, y0, x1, y1 = rect
    high = (y1 - y0) // len(items)
    def part(im, t, starts, j):
        for i, (step, name, value) in enumerate(items):
            r = (x0, y0 + i * high, x1, y0 + (i + 1) * high - 16)
            def paint(to, r=r, name=name, value=value, step=step):
                box(to, r, PANEL, 12, GOLD if j == step else LINE, 5 if j == step else 2)
                m = (r[1] + r[3]) / 2
                if value:
                    base.fit_text(to, r[0] + 34, m, name, size, round((x1 - x0) * .4), GREEN)
                    base.fit_text(to, r[0] + round((x1 - x0) * .46), m, value, size, round((x1 - x0) * .5), ivory)
                else:
                    base.fit_text(to, r[0] + 34, m, name, size, x1 - x0 - 60, ivory)
            _show(im, t, starts, step, paint)
    return part


def blank(step=0, until=None):
    return panel(step, (0, 0, W, EDGE), '#000000', '#0E1418', until, 0)


def shot(step, xy, scale, picture, marks=None, crop=None, until=None, color=LINE):
    def part(im, t, starts, j):
        def paint(to):
            at = g.paste_at(to, picture, xy[0], xy[1], scale, crop, color)
            for k, rect in (marks or {}).items():
                if j in (k if isinstance(k, tuple) else (k,)) and t > starts[j] + .25:
                    g.corners(to, at, rect)
        _show(im, t, starts, step, paint, until)
    return part


def graph(boxes, wires=(), dots=(), dim=.0):
    """boxes: {name: (step, x, y, w, title, left pins, right pins, kind)}; kind is a key of HEAD.
    wires: (step, 'box.pin', 'box.pin', colour); the cable grows at its step.
    dots: (step, wire number, text or None, seconds for one trip); the value runs along the cable again and again.
    The boxes named in lit(j) are outlined: a box is outlined in the step it appears with."""
    def part(im, t, starts, j):
        pins = {}
        for name, (step, x, y, w, title, left, right, kind) in boxes.items():
            holder = {}
            def paint(to, x=x, y=y, w=w, title=title, left=left, right=right, kind=kind, step=step):
                holder.update(g.node(to, x, y, w, title, left, right, HEAD[kind], edge=GOLD if j == step and step else LINE))
            _show(im, t, starts, step, paint)
            pins[name] = holder
        ends = []
        for step, a, b, color in wires:
            (a, p), (b, q) = a.split('.', 1), b.split('.', 1)
            grown = ramp(t, starts[step], starts[step] + .6)
            ready = p in pins[a] and q in pins[b]
            ends.append((pins[a].get(p), pins[b].get(q), color))
            if ready and grown > 0:
                g.wire(im, pins[a][p], pins[b][q], grown, color, 7)
        for step, k, word, trip in dots:
            if j >= step and ends[k][0] and ends[k][1] and t > starts[step] + .6:
                g.wire(im, ends[k][0], ends[k][1], 0, ends[k][2], dot=((t - starts[step] - .6) / trip) % 1, text=word)
    return part


def text(step, x, y, words, size=40, color=ivory, anchor='mm', until=None, width=None):
    return lambda im, t, starts, j: _show(im, t, starts, step, lambda to: base.fit_text(to, x, y, words, size, width or W - 60, color, anchor), until)


def tag(step, x, y, words, color='gold', size=36, until=None):
    def paint(to):
        w = font(size).getlength(words) + 46
        h = round(size * .95)
        box(to, (round(x - w / 2), y - h, round(x + w / 2), y + h), INK, 10, COLORS[color], 3)
        tx(to, (x, y), words, size, ivory, 'mm')
    return lambda im, t, starts, j: _show(im, t, starts, step, paint, until)


def dart(step, a, b, color='gold', until=None, late=0., width=9):
    def part(im, t, starts, j):
        if j < step or until is not None and j >= until:
            return
        base.shaft(im, a, b, COLORS[color], ramp(t, starts[step] + late, starts[step] + late + .5), width)
    return part


def panel(step, rect, color=LINE, fill=PANEL, until=None, width=3):
    return lambda im, t, starts, j: _show(im, t, starts, step, lambda to: box(to, rect, fill, 14, color, width), until)


def mark(step, rect, until=None):
    """The gold corner mark; until defaults to the next step."""
    def part(im, t, starts, j):
        if step <= j < (step + 1 if until is None else until) and t > starts[step] + .2:
            base.marker(im, rect)
    return part


def press(step, x, y, words, until=None, down=None):
    """A keyboard key; down(t since its step) -> True while it is pressed."""
    def part(im, t, starts, j):
        def paint(to):
            w = max(84, font(40).getlength(words) + 46)
            held = down and down(t - starts[step])
            low = 8 if held else 0
            box(to, (round(x - w / 2), y - 38, round(x + w / 2), y + 44), '#090C0F', 12)
            box(to, (round(x - w / 2), y - 42 + low, round(x + w / 2), y + 34 + low), GOLD if held else '#F3F5F4', 12, '#9FB0B8', 3)
            tx(to, (x, y - 4 + low), words, 40, '#12181C', 'mm')
        _show(im, t, starts, step, paint, until)
    return part


def cards_(items, **k):
    """As early.cards; a crop may be given in parts of the picture."""
    def whole_pixels(item):
        step, title, below, picture, crop = item
        if crop and max(crop) <= 1:
            w, h = pic_of(picture).size
            crop = tuple(round(v * (h if i % 2 else w)) for i, v in enumerate(crop))
        return step, title, below, picture, crop
    kept = []
    def part(im, t, starts, j):
        if not kept:
            kept.extend(whole_pixels(i) for i in items)
        cards(im, t, starts, kept, **k)
    return part


FULL = dict(rect=(0, 0, W, EDGE), crop=(0., .0769, 1., .9231))


def clip(step, take, plays, until=None, top=False):
    """A take over the whole area, also one without states (the captures of the chapters 6 and 7); top = keep the upper edge."""
    return film(step, FULL['rect'], take, plays, (0., 0., 1., .8462) if top else FULL['crop'], INK, until)


def slot(i, n, top=120, gap=36, side=70):
    """Picture area of card i of n, the geometry of early.cards."""
    w = (W - 2 * side - gap * (n - 1)) // n
    x = (W - (w * n + gap * (n - 1))) // 2 + i * (w + gap)
    return x + 8, top + 8, x + w - 8, top + min(520, round(w * .62)) - 2


def tile(step, i, n, title, below='', top=120, lit_=None, until=None):
    """A card without a picture; draw the picture as further parts into slot(i, n)."""
    def part(im, t, starts, j):
        a, b, c, d = slot(i, n, top)
        def paint(to):
            on = lit(lit_ if lit_ is not None else step, j)
            box(to, (a - 8, b - 8, c + 8, d + 152), PANEL, 14, GOLD if on else LINE, 5 if on else 2)
            base.fit_text(to, (a + c) / 2, d + 46, title, 42, c - a - 24, GOLD if on else ivory, 'mm')
            if below:
                base.fit_text(to, (a + c) / 2, d + 106, below, 31, c - a - 20, SUB, 'mm')
        _show(im, t, starts, step, paint, until)
    return part


def tilefilm(step, i, n, take, plays, middle=.5, zoom=1., low=.5, top=120, until=None):
    """A take in the picture area of card i of n; middle, low = centre of the part shown, zoom > 1 comes nearer."""
    a, b, c, d = slot(i, n, top)
    part_h = .84 / zoom
    part_w = part_h * 1080 / 1920 * (c - a) / (d - b)
    x = max(0., min(1 - part_w, middle - part_w / 2))
    y = max(0., min(1 - part_h, low - part_h / 2))
    return film(step, (a, b, c, d), take, plays, (x, y, x + part_w, y + part_h), INK, until)


def zone(ends, color='#FF8A3C', when=None, words=None):
    """An area of the level as a wire box; ends = (x0, y0, z0, x1, y1, z1). Goes into stage(over=...)."""
    def draw(im, at, values):
        if when and not when(values):
            return
        a = ends
        p = {(i, j, k): at((a[3 * i], a[1 + 3 * j], a[2 + 3 * k])) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        for q in p:
            for axis in range(3):
                r = tuple(1 if n == axis else v for n, v in enumerate(q))
                if r != q:
                    ln(im, [p[q], p[r]], '#12202A', 12), ln(im, [p[q], p[r]], color, 6)
        if words:
            x, y = min(v[0] for v in p.values()), min(v[1] for v in p.values())
            plate(im, (x + max(v[0] for v in p.values())) / 2, y - 44, words, color, 38)
    return draw


def strip(step, rect, take, frames, moving=None, still=None, until=None, middle=.5):
    """Single pictures of a take side by side like a roll of film. moving = {step: pictures per second}: the light goes
    along them; still = {step: number}: the light stays on that picture; middle = centre of the part of the take shown."""
    x0, y0, x1, y1 = rect
    n = len(frames)
    w = (x1 - x0 - 14 * (n + 1)) // n
    def part(im, t, starts, j):
        def paint(to):
            box(to, (x0, y0, x1, y1), '#15191C', 10, LINE, 3)
            for k in range(x0 + 20, x1 - 20, 44):
                for y in (y0 + 12, y1 - 30):
                    box(to, (k, y, k + 22, y + 18), '#4B565D', 4)
            on = (still or {}).get(j)
            if on is None and j in (moving or {}):
                on = int((t - starts[j]) * moving[j]) % n
            for i, f in enumerate(frames):
                x = x0 + 14 + i * (w + 14)
                r = (x, y0 + 44, x + w, y1 - 44)
                part_w = min(1., .84 * 1080 / 1920 * w / (r[3] - r[1]))
                play(to, r, take, f, (middle - part_w / 2, .09, middle + part_w / 2, .93), GOLD if on == i else '#000000')
                if on == i:
                    ImageDraw.Draw(to).rectangle((r[0] - 6, r[1] - 6, r[2] + 5, r[3] + 5), outline=GOLD, width=8)
        _show(im, t, starts, step, paint, until)
    return part


def sheet(step, rect, lines, until=None, size=34, title=None):
    """Written code or a list in a dark window; a line is text or (text, colour)."""
    x0, y0, x1, y1 = rect
    def paint(to):
        box(to, rect, '#15191C', 12, LINE, 3)
        top = y0 + 30
        if title:
            tx(to, (x0 + 34, y0 + 44), title, 36, GOLD)
            top += 60
        for i, line in enumerate(lines):
            words, color = line if isinstance(line, tuple) else (line, ivory)
            tx(to, (x0 + 34 + 34 * (len(words) - len(words.lstrip(' '))) // 2, top + i * round(size * 1.6) + size // 2), words.strip(), size, color)
    return lambda im, t, starts, j: _show(im, t, starts, step, paint, until)


def cross(step, x, y, r=34, until=None, color='#FF5A4F'):
    def paint(to):
        for a, b in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))):
            ln(to, [a, b], '#12202A', 20)
        for a, b in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))):
            ln(to, [a, b], color, 12)
    return lambda im, t, starts, j: _show(im, t, starts, step, paint, until)


def finder(word, found, off, close, rows_, plain='맞는 액션만'):
    """The search list of the graph. off = step in which Context Sensitive is cleared; before it `found` stands there.
    word: text, or {step: text} from that step on.
    rows_: (step, group, node, what it is for[, steps in which it is listed]); close = steps in which the check is marked."""
    def part(im, t, starts, j):
        x0, y0, x1, y1 = rect = (330, 60, 1590, 850)
        clear = j > off or j == off and t > starts[off] + .5
        box(im, rect, '#1E2226', 14, '#56656E', 3)
        tx(im, (x0 + 40, y0 + 52), '이 블루프린트의 모든 액션' if clear else plain, 38, ivory)
        m = (x1 - 420, y0 + 28, x1 - 372, y0 + 76)
        box(im, m, '#0D1114', 6, '#9FB0B8', 3)
        if not clear:
            ln(im, [(m[0] + 9, y0 + 53), (m[0] + 20, y0 + 65), (m[0] + 40, y0 + 38)], '#4AA8F0', 7)
        tx(im, (x1 - 354, y0 + 52), 'Context Sensitive', 38, GOLD if j in close else ivory)
        box(im, (x0 + 34, y0 + 104, x1 - 34, y0 + 174), '#0D1114', 8, LINE, 2)
        tx(im, (x0 + 64, y0 + 139), word if isinstance(word, str) else word[max(k for k in word if k <= j)], 40, ivory)
        now = [r for r in rows_ if clear and (len(r) < 5 or j in r[4])]
        if not now:
            tx(im, ((x0 + x1) // 2, 500), found, 44, SUB, 'mm')
        y, last = 262, None
        for step, group, node_, what, *_ in now:
            if group != last:
                tx(im, (x0 + 60, y + 4), '▼  ' + group, 34, GREEN)
                y, last = y + 36, group
            row = (x0 + 100, y, x1 - 60, y + 70)
            box(im, row, '#2A3136', 8, GOLD if j == step else LINE, 5 if j == step else 2)
            tx(im, (row[0] + 34, y + 35), 'ƒ   ' + node_, 38, ivory)
            if what and j >= step:
                tx(im, (row[2] - 30, y + 35), what, 34, SUB, 'rm')
            y += 82
        if j in close:
            base.marker(im, (m[0] - 18, y0 + 12, x1 - 24, y0 + 92))
    return part


def rows_(items, **k):
    return lambda im, t, starts, j: rows(im, t, starts, items, **k) and None


def window(step, rect, title, lines, mark_at=None, until=None):
    """A drawn editor list or menu; lines: text, or (text, colour); mark_at = {step: line}."""
    x0, y0, x1, y1 = rect
    def part(im, t, starts, j):
        def paint(to):
            box(to, rect, '#22272C', 14, '#56656E', 3)
            tx(to, (x0 + 30, y0 + 40), title, 35, GOLD)
            ln(to, [(x0 + 2, y0 + 76), (x1 - 2, y0 + 76)], LINE, 2)
            row = (y1 - y0 - 92) / len(lines)
            for i, line in enumerate(lines):
                words, color = line if isinstance(line, tuple) else (line, ivory)
                base.fit_text(to, x0 + 34, round(y0 + 84 + row * (i + .5)), words, 34, x1 - x0 - 60, color)
                if (mark_at or {}).get(j) == i and t > starts[j] + .2:
                    base.marker(to, (x0 + 14, round(y0 + 86 + row * i), x1 - 14, round(y0 + 82 + row * (i + 1))))
        _show(im, t, starts, step, paint, until)
    return part


def B(*parts):
    """A scene: B(part, ...)(S(...), S(...))."""
    return lambda *steps, **k: dict(board=board(*parts), steps=list(steps), **k)


def table(key, scenes, labels=None):
    """SCENES and ZONE of a lesson: scenes = {label: entry} for the added scenes, matched to the script by label.

    The section at the lower left is the one of the finished scene before (or labels[label], from there on)."""
    import walk_frames
    made, zone, last, named = {}, [], '', labels or {}
    for n, s in enumerate(lesson(key)['scenes'], 1):
        if 'from' in s:
            last = next(q[2] for q in walk_frames.ZONE[key] if s['from'] <= q[0])
        else:
            made[n] = scenes[s['label']]
            last = named.get(s['label'], last)
        zone.append((n, last))
    left = set(scenes) - {s['label'] for s in lesson(key)['scenes'] if 'from' not in s}
    assert not left, (key, 'pictures without a scene', left)
    return made, zone


def say(im, xy, words, size=52, color=ivory, anchor='lm'):
    """Text of a game screen: white letters with a dark rim."""
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 4)):
        tx(im, (xy[0] + dx, xy[1] + dy), words, size, '#101820', anchor)
    tx(im, xy, words, size, color, anchor)


def errorband(step, x, y, w, words='ERROR!', until=None):
    """The red band under a node."""
    def paint(to):
        box(to, (x, y, x + w, y + 62), '#B32A20', 6, '#FF8A7E', 3)
        tx(to, (x + w // 2, y + 31), words, 38, ivory, 'mm')
    return lambda im, t, starts, j: _show(im, t, starts, step, paint, until)


def game(rect, take='6.1-view', frames=(210, 419)):
    """draw(im, seconds): the take again and again inside rect, forward and back, as the game behind a HUD."""
    a, b = frames
    part_w = .84 * 1080 / 1920 * (rect[2] - rect[0]) / (rect[3] - rect[1])
    crop = (.5 - part_w / 2, .08, .5 + part_w / 2, .92)
    def draw(im, t):
        n = round(t * 60) % (2 * (b - a))
        play(im, rect, take, a + (n if n <= b - a else 2 * (b - a) - n), crop)
    return draw


def during(first, until, *parts):
    """Parts that are only drawn while first <= step < until; a graph or a table that makes room for the next one."""
    def part(im, t, starts, j):
        if first <= j < until:
            for p in parts:
                p(im, t, starts, j)
    return part


def eye(im, x, y, open_, r=30, color=ivory):
    """The eye beside a variable: open = may be changed from outside."""
    d = ImageDraw.Draw(im)
    if open_:
        rim = [(x + r * 1.5 * q / 12, y - r * .85 * (1 - (q / 12) ** 2)) for q in range(-12, 13)]
        ln(im, rim, color, 6), ln(im, [(px, 2 * y - py) for px, py in rim], color, 6)
        circle(im, x, y, r * .42, color)
    else:
        d.arc((x - r * 1.5, y - r * 1.75, x + r * 1.5, y + r * .55), 20, 160, color, 6)
        for a in (45, 90, 135):
            q = math.radians(a)
            c, s_ = math.cos(q), math.sin(q)
            ln(im, [(x + c * r * 1.3, y - r * .5 + s_ * r * 1.0), (x + c * r * 1.7, y - r * .5 + s_ * r * 1.5)], color, 6)


def tick(im, x, y, on, r=26, color='#4AA8F0'):
    """A check box."""
    box(im, (x - r, y - r, x + r, y + r), '#0D1114', 6, '#9FB0B8', 3)
    if on:
        ln(im, [(x - r * .6, y), (x - r * .15, y + r * .5), (x + r * .65, y - r * .55)], color, 8)
