"""Own music and long sounds for demos that are about hearing. Everything is synthesised here, no samples and no outside music.
A scene names the piece that sounds on each frame (trace value "music"); mix.py plays it there instead of the background piece.
A scene can also report loudness 0-1 and direction in degrees of one continuous sound ("amb", "ambAz"); the plan names that sound.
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
PIECES = dict(calm=calm, eerie=eerie)
_made = {}
def piece(name, sec=8.0):
    """The first `sec` seconds of a piece, peak at most 0.9; mix.py sets the loudness."""
    key = (name, round(sec, 3))
    if key not in _made: y = PIECES[name](sec); _made[key] = (y * (.9 / np.abs(y).max())).astype(np.float32)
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
