"""Explanation layers drawn over the footage (research-black-v1 / yamyam-video-ui-v1).

Every element is rendered once with PIL to an RGBA layer and then placed per frame
with a short fade/slide (cards) or a left-to-right wipe (marks on real page text).
`frames(elements, start_frame, count)` yields raw RGBA bytes for ffmpeg's stdin;
frames with the same visible state reuse the same bytes object.
All text sits above y=880 so the fixed caption box at (960, 970) stays clear.
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1920, 1080
BG = (11, 13, 19); INK = (245, 247, 251); MUTED = (184, 192, 204); LINE = (86, 96, 112)
YELLOW = (232, 207, 131); TEAL = (115, 199, 194); RED = (239, 133, 133); GREEN = (164, 198, 160); MARK = (251, 191, 36)
ROLE = {'title': YELLOW, 'ink': INK, 'muted': MUTED, 'teal': TEAL, 'red': RED, 'green': GREEN}
_fonts = {}
def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts: _fonts[key] = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if bold else 'C:/Windows/Fonts/malgun.ttf', size)
    return _fonts[key]
def width(text, f): return f.getlength(text)
def wrap(text, f, limit):
    out = []
    for para in text.split('\n'):
        line = ''
        for word in para.split(' '):
            trial = (line + ' ' + word).strip()
            if width(trial, f) <= limit or not line: line = trial
            else: out.append(line); line = word
        out.append(line)
    return out
def ease(p): p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3

class Layer:
    """One drawn element: RGBA image at (x, y), visible from t_in to t_out (seconds)."""
    def __init__(self, image, x, y, t_in, t_out, kind='card', name=''):
        self.image, self.x, self.y, self.t_in, self.t_out, self.kind, self.name = image, int(x), int(y), t_in, t_out, kind, name
        self.a_in = 0.45 if kind == 'mark' else 0.32; self.a_out = 0.2
    def state(self, t):
        if t < self.t_in or t >= self.t_out: return None
        p_in = ease((t - self.t_in) / self.a_in) if self.a_in else 1.0; p_out = ease((self.t_out - t) / self.a_out) if self.a_out else 1.0   # 0 = no fade (a layer that starts or ends together with a cut)
        return (round(p_in, 3), round(p_out, 3))
    def paint(self, canvas, state):
        p_in, p_out = state; img = self.image
        if self.kind == 'mark':
            w = max(1, round(img.width * p_in)); dy = 0
            if getattr(self, 'reverse', False): full = Image.new('RGBA', img.size, (0, 0, 0, 0)); full.paste(img.crop((img.width - w, 0, img.width, img.height)), (img.width - w, 0)); img = full
            else: img = img.crop((0, 0, w, img.height))
        elif self.kind in ('dim', 'still'): dy = 0
        else: dy = round(14 * (1 - p_in))
        alpha = (p_in if self.kind != 'mark' else 1.0) * p_out
        if alpha < 0.999:
            a = img.getchannel('A').point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
        canvas.alpha_composite(img, (self.x, self.y + dy))

def panel(w, h, accent=YELLOW, alpha=238):
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=BG + (alpha,), outline=LINE + (255,), width=2)
    if accent: d.rounded_rectangle((0, 0, 9, h - 1), radius=5, fill=accent + (255,))
    return img, d
def rich(d, x, y, spans, f_size, bold=False):
    """Draw [(text, role)] spans on one line; returns the right edge."""
    for text, role in spans:
        f = font(f_size, bold or role in ('title',)); d.text((x, y), text, font=f, fill=ROLE.get(role, INK) + (255,)); x += width(text, f)
    return x

def dim(t_in, t_out, strength=0.55, side=None, hard_in=False, hard_out=False):
    """Darkens the footage: all of it, or with side=(x0, x1) only the left part (full up to x0, nothing from x1 on)."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * strength)))
    if side:
        a = Image.new('L', (W, 1)); a.putdata([int(255 * strength * (1 if x < side[0] else 0 if x >= side[1] else (1 + math.cos(math.pi * (x - side[0]) / (side[1] - side[0]))) / 2)) for x in range(W)]); img.putalpha(a.resize((W, H)))
    l = Layer(img, 0, 0, t_in, t_out, 'dim', 'dim')
    if hard_in: l.a_in = 0
    if hard_out: l.a_out = 0
    return l
