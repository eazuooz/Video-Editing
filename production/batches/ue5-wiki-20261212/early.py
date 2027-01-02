"""Pictures of the new lessons for the sections the first uploads covered (1.1 ... 5.3).

Same frame as the finished lessons: the editor or a board above y=914, captions and the step
line below. Added here: a camera that moves to the part being explained, so that small editor
text stays readable, and boards (picture cards, value rows) for things no capture shows.

Every lesson has one table, early_<chapter>_<section>.py:

  ZONE   = [(last scene, label at the lower left), ...]
  SCENES = {scene: [S(...), ...]                      steps over the scene's capture
            scene: dict(take='7.1-07', track=[(from, to), ...], steps=[...])   a UE take at its own speed
            scene: dict(board=function, steps=[...])} a drawn board

S(cue, title, note, focus, pic=, view=, over=, late=, kind=)
  cue    subtitle line the step starts with        late   seconds after that line
  focus  rectangle to mark, in the picture's own pixels (or in screen pixels on a board or a take)
  view   part of the picture the camera shows, in the picture's own pixels; None = all of it
  pic    another capture for this step, e.g. '2.3-11', one frame of a UE take ('1.2-modes', 40),
         or a moving part of it ('1.2-modes', 0, 80), played at its own speed and then held
  over   things drawn on top: chip(), arrow(), key(), mouse(), frame(), field(), dialog(), values()
  kind   label at the lower right when the picture was changed or drawn, e.g. '화면 재구성'
"""
import sys
import bisect
import functools
import importlib
import math

from PIL import Image, ImageDraw

from course_scope import *
from opening import box, circle, font, ivory, ln, ramp, tx
import walk_frames as base

W, H, EDGE = 1920, 1080, 914
DARK, INK, PANEL, LINE, SUB = '#16191D', '#0E1318', '#1A2229', '#3E4F59', '#B6C3C8'
GOLD, GREEN, BLUE, RED = '#FFDD71', '#74E0BC', '#80CBFE', '#FF786E'
COLORS = dict(gold=GOLD, green=GREEN, blue=BLUE, red=RED, white=ivory, sub=SUB)
LANCZOS = Image.Resampling.LANCZOS


class S:
    def __init__(self, cue, title, note='', focus=None, pic=None, view=None, over=(), late=0., kind=None):
        self.cue, self.title, self.note, self.focus = cue, title, note, focus
        self.pic, self.view, self.over, self.late, self.kind = pic, view, tuple(over), late, kind


def chip(x, y, text, color='gold', at=0., size=32, screen=False):
    return dict(type='chip', x=x, y=y, text=text, color=COLORS[color], at=at, size=size, screen=screen)


def arrow(a, b, color='gold', at=0., screen=False):
    return dict(type='arrow', a=a, b=b, color=COLORS[color], at=at, screen=screen)


def key(x, y, text, at=0., screen=True):
    return dict(type='key', x=x, y=y, text=text, at=at, screen=screen)


def frame(rect, color='gold', at=0., screen=False):
    return dict(type='frame', rect=rect, color=COLORS[color], at=at, screen=screen)


def field(rect, text, bg='#0F0F0F', fg='#D8D8D8', at=0., pad=8, size=60):
    """Replace the text of an input box in a capture. rect in the picture's own pixels, size the largest letter height."""
    return dict(type='field', rect=rect, text=text, bg=bg, fg=fg, pad=pad, at=at, size=size, screen=False)


def dialog(x, y, w, title, lines, button=None, mark=None, tabs=None, at=0.):
    """A drawn window in screen pixels, for a window no capture shows.

    lines: (text, kind) with kind 'text', 'check' or 'item'; tabs: (names, active one);
    mark: the line, 'button' or 'tab' to outline.
    """
    return dict(type='dialog', x=x, y=y, w=w, title=title, lines=lines, button=button, mark=mark, tabs=tabs, at=at, screen=True)


def mouse(x, y, press='', at=0.):
    """A mouse in screen pixels; press: any of 'L', 'R', 'wheel', 'LR' is lit."""
    return dict(type='mouse', x=x, y=y, press=press, at=at, screen=True)


def values(x, y, title, rows, w=560, at=0.):
    """A drawn Details panel in screen pixels that follows a take.

    rows: (name, function) with function(state) -> text; state is what viewport/film.py kept for the
    frame on screen: eye, turn, fov and values[actor]['loc'|'rot'|'scale'].
    """
    return dict(type='values', x=x, y=y, title=title, rows=rows, w=w, at=at, screen=True)


