"""Fit the takes of dub_voice.py into their time slots and write one narration file per language.
A take longer than its slot is sped up by at most MAX (pitch kept); anything still longer runs on into the pause and the next
take starts right after it. usage: dub_track.py <job.json> <audioDir> <outDir> [--langs en,ja]"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / 'ue5-wiki-20261212')]; from dub_voice import name; from take_leveling import level
MAX, GAP, TARGET, SR = 1.30, .06, -22.0, 24000

def median(w):
    n = SR // 20; f = w[:len(w) // n * n].reshape(-1, n); db = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-9); return float(np.median(db[db > db.max() - 25]))
def tempo(w, r):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'rubberband=tempo={r:.4f}:formant=preserved', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=w.astype('<f4').tobytes(), capture_output=True)
    if p.returncode: p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={r:.4f}', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=w.astype('<f4').tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()
def main():
    p = argparse.ArgumentParser(); p.add_argument('job'); p.add_argument('audio'); p.add_argument('out'); p.add_argument('--langs'); a = p.parse_args()
    job = json.loads(Path(a.job).read_text(encoding='utf-8')); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); assert out.drive.upper() in ('D:', 'E:')
    for l in (a.langs.split(',') if a.langs else job['units']):
        U = job['units'][l]; x = np.zeros(int(job['duration'] * SR), np.float32); end = 0.0; rep = []
        for i, u in enumerate(U):
            w, sr = sf.read(Path(a.audio) / l / name(i, u['text']), dtype='float32'); assert sr == SR; w = np.asarray(level(w, sr)[0], np.float32)   # later phrases of a take drift quieter
            w = w * 10 ** (np.clip(TARGET - median(w), -12, 12) / 20); k = int(.008 * SR); w[:k] *= np.linspace(0, 1, k); w[-k:] *= np.linspace(1, 0, k)
            start = max(u['start'], end); lim = u.get('limit', U[i + 1]['start'] if i + 1 < len(U) else job.get('speechEnd', u['end'] + .8)) - GAP
            need = (len(w) / SR) / max(.3, lim - start); r = min(MAX, max(1.0, need))
            if r > 1.01: w = tempo(w, r)
            w = w * 10 ** (np.clip(TARGET - median(w), -6, 6) / 20)
            s = int(start * SR); x[s:s + len(w)] += w[:len(x) - s]; end = start + len(w) / SR + GAP
            rep.append(dict(i=i, start=round(start, 2), late=round(start - u['start'], 2), seconds=round(len(w) / SR, 2), slot=round(lim - u['start'], 2), tempo=round(r, 3)))
        x *= min(1.0, .97 / np.abs(x).max()); sf.write(out / f'{l}.voice.wav', x, SR)
        (out / f'{l}.fit.json').write_text(json.dumps(rep, indent=0), encoding='utf-8')
        t = [q['tempo'] for q in rep]; print(l, 'units', len(U), 'sped up', sum(q > 1.01 for q in t), 'mean', round(float(np.mean(t)), 3), 'at limit', [q['i'] for q in rep if q['tempo'] >= MAX], 'latest start', max(q['late'] for q in rep), 's')
if __name__ == '__main__': main()
