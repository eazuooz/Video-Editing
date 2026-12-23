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
SOUNDS = dict(whoosh=whoosh, hit=hit, knock=knock, drum=drum)
def track(events, samples):
    """events: (start sample, name). Returns one mono track."""
    out = np.zeros(samples, np.float32); made = {}
    for at, name in events:
        y = made.setdefault(name, SOUNDS[name]()); b = min(samples, at + len(y))
        if at < samples: out[at:b] += y[:b - at].astype(np.float32)
    return out