def trace(lines, at=0., top=83):
    """Lines of the level drawn over a take: lines(state) -> [(points in the level, colour, width)]; drawn where the camera of that frame sees them."""
    return dict(type='trace', lines=lines, at=at, top=top, screen=True)


REMADE = '화면 재구성'


def spot(take, index, point, crop=83):
    """Where a point of the level is on the lesson's screen in one frame of a take; crop=0 in the frame's own pixels."""
    if not (CLIPS / (take + '.json')).exists():
        return 960, 457          # not filmed yet
    x, y = seen(states_of(take)[index], point)
    return x, y - crop


def seen(state, point):
    """Screen position of a point of the level in a frame of a take; None behind the camera."""
    here = str(Path(__file__).resolve().parent / 'viewport')
    if here not in sys.path:
        sys.path.insert(0, here)
    from film import project
    return project(state, point)


def around(take, index, low, high, pad=14):
    """Rectangle on the lesson's screen around a box in the level."""
    pts = [spot(take, index, (x, y, z)) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (max(10, round(min(xs) - pad)), max(10, round(min(ys) - pad)), min(1910, round(max(xs) + pad)), min(905, round(max(ys) + pad)))


def three(v, digits=0):
    return '   '.join(f'{x:.{digits}f}'.replace('-0', '0') if abs(x) < .5 and not digits else f'{x:.{digits}f}' for x in v)


def place(name):
    """For values(): the location of an actor."""
    return lambda s: three(s['values'][name]['loc'])


def size(name):
    return lambda s: three(s['values'][name]['scale'], 2)


def eye(s):
    return three(s['eye'])


@functools.lru_cache(None)
def table(lesson_key):
    return importlib.import_module('early_' + lesson_key.replace('.', '_'))


def scene_of(lesson_key, n):
    entry = table(lesson_key).SCENES[n]
    return entry if isinstance(entry, dict) else dict(steps=entry)


@functools.lru_cache(12)
def pic_of(stem):
    """A capture by name, or one frame of a UE take given as (take, frame number)."""
    if isinstance(stem, str):
        return base.get(stem + '.png')
    name, wanted = stem[:2]
    import av
    with av.open(str(CLIPS / (name + '.mp4'))) as clip:
        for i, f in enumerate(clip.decode(video=0)):
            if i == wanted:
                return f.to_image().convert('RGB')
    raise IndexError(stem)


class Reader:
    """Frames of a UE take in order, without keeping them all in memory."""
    open_now = {}

    def __init__(self, take):
        self.path, self.at, self.image, self.clip = str(CLIPS / (take + '.mp4')), -1, None, None

    def get(self, index):
        import av
        if self.clip is None or index < self.at:
            if self.clip:
                self.clip.close()
            self.clip = av.open(self.path)
            self.frames, self.at = self.clip.decode(video=0), -1
        while self.at < index:
            f = next(self.frames, None)
            if f is None:
                break
            self.at += 1
            if self.at == index:
                self.image = f.to_image().convert('RGB')
        return self.image


def moment(stem, dt):
    """Frame number and picture of a moving part (take, from, to) dt seconds after its start."""
    take, a, b = stem
    index = max(a, min(b, a + round(dt * 60)))
    if take not in Reader.open_now:
        if len(Reader.open_now) > 3:
            Reader.open_now.pop(next(iter(Reader.open_now)))
        Reader.open_now[take] = Reader(take)
    return index, Reader.open_now[take].get(index)


@functools.lru_cache(8)
def states_of(take):
    return read(CLIPS / (take + '.json')).get('states')


@functools.lru_cache(6)
def reel(take, width):
    """A UE take scaled for a panel on a board: one JPEG per frame, kept in memory."""
    import av
    import io
    out = []
    with av.open(str(CLIPS / (take + '.mp4'))) as clip:
        for f in clip.decode(video=0):
            im = f.to_image().convert('RGB')
            keep = io.BytesIO()
            im.resize((width, round(im.height * width / im.width)), LANCZOS).save(keep, 'JPEG', quality=92)
            out.append(keep.getvalue())
    return out


def play(im, rect, take, index, crop=(0., 0., 1., 1.), color=LINE):
    """Paste one frame of a take into rect (screen pixels); crop in parts of the frame."""
    import io
    x0, y0, x1, y1 = rect
    a, b, c, d = crop
    width = round((x1 - x0) / (c - a))
    frames = reel(take, width)
    with Image.open(io.BytesIO(frames[max(0, min(len(frames) - 1, index))])) as f:
        f = f.convert('RGB')
        left, top = round(a * f.width), round(b * f.height)
        im.paste(f.crop((left, top, left + x1 - x0, top + y1 - y0)), (x0, y0))
    ImageDraw.Draw(im).rectangle((x0 - 3, y0 - 3, x1 + 2, y1 + 2), outline=color, width=3)
    return rect


# --- camera -----------------------------------------------------------------------------------

def camera(pic, view, focus):
    """focus: a rectangle to keep visible when the picture is taller than the area above the captions."""
    if view is None:
        if pic.size == (1920, 1080):
            return 1., 0., -83.        # a frame of a take sits where a playing take does
        s = min(W / pic.width, max(2.4, min(3.6, EDGE * .86 / pic.height)))          # low, small captures up to 3.6 times
        if pic.height * s > 1280:
            s = min(EDGE / pic.height, s)
        w, h = pic.width * s, pic.height * s
        x = (W - w) / 2
        if h <= EDGE:
            y = (EDGE - h) / 2
        else:
            y = max(EDGE - h, min(0, EDGE - 52 - focus[3] * s)) if focus else min(0, (EDGE - h) * .4)
        return s, x, y
    a, b, c, d = view
    assert 0 <= a < c <= pic.width and 0 <= b < d <= pic.height, (view, pic.size)
    s = min(W / (c - a), EDGE / (d - b), max(3.4, min(6., 1100 / (c - a))))          # small captures up to 6 times
    w, h = pic.width * s, pic.height * s
    x, y = W / 2 - (a + c) / 2 * s, EDGE / 2 - (b + d) / 2 * s
    x = min(0, max(W - w, x)) if w >= W else (W - w) / 2
    y = min(0, max(EDGE - h, y)) if h >= EDGE else (EDGE - h) / 2
    return s, x, y


def between(a, b, q):
    """Zoom and pan at once, both measured at the middle of the screen."""
    s = math.exp(math.log(a[0]) + (math.log(b[0]) - math.log(a[0])) * q)
    mid = [((W / 2 - c[1]) / c[0], (EDGE / 2 - c[2]) / c[0]) for c in (a, b)]
    x, y = (mid[0][i] + (mid[1][i] - mid[0][i]) * q for i in (0, 1))
    return s, W / 2 - x * s, EDGE / 2 - y * s


def paint(pic, cam):
    s, x, y = cam
    im = Image.new('RGB', (W, H), DARK)
    a, b = max(0., -x / s), max(0., -y / s)
    c, d = min(pic.width, (W - x) / s), min(pic.height, (EDGE - y) / s)
    part = pic.resize((max(1, round((c - a) * s)), max(1, round((d - b) * s))), LANCZOS, box=(a, b, c, d))
    at = round(x + a * s), round(y + b * s)
    im.paste(part, at)
    if part.width < W - 8 or part.height < EDGE - 8:
        ImageDraw.Draw(im).rectangle((at[0] - 2, at[1] - 2, at[0] + part.width + 1, at[1] + part.height + 1), outline=LINE, width=2)
    return im


def onto(rect, cam):
    s, x, y = cam
    a, b, c, d = rect
    return (round(a * s + x), round(b * s + y), round(c * s + x), round(d * s + y))


# --- drawing on top ---------------------------------------------------------------------------

def settled(steps, j, same):
    """What step j shows from its first moment, without fading in.

    (fields that belong to its new picture, overlays the step before already showed)
    A field hides letters of the capture, so those letters must not shine through while the picture changes.
    """
    before = steps[j - 1].over if j else ()
    part = [] if same else [o for o in steps[j].over if o['type'] == 'field' and o['at'] <= 0]
    return part, [o for o in steps[j].over if o in before and o not in part]


def touched(lesson_key, n):
    """Does settled() change any frame of this scene? If not, a picture part drawn before it existed is still right (early_code.py)."""
    entry = scene_of(lesson_key, n)
    if 'board' in entry:
        return False
    steps, film = entry['steps'], 'take' in entry
    for j, s in enumerate(steps):
        same = film or (j and s.pic == steps[j - 1].pic)
        part, stay = settled(steps, j, same)
        if any(o['at'] > -.28 for o in part + stay):
            return True
        if j and not same and any(o['type'] == 'field' for o in steps[j - 1].over + s.over):
            return True
    return False


def draw_over(im, items, dt, cam, state=None):
    for o in items:
        q = ramp(dt, o['at'], o['at'] + .28)
        if q <= 0:
            continue
        s, x, y = (1, 0, 0) if o['screen'] or cam is None else cam
        layer = im.copy()
        if o['type'] == 'chip':
            cx, cy = o['x'] * s + x, o['y'] * s + y
            w = font(o['size']).getlength(o['text']) + 44
            cx = min(W - 24 - w / 2, max(24 + w / 2, cx))
            half = round(o['size'] * .95)
            box(layer, (round(cx - w / 2), round(cy - half), round(cx + w / 2), round(cy + half)), INK, 10, o['color'], 3)
            tx(layer, (cx, cy), o['text'], o['size'], ivory, 'mm')
        elif o['type'] == 'key':
            cx, cy = o['x'] * s + x, o['y'] * s + y
            w = max(84, font(40).getlength(o['text']) + 46)
            if not w / 2 < cx < W - w / 2:
                continue
            box(layer, (round(cx - w / 2), round(cy - 38), round(cx + w / 2), round(cy + 44)), '#090C0F', 12)
            box(layer, (round(cx - w / 2), round(cy - 42), round(cx + w / 2), round(cy + 34)), '#F3F5F4', 12, '#9FB0B8', 3)
            tx(layer, (cx, cy - 4), o['text'], 40, '#12181C', 'mm')
        elif o['type'] == 'field':
            r = onto(o['rect'], (s, x, y))
            if r[2] <= 0 or r[0] >= W or r[3] <= 0 or r[1] >= EDGE:
                continue          # the camera has not reached it yet
            box(layer, r, o['bg'], 4)
            size = max(14, min(o['size'], round((r[3] - r[1]) * .62)))
            tile = Image.new('RGB', (W, size * 2), o['bg'])          # may start left of the screen while the camera moves
            tx(tile, (0, size), o['text'], size, o['fg'])
            wide = min(W, round(font(size).getlength(o['text'])) + 4)
            layer.paste(tile.crop((0, 0, wide, size * 2)), (r[0] + round(o['pad'] * s), round((r[1] + r[3]) / 2) - size))
        elif o['type'] == 'dialog':
            draw_dialog(layer, o)
        elif o['type'] == 'mouse':
            draw_mouse(layer, o)
        elif o['type'] == 'values':
            draw_values(layer, o, state)
        elif o['type'] == 'trace':
            draw_trace(layer, o, state)
        elif o['type'] == 'frame':
            base.marker(layer, onto(o['rect'], (s, x, y)), o['color'])
        else:
            a = o['a'][0] * s + x, o['a'][1] * s + y
            b = o['b'][0] * s + x, o['b'][1] * s + y
            base.shaft(layer, a, b, o['color'], ramp(dt, o['at'], o['at'] + .5), 9)
            im.paste(layer)
            continue
        im.paste(Image.blend(im, layer, q))
    return im


def draw_trace(im, o, state):
    for points, color, width in o['lines'](state):
        mask = Image.new('L', (W * 2, EDGE * 2), 0)
        d, run = ImageDraw.Draw(mask), []
        for p in list(points) + [None]:
            at = p and seen(state, p)
            if at and abs(at[0]) < 9000 and abs(at[1]) < 9000:
                run.append((at[0] * 2, (at[1] - o['top']) * 2))
                continue
            if len(run) > 1:
                d.line(run, fill=255, width=round(width * 2), joint='curve')
            run = []
        mask = mask.resize((W, EDGE), LANCZOS)
        im.paste(Image.new('RGB', (W, EDGE), COLORS.get(color, color)), (0, 0), mask)


def draw_mouse(im, o):
    x, y = o['x'], o['y']
    d = ImageDraw.Draw(im)
    w, h = 58, 92
    d.rounded_rectangle((x - w - 8, y - h - 8, x + w + 8, y + h + 8), 60, fill='#0E1318')
    d.rounded_rectangle((x - w, y - h, x + w, y + h), 54, fill='#E9EEF0', outline='#9FB0B8', width=4)
    for side, a, b in (('L', x - w, x), ('R', x, x + w)):
        if side in o['press'].replace('wheel', ''):
            piece = Image.new('L', im.size, 0)
            q = ImageDraw.Draw(piece)
            q.rounded_rectangle((x - w + 4, y - h + 4, x + w - 4, y + h - 4), 50, fill=255)
            q.rectangle((0, y - 6, im.width, im.height), fill=0)
            q.rectangle((0, 0, a, im.height), fill=0)
            q.rectangle((b, 0, im.width, im.height), fill=0)
            im.paste(Image.new('RGB', im.size, GOLD), (0, 0), piece)
    d = ImageDraw.Draw(im)
    d.line([(x, y - h + 4), (x, y - 6)], fill='#6B7C85', width=4)
    d.line([(x - w + 4, y - 6), (x + w - 4, y - 6)], fill='#6B7C85', width=4)
    d.rounded_rectangle((x - 11, y - 66, x + 11, y - 22), 10, fill=GOLD if 'wheel' in o['press'] else '#51616A', outline='#22313A', width=3)


def draw_values(im, o, state):
    x, y, w, row = o['x'], o['y'], o['w'], 66
    h = 70 + row * len(o['rows']) + 14
    box(im, (x, y, x + w, y + h), '#1B2126', 12, '#56656E', 3)
    base.fit_text(im, x + 26, y + 37, o['title'], 32, w - 52, GOLD)
    ln(im, [(x + 2, y + 70), (x + w - 2, y + 70)], '#3E4F59', 2)
    for i, (name, value) in enumerate(o['rows']):
        cy = y + 74 + row * i + row // 2
        tx(im, (x + 26, cy), *((name[0], 31, COLORS[name[1]]) if isinstance(name, tuple) else (name, 31, SUB)))
        tx(im, (x + w - 26, cy), value(state) if callable(value) else value, 34, ivory, 'rm')


def draw_dialog(im, o):
    x, y, w, row = o['x'], o['y'], o['w'], 74
    top = y + 78 + (76 if o['tabs'] else 0)
    h = top - y + row * len(o['lines']) + (104 if o['button'] else 22)
    box(im, (x + 10, y + 12, x + w + 10, y + h + 12), '#07090B', 14)
    box(im, (x, y, x + w, y + h), '#22272C', 14, '#56656E', 3)
    tx(im, (x + 32, y + 40), o['title'], 36, ivory)
    ln(im, [(x + 2, y + 76), (x + w - 2, y + 76)], '#3E4F59', 2)
    marked = None
    if o['tabs']:
        names, active = o['tabs']
        at = x + 32
        for name in names:
            tw = font(32).getlength(name) + 40
            on = name == active
            box(im, (round(at), y + 92, round(at + tw), y + 142), '#2F6FB2' if on else '#2C343A', 8)
            tx(im, (at + tw / 2, y + 117), name, 32, ivory if on else SUB, 'mm')
            if on and o['mark'] == 'tab':
                marked = round(at) - 10, y + 84, round(at + tw) + 10, y + 150
            at += tw + 14
    for i, (text, kind) in enumerate(o['lines']):
        cy = top + row * i + row // 2
        left = x + 32
        if kind == 'check':
            box(im, (left, cy - 18, left + 36, cy + 18), '#2F6FB2', 6, '#8FB7DD', 2)
            ln(im, [(left + 8, cy), (left + 16, cy + 9), (left + 29, cy - 9)], ivory, 5)
            left += 56
        elif kind == 'item':
            box(im, (left, cy - 26, left + 52, cy + 26), '#C9A24B', 8)
            left += 72
        tx(im, (left, cy), text, 34, ivory)
        if o['mark'] == i:
            marked = x + 18, cy - 35, x + w - 18, cy + 35
    if o['button']:
        bw = font(34).getlength(o['button']) + 60
        r = round(x + w - 32 - bw), y + h - 84, x + w - 32, y + h - 26
        box(im, r, '#1A73D9', 8)
        tx(im, ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), o['button'], 34, ivory, 'mm')
        if o['mark'] == 'button':
            marked = r[0] - 10, r[1] - 10, r[2] + 10, r[3] + 10
    if marked:
        base.marker(im, marked)
    return x, y, x + w, y + h


