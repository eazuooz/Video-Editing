"""Sound effects made from scratch for the demos. A scene names a sound on the frame it happens (trace value "snd") and mix.py places it there."""
import numpy as np
SR = 48000
def _band(n, lo, hi, seed):
    """Noise between two frequencies."""
    x = np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); x *= np.exp(-((np.log2(np.maximum(f, 1)) - np.log2((lo * hi) ** .5)) / (np.log2(hi / lo) / 2)) ** 2); y = np.fft.irfft(x, n); return y / np.abs(y).max()
def whoosh():
    n = int(.20 * SR); t = np.arange(n) / SR; u = t / t[-1]
    y = _band(n, 350, 900, 1) * (1 - u) + _band(n, 1200, 3200, 2) * u; return .52 * y * np.sin(np.pi * u ** 1.6) ** 1.5
def hit():
    n = int(.34 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * np.cumsum(46 + 120 * np.exp(-t * 34)) / SR) * np.exp(-t * 15); slap = _band(n, 500, 1700, 3) * np.exp(-t * 60); click = _band(n, 2500, 7000, 4) * np.exp(-t * 180)
    y = .62 * low + .42 * slap + .20 * click; y[:48] *= np.linspace(0, 1, 48); return .50 * y / np.abs(y).max()
def knock():
    n = int(.16 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 740 * t) * np.exp(-t * 48) + .5 * np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 70) + .25 * _band(n, 1500, 4000, 5) * np.exp(-t * 200); y[:48] *= np.linspace(0, 1, 48); return .34 * y / np.abs(y).max()
def drum():
    n = int(.55 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * np.cumsum(78 + 70 * np.exp(-t * 28)) / SR) * np.exp(-t * 8) + .35 * np.sin(2 * np.pi * 168 * t) * np.exp(-t * 14) + .30 * _band(n, 700, 2400, 6) * np.exp(-t * 80); y[:48] *= np.linspace(0, 1, 48); return .52 * y / np.abs(y).max()
def psst():
    """A breathy 'psst': two bursts of wide noise, so a tone that depends on direction has something to change."""
    n = int(.34 * SR); t = np.arange(n) / SR
    e = .7 * np.exp(-((t - .05) / .022) ** 2) + np.where(t > .10, np.minimum(1, (t - .10) / .02) * np.exp(-np.maximum(0, t - .20) * 22), 0)
    y = _band(n, 1800, 11000, 7) * e; return .24 * y / np.abs(y).max()
def soft(): return .40 * knock()
def creak():
    """An old hinge: a train of small slips that gets faster, ringing in a wooden door."""
    n = int(.85 * SR); t = np.arange(n) / SR; rate = 34 + 95 * (t / t[-1]) ** 1.6 + 9 * np.sin(2 * np.pi * 5.2 * t); ph = np.cumsum(rate) / SR; x = np.zeros(n); at = np.flatnonzero(np.diff(np.floor(ph)) > 0); x[at] = np.random.default_rng(9).uniform(.5, 1, len(at)); r = np.arange(int(.05 * SR)) / SR
    ir = sum(a * np.sin(2 * np.pi * f * r) * np.exp(-r * q) for f, a, q in ((430, .5, 70), (760, 1, 90), (1290, .8, 110), (2150, .4, 160))); y = np.convolve(x, ir)[:n] * np.sin(np.pi * np.minimum(1, t / t[-1])) ** .5; return .30 * y / np.abs(y).max()
def brass(f, sec):
    n = int(sec * SR); t = np.arange(n) / SR; b = np.minimum(1, t / .035) * np.exp(-t * 1.1); y = sum(np.sin(2 * np.pi * k * f * t + .3 * k) / k * b ** (.6 + .28 * k) for k in range(1, 11)); return y * np.minimum(1, (sec - t) / .09)
def tada():
    """Two short party-horn chords of our own: a pick-up and a long one."""
    y = np.zeros(int(1.05 * SR))
    for at, sec, notes in ((0, .13, (392.0, 493.88, 587.33)), (.15, .88, (523.25, 659.26, 783.99, 1046.5))):
        for f in notes: z = brass(f, sec); a = int(at * SR); y[a:a + len(z)] += z
    return .36 * y / np.abs(y).max()
def pluck(f):
    """One short marimba-like note, for demos where a press plays a tone."""
    n = int(.55 * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .30 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 32) + .10 * _band(n, 1500, 5000, 8) * np.exp(-t * 220); y[:72] *= np.linspace(0, 1, 72); y[-2400:] *= np.linspace(1, 0, 2400); return .30 * y / np.abs(y).max()
NOTES = [392.0, 440.0, 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]   # five-tone scale from G4 to C6
SOUNDS = dict(creak=creak, tada=tada, whoosh=whoosh, hit=hit, knock=knock, drum=drum, psst=psst, soft=soft, **{f'n{i}': (lambda f=f: pluck(f)) for i, f in enumerate(NOTES)})
REAR = ([1000, 1500, 2200, 3300, 4800, 7000, 9500, 12000], [-2.9, -2.7, -4.8, -3.6, -3.2, -4.6, -6.1, -11.9])   # back minus front, dB, from the ear-flap wave model of episode 136
def ears(y, az):
    """What reaches the left and right ear when a mono sound comes from one side: 0 front, 90 right, 180 back, -90 left. Spherical-head delay and shadow (Woodworth; Brown and Duda), duller from behind. Levels are kept as they come out."""
    th = np.deg2rad(az); lat = np.arcsin(np.clip(np.sin(th), -1, 1)); w0 = 343.0 / .0875; itd = (abs(lat) + abs(np.sin(lat))) / w0; n = len(y) + 256; F = np.fft.rfft(y, n); f = np.fft.rfftfreq(n, 1 / SR); w = 2 * np.pi * f; out = np.zeros((n, 2), np.float32)
    back = max(0.0, -np.cos(th)); tone = 10 ** (np.interp(np.log(np.maximum(f, 1)), np.log(REAR[0]), REAR[1]) * back / 20)
    for ear, side in ((0, -1), (1, 1)):
        inc = np.degrees(np.arccos(np.clip(side * np.sin(th), -1, 1))); al = 1.05 + .95 * np.cos(np.radians(inc / 150 * 180)); H = (1 + 1j * al * w / (2 * w0)) / (1 + 1j * w / (2 * w0)); late = itd if side * np.sin(th) < -1e-9 else 0.0
        out[:, ear] = np.fft.irfft(F * H * tone * np.exp(-1j * w * late), n)
    return out
def place(y, az):
    """Headphone placement of one short effect; the louder ear keeps the peak of the original."""
    out = ears(y, az); return out * float(np.abs(y).max() / np.abs(out).max())
def track(events, samples):
    """events: (start sample, name). Returns one mono track, or a left/right pair when a name carries a direction such as psst@-90."""
    if any('@' in name for _, name in events):
        out = np.zeros((samples, 2), np.float32)
        for at, name in events:
            nm, _, az = name.partition('@'); y = SOUNDS[nm](); y = place(y, float(az)) if az else np.repeat(np.asarray(y, np.float32)[:, None], 2, 1); b = min(samples, at + len(y))
            if at < samples: out[at:b] += y[:b - at]
        return out
    out = np.zeros(samples, np.float32); made = {}
    for at, name in events:
        y = made.setdefault(name, SOUNDS[name]()); b = min(samples, at + len(y))
        if at < samples: out[at:b] += y[:b - at].astype(np.float32)
    return out