def chip(title, sub, t_in, t_out):
    ft, fs = font(34, True), font(25)
    w = int(max(width(title, ft), width(sub, fs))) + 62; h = 104 if sub else 68
    img, d = panel(w, h); d.text((32, 12), title, font=ft, fill=YELLOW + (255,))
    if sub: d.text((32, 60), sub, font=fs, fill=MUTED + (255,))
    return Layer(img, 56, 40, t_in, t_out, 'card', 'chip:' + title)
def text_card(lines, x, y, t_in, t_out, max_width=980, accent=YELLOW, name='card'):
    """lines: [(text, size, role, bold)] — wrapped, left aligned inside one panel."""
    rows = []
    for text, size, role, bold in lines:
        f = font(size, bold)
        for part in wrap(text, f, max_width - 76): rows.append((part, f, role, size))
    h = 36 + sum(int(size * 1.42) for _, _, _, size in rows) + 18
    w = int(max(width(t, f) for t, f, _, _ in rows)) + 76
    img, d = panel(w, h, accent); yy = 26
    for t, f, role, size in rows: d.text((40, yy), t, font=f, fill=ROLE.get(role, INK) + (255,)); yy += int(size * 1.42)
    if x == 'center': x = (W - w) // 2
    elif x == 'right': x = W - 96 - w
    return Layer(img, x, y, t_in, t_out, 'card', name)
def number_card(big, caption, x, y, t_in, t_out, note=None, color=YELLOW, name='number'):
    fb, fc, fn = font(92, True), font(36, True), font(26)
    cap = wrap(caption, fc, 760); w = int(max([width(big, fb)] + [width(c, fc) for c in cap] + ([width(note, fn)] if note else []))) + 84
    h = 44 + 116 + len(cap) * 52 + (40 if note else 0) + 20
    img, d = panel(w, h, color); d.text((44, 22), big, font=fb, fill=color + (255,)); yy = 148
    for c in cap: d.text((44, yy), c, font=fc, fill=INK + (255,)); yy += 52
    if note: d.text((44, yy + 4), note, font=fn, fill=MUTED + (255,))
    if x == 'right': x = W - 96 - w
    elif x == 'center': x = (W - w) // 2
    return Layer(img, x, y, t_in, t_out, 'card', name)
def quote_card(ko, who, y, t_in, t_out, original=None, x='center', max_width=1320, name='quote'):
    fk, fw, fo = font(42, True), font(30, True), font(26)
    rows = wrap('“' + ko + '”', fk, max_width - 96); orig = wrap(original, fo, max_width - 96) if original else []
    w = int(max([width(r, fk) for r in rows] + [width(who, fw)] + [width(o, fo) for o in orig])) + 96
    h = 34 + len(rows) * 60 + len(orig) * 38 + 56 + 22
    img, d = panel(w, h, TEAL); yy = 26
    for r in rows: d.text((52, yy), r, font=fk, fill=INK + (255,)); yy += 60
    for o in orig: d.text((52, yy), o, font=fo, fill=MUTED + (255,)); yy += 38
    d.text((52, yy + 8), '— ' + who, font=fw, fill=TEAL + (255,))
    if x == 'center': x = (W - w) // 2
    return Layer(img, x, y, t_in, t_out, 'card', name)
