"""Own music and long sounds for demos that are about hearing. Everything is synthesised here, no samples and no outside music.
A scene names the piece that sounds on each frame (trace value "music"); mix.py plays it there instead of the background piece. A trace value "mg" (0-1) turns that piece down or up on every frame.
A scene can also report loudness 0-1 and direction in degrees of one continuous sound on every frame ("amb", "ambAz"); without a direction both ears get the same. The plan names that sound ("score": {"amb": "falls"}).
usage: score.py <piece> <seconds> <out.wav>   writes one piece for a check"""
import sys
import numpy as np
SR = 48000; FPS = 60; SPF = SR // FPS
def _n(sec): return np.arange(int(sec * SR)) / SR
def _noise(n, lo, hi, seed):
    x = np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); x *= np.exp(-((np.log2(np.maximum(f, 1)) - np.log2((lo * hi) ** .5)) / (np.log2(hi / lo) / 2)) ** 2); y = np.fft.irfft(x, n); return y / np.sqrt((y * y).mean())
def note(name):
    k = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[name[0]] + name.count('#') - name.count('b'); return 440 * 2 ** ((k + 12 * (int(name[-1]) + 1) - 69) / 12)
def bell(f, sec=1.3):
    """Toy xylophone / music box."""
    t = _n(sec); y = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.6) + .42 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 12) + .16 * np.sin(2 * np.pi * 5.40 * f * t) * np.exp(-t * 26); y[:48] *= np.linspace(0, 1, 48); return y * np.minimum(1, (sec - t) / .05)
def pluck(f, sec=.9, soft=.5, seed=1):
    """Small guitar string (Karplus-Strong, one period at a time), tuned by resampling."""
    N = int(SR / f - .5); buf = np.random.default_rng(seed).uniform(-1, 1, N)
    for _ in range(2): buf = (1 - soft) * buf + soft * np.roll(buf, 1)
    buf -= buf.mean()
    out = []; g = .996
    for _ in range(int(sec * SR / N) + 2): out.append(buf); buf = g * .5 * (buf + np.roll(buf, 1))
    y = np.concatenate(out); x = np.arange(int(sec * SR)) * (f * (N + .5) / SR); y = np.interp(x, np.arange(len(y)), y); y[:40] *= np.linspace(0, 1, 40); return y * np.minimum(1, (len(y) - np.arange(len(y))) / 2400)
def thump(f0=120, f1=52, sec=.3, d=14):
    t = _n(sec); y = np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 30)) / SR) * np.exp(-t * d); y[:60] *= np.linspace(0, 1, 60); return y
def burst(lo, hi, sec, d, seed):
    n = int(sec * SR); return .4 * _noise(n, lo, hi, seed) * np.exp(-np.arange(n) / SR * d)
class Track:
    def __init__(s, sec): s.y = np.zeros((int(sec * SR), 2))
    def put(s, y, at, gain=1.0, pan=0.0):
        a = int(at * SR); b = min(len(s.y), a + len(y))
        if a < b: th = (pan + 1) * np.pi / 4; s.y[a:b, 0] += y[:b - a] * gain * np.cos(th); s.y[a:b, 1] += y[:b - a] * gain * np.sin(th)
    def room(s, sec, wet, seed):
        n = int(sec * SR); t = np.arange(n) / SR; out = s.y.copy()
        for c in (0, 1):
            ir = _noise(n, 300, 5000, seed + c) * np.exp(-t * 6.9 / sec); ir /= np.sqrt((ir * ir).sum()); m = len(s.y) + n; out[:, c] += wet * np.fft.irfft(np.fft.rfft(s.y[:, c], m) * np.fft.rfft(ir, m), m)[:len(s.y)]
        s.y = out; return s
