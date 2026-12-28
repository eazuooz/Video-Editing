"""Join the per-paragraph takes into one file per scene at one speech level (line-level-takes-v1) and write exact paragraph times.
Run after voxcpm-tts/render_project.py and before review-voice.py. The takes themselves are never changed."""
from pathlib import Path
import json, hashlib
import numpy as np, soundfile as sf
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; tts = json.loads((P / 'project.json').read_text(encoding='utf8'))['tts']; OUT = R / tts['outputDir']; C = OUT / 'chunks'; STEM = tts['filenameStem']
script = json.loads((P / 'script/narration.ko.json').read_text(encoding='utf8')); book = json.loads((C / 'takes.json').read_text(encoding='utf8'))
TARGET, MAX, FADE = -22.0, 12.0, .006
db = lambda v: float(20 * np.log10(max(float(v), 1e-10)))
def speech_median(a, sr):
    n = round(sr * .03); lv = np.array([db(np.sqrt(np.mean(f * f))) for f in a[:len(a) // n * n].reshape(-1, n)]); return float(np.median(lv[lv >= lv.max() - 30]))
gap, scene_gap = float(tts['lineGapSeconds']), float(tts['sceneGapSeconds']); pieces, entries, levels, pos, sr0 = [], [], [], 0.0, None
for si, s in enumerate(script['scenes']):
    parts, local = [], 0.0
    for n, line in enumerate(s['lines'], 1):
        k = f"{s['id']}-{n:02d}"; assert book[k]['text'].replace(' ', '') == line.replace(' ', ''), ('this paragraph was edited after it was recorded', k); f = C / f'{k}.wav'; a, sr = sf.read(f, dtype='float32'); a = a.mean(1) if a.ndim > 1 else a; sr0 = sr0 or sr; assert sr == sr0
        m = speech_median(a, sr); g = float(np.clip(TARGET - m, -MAX, MAX)); e = round(FADE * sr); y = a * np.float32(10 ** (g / 20)); y[:e] *= np.linspace(0, 1, e, dtype=np.float32); y[-e:] *= np.linspace(1, 0, e, dtype=np.float32)
        if n > 1: parts.append(np.zeros(round(gap * sr), np.float32)); local += round(gap * sr) / sr
        entries.append({'index': len(entries) + 1, 'scene_id': s['id'], 'scene_title': s['title'], 'text': line, 'start': pos + local, 'end': pos + local + len(y) / sr}); parts.append(y); local += len(y) / sr
        levels.append({'line': k, 'speechMedianDbfs': round(m, 2), 'gainDb': round(g, 2), 'seconds': round(len(a) / sr, 3), 'peak': round(float(np.abs(y).max()), 3), 'takeSha256': hashlib.sha256(f.read_bytes()).hexdigest()})
    wav = np.concatenate(parts); sf.write(C / f"{s['id']}-scene.wav", wav, sr0, subtype='FLOAT'); pieces.append(wav); pos += len(wav) / sr0
    if si < len(script['scenes']) - 1: q = round(scene_gap * sr0); pieces.append(np.zeros(q, np.float32)); pos += q / sr0
sf.write(OUT / f'{STEM}.wav', np.concatenate(pieces), sr0, subtype='FLOAT')
(OUT / f'{STEM}.timing.json').write_text(json.dumps({'sample_rate': sr0, 'duration_seconds': pos, 'render_mode': 'line-takes-assembled-per-scene', 'example_seconds': 0.0, 'narration_placement': 'continuous-across-example-and-explanation', 'entries': entries}, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
before = [l['speechMedianDbfs'] for l in levels]; (OUT / 'line-levels.json').write_text(json.dumps({'targetSpeechFrameMedianDbfs': TARGET, 'lineGapSeconds': gap, 'sceneGapSeconds': scene_gap, 'rangeBeforeDb': round(max(before) - min(before), 2), 'lines': levels}, indent=2) + '\n')
print('assembled', len(script['scenes']), 'scenes,', len(levels), 'paragraphs,', round(pos, 2), 's; level range before', round(max(before) - min(before), 2), 'dB; highest peak', max(l['peak'] for l in levels))