def question_card(lines, y, t_in, t_out):
    f = font(64, True); w = int(max(width(l, f) for l in lines)) + 120; h = 60 + len(lines) * 92 + 30
    img, d = panel(w, h, YELLOW, 244); yy = 40
    for l in lines: d.text(((w - width(l, f)) / 2, yy), l, font=f, fill=INK + (255,)); yy += 92
    return Layer(img, (W - w) // 2, y, t_in, t_out, 'card', 'question')
def list_item(index, text, x, y, t_in, t_out, width_px=1180, color=YELLOW, sub=None):
    """One numbered row of a step/recap list; rows are separate layers so each appears with its sentence."""
    fn, ft, fs = font(44, True), font(40, True), font(28)
    rows = wrap(text, ft, width_px - 150); subs = wrap(sub, fs, width_px - 150) if sub else []
    h = 34 + len(rows) * 56 + len(subs) * 40 + 20
    img, d = panel(width_px, h, color); d.ellipse((34, 26, 94, 86), fill=color + (255,)); n = str(index)
    d.text((64 - width(n, fn) / 2, 26), n, font=fn, fill=BG + (255,)); yy = 26
    for r in rows: d.text((122, yy), r, font=ft, fill=INK + (255,)); yy += 56
    for s in subs: d.text((122, yy + 2), s, font=fs, fill=MUTED + (255,)); yy += 40
    return Layer(img, x, y, t_in, t_out, 'card', f'list:{index}'), h
def heading(text, x, y, t_in, t_out, size=46):
    f = font(size, True); w = int(width(text, f)) + 64; img, d = panel(w, size + 44, None, 244)
    d.text((32, 18), text, font=f, fill=YELLOW + (255,)); return Layer(img, (W - w) // 2 if x == 'center' else x, y, t_in, t_out, 'card', 'heading')
def column_card(title, items, x, y, w, t_in, t_out, color=TEAL, mark='•'):
    ft, fi = font(40, True), font(34, True); rows = []
    for it in items: rows += [(k == 0, part) for k, part in enumerate(wrap(it, fi, w - 120))]
    h = 40 + 62 + 14 + len(rows) * 50 + 26
    img, d = panel(w, h, color); d.text((40, 26), title, font=ft, fill=color + (255,)); d.line((40, 90, w - 40, 90), fill=LINE + (255,), width=2); yy = 106
    for first, part in rows:
        if first: d.text((40, yy), mark, font=fi, fill=color + (255,))
        d.text((84, yy), part, font=fi, fill=INK + (255,)); yy += 50
    return Layer(img, x, y, t_in, t_out, 'card', 'column:' + title)
def bars(rows, x, y, t_in, t_out, title=None):
    """rows: [(label, value_text, fraction, role)] — a labelled bar comparison (durations)."""
    fl, fv, ft = font(34, True), font(40, True), font(36, True); w = 1040; h = (76 if title else 24) + len(rows) * 96 + 26
    img, d = panel(w, h, GREEN); yy = 26
    if title: d.text((40, yy), title, font=ft, fill=YELLOW + (255,)); yy += 58
    for label, value, frac, role in rows:
        d.text((40, yy), label, font=fl, fill=INK + (255,)); bw = max(10, int(620 * frac))
        d.rounded_rectangle((40, yy + 50, 40 + bw, yy + 76), radius=6, fill=ROLE[role] + (255,))
        d.text((40 + bw + 26, yy + 36), value, font=fv, fill=(INK if role == 'muted' else ROLE[role]) + (255,)); yy += 96
    return Layer(img, (W - w) // 2 if x == 'center' else x, y, t_in, t_out, 'card', 'bars')
def marks(line_rects, t_in, t_out, color=MARK, stagger=0.28):
    """Highlighter + underline on the real on-screen text lines (rects from the recorder)."""
    out = []
    for i, r in enumerate(line_rects):
        pad = 6; w = r['w'] + pad * 2; h = r['h'] + pad * 2 + 6
        img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 2, w - 1, h - 8), radius=6, fill=color + (70,))
        d.rounded_rectangle((0, h - 8, w - 1, h - 2), radius=3, fill=color + (255,))
        out.append(Layer(img, r['x'] - pad, r['y'] - pad, t_in + i * stagger, t_out, 'mark', 'mark'))
    return out
def tag(text, x, y, t_in, t_out, color=MARK, center=False, size=28):
    """Short label on the picture; with center the label's middle stands at x."""
    if size != 28: f = font(size, True); w = int(width(text, f)) + 48; h = int(size * 1.62); img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img); d.rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=color + (255,)); d.text((24, size * .1), text, font=f, fill=BG + (255,)); return Layer(img, x - w // 2 if center else x, y, t_in, t_out, 'card', 'tag:' + text)
    f = font(28, True); w = int(width(text, f)) + 36; img = Image.new('RGBA', (w, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, 47), radius=8, fill=color + (255,)); d.text((18, 5), text, font=f, fill=BG + (255,))
    return Layer(img, x - w // 2 if center else x, y, t_in, t_out, 'card', 'tag:' + text)
def bracket(x0, x1, y, text, t_in, t_out, color=YELLOW, size=36, above=False):
    """Bracket under (or above) a row of cards, drawn left to right, with one label for all of them."""
    k = 3; f = font(size, True); tw = int(width(text, f)) + 40; W0 = x1 - x0; H0 = 40 + size + 26; img = Image.new('RGBA', (W0 * k, H0 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(img); m = lambda v: H0 - v if above else v
    for a, b in (((6, 0), (6, 24)), ((6, 24), (W0 - 6, 24)), ((W0 - 6, 24), (W0 - 6, 0))): d.line([(a[0] * k, m(a[1]) * k), (b[0] * k, m(b[1]) * k)], fill=color + (255,), width=8 * k)
    ty = 0 if above else 36; img = img.resize((W0, H0), Image.LANCZOS); d = ImageDraw.Draw(img); d.rounded_rectangle(((W0 - tw) / 2, ty, (W0 + tw) / 2, ty + H0 - 37), radius=8, fill=color + (255,)); d.text(((W0 - tw) / 2 + 20, ty + 2), text, font=f, fill=BG + (255,))
    return Layer(img, x0, y, t_in, t_out, 'mark', 'bracket:' + text)

def grid(names, y, t_in, t_out, title=None, cols=7, cell=(236, 66), gap=14, size=32, color=YELLOW, x='center'):
    """Every name of a counted set in one panel, so that a spoken count can be seen (centred)."""
    f, ft = font(size, True), font(36, True); rows = -(-len(names) // cols); w = cols * cell[0] + (cols - 1) * gap + 64; top = 84 if title else 28; h = top + rows * cell[1] + (rows - 1) * gap + 28
    img, d = panel(w, h, color)
    if title: d.text((32, 20), title, font=ft, fill=color + (255,))
    for i, n in enumerate(names):
        cx, yy = 32 + i % cols * (cell[0] + gap), top + i // cols * (cell[1] + gap); d.rounded_rectangle((cx, yy, cx + cell[0], yy + cell[1]), radius=10, fill=(34, 40, 52, 255), outline=LINE + (255,), width=2); d.text((cx + (cell[0] - width(n, f)) / 2, yy + (cell[1] - size * 1.42) / 2), n, font=f, fill=INK + (255,))
    return Layer(img, W - 60 - w if x == 'right' else (W - w) // 2, y, t_in, t_out, 'card', 'grid')

def row_card(text, x, y, t_in, t_out, w=420, number=None, color=YELLOW, size=36, role='ink'):
    """One compact row of a list that grows with the words; the rows stay, so a short phrase can still be read."""
    f = font(size, True); h = int(size * 1.42) + 26; img, d = panel(w, h, color); x0 = 34
    if number is not None: r0 = h / 2; d.ellipse((26, r0 - 22, 70, r0 + 22), fill=color + (255,)); fn = font(30, True); d.text((48 - width(str(number), fn) / 2, r0 - 22), str(number), font=fn, fill=BG + (255,)); x0 = 86
    assert x0 + width(text, f) <= w - 20, ('row text too wide', text, w); d.text((x0, 11), text, font=f, fill=ROLE.get(role, INK) + (255,)); return Layer(img, W - 60 - w if x == 'right' else x, y, t_in, t_out, 'card', 'row:' + text)
def stepbar(names, active, y, t_in, t_out, size=36, color=YELLOW, first=False, last=False):
    """All steps on one connected line with the current one filled; one layer per state, exchanged without a fade."""
    f, fn = font(size, True), font(30, True); ws = [int(width(s, f)) + 108 for s in names]; gap = 56; w = sum(ws) + gap * (len(names) - 1) + 40; h = 92; img, d = panel(w, h, None, 244); x = 20
    for i, (s, cw) in enumerate(zip(names, ws)):
        on, done = i == active, i < active; c = BG if on else INK if done else MUTED
        if on: d.rounded_rectangle((x, 12, x + cw, h - 13), radius=12, fill=color + (255,))
        d.ellipse((x + 16, h / 2 - 22, x + 60, h / 2 + 22), fill=(BG if on else color if done else LINE) + (255,)); d.text((x + 38 - width(str(i + 1), fn) / 2, h / 2 - 22), str(i + 1), font=fn, fill=(color if on else BG) + (255,)); d.text((x + 74, h / 2 - size * .71), s, font=f, fill=c + (255,)); x += cw
        if i < len(names) - 1: d.line((x + 10, h / 2, x + gap - 22, h / 2), fill=MUTED + (255,), width=6); d.polygon([(x + gap - 8, h / 2), (x + gap - 26, h / 2 - 12), (x + gap - 26, h / 2 + 12)], fill=MUTED + (255,)); x += gap
    l = Layer(img, (W - w) // 2, y, t_in, t_out, 'still', f'steps:{active}'); l.a_in = 0.3 if first else 0; l.a_out = 0.2 if last else 0; return l

# ---------- pictograms (drawn at 4x and reduced, so edges stay smooth) ----------
def icon(name, size, color=INK, second=MUTED):
    k = 4; n = size * k; img = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(img); u = n / 100; c = color + (255,); c2 = second + (255,)
    def P(*a): return [v * u for v in a]
    if name in ('person', 'person-small'): d.ellipse(P(33, 8, 67, 42), fill=c); d.pieslice(P(14, 50, 86, 142), 180, 360, fill=c)
    elif name == 'axe':  # stone axe: strength
        d.line(P(26, 92, 66, 20), fill=(176, 128, 82, 255), width=int(9 * u)); d.polygon(P(48, 10, 86, 14, 92, 46, 62, 52, 56, 34), fill=c); d.line(P(52, 30, 66, 48), fill=c2, width=int(5 * u)); d.line(P(58, 24, 72, 44), fill=c2, width=int(5 * u))
    elif name == 'clock':  # clock with gear teeth: time and manual
        for a in range(0, 360, 45): r = math.radians(a); cx, cy = 50 + 41 * math.cos(r), 50 + 41 * math.sin(r); d.ellipse(P(cx - 8, cy - 8, cx + 8, cy + 8), fill=c2)
        d.ellipse(P(12, 12, 88, 88), fill=c); d.ellipse(P(21, 21, 79, 79), fill=BG + (255,)); d.line(P(50, 50, 50, 28), fill=c, width=int(7 * u)); d.line(P(50, 50, 66, 58), fill=c, width=int(7 * u)); d.ellipse(P(45, 45, 55, 55), fill=c)
    elif name == 'exam':  # answer sheet with a check: memory and right answers
        d.rounded_rectangle(P(20, 8, 80, 92), radius=6 * u, fill=c)
        for y in (24, 38, 52): d.line(P(32, y, 68, y), fill=BG + (255,), width=int(5 * u))
        d.line(P(36, 72, 47, 82), fill=RED + (255,), width=int(8 * u)); d.line(P(47, 82, 68, 60), fill=RED + (255,), width=int(8 * u))
    elif name == 'chip':  # AI
        for t in (28, 42, 58, 72): d.line(P(t, 4, t, 96), fill=c2, width=int(5 * u)); d.line(P(4, t, 96, t), fill=c2, width=int(5 * u))
        d.rounded_rectangle(P(16, 16, 84, 84), radius=9 * u, fill=c); f = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', int(34 * u)); w = f.getlength('AI'); d.text((50 * u - w / 2, 26 * u), 'AI', font=f, fill=BG + (255,))
    elif name == 'question': f = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', int(84 * u)); w = f.getlength('?'); d.text((50 * u - w / 2, -8 * u), '?', font=f, fill=c)
    elif name == 'heart': d.ellipse(P(12, 16, 54, 58), fill=c); d.ellipse(P(46, 16, 88, 58), fill=c); d.polygon(P(16, 46, 84, 46, 50, 90), fill=c)
    elif name == 'puzzle': d.rounded_rectangle(P(14, 30, 72, 88), radius=5 * u, fill=c); d.ellipse(P(33, 10, 55, 36), fill=c); d.ellipse(P(64, 48, 92, 72), fill=c)
    elif name == 'star': d.polygon([v * u for a in range(10) for v in (50 + (44 if a % 2 == 0 else 19) * math.sin(math.pi * a / 5), 52 - (44 if a % 2 == 0 else 19) * math.cos(math.pi * a / 5))], fill=c)
    elif name == 'x': d.line(P(20, 20, 80, 80), fill=c, width=int(15 * u)); d.line(P(80, 20, 20, 80), fill=c, width=int(15 * u))
    elif name == 'o': d.ellipse(P(14, 14, 86, 86), outline=c, width=int(14 * u))
    return img.resize((size, size), Image.LANCZOS)
def icon_card(name, title, lines, x, y, t_in, t_out, w=400, color=YELLOW, size=150):
    """Pictogram above a title and short lines (era cards, the three questions)."""
    ft, fl = font(40, True), font(32, True); h = 34 + size + 20 + 56 + len(lines) * 46 + 26; img, d = panel(w, h, None); d.rounded_rectangle((0, 0, w - 1, 9), radius=5, fill=color + (255,))
    ic = icon(name, size, color if name in ('question', 'heart', 'puzzle', 'star', 'chip') else INK); img.alpha_composite(ic, ((w - size) // 2, 34)); yy = 34 + size + 16; d.text(((w - width(title, ft)) / 2, yy), title, font=ft, fill=color + (255,)); yy += 60
    for l in lines: d.text(((w - width(l, fl)) / 2, yy), l, font=fl, fill=INK + (255,)); yy += 46
    return Layer(img, x, y, t_in, t_out, 'card', 'icon:' + title)
def mini_card(name, title, text, x, y, t_in, t_out, w=440, color=INK, accent=YELLOW):
    """Small icon beside two short lines: the era row once more in the recap."""
    img, d = panel(w, 118, None); d.rounded_rectangle((0, 0, w - 1, 8), radius=4, fill=accent + (255,)); img.alpha_composite(icon(name, 76, color), (22, 24)); d.text((116, 18), title, font=font(26), fill=MUTED + (255,)); d.text((116, 52), text, font=font(36, True), fill=color + (255,)); assert 116 + width(text, font(36, True)) <= w - 12, text
    return Layer(img, x, y, t_in, t_out, 'card', 'mini:' + title)
def node(name, title, x, y, t_in, t_out, color=INK, count=1, size=120):
    """Person or AI pictogram(s) with a name under it; (x, y) is the centre of the pictogram."""
    f = font(36, True); w = max(int(width(title, f)), count * (size + 16)) + 40; img = Image.new('RGBA', (w, size + 66), (0, 0, 0, 0)); d = ImageDraw.Draw(img); ic = icon(name, size, color); total = count * size + (count - 1) * 16
    for i in range(count): img.alpha_composite(ic, ((w - total) // 2 + i * (size + 16), 0))
    d.text(((w - width(title, f)) / 2, size + 10), title, font=f, fill=color + (255,)); return Layer(img, x - w // 2, y - size // 2, t_in, t_out, 'card', 'node:' + title)
def arrow(x0, y0, x1, y1, t_in, t_out, color=YELLOW, thick=12, text=None):
    """Straight arrow drawn from start to end while it is spoken (left-to-right or right-to-left wipe)."""
    k = 3; pad = 40; L, T = min(x0, x1) - pad, min(y0, y1) - pad - (50 if text else 0); W0, H0 = abs(x1 - x0) + 2 * pad, abs(y1 - y0) + 2 * pad + (50 if text else 0); img = Image.new('RGBA', (W0 * k, H0 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    a = math.atan2(y1 - y0, x1 - x0); hx, hy = x1 - 34 * math.cos(a), y1 - 34 * math.sin(a); S = lambda x, y: ((x - L) * k, (y - T) * k); d.line([S(x0, y0), S(hx, hy)], fill=color + (255,), width=thick * k)
    d.polygon([S(x1, y1), S(hx - 24 * math.sin(a), hy + 24 * math.cos(a)), S(hx + 24 * math.sin(a), hy - 24 * math.cos(a))], fill=color + (255,)); img = img.resize((W0, H0), Image.LANCZOS)
    if text: d = ImageDraw.Draw(img); f = font(32, True); d.text(((W0 - width(text, f)) / 2, 14), text, font=f, fill=color + (255,), stroke_width=4, stroke_fill=BG + (255,))
    l = Layer(img, L, T, t_in, t_out, 'mark', 'arrow'); l.reverse = x1 < x0; return l
def ring(cx, cy, rx, ry, t_in, t_out, color=MARK, text=None, side='top'):
    """Thick hollow ellipse on the narrated object, with a short label."""
    k = 3; f = font(34, True); tw = int(width(text, f)) + 28 if text else 0; W0 = max(2 * rx, tw) + 24; H0 = 2 * ry + 24 + (58 if text else 0); img = Image.new('RGBA', (W0 * k, H0 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(img); top = 58 if text and side == 'top' else 0
    box = ((W0 / 2 - rx) * k, (top + 12) * k, (W0 / 2 + rx) * k, (top + 12 + 2 * ry) * k); d.ellipse(box, outline=BG + (170,), width=14 * k); d.ellipse((box[0] + 3 * k, box[1] + 3 * k, box[2] - 3 * k, box[3] - 3 * k), outline=color + (255,), width=8 * k); img = img.resize((W0, H0), Image.LANCZOS)
    if text: d = ImageDraw.Draw(img); ty = 0 if side == 'top' else H0 - 50; d.rounded_rectangle(((W0 - tw) / 2, ty, (W0 + tw) / 2, ty + 48), radius=8, fill=color + (255,)); d.text(((W0 - tw) / 2 + 14, ty + 1), text, font=f, fill=BG + (255,))
    return Layer(img, cx - W0 // 2, cy - ry - 12 - top, t_in, t_out, 'mark', 'ring:' + (text or ''))
def stamp(name, text, x, y, t_in, t_out, color=RED):
    """Verdict on one of the small games: cross or circle with a word. (x, y) is the centre."""
    f = font(44, True); w = int(width(text, f)) + 130; img, d = panel(w, 96, None, 240); d.rounded_rectangle((0, 0, w - 1, 95), radius=16, outline=color + (255,), width=6); img.alpha_composite(icon(name, 60, color), (22, 18)); d.text((98, 18), text, font=f, fill=color + (255,)); return Layer(img, x - w // 2, y - 48, t_in, t_out, 'card', 'stamp:' + text)
def timeline(points, x, y, w, t_in, t_out, title=None):
    """points: [(fraction, top label, under label)] on one line; all dates come from the cited article."""
    ft, fu = font(38, True), font(30, True); h = 250 if title else 200; img, d = panel(w, h, GREEN); yy = 150 if title else 100
    if title: d.text((44, 22), title, font=font(34, True), fill=YELLOW + (255,))
    a, b = 170, w - 150; d.line((a, yy, b, yy), fill=LINE + (255,), width=8); d.line((a, yy, a + (b - a) * points[-1][0], yy), fill=GREEN + (255,), width=8)
    for fr, top, under in points: cx = a + (b - a) * fr; d.ellipse((cx - 14, yy - 14, cx + 14, yy + 14), fill=YELLOW + (255,)); d.text((cx - width(top, ft) / 2, yy - 68), top, font=ft, fill=INK + (255,)); d.text((cx - width(under, fu) / 2, yy + 26), under, font=fu, fill=MUTED + (255,))
    return Layer(img, (W - w) // 2 if x == 'center' else x, y, t_in, t_out, 'card', 'timeline')

EMPTY = bytes(W * H * 4)
def frames(layers, start_frame, count, fps=60):
    """Yield raw RGBA frame bytes for frames start_frame..start_frame+count-1 (absolute video frames)."""
    last_sig, last_bytes = None, None
    for f in range(start_frame, start_frame + count):
        t = f / fps; active = [(i, s) for i, l in enumerate(layers) if (s := l.state(t)) is not None]
        sig = tuple(active)
        if sig != last_sig:
            if not active: last_bytes = EMPTY
            else:
                canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                for i, s in sorted(active, key=lambda a: (0 if layers[a[0]].kind == 'dim' else 1 if layers[a[0]].kind == 'mark' else 2)): layers[i].paint(canvas, s)
                last_bytes = canvas.tobytes()
            last_sig = sig
        yield last_bytes
def preview(layers, t, base=None):
    canvas = base.convert('RGBA') if base else Image.new('RGBA', (W, H), (40, 44, 52, 255))
    over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for l in sorted(layers, key=lambda l: (0 if l.kind == 'dim' else 1 if l.kind == 'mark' else 2)):
        s = l.state(t)
        if s is not None: l.paint(over, s)
    canvas.alpha_composite(over); return canvas

COLORS = {'yellow': YELLOW, 'title': YELLOW, 'teal': TEAL, 'red': RED, 'green': GREEN, 'ink': INK, 'muted': MUTED, 'mark': MARK}
FUNCS = {'dim': dim, 'chip': chip, 'text_card': text_card, 'number_card': number_card, 'quote_card': quote_card, 'question_card': question_card,
         'list_item': list_item, 'heading': heading, 'column_card': column_card, 'bars': bars, 'marks': marks, 'tag': tag, 'bracket': bracket, 'grid': grid, 'icon_card': icon_card, 'mini_card': mini_card, 'row_card': row_card, 'stepbar': stepbar, 'node': node, 'arrow': arrow, 'ring': ring, 'stamp': stamp, 'timeline': timeline}
def build(spec, t_in=None, t_out=None):
    """Layers for one planned element {'fn', 'a', 'k', 'tIn', 'tOut'} (colours given by role name)."""
    k = {key: (COLORS[v] if key in ('color', 'accent') and isinstance(v, str) else v) for key, v in (spec.get('k') or {}).items() if v is not None}
    out = FUNCS[spec['fn']](*spec['a'], spec['tIn'] if t_in is None else t_in, spec['tOut'] if t_out is None else t_out, **k)
    if isinstance(out, tuple): out = out[0]
    return out if isinstance(out, list) else [out]
def bounds(layer): return (layer.x, layer.y, layer.x + layer.image.width, layer.y + layer.image.height)