def footer(im, lesson_key, n, title, note, kind):
    zone = next(label for last, label in table(lesson_key).ZONE if n <= last)
    box(im, (0, EDGE, W, H), '#0D1216', 0)
    ln(im, [(0, EDGE), (W, EDGE)], '#394648', 2)
    base.fit_text(im, 39, 1049, zone, 24, 475, GREEN)
    message = '   ·   '.join(x for x in (title, note) if x)
    if message:
        base.fit_text(im, 960, 1049, message, 26, 904, ivory, 'mm')
    base.fit_text(im, 1880, 1049, kind + '     /     ' + lesson_key, 23, 431, SUB, 'rm')
    return im


# --- shared boards ----------------------------------------------------------------------------

def ground():
    return Image.new('RGB', (W, H), INK)


def lit(step, j):
    return j in step if isinstance(step, tuple) else j == step


def cards(im, t, starts, items, size=None, top=120, wait=False):
    """Picture cards side by side. items: (step, title, line below, picture, crop).

    step: the step a card appears with, or a tuple of steps it is lit in (it appears with the first).
    wait=True keeps every card visible but dark until its step.
    """
    n = len(items)
    gap = 36
    w = size[0] if size else (W - 2 * 70 - gap * (n - 1)) // n
    h = size[1] if size else min(520, round(w * .62))
    left = (W - (w * n + gap * (n - 1))) // 2
    now_at = max(0, bisect.bisect_right(starts, t + 1e-5) - 1)
    rects = []
    for i, (step, title, below, picture, crop) in enumerate(items):
        x, y = left + i * (w + gap), top
        rects.append((x, y, x + w, y + h + 150))
        first = step[0] if isinstance(step, tuple) else step
        q = ramp(t, starts[first], starts[first] + .35)
        if wait:
            q = .5 + .5 * q
        if q <= 0:
            continue
        layer = im.copy()
        active = lit(step, now_at)
        box(layer, (x, y, x + w, y + h + 150), PANEL, 14, GOLD if active else LINE, 5 if active else 2)
        source = pic_of(picture) if isinstance(picture, (str, tuple)) else picture
        if source is not None:
            piece = source.crop(crop) if crop else source
            f = max((w - 16) / piece.width, (h - 10) / piece.height)
            piece = piece.resize((max(w - 16, round(piece.width * f)), max(h - 10, round(piece.height * f))), LANCZOS)
            cx, cy = (piece.width - (w - 16)) // 2, (piece.height - (h - 10)) // 2
            layer.paste(piece.crop((cx, cy, cx + w - 16, cy + h - 10)), (x + 8, y + 8))
        base.fit_text(layer, x + w / 2, y + h + 44, title, 42, w - 40, GOLD if active else ivory, 'mm')
        if below:
            base.fit_text(layer, x + w / 2, y + h + 104, below, 31, w - 36, SUB, 'mm')
        im.paste(Image.blend(im, layer, q))
    return rects


