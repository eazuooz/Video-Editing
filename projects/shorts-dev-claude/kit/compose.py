"""Compose one episode into the series layout (1080x1920, 60 fps): headline, per-beat sub-headline,
stage panel (actual game views or the Unity capture with anchored labels) and the fixed boxed caption.
usage: compose.py <ep> [job|render|cover]"""
import importlib.util, math, re, sys
from common import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from voice import spoken, CLEAN, voice_matches

W, H, FPS = 1080, 1920, 60
PX, PY, PW, PH = 48, 396, 984, 984          # navy panel
CHIP = 76; CX, CY, CW, CHh = PX, PY + CHIP, 984, 908   # stage content rect
HEAD = 0.30                                  # seconds before the first word
COL = dict(white='#f5f5f5', gold='#edce83', mint='#79e3ce', navy='#101d32', ink='#0b2033', red='#ff7a6b', cyan='#6ceaff', yellow='#ffdf59',
           green='#7be495', orange='#ffa45c', black='#000000', grey='#9fb0c8', pink='#ff9ad5')
EMPH = dict(t='#0b6b66', r='#1a7f37', p='#b42318')   # caption role colours: term / result / problem
FONT = 'C:/Windows/Fonts/malgunbd.ttf'
_f = {}
def font(n):
    if n not in _f: _f[n] = ImageFont.truetype(FONT, n)
    return _f[n]
def col(c): return COL.get(c, c)
def tw(d, s, f): b = d.textbbox((0, 0), s, font=f); return b[2] - b[0], b
def center(d, x, y, s, f, fill):
    w, b = tw(d, s, f); d.text((round(x - (b[0] + b[2]) / 2), round(y - (b[1] + b[3]) / 2)), s, font=f, fill=fill)

# ---------- timeline ----------
def timeline(ep):
    pl = plan(ep); tm = read(AUD / f'{ep:03}' / 'timing.json'); assert voice_matches(tm, pl), 'timing is older than the script lines'
    lines = {l['id']: l for l in pl['lines']}; cues = []
    for c in tm['cues']:
        a = 0 if not cues else round((c['start'] + HEAD) * FPS); b = round((c['end'] + HEAD) * FPS)
        cues.append(dict(lines[c['id']], a=a, b=b))
    for c, n in zip(cues, cues[1:]): c['b'] = n['a']
    runs = []
    for c in cues:
        if runs and runs[-1]['shot'] == c['shot']: runs[-1]['b'] = c['b']; runs[-1]['cues'].append(c)
        else: runs.append(dict(shot=c['shot'], a=c['a'], b=c['b'], cues=[c]))
    names = [r['shot'] for r in runs]; assert len(set(names)) == len(names), 'a shot id must be one contiguous run'
    return pl, cues, runs, cues[-1]['b']

def planned_seconds(pl, shot): s = [max(0.9, len(spoken(l['ko'])) * 0.115) for l in pl['lines'] if l['shot'] == shot]; s[-1] += 0.3 + pl['shots'][shot].get('after', 0); return s
def cue_starts(lengths):
    """Start of each cue inside its shot as a 0..1 fraction (k1 = 0), so the scene can act on the spoken line."""
    tot = sum(lengths); acc = 0; out = {}
    for i, n in enumerate(lengths, 1): out[f'k{i}'] = acc / tot; acc += n
    return out
def job(ep, mode='full', samples=3):
    """Write the Unity job (demo shots in timeline order). In pilot mode before narration exists, use planned seconds."""
    from unity_run import write_job
    pl = plan(ep)
    if mode == 'full': _, _, runs, _ = timeline(ep); shots = [dict(name=r['shot'], frames=r['b'] - r['a'], p=dict(pl['shots'][r['shot']].get('p', {}), **cue_starts([c['b'] - c['a'] for c in r['cues']]))) for r in runs if pl['shots'][r['shot']]['type'] == 'demo']
    else:
        order = []; [order.append(l['shot']) for l in pl['lines'] if l['shot'] not in order]
        try: secs = {r['shot']: [(c['b'] - c['a']) / FPS for c in r['cues']] for r in timeline(ep)[2]}          # real lengths once the voice exists
        except (FileNotFoundError, AssertionError): secs = {k: planned_seconds(pl, k) for k in order}
        shots = [dict(name=k, frames=round(60 * sum(secs[k])), p=dict(pl['shots'][k].get('p', {}), **cue_starts(secs[k]))) for k in order if pl['shots'][k]['type'] == 'demo']
    out = CAP / f'{ep:03}' / mode; out.mkdir(parents=True, exist_ok=True); write_job(out / 'job.txt', mode, out, shots, samples); return out