def calm(sec):
    """Bouncy tune in C major: toy xylophone over a small strummed guitar, 120 beats a minute."""
    T = Track(sec); chords = [('C3', 'G3', ['G4', 'C4', 'E4']), ('F3', 'C3', ['A4', 'C4', 'F4']), ('G3', 'D3', ['G4', 'B3', 'D4']), ('C3', 'G3', ['G4', 'C4', 'E4'])]
    tune = [['E5', 0, 'G5', 'E5', 'C6', 0, 'G5', 0], ['A5', 0, 'C6', 'A5', 'F5', 0, 'A5', 0], ['G5', 0, 'B5', 'G5', 'D6', 0, 'B5', 0], ['C6', 'G5', 'E5', 'G5', 'C6', 0, 'E6', 0]]
    for i in range(int(sec / .25) + 1):
        at = i * .25; bar, k = (i // 8) % 4, i % 8; b1, b2, ch = chords[bar]
        if tune[bar][k]: T.put(bell(note(tune[bar][k])), at, .55, .15)
        if k in (0, 4): T.put(pluck(note(b1 if k == 0 else b2), .5, .6, 3), at, .62, -.1); T.put(thump(), at, .34)
        if k in (2, 3, 6, 7):
            for j, s in enumerate(ch): T.put(pluck(note(s), .42, .35, 5 + j), at + .012 * j, .40 if k in (2, 6) else .24, -.3)
        if k in (2, 6): T.put(burst(1300, 3800, .10, 55, 9), at, .10, .2)
        T.put(burst(5500, 11000, .05, 90, 11 + i % 3), at, .045 if i % 2 else .028, .35)
    return T.room(.45, .14, 21).y
def eerie(sec):
    """A place that seems to hold its breath: a low minor second that beats, a thin cluster of high strings, a detuned music box, a heartbeat."""
    T = Track(sec); t = _n(sec); n = len(t); rng = np.random.default_rng(4); d = np.zeros(n)
    for f, a in ((note('D2'), 1.0), (note('Eb2') * 1.004, .8)):
        for k in range(1, 9): d += a / k ** .9 * np.sin(2 * np.pi * k * f * t + rng.uniform(0, 6.28))
    d /= np.sqrt((d * d).mean()); T.put(d * (.75 + .25 * np.sin(2 * np.pi * .31 * t)) * np.minimum(1, t / .05), 0, .10)
    w = _noise(n, 280, 620, 6) * (.5 + .5 * np.sin(2 * np.pi * .37 * t + 1.0)) + _noise(n, 700, 1500, 7) * (.5 + .5 * np.sin(2 * np.pi * .29 * t + 3.6)); T.put(w * np.minimum(1, t / .3), 0, .035, -.3)
    for i, nm in enumerate(('Ab5', 'A5', 'Bb5')):
        ph = 2 * np.pi * np.cumsum(note(nm) * (1 + .006 * np.sin(2 * np.pi * (5.3 + .4 * i) * t + i))) / SR; s = np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph); T.put(s * (.62 + .38 * np.sin(2 * np.pi * (7.4 + .7 * i) * t + 2 * i)) * np.minimum(1, .35 + t / 1.6), 0, .040, (-.5, .1, .6)[i])
    box = ['D6', 'Ab5', 'C#6', 0, 'Eb6', 'A5', 0, 0]
    for i in range(int(sec / .45) + 1):
        nm = box[i % 8]
        if nm:
            for e in range(4): T.put(bell(note(nm) * 2 ** ((9 if i % 2 else -11) / 1200), 1.6), i * .45 + .335 * e, .34 * .46 ** e, (.35, -.45, .5, -.5)[e])
    for i in range(int(sec / 1.35) + 1):
        for dt, g in ((.0, .55), (.27, .36)): T.put(thump(150, 58, .32, 11), i * 1.35 + dt, g); T.put(burst(160, 420, .12, 30, 13), i * 1.35 + dt, g * .25)
    return T.room(1.5, .30, 33).y