def rows(im, t, starts, items, title=None, top=170, height=118, left=250, split=560):
    """Name and value, one line each. items: (step, name, value)."""
    if title:
        tx(im, (W // 2, 92), title, 50, GOLD, 'mm')
    now_at = max(0, bisect.bisect_right(starts, t + 1e-5) - 1)
    rects = []
    for i, (step, name, value) in enumerate(items):
        y = top + i * (height + 16)
        rects.append((left, y, W - left, y + height))
        q = ramp(t, starts[step], starts[step] + .3)
        if q <= 0:
            continue
        layer = im.copy()
        active = now_at == step
        box(layer, (left, y, W - left, y + height), PANEL, 12, GOLD if active else LINE, 5 if active else 2)
        base.fit_text(layer, left + 44, y + height / 2, name, 42, split - 60, GREEN)
        base.fit_text(layer, left + split, y + height / 2, value, 44, W - 2 * left - split - 40, ivory)
        im.paste(Image.blend(im, layer, q))
    return rects


def beside(stem, view, marks, take, track, split=800, middle=.5, steps=(), color=LINE, change=None):
    """Scene entry: a capture on the left with one mark per step, a UE take playing on the right.

    view and marks in the capture's own pixels; marks[j] may be None; middle = centre of the take's crop.
    change(copy of the capture, step) draws what the panel would say at that step.
    """
    def board(im, t, starts, j, dt):
        pic = pic_of(stem[j] if isinstance(stem, (list, tuple)) else stem)
        if change:
            pic = pic.convert('RGB').copy()
            change(pic, j)
        a, b, c, d = view[j] if isinstance(view, list) else view
        s = min(split / (c - a), 820 / (d - b), 3.4)
        w, h = round((c - a) * s), round((d - b) * s)
        x, y = 50 + (split - w) // 2, 50 + (820 - h) // 2
        im.paste(pic.resize((w, h), LANCZOS, box=(a, b, c, d)), (x, y))
        ImageDraw.Draw(im).rectangle((x - 3, y - 3, x + w + 2, y + h + 2), outline=LINE, width=3)
        box_r = (split + 90, 50, 1870, 870)
        half = (box_r[2] - box_r[0]) / 820 * 9 / 16 / 2
        left = max(0., min(1 - 2 * half, middle - half))
        first, last = track[j]
        play(im, box_r, take, min(last, first + round(dt * 60)), (left, 0., left + 2 * half, 1.), color)
        if marks[j]:
            return onto(marks[j], (s, x - a * s, y - b * s))
    return dict(board=board, take=take, track=track, steps=list(steps), every=1)


# --- renderer interface used by course_render.piece and scene_preview -----------------------------

_row = {}
_cache = {}
_prior = _priorxy = _final = _endxy = None


def begin(lesson_key, row, previous):
    global _row, _cache, _prior, _priorxy
    _row, _cache, _prior, _priorxy = row, {}, None, None
    if previous:
        with Image.open(previous / 'carry.png') as im:
            _prior = im.convert('RGB')
        _priorxy = read(previous / 'carry.json')['pointer']


def end(work):
    assert _final is not None
    _final.save(work / 'carry.png', compress_level=2)
    save(work / 'carry.json', dict(pointer=_endxy, frame=_row['frames'] - 1))


def steps(*args):
    return 30


def starts_of(lesson_key, n, cues, duration):
    out = []
    for s in scene_of(lesson_key, n)['steps']:
        assert 0 <= s.cue < len(cues), (lesson_key, n, s.title, 'cue', s.cue, 'of', len(cues))
        out.append(cues[s.cue][0] / 60 + s.late)
    assert out[0] == 0 and all(b - a >= .5 for a, b in zip(out, out[1:])) and out[-1] < duration - .6, (lesson_key, n, out, duration)
    return out


def takes_in(lesson_key):
    """Names of all UE takes a lesson's table mentions, also those inside boards."""
    import re
    text = Path(table(lesson_key).__file__).read_text('utf8')
    return sorted({name for name in re.findall(r"'(\d\.\d-[a-z][a-z-]*|\d\.\d-\d\d)'", text) if (CLIPS / (name + '.json')).exists()
                   and (CLIPS / (name + '.mp4')).exists()})


def layout(lesson_key, n, scene):
    """For scene_preview: (start, title, note, rect) of every step."""
    starts = starts_of(lesson_key, n, scene['_cues'], scene['_duration'])
    return [(a, s.title, s.note, s.focus) for a, s in zip(starts, scene_of(lesson_key, n)['steps'])]


def synced(lesson_key, n, beats, scene):
    return [b[0] for b in beats]


def frame_index(lesson_key, n, scene, u, total):
    entry = scene_of(lesson_key, n)
    seconds = u * (_row['frames'] - 1) / 60
    if 'track' in entry:
        # Per step: play from a to b at the take's own speed, then hold b.
        starts = starts_of(lesson_key, n, scene['_cues'] if '_cues' in scene else _row['cues'], _row['frames'] / 60)
        j = max(0, bisect.bisect_right(starts, seconds + 1e-5) - 1)
        a, b = entry['track'][j]
        return min(total - 1, b, a + round((seconds - starts[j]) * 60))
    at = entry.get('first', 0) + seconds * 60 * entry.get('speed', 1.)
    if entry.get('loop'):
        a, b = entry['loop']
        if at >= b:
            at = a + (at - a) % (b - a)
    return min(total - 1, max(0, round(at)))


def shot(lesson_key, n, scene, j):
    """Picture and camera of one step."""
    if j not in _cache:
        s = scene_of(lesson_key, n)['steps'][j]
        stem = s.pic or f"{lesson_key}-{scene['asset']:02d}"
        pic = pic_of(stem)
        if s.focus:
            a, b, c, d = s.focus
            assert 0 <= a < c <= pic.width and 0 <= b < d <= pic.height, (lesson_key, n, j, s.focus, pic.size)
        keep = s.focus
        if s.view is None:
            # Steps on the same whole picture share one camera while all their marks fit in it.
            marks = [q.focus for q in scene_of(lesson_key, n)['steps']
                     if q.focus and q.view is None and (q.pic or f"{lesson_key}-{scene['asset']:02d}") == stem]
            if marks:
                top, low = min(r[1] for r in marks), max(r[3] for r in marks)
                scale = camera(pic, None, None)[0]
                if (low - top) * scale <= EDGE - 60:
                    keep = 0, top, 1, low
        _cache[j] = stem, pic, camera(pic, s.view, keep)
    return _cache[j]


def times(lesson_key, n, scene, row):
    length, duration = row['frames'], row['frames'] / 60
    entry = scene_of(lesson_key, n)
    starts = starts_of(lesson_key, n, row['cues'], duration)
    updates = {0, length - 1} | {c[0] for c in row['cues']} | set(range(0, min(length, 24)))
    if 'board' in entry:
        return updates | set(range(0, length, entry.get('every', 2)))
    for j, (a, s) in enumerate(zip(starts, entry['steps'])):
        first = max(0, round(a * 60) - 1)
        moving = j and shot(lesson_key, n, scene, j)[0] == shot(lesson_key, n, scene, j - 1)[0] \
            and shot(lesson_key, n, scene, j)[2] != shot(lesson_key, n, scene, j - 1)[2]
        updates.update(range(first, min(length, first + 44), 1 if moving else 2))
        updates.update(range(first, min(length, first + 72), 2))
        if isinstance(s.pic, tuple) and len(s.pic) == 3:
            updates.update(range(first, min(length, first + s.pic[2] - s.pic[1] + 3)))
        for o in s.over:
            if o['type'] in ('values', 'trace'):
                last = round(starts[j + 1] * 60) if j + 1 < len(starts) else length
                updates.update(range(first, min(length, last), 2))
            begin_at = first + round(o['at'] * 60)
            updates.update(range(begin_at, min(length, begin_at + 40), 2))
    return updates


def render(lesson_key, n, scene, u, src, unused=None):
    global _final, _endxy
    t = u * (_row['frames'] - 1) / 60
    entry = scene_of(lesson_key, n)
    starts = starts_of(lesson_key, n, scene['_cues'], scene['_duration'])
    j = max(0, bisect.bisect_right(starts, t + 1e-5) - 1)
    s, dt = entry['steps'][j], t - starts[j]
    cam, rect, before, state, part, stay = None, None, None, None, [], []
    if 'board' in entry:
        im = ground()
        rect = entry['board'](im, t, starts, j, dt)
        kind = '설명 그림'
    elif scene['_total']:
        f = max(W / src.width, EDGE / src.height)
        full = src if f == 1 else src.resize((round(src.width * f), round(src.height * f)), LANCZOS)
        im = Image.new('RGB', (W, H), DARK)
        im.paste(full.crop((0, entry.get('top', 83), W, entry.get('top', 83) + EDGE)))
        rect = s.focus
        kind = 'UE 5.8  실습 재현'
        stay = settled(entry['steps'], j, True)[1]
    else:
        stem, pic, cam = shot(lesson_key, n, scene, j)
        kind = table(lesson_key).KIND.get(stem, '에디터 안내') if hasattr(table(lesson_key), 'KIND') else '에디터 안내'
        same = j and shot(lesson_key, n, scene, j - 1)[0] == stem
        if same and dt < .62:
            cam = between(shot(lesson_key, n, scene, j - 1)[2], cam, ramp(dt, 0, .6))
        still = ('still', j)
        if isinstance(stem, tuple) and len(stem) == 3:
            index, pic = moment(stem, dt)
            im = paint(pic, cam)
            known = states_of(stem[0])
            state = known[index] if known else None
            kind = 'UE 5.8  실습 재현'
        elif same and dt < .62:
            im = paint(pic, cam)
        else:
            if still not in _cache:
                _cache[still] = paint(pic, cam)
            im = _cache[still].copy()
        part, stay = settled(entry['steps'], j, same)
        im = draw_over(im, part, 99, cam, state)
        if j and not same and dt < .22:
            old = shot(lesson_key, n, scene, j - 1)
            if isinstance(old[0], tuple) and len(old[0]) == 3:
                if ('last', j) not in _cache:
                    _cache['last', j] = moment(old[0], starts[j] - starts[j - 1])[1]
                old = old[0], _cache['last', j], old[2]
            last = draw_over(paint(old[1], old[2]), [o for o in entry['steps'][j - 1].over if o['type'] == 'field'], 99, old[2])
            im = Image.blend(last, im, ramp(dt, 0, .22))
        rect = onto(s.focus, cam) if s.focus else None
        if j and entry['steps'][j - 1].focus:
            before = onto(entry['steps'][j - 1].focus, shot(lesson_key, n, scene, j - 1)[2])
    clipped = None
    if rect:
        clipped = max(6, rect[0]), max(6, rect[1]), min(W - 7, rect[2]), min(EDGE - 5, rect[3])
        if clipped[2] - clipped[0] < 8 or clipped[3] - clipped[1] < 8:
            clipped = None
    target = base.aim(clipped) if clipped else None
    came = base.aim(before) if before else _priorxy if not j else None
    xy = None
    if target is not None:
        if came is None:
            came = max(75, target[0] - 158), min(865, target[1] + 68)
        xy = base.move(came, target, ramp(dt, .02, .56))
        if dt > .32:
            base.marker(im, clipped)
    if 'take' in entry and any(o['type'] in ('values', 'trace') for o in s.over):
        known = states_of(entry['take'])
        state = known[frame_index(lesson_key, n, scene, u, len(known))]
    im = draw_over(im, [dict(o, at=-9) if o in stay else o for o in s.over if o not in part], dt, cam, state)
    if not scene['_total'] and 'board' not in entry:
        base.pointer(im, xy, (dt - .54) / .4)
    footer(im, lesson_key, n, s.title, s.note, s.kind or kind)
    if _prior is not None and t < .30 and not scene['_total']:
        im = Image.blend(_prior, im, ramp(t, 0, .30))
    _final, _endxy = im, xy
    return im
