"""Loudness continuity of finished narration tracks: median of the active 50 ms frames per unit and the step to the next unit.
usage: dub_levels.py <workDir> [--langs en,ja]   (reads <lang>.voice.wav and <lang>.fit.json)"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
def med(w, sr):
    n = sr // 20; f = w[:len(w) // n * n].reshape(-1, n); d = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-9); return float(np.median(d[d > d.max() - 25]))
d = Path(sys.argv[1]); L = sys.argv[3].split(',') if '--langs' in sys.argv else [p.name.split('.')[0] for p in sorted(d.glob('*.fit.json'))]
for l in L:
    w, sr = sf.read(d / f'{l}.voice.wav', dtype='float32'); r = json.loads((d / f'{l}.fit.json').read_text()); v = []; inner = []
    for q in r:
        x = w[int(q['start'] * sr):int((q['start'] + q['seconds']) * sr)]; v.append(med(x, sr)); k = len(x) // 3
        if k > sr: inner.append((abs(med(x[:k], sr) - med(x[-k:], sr)), q['i']))
    print('  drift over 6 dB:', [(i, round(float(z), 1)) for z, i in inner if z > 6]); s = np.abs(np.diff(v)); print(l, 'seconds', round(len(w) / sr, 2), 'unit range dB', round(max(v) - min(v), 2), 'largest step', round(float(s.max()), 2), 'start-to-end drift in a line: max', tuple(round(float(z), 1) for z in max(inner)), 'median', round(float(np.median([z[0] for z in inner])), 2))
