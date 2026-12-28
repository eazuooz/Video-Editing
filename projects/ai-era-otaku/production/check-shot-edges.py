"""Look for a sliver of another shot at the start or end of a cut (trailer edits, camera jumps) and for hard jumps inside a cut."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, re, subprocess
R = Path(__file__).resolve().parents[3]; O = R / 'projects/ai-era-otaku/production/local/edit'; plan = json.loads((O / 'edit-plan.json').read_text(encoding='utf8'))
def one(c):
    t = subprocess.run(['ffmpeg', '-hide_banner', '-threads', '2', '-i', str(O / 'cuts' / (c['id'] + '.mp4')), '-an', '-vf', "scale=192:108,select='gt(scene,0.22)',metadata=print:file=-", '-f', 'null', '-'], capture_output=True, text=True, encoding='utf8', errors='replace').stdout
    return c, [(float(a), float(b)) for a, b in re.findall(r'pts_time:([\d.]+)\s+lavfi\.scene_score=([\d.]+)', t)]
with ThreadPoolExecutor(4) as ex:
    for c, hits in ex.map(one, [c for c in plan['cuts'] if c['footage'] != 'own-unity-demo']):
        n = c['frames'] / 60
        if len(hits) > 12: print('moving picture', c['id'], c['source'], len(hits), 'changes'); continue   # fast camera, not edits
        for t, v in hits: print(('EDGE ' if t < .7 or n - t < .7 else 'jump ') + c['id'], c['scene'], c['source'], f"video {c['startFrame'] / 60 + t:.2f}", f'at {t:.2f} of {n:.2f}', f'source {c["sourceStart"] + t:.2f}', f'score {v:.2f}')