# ---------- drawing toolkit ----------
class Kit:
    def __init__(self, d, ox=0, oy=0): self.d = d; self.ox = ox; self.oy = oy
    def tag(self, x, y, s, color='white', size=36, bg='ink'):
        f = font(size); w, b = tw(self.d, s, f); k = w // 2 + 14; x += self.ox; y += self.oy
        x = min(max(x, k + 6), CW - k - 6) if self.ox == 0 else x
        self.d.rounded_rectangle((x - k, y - size // 2 - 9, x + k, y + size // 2 + 9), 12, fill=col(bg)); center(self.d, x, y, s, f, col(color))
    def text(self, x, y, s, color='white', size=36, stroke=3):
        f = font(size); w, b = tw(self.d, s, f); self.d.text((round(x + self.ox - (b[0] + b[2]) / 2), round(y + self.oy - (b[1] + b[3]) / 2)), s, font=f, fill=col(color), stroke_width=stroke, stroke_fill=col('ink'))
    def line(self, a, b, color='gold', w=5, dash=None):
        a = (a[0] + self.ox, a[1] + self.oy); b = (b[0] + self.ox, b[1] + self.oy)
        if not dash: self.d.line([a, b], fill=col(color), width=w); return
        L = math.dist(a, b); n = max(1, int(L / (dash[0] + dash[1])))
        for i in range(n + 1):
            s = i * (dash[0] + dash[1]); e = min(L, s + dash[0])
            if s >= L: break
            self.d.line([(a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L), (a[0] + (b[0] - a[0]) * e / L, a[1] + (b[1] - a[1]) * e / L)], fill=col(color), width=w)
    def arrow(self, a, b, color='gold', w=6, head=18):
        self.line(a, b, color, w); ang = math.atan2(b[1] - a[1], b[0] - a[0]); bx, by = b[0] + self.ox, b[1] + self.oy
        self.d.polygon([(bx, by), (bx - head * math.cos(ang - .45), by - head * math.sin(ang - .45)), (bx - head * math.cos(ang + .45), by - head * math.sin(ang + .45))], fill=col(color))
    def ring(self, x, y, r, color='gold', w=6):
        x += self.ox; y += self.oy; self.d.ellipse((x - r, y - r, x + r, y + r), outline=col(color), width=w)
    def box(self, x0, y0, x1, y1, color='gold', w=5, fill=None):
        self.d.rounded_rectangle((x0 + self.ox, y0 + self.oy, x1 + self.ox, y1 + self.oy), 10, outline=col(color), width=w, fill=fill and col(fill))
    def bar(self, x, y, w, h, frac, color='mint', label=None, bg='ink'):
        x += self.ox; y += self.oy; self.d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=col(bg), outline=col('grey'), width=2)
        if frac > 0.01: self.d.rounded_rectangle((x + 3, y + 3, x + 3 + (w - 6) * min(1, frac), y + h - 3), max(1, h // 2 - 3), fill=col(color))
        if label: self.text(x - self.ox + w / 2, y - self.oy - 24, label, 'white', 28, 2)

def draw_items(K, items, u, t, marks, vals, ci=None):
    for it in items or []:
        if ci is not None and 'c' in it and not (it['c'][0] <= ci <= it['c'][1]): continue
        a, b = it.get('u', [0, 1]); ts = it.get('s')
        if ts is not None and not (ts[0] <= t <= ts[1]): continue
        if not (a <= u <= b): continue
        def pt(key):
            v = it.get(key)
            if isinstance(v, str):
                m = marks.get(v); return None if m is None or not m[2] else (m[0], m[1])
            return None if v is None else tuple(v)
        kind = it['t']; c = it.get('color', 'white')
        try:
            if kind in ('tag', 'text', 'ring', 'val'):
                p = pt('at')
                if p is None: continue
                x, y = p[0] + it.get('dx', 0), p[1] + it.get('dy', 0); s = it.get('text', '')
                if '{' in s: s = s.format(**vals)
                if kind == 'tag': K.tag(x, y, s, c, it.get('size', 34))
                elif kind in ('text', 'val'): K.text(x, y, s, c, it.get('size', 36))
                else: K.ring(x, y, it.get('r', 40), c, it.get('w', 6))
            elif kind in ('line', 'arrow'):
                pa, pb = pt('a'), pt('b')
                if pa is None or pb is None: continue
                (K.arrow if kind == 'arrow' else K.line)(pa, pb, c, it.get('w', 5), *([it['dash']] if kind == 'line' and it.get('dash') else []))
            elif kind == 'box': x0, y0, x1, y1 = it['rect']; K.box(x0, y0, x1, y1, c, it.get('w', 5))
            elif kind == 'bar': x, y = it['xy']; K.bar(x, y, it.get('w', 300), it.get('h', 26), vals.get(it['key'], 0) / it.get('max', 1), c, it.get('label'))
        except KeyError: pass

# ---------- static layers ----------
_base = {}
def base(pl, sub, left, right, kind):
    key = (sub, left, right, kind)
    if key not in _base:
        im = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
        h1, h2 = pl['headline']; f1 = font(66 if tw(d, h1, font(66))[0] <= 1000 else 58); f2 = font(54 if tw(d, h2, font(54))[0] <= 1000 else 46)
        center(d, W / 2, 135, h1, f1, col('white')); center(d, W / 2, 238, h2, f2, col('gold'))
        if sub: center(d, W / 2, 343, sub, font(44 if tw(d, sub, font(44))[0] <= 980 else 38), col('mint'))
        d.rectangle((PX, PY, PX + PW - 1, PY + PH - 1), fill=col('navy'))
        fl = font(32); wl, _ = tw(d, left, fl); d.text((PX + 50, PY + 20), left, font=fl, fill=col('mint' if kind == 'demo' else 'cyan'))
        d.line([(PX + 50 + wl + 34, PY + 18), (PX + 50 + wl + 34, PY + 60)], fill='#5b6b85', width=3)
        fr = font(34 if tw(d, right, font(34))[0] <= PW - wl - 190 else 28); wr, _ = tw(d, right, fr)
        x0 = PX + 50 + wl + 68; center(d, x0 + (PX + PW - 30 - x0) / 2, PY + 39, right, fr, col('gold'))
        _base[key] = np.asarray(im).copy()
        if len(_base) > 64: _base.pop(next(iter(_base)))
    return _base[key]
def caption_sprite(text):
    """Boxed white caption with forest shadow; one optional emphasised span {t|..} {r|..} {p|..}."""
    parts = []; pos = 0
    for m in CLEAN.finditer(text):
        if m.start() > pos: parts.append((text[pos:m.start()], '#101010'))
        parts.append((m.group(1), EMPH[m.group(0)[1]])); pos = m.end()
    if pos < len(text): parts.append((text[pos:], '#101010'))
    plain = ''.join(p for p, _ in parts); f = font(50); probe = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    if tw(probe, plain, f)[0] > 900: f = font(44)
    rows = [parts]
    if tw(probe, plain, f)[0] > 900:      # two balanced rows at a space
        words = plain.split(' '); spans, q = [], 0
        for w, c in parts:
            if c != '#101010': spans.append((q, q + len(w)))
            q += len(w)
        def cost(i):                      # even halves, but rather after a comma or full stop, never next to a one-letter word or inside an emphasised phrase
            wa, wb = tw(probe, ' '.join(words[:i]), f)[0], tw(probe, ' '.join(words[i:]), f)[0]
            at = len(' '.join(words[:i])); return (260 if any(x < at < y for x, y in spans) else 0) + abs(wa - wb) - (320 if words[i - 1][-1] in ',.?!' else 0) + (200 if len(words[i].strip(',.?!')) == 1 and words[i - 1][-1] not in ',.?!' else 0) + (200 if len(words[i - 1].strip(',.?!')) == 1 else 0) + (5000 if max(wa, wb) > lim else 0)
        wide = lambda i: max(tw(probe, ' '.join(words[:i]), f)[0], tw(probe, ' '.join(words[i:]), f)[0])
        for size, lim in ((44, 900), (44, 960), (40, 960)):      # a very long line first gets a little more width, then a smaller font
            f = font(size); best = min(range(1, len(words)), key=cost)
            if wide(best) <= lim: break
        assert wide(best) <= 960, 'caption is too long for two rows: ' + plain
        cut = len(' '.join(words[:best]))
        r1, r2, n = [], [], 0
        for s, c in parts:
            if n + len(s) <= cut: r1.append((s, c))
            elif n >= cut: r2.append((s.lstrip() if not r2 else s, c))
            else: r1.append((s[:cut - n], c)); r2.append((s[cut - n:].lstrip(), c))
            n += len(s)
        rows = [r1, r2]
    widths = [sum(tw(probe, s, f)[0] for s, _ in r) for r in rows]; lh = f.size + 16; bw = max(widths) + 56; bh = lh * len(rows) + 26
    im = Image.new('RGBA', (bw + 20, bh + 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((14, 20, bw + 18, bh + 20), fill='#12492f'); d.rectangle((0, 0, bw, bh), fill='#ffffff', outline='#0d1b2a', width=4)
    for i, (r, wd) in enumerate(zip(rows, widths)):
        x = (bw - wd) / 2; y = 13 + i * lh
        for s, c in r: d.text((x, y), s, font=f, fill=c); x += tw(probe, s, f)[0]
    return np.asarray(im).copy()
def blend(frame, sprite, x, y):
    h, w = sprite.shape[:2]; x = int(x); y = int(y); x0, y0 = max(0, x), max(0, y); x1, y1 = min(frame.shape[1], x + w), min(frame.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = sprite[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4].astype(np.uint16); dst = frame[y0:y1, x0:x1]
    dst[...] = ((s[..., :3].astype(np.uint16) * a + dst.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)
_cat = {}
def cat(name):
    if name not in _cat:
        im = Image.open(R / 'shared/assets/branding/cat-reactions-v1' / (name + '.png')).convert('RGBA'); im.thumbnail((170, 170), Image.Resampling.LANCZOS); _cat[name] = np.asarray(im).copy()
    return _cat[name]

# ---------- game views ----------
def game_views(shot):
    """Stacked views of the 1920x1080 source. Each view: crop xywh -> dest x,y,w,h inside the 984x908 stage."""
    lay = shot.get('layout', 'full+zoom')
    if lay == 'full+zoom':
        x, y, w, h = shot['zoom']; zh = round(CW * h / w); zh -= zh % 2; gap = 46
        fw = CW
        while round(fw * 9 / 16) + gap + zh > CHh and fw > 520: fw -= 8
        fh = round(fw * 9 / 16); fh -= fh % 2; assert fh + gap + zh <= CHh, 'zoom crop is too tall for the stage'
        top = (CHh - fh - gap - zh) // 2
        return [dict(crop=(0, 0, 1920, 1080), x=(CW - fw) // 2, y=top, w=fw, h=fh), dict(crop=(x, y, w, h), x=0, y=top + fh + gap, w=CW, h=zh)], top + fh
    if lay == 'stack':   # two parts of the same moment, one above the other (for example the action and a small meter far away from it)
        hs = [round(CW * c[3] / c[2]) // 2 * 2 for c in shot['stack']]; gap = 46; top = (CHh - sum(hs) - gap) // 2; assert top >= 0, 'stacked crops are too tall for the stage'
        return [dict(crop=tuple(c), x=0, y=top + i * (hs[0] + gap), w=CW, h=hs[i]) for i, c in enumerate(shot['stack'])], top + hs[0]
    x, y, w, h = shot.get('crop', (0, 0, 1920, 1080)); ch = round(CW * h / w); ch -= ch % 2; assert ch <= CHh, 'crop too tall'
    views = [dict(crop=(x, y, w, h), x=0, y=(CHh - ch) // 2, w=CW, h=ch, gamma=shot.get('gamma'), look=shot.get('look'))]   # gamma: optional brightness lift for very dark footage; look: optional ffmpeg eq settings for washed-out footage
    i = shot.get('inset')   # a window over the picture with another part of the same frame enlarged, such as a small caption box: {"crop": [x, y, w, h], "at": [left, top, width], "s": [from, to]}
    if i: iw = i['at'][2]; views.append(dict(crop=tuple(i['crop']), x=i['at'][0], y=i['at'][1], w=iw, h=round(iw * i['crop'][3] / i['crop'][2]) // 2 * 2, gamma=i.get('gamma'), s=i.get('s', [0, 1e9])))
    return views, None
def game_reader(src, start, frames, views, rate=1):
    chain = ';'.join(f"[v{i}]crop={v['crop'][2]}:{v['crop'][3]}:{v['crop'][0]}:{v['crop'][1]},scale={v['w']}:{v['h']}:flags=lanczos{',eq=gamma=' + str(v['gamma']) if v.get('gamma') else ''}{',eq=' + v['look'] if v.get('look') else ''},pad={CW}:{v['h']}:{v['x']}:0:color=0x101d32[o{i}]" for i, v in enumerate(views))
    fc = f'[0:v]' + (f'setpts=(PTS-STARTPTS)/{rate},' if rate != 1 else '') + f'fps={FPS},split={len(views)}' + ''.join(f'[v{i}]' for i in range(len(views))) + ';' + chain + ';' + ''.join(f'[o{i}]' for i in range(len(views))) + (f'vstack={len(views)}[o]' if len(views) > 1 else 'null[o]')
    tot = sum(v['h'] for v in views)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{start:.4f}', '-i', str(src), '-filter_complex', fc, '-map', '[o]', '-frames:v', str(frames), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=1 << 24)
    return p, tot
def paste_views(stage, buf, views, t=0.0):
    yy = 0
    for v in views:
        if 's' not in v: stage[v['y']:v['y'] + v['h']] = buf[yy:yy + v['h']]
        elif v['s'][0] <= t <= v['s'][1]:
            x, y, w, h = (v[k] for k in 'xywh')
            for g, c in ((13, (16, 29, 50)), (7, (255, 255, 255))): stage[max(0, y - g):y + h + g, max(0, x - g):x + w + g] = c
            stage[y:y + h, x:x + w] = buf[yy:yy + h, x:x + w]
        yy += v['h']
def map_mark(it, v):
    """Map a mark given in source pixels into one view; None when its anchor falls outside the view."""
    sc = v['w'] / v['crop'][2]; q = dict(it); fx = lambda p: [v['x'] + (p[0] - v['crop'][0]) * sc, v['y'] + (p[1] - v['crop'][1]) * sc]
    for key in ('at', 'a', 'b'):
        if key in it: q[key] = fx(it[key])
    if 'r' in it: q['r'] = it['r'] * sc
    if 'rect' in it: q['rect'] = fx(it['rect'][:2]) + fx(it['rect'][2:])
    p0 = q.get('at') or q.get('a') or q['rect'][:2]
    if not (v['x'] - 20 <= p0[0] <= v['x'] + v['w'] + 20 and v['y'] - 20 <= p0[1] <= v['y'] + v['h'] + 20): return None
    q.pop('s', None); return q
def source_file(sid):
    for root in (GAME, GPT / 'game'):
        e = root / sid / 'evidence.json'
        if e.exists(): return root / sid / read(e)['name'], read(e)
    raise FileNotFoundError(sid)

def game_overlay(d, K, sh, views, split_y, t):
    if split_y is not None:
        center(d, CW / 2, split_y + 23, sh.get('zoomLabel', '같은 순간 · 부분 확대'), font(28), col('white'))
        if 'zoom' not in sh: sh = dict(sh, zoom=None)
        v = views[0]; zx, zy, zw, zh = sh['zoom'] or (0, 0, 0, 0); s = v['w'] / 1920; x0, y0, x1, y1 = v['x'] + zx * s, v['y'] + zy * s, v['x'] + (zx + zw) * s, v['y'] + (zy + zh) * s; L = 22
        for (px, py, sx, sy) in () if not sh['zoom'] else ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): d.line([(px + sx * L, py), (px, py), (px, py + sy * L)], fill=col('yellow'), width=5)
    for it in sh.get('marks', []):
        ts = it.get('s', [0, 1e9])
        if not (ts[0] <= t <= ts[1]): continue
        for v in views:
            q = map_mark(it, v)
            if q is not None: draw_items(K, [q], 0, 0, {}, {})
# ---------- render ----------
def hook(ep, name='draw'):
    f = P / 'plans' / f'{ep:03}_draw.py'
    if not f.exists(): return None
    spec = importlib.util.spec_from_file_location(f'draw{ep}', f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return getattr(m, name, None)
PARTS = 4
def split_runs(runs, n):
    """Contiguous groups of shots with the smallest possible longest group."""
    from itertools import combinations
    sizes = [r['b'] - r['a'] for r in runs]; n = min(n, len(runs))
    cuts = min(combinations(range(1, len(runs)), n - 1), key=lambda c: max(sum(sizes[a:b]) for a, b in zip((0,) + c, c + (len(runs),))))
    return list(zip((0,) + cuts, cuts + (len(runs),)))
def render_parallel(ep):
    """Render groups of shots in separate processes, join the encoded parts without re-encoding, then add the mixed audio."""
    pl, cues, runs, total = timeline(ep); groups = split_runs(runs, PARTS); out = WORK / f'{ep:03}'; out.mkdir(parents=True, exist_ok=True)
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, str(ep), 'part', str(i), str(len(groups))]) for i in range(len(groups))]
    codes = [p.wait() for p in ps]; assert not any(codes), ('a render part failed', codes)
    for name in ('clean', 'captioned'):
        lst = out / f'parts-{name}.txt'; lst.write_text(''.join(f"file 'part{i}-{name}.mp4'\n" for i in range(len(groups))), encoding='utf-8', newline='\n')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-i', str(AUD / f'{ep:03}' / 'master.m4a'), '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', str(out / f'{name}.mp4')], check=True)
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', str(out / f'{name}.mp4')], capture_output=True, text=True, check=True).stdout.strip()); assert n == total, (name, n, total)
        for i in range(len(groups)): (out / f'part{i}-{name}.mp4').unlink()
        lst.unlink()
    write_records(ep, pl, cues, runs, total, out)
def write_records(ep, pl, cues, runs, total, out):
    shots_meta = [dict(shot=r['shot'], type=pl['shots'][r['shot']]['type'], a=r['a'], b=r['b'], seconds=(r['b'] - r['a']) / FPS) for r in runs]
    def stamp(fr): ms = round(fr * 1000 / FPS); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    for lang in ('ko', 'en'):
        (out / f'{lang}.srt').write_text('\n'.join(f"{i}\n{stamp(c['a'])} --> {stamp(c['b'])}\n{spoken(c[lang])}\n" for i, c in enumerate(cues, 1)), encoding='utf-8', newline='\n')
    game_frames = sum(s['b'] - s['a'] for s in shots_meta if s['type'] == 'game')
    store(out / 'edit.json', dict(ep=ep, frames=total, seconds=total / FPS, shots=shots_meta, gameFrames=game_frames, demoFrames=total - game_frames, gameShare=round(game_frames / total, 4), cues=[dict(id=c['id'], a=c['a'], b=c['b'], shot=c['shot']) for c in cues], planSha=sha(P / 'plans' / f'{ep:03}.json')))
    print('rendered', total, 'frames', round(total / FPS, 2), 's  game share', round(game_frames / total, 3))
def render(ep, only=None, part=None):
    check_storage(); pl, cues, runs, total = timeline(ep); cap = CAP / f'{ep:03}' / 'full'; custom = hook(ep); on_game = hook(ep, 'game')
    trace = [json.loads(l) for l in (cap / 'trace.jsonl').read_text(encoding='utf-8').splitlines()] if (cap / 'trace.jsonl').exists() else []
    demo_total = sum(r['b'] - r['a'] for r in runs if pl['shots'][r['shot']]['type'] == 'demo'); assert len(trace) == demo_total, ('capture does not match the narration timing', len(trace), demo_total)
    out = WORK / f'{ep:03}'; out.mkdir(parents=True, exist_ok=True); audio = AUD / f'{ep:03}' / 'master.m4a'
    enc = lambda name: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *(['-i', str(audio), '-map', '0:v', '-map', '1:a'] if part is None else []), '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', *(['-c:a', 'copy'] if part is None else []), '-frames:v', str(sum(r['b'] - r['a'] for r in runs)), '-movflags', '+faststart', str(out / name)], stdin=subprocess.PIPE, bufsize=1 << 24)
    g = 0; step = 0
    if part is not None:
        lo, hi = split_runs(runs, part[1])[part[0]]; before = [r for r in runs[:lo] if pl['shots'][r['shot']]['type'] == 'demo']; g = sum(r['b'] - r['a'] for r in before); step = len(before); runs = runs[lo:hi]; demo_total = sum(r['b'] - r['a'] for r in runs if pl['shots'][r['shot']]['type'] == 'demo')
    pre = '' if part is None else f'part{part[0]}-'; clean, capd = (None, None) if only else (enc(pre + 'clean.mp4'), enc(pre + 'captioned.mp4'))
    demo = subprocess.Popen(['ffmpeg', '-v', 'error', *(['-ss', f'{(g - 0.5) / FPS:.6f}'] if g else []), '-i', str(cap / 'demo.mp4'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=1 << 24) if demo_total else None
    samples = {}
    for r in runs:
        sh = pl['shots'][r['shot']]; n = r['b'] - r['a']; kind = sh['type']
        if kind == 'demo': step += 1; left = sh.get('engine', 'Unity 3D'); right = f"{step:02}   {sh['chip']}"
        else:
            left = sh.get('gameKo') or pl['gameKo']; right = sh['chip']; src, ev = source_file(sh['src']); views, split_y = game_views(sh); reader, tot = game_reader(src, sh['in'], n, views, sh.get('rate', 1))
        sprites = {c['id']: caption_sprite(c['ko']) for c in r['cues']}
        for i in range(n):
            fidx = r['a'] + i; cue = next(c for c in r['cues'] if c['a'] <= fidx < c['b']); u = i / max(1, n - 1); t = i / FPS
            frame = base(pl, cue.get('sub', sh.get('sub', '')), left, right, kind).copy(); stage = frame[CY:CY + CHh, CX:CX + CW]
            if kind == 'demo':
                raw = demo.stdout.read(CW * CHh * 3); assert len(raw) == CW * CHh * 3, 'demo stream ended early'
                stage[...] = np.frombuffer(raw, np.uint8).reshape(CHh, CW, 3); tr = trace[g]; assert tr['shot'] == r['shot'], (tr['shot'], r['shot']); g += 1
                marks = {k: v for k, v in tr.items() if isinstance(v, list)}; vals = {k: v for k, v in tr.items() if isinstance(v, (int, float, str))}
                if sh.get('overlay') or custom:
                    im = Image.fromarray(stage); K = Kit(ImageDraw.Draw(im)); draw_items(K, sh.get('overlay'), u, t, marks, vals, r['cues'].index(cue) + 1)
                    if custom: custom(K, r['shot'], u, t, marks, vals, cue)
                    stage[...] = np.asarray(im)
            else:
                raw = reader.stdout.read(CW * tot * 3); assert len(raw) == CW * tot * 3, ('game stream ended early', r['shot'], i)
                buf = np.frombuffer(raw, np.uint8).reshape(tot, CW, 3); paste_views(stage, buf, views, t)
                im = Image.fromarray(stage); d = ImageDraw.Draw(im); K = Kit(d); game_overlay(d, K, sh, views, split_y, t)
                if on_game: on_game(K, r['shot'], t)
                stage[...] = np.asarray(im)
            if sh.get('cat') and t < sh.get('catSeconds', 2.4): cs = cat(sh['cat']); blend(frame, cs, CX + 14, CY + 10 if sh.get('catAt') != 'bottom' else CY + CHh - cs.shape[0] - 12)   # 'bottom' keeps evidence in the top-left corner visible
            if only is not None:
                if fidx in only: sp = sprites[cue['id']]; fr = frame.copy(); blend(fr, sp, (W - sp.shape[1] + 20) // 2, 1600 - sp.shape[0] // 2); samples[fidx] = fr
                continue
            clean.stdin.write(frame.tobytes()); sp = sprites[cue['id']]; blend(frame, sp, (W - sp.shape[1] + 20) // 2, 1600 - sp.shape[0] // 2); capd.stdin.write(frame.tobytes())
        if kind != 'demo': reader.stdout.close(); reader.wait()
        print('shot', r['shot'], kind, n, flush=True)
    if only is not None: return samples
    for p in (clean, capd): p.stdin.close(); assert p.wait() == 0
    if demo: demo.stdout.close(); demo.wait()
    if part is None: write_records(ep, pl, cues, runs, total, out)

def gameprev(ep, times=(0.0, 1.5, 3.0, 4.5, 6.0)):
    """Preview every game shot in the stage layout (with marks) at a few offsets; no narration needed."""
    pl = plan(ep); out = REV / f'{ep:03}'; out.mkdir(parents=True, exist_ok=True); cells = []
    for name, sh in pl['shots'].items():
        if sh['type'] != 'game': continue
        src, ev = source_file(sh['src']); views, split_y = game_views(sh); tot = sum(v['h'] for v in views)
        for t in times:
            reader, _ = game_reader(src, sh['in'] + t * sh.get('rate', 1), 1, views); raw = reader.stdout.read(CW * tot * 3); reader.wait()
            if len(raw) != CW * tot * 3: continue
            buf = np.frombuffer(raw, np.uint8).reshape(tot, CW, 3); stage = np.zeros((CHh, CW, 3), np.uint8); stage[...] = (16, 29, 50); paste_views(stage, buf, views, t)
            im = Image.fromarray(stage); d = ImageDraw.Draw(im); K = Kit(d); game_overlay(d, K, sh, views, split_y, t); on_game = hook(ep, 'game')
            if on_game: on_game(K, name, t)
            d.text((10, 8), f'{name} +{t:.1f}s (src {sh["in"] + t * sh.get("rate", 1):.2f})', font=font(26), fill='#ffff00', stroke_width=3, stroke_fill='#000000'); cells.append(im.resize((492, 454)))
    if not cells: return
    cols = len(times); sheet = Image.new('RGB', (492 * cols, 454 * ((len(cells) + cols - 1) // cols)))
    for i, c in enumerate(cells): sheet.paste(c, ((i % cols) * 492, (i // cols) * 454))
    sheet.save(out / 'gameprev.jpg', quality=88); print(out / 'gameprev.jpg')
def pilotsheet(ep, picks=None):
    """Contact sheet of the Unity pilot stills (optionally only the named ones, e.g. D3-1)."""
    d = CAP / f'{ep:03}' / 'pilot'; files = sorted(d.glob('*.png'), key=lambda f: (int(re.sub(r'\D', '', f.stem.split('-')[0]) or 0), f.stem))
    if picks: files = [f for f in files if f.stem in picks]
    cols = 6 if len(files) > 15 else 5; w, h = (410, 378) if cols == 6 else (492, 454); sheet = Image.new('RGB', (w * cols, h * ((len(files) + cols - 1) // cols)))
    pl = plan(ep); frames = {l.split('\t')[1]: int(l.split('\t')[2]) for l in (d / 'job.txt').read_text(encoding='utf-8').splitlines() if l.startswith('shot')}; tr = {}; seen = {}
    for l in ((d / 'trace.jsonl').read_text(encoding='utf-8').splitlines() if (d / 'trace.jsonl').exists() else []):
        r = json.loads(l); k = seen.get(r['shot'], 0); seen[r['shot']] = k + 1; tr[f"{r['shot']}-{k}"] = r
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB'); r = tr.get(f.stem)
        if r and im.size == (CW, CHh):  # draw the planned overlay so label placement is reviewed before the full capture
            sh = pl['shots'].get(r['shot'], {}); u = r['f'] / max(1, frames.get(r['shot'], 1) - 1)
            marks = {k: v for k, v in r.items() if isinstance(v, list)}; vals = {k: v for k, v in r.items() if isinstance(v, (int, float, str))}
            st = list(cue_starts(planned_seconds(pl, r['shot'])).values()); draw_items(Kit(ImageDraw.Draw(im)), sh.get('overlay'), u, r['f'] / FPS, marks, vals, sum(1 for v in st if v <= u + 1e-6))
            custom = hook(ep)
            if custom: said = [l for l in pl['lines'] if l['shot'] == r['shot']]; custom(Kit(ImageDraw.Draw(im)), r['shot'], u, r['f'] / FPS, marks, vals, said[max(0, sum(1 for v in st if v <= u + 1e-6) - 1)])
        im = im.resize((w, h), Image.Resampling.LANCZOS); ImageDraw.Draw(im).text((6, 4), f.stem, font=font(22), fill='#ffff00', stroke_width=2, stroke_fill='#000000'); sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    out = REV / f'{ep:03}'; out.mkdir(parents=True, exist_ok=True); sheet.save(out / 'pilot.jpg', quality=88); print(out / 'pilot.jpg')
if __name__ == '__main__':
    ep = int(sys.argv[1]); cmd = sys.argv[2] if len(sys.argv) > 2 else 'render'
    if cmd == 'job': print(job(ep, sys.argv[3] if len(sys.argv) > 3 else 'full', int(sys.argv[4]) if len(sys.argv) > 4 else 3))
    elif cmd == 'render': render_parallel(ep)
    elif cmd == 'part': render(ep, part=(int(sys.argv[3]), int(sys.argv[4])))
    elif cmd == 'gameprev': gameprev(ep)
    elif cmd == 'pilotsheet': pilotsheet(ep, sys.argv[3].split(',') if len(sys.argv) > 3 else None)