def lull(sec, P=.438):
    """Slow music-box lullaby of our own in three, one beat = P seconds: the same little turn again and again."""
    T = Track(sec); bars = [('C4', 'E4', 'G4', 'E5', 'G5'), ('A3', 'F4', 'A4', 'F5', 'A5'), ('B3', 'D4', 'G4', 'D5', 'G5'), ('C4', 'E4', 'G4', 'E5', 'C5')]; t = _n(sec)
    for i in range(int(sec / P) + 1):
        b = bars[(i // 3) % 4]; k = i % 3
        if k == 0: T.put(bell(note(b[4]), 1.7), i * P, .50, .15); T.put(pluck(note(b[0]) / 2, 1.1, .75, 3), i * P, .50, -.1)
        else: T.put(pluck(note(b[k]), .7, .7, 4 + k), i * P, .30, -.3)
        if k == 2: T.put(bell(note(b[3]), 1.5), i * P, .34, .25)
    for j, f in enumerate((note('C3'), note('G3'))): T.put(np.sin(2 * np.pi * f * t) * (.8 + .2 * np.sin(2 * np.pi * .4 * t + j)) * np.minimum(1, t / .4), 0, .05, (-.4, .4)[j])
    return T.room(1.1, .24, 41).y
def step(sec, P=.438):
    """Four beats to the bar, one beat = P seconds: a drum on the three jump beats, an open chord on the rest beat, and a closing chord after three bars."""
    T = Track(sec); chords = [('C3', 'G3', ['G4', 'C4', 'E4']), ('F3', 'C3', ['A4', 'C4', 'F4']), ('G3', 'D3', ['G4', 'B3', 'D4'])]
    for i in range(12):
        at = i * P; bar, k = i // 4, i % 4; b1, b2, ch = chords[bar]
        if k < 3:
            T.put(thump(130, 54, .28, 14), at, .52 if k == 0 else .36); T.put(pluck(note((b1, b1, b2)[k]), min(.5, P * 1.1), .6, 3), at, (.66, .40, .50)[k], -.1)
            for j, s in enumerate(ch): T.put(pluck(note(s), .24, .35, 5 + j), at + P / 2 + .008 * j, .24, -.3)
            T.put(burst(1300, 3800, .10, 55, 9), at + P / 2, .08, .2)
        else:
            for j, s in enumerate(ch): T.put(pluck(note(s), .9, .3, 5 + j), at + .02 * j, .50, -.25); T.put(bell(2 * note(s), min(.9, P * 1.3)), at + P * .5 + P * .14 * j, .17, .3)
            for j in range(4): T.put(burst(4200, 9500, .07, 60, 21 + j), at + P * (.25 * j), .05 + .015 * j, .4)
        if k == 0: T.put(burst(3000, 9500, .5, 9, 31), at, .10, -.2)
        T.put(burst(5500, 11000, .05, 90, 11 + i % 3), at, .035, .35)
    at = 12 * P
    if at < sec:
        T.put(thump(130, 50, .4, 9), at, .6); T.put(burst(2600, 9500, .9, 4.5, 33), at, .15)
        for j, s in enumerate(('C3', 'G3', 'C4', 'E4', 'G4', 'C5')): T.put(pluck(note(s), 1.3, .3, 5 + j), at + .012 * j, .42, -.5 + .2 * j)
        for s, g in (('C5', .34), ('E5', .22), ('C6', .16)): T.put(bell(note(s), 1.5), at, g, .2)
        w = _n(2.8)          # a soft held chord, so the ending rings out instead of stopping dead
        for j, s in enumerate(('C4', 'E4', 'G4', 'C5')): T.put(np.sin(2 * np.pi * note(s) * w) * np.minimum(1, w / .06) * np.exp(-w * .62) * (.86 + .14 * np.sin(2 * np.pi * 4.6 * w + j)) * np.minimum(1, (2.8 - w) / .2), at, .23, (-.5, .3, -.2, .5)[j])
    return T.room(.5, .15, 43).y
def saw(f, sec, d, c):
    """A buzzing synth tone; its upper partials die away faster."""
    t = _n(sec); y = sum(np.sin(2 * np.pi * k * f * t) / k * np.exp(-t * (d + c * k)) for k in range(1, max(2, min(28, int(9000 / f))))); y[:72] *= np.linspace(0, 1, 72); return y * np.minimum(1, (sec - t) / .02)
def party(sec, P=.24):
    """Loud dance tune of our own, one half beat = P seconds: drum on every beat, clap on two and four, and a busy lead between 900 and 2400 Hz, where the squeaky shoes sound too."""
    T = Track(sec); bars = [('A2', ['A4', 'C5', 'E5']), ('F2', ['A4', 'C5', 'F5']), ('C3', ['G4', 'C5', 'E5']), ('G2', ['G4', 'B4', 'D5'])]; riff = [['E6', 'C6', 'A5', 'C6', 'E6', 'D6', 'C6', 'A5'], ['F6', 'C6', 'A5', 'C6', 'F6', 'E6', 'C6', 'A5'], ['G6', 'E6', 'C6', 'E6', 'G6', 'E6', 'D6', 'C6'], ['D6', 'B5', 'G5', 'B5', 'D6', 'E6', 'D6', 'B5']]
    for i in range(int(sec / P) + 1):
        at = i * P; b = (i // 8) % 4; k = i % 8; low, ch = bars[b]
        if k % 2 == 0: T.put(thump(165, 48, .30, 12), at, .95)
        else:
            T.put(saw(note(low), .20, 6, 1.2), at, .34); T.put(burst(6500, 13000, .14, 22, 51), at, .16, .25)
            for j, s in enumerate(ch): T.put(saw(note(s), .20, 7, 1.0), at, .13, (-.5, 0, .5)[j])
        if k in (2, 6): T.put(burst(1100, 5200, .16, 24, 52), at, .46)
        for h in (0, 1): s = riff[b][(k + 3 * h) % 8]; T.put(saw(note(s), .125, 5, .5), at + h * P / 2, .20, (-.25, .25)[h]); T.put(saw(note(s) * 1.5, .125, 4, .8), at + h * P / 2, .17, (.3, -.3)[h])
        for h in (0, 1): T.put(burst(1250, 2500, .12, 6, 53 + h), at + h * P / 2, .60, (-.3, .3)[h])          # a tambourine without bells: wide noise where a toy squeak sounds
    return T.room(.35, .14, 61).y
def falls(sec, seed=5):
    """A waterfall: a low roar, a hiss whose strength wanders, and thousands of small bubbles, each a short rising tone that dies away."""
    n = int(sec * SR); t = np.arange(n) / SR; rng = np.random.default_rng(seed); y = np.zeros(n)
    for i, (lo, hi, a, r) in enumerate(((90, 260, .30, 2.2), (260, 700, .52, 3.1), (700, 1600, .55, 4.3), (1600, 3600, .56, 5.7), (3600, 9000, .44, 7.9))):
        k = int(sec * r * 2) + 4; y += a * _noise(n, lo, hi, seed + i) * np.interp(t, np.arange(k) / (r * 2), rng.uniform(.75, 1.2, k))
    for at in rng.uniform(0, max(.1, sec - .12), int(sec * 170)):
        f = 420 * 2 ** rng.uniform(0, 2.7); m = int(rng.uniform(.018, .075) * SR); q = np.arange(m) / SR; b = np.sin(2 * np.pi * f * q * (1 + rng.uniform(.5, 4) * q)) * np.exp(-q * 5.5 / q[-1]) * min(1, 900 / f) * rng.gamma(1.4, .55); b[:24] *= np.linspace(0, 1, 24); a = int(at * SR); y[a:a + m] += b[:max(0, n - a)]
    return np.repeat(y[:, None], 2, 1)
def amb_track(rows, samples, name, gain):
    """One continuous sound that follows the scene: every frame has its own loudness and direction, neighbouring frames are cross-faded."""
    import sfx
    on = [i for i, r in enumerate(rows) if r.get('amb')]; out = np.zeros((samples + 4096, 2), np.float32)
    if not on: return out[:samples]
    a = on[0]; src = PIECES[name]((on[-1] - a + 4) / FPS)[:, 0]; src = src * (.9 / np.abs(src).max()) * gain; w = np.hanning(2 * SPF + 1)[:-1]
    for i in on:
        y = src[(i - a) * SPF:(i - a + 2) * SPF] * w * rows[i]['amb']; az = rows[i].get('ambAz'); y = np.repeat(y[:, None], 2, 1) if az is None else sfx.ears(y, az); at = i * SPF - SPF // 2; k = max(0, -at); y = y[k:]; at += k; out[at:at + len(y)] += y[:max(0, len(out) - at)]
    return out[:samples]
def ear_levels(name, steps=72):
    """[direction step] -> (left, right) in dB against the same sound without a direction; the labels draw the two ear meters from this."""
    import sfx
    y = PIECES[name](1.0)[:, 0]; e = lambda x: 10 * np.log10((x * x).mean()); return [tuple(float(e(z[:, c]) - e(y)) for c in (0, 1)) for z in (sfx.ears(y, 360 * i / steps) for i in range(steps))]
PIECES = dict(calm=calm, eerie=eerie, lull=lull, step=step, party=party, falls=falls)
_made = {}
def piece(name, sec=8.0):
    """The first `sec` seconds of a piece, peak at most 0.9; mix.py sets the loudness. Digits at the end of a name set the beat in milliseconds (step285)."""
    key = (name, round(sec, 3))
    if key not in _made: k = name.rstrip('0123456789'); y = PIECES[k](sec, int(name[len(k):]) / 1000) if len(k) < len(name) else PIECES[name](sec); _made[key] = (y * (.9 / np.abs(y).max())).astype(np.float32)
    return _made[key]
def runs_of(rows, key):
    """[(first row, end row, value)] of equal neighbouring values; a row without the key ends a run."""
    out = []
    for i, r in enumerate(rows):
        v = r.get(key)
        if out and out[-1][1] == i and out[-1][2] == v: out[-1][1] = i + 1
        elif v is not None: out.append([i, i + 1, v])
    return [tuple(x) for x in out]
def music_track(rows, samples, gain_of):
    """rows: one dict per video frame (empty outside the demos). Returns the stereo track and the 0-1 curve for the background piece."""
    out = np.zeros((samples, 2), np.float32); keep = np.ones(samples, np.float32)
    for a, b, name in runs_of(rows, 'music'):
        i, j = a * SPF, min(samples, b * SPF); keep[i:j] = 0
        if not name: continue
        y = piece(name, max(8.0, (j - i) / SR + .1))[:j - i] * gain_of(name); m = min(480, len(y)); y = y.copy(); y[:m] *= np.linspace(0, 1, m)[:, None]; m = min(2880, len(y)); y[-m:] *= np.linspace(1, 0, m)[:, None]; out[i:j] += y
    if any('mg' in r for r in rows): out *= np.interp(np.arange(samples), np.arange(len(rows)) * SPF + SPF / 2, [float(r.get('mg', 1)) for r in rows])[:, None].astype(np.float32)          # the scene's own volume knob
    k = 2880; keep = np.convolve(np.pad(keep, k // 2, mode='edge'), np.ones(k) / k, 'same')[k // 2:-(k // 2)] if (keep < 1).any() else keep
    return out, keep.astype(np.float32)
def levels(name, sec=8.0, bands=14):
    """[frame][band] 0-1: how strong each pitch range of the piece really is at each video frame; the labels draw their meter from this."""
    y = piece(name, sec).mean(axis=1); W = 2048; edges = np.geomspace(110, 7000, bands + 1); f = np.fft.rfftfreq(W, 1 / SR); out = []
    for i in range(int(sec * FPS) - 3):
        s = np.abs(np.fft.rfft(y[i * SPF:i * SPF + W] * np.hanning(W))) ** 2; out.append([10 * np.log10(s[(f >= a) & (f < max(b, a + 24))].sum() + 1e-9) for a, b in zip(edges, edges[1:])])
    e = np.array(out); e = (e - (e.max(axis=0) * .5 + e.max() * .5 - 32)) / 32; return np.clip(e, 0, 1)
if __name__ == '__main__':
    import soundfile as sf
    y = piece(sys.argv[1], float(sys.argv[2])); sf.write(sys.argv[3], y, SR, subtype='PCM_16'); print(sys.argv[1], len(y) / SR, 's rms', round(float(20 * np.log10(np.sqrt((y * y).mean()))), 1), 'dB')
