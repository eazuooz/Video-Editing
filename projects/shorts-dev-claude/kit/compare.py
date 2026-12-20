# Builds the side-by-side review page: GPT's episodes 089-098 next to Claude's finished episodes (101-110 range).
# Every number in the "same method" rows is measured here from the final captioned.mp4 / ko.srt of both sets.
# Record-derived rows (game share, shot counts) come from each producer's own records and are labelled as such.
# Reads GPT's outputs and records only; writes nothing there.
import json, re, subprocess, sys, time, html
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[3]
GPT_OUT = Path('D:/YamyamProduction/shorts-dev-catalog/v1/output')
CL_OUT = Path('D:/YamyamProduction/shorts-dev-claude/v1/output')
PAGE = Path('D:/YamyamProduction/shorts-dev-claude/v1/review/compare')
GPT_REC = REPO / 'projects/shorts-dev-catalog'
CL_REC = REPO / 'projects/shorts-dev-claude'
GPT_EPS = list(range(89, 99))
CL_EPS = list(range(101, 111))

def probe(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size,bit_rate:stream=codec_type,width,height,r_frame_rate', '-of', 'json', str(f)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video'); a, b = v['r_frame_rate'].split('/')
    return dict(seconds=round(float(j['format']['duration']), 2), mb=round(int(j['format']['size']) / 1e6, 1), mbps=round(int(j['format']['bit_rate']) / 1e6, 2), w=v['width'], h=v['height'], fps=round(int(a) / int(b), 2))

def loud(f):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    s = e[e.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s*(-?[\d.]+)', s).group(1))
    return dict(lufs=g('I'), lra=g('LRA'), peak=g('Peak'))

def srt(f):
    out = []
    for blk in re.split(r'\n\s*\n', Path(f).read_text(encoding='utf-8-sig').strip()):
        m = re.search(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)\s*\n(.*)', blk, re.S)
        if not m: continue
        g = m.groups(); t0 = int(g[0]) * 3600 + int(g[1]) * 60 + int(g[2]) + int(g[3]) / 1000; t1 = int(g[4]) * 3600 + int(g[5]) * 60 + int(g[6]) + int(g[7]) / 1000
        out.append((t0, t1, ' '.join(g[8].split())))
    return out

def levels(f, cues):
    # speech level per caption cue on the final encoded mix: 20 ms frames, mean power of the louder half of the cue's frames
    # (robust to pauses inside a cue). Reported as the spread across cues: standard deviation and 10th-90th percentile width.
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, dtype=np.float32); n = 320; fr = x[:len(x) // n * n].reshape(-1, n); pw = np.mean(fr * fr, axis=1) + 1e-12
    lv = []
    for t0, t1, _ in cues:
        seg = np.sort(pw[int(t0 * 50):int(t1 * 50)])
        if len(seg) >= 20: lv.append(10 * np.log10(float(np.mean(seg[len(seg) // 2:]))))
    if len(lv) < 4: return dict(sd=None, spread=None, n=len(lv))
    lv = np.array(lv); return dict(sd=round(float(np.std(lv)), 2), spread=round(float(np.percentile(lv, 90) - np.percentile(lv, 10)), 2), n=len(lv))

def measure(folder):
    f = folder / 'captioned.mp4'; cues = srt(folder / 'ko.srt'); p = probe(f); chars = sum(len(c[2].replace(' ', '')) for c in cues)
    d = dict(p); d.update(loud(f)); d.update({'lv' + k.capitalize(): v for k, v in levels(f, cues).items()})
    d.update(cues=len(cues), cuesPerMin=round(len(cues) / p['seconds'] * 60, 1), charsPerSec=round(chars / p['seconds'], 2), firstCue=cues[0][2] if cues else '', lastCue=cues[-1][2] if cues else '')
    d['title'] = (folder / 'title.ko.txt').read_text(encoding='utf-8-sig').strip()
    return d

def shots(pl):
    ids = [l['shot'] for l in pl.get('lines', [])]; uniq = list(dict.fromkeys(ids)); runs = sum(1 for i, x in enumerate(ids) if i == 0 or ids[i - 1] != x)
    return dict(gameShots=sum(1 for u in uniq if u.startswith('G')), demoShots=sum(1 for u in uniq if not u.startswith('G')), shotRuns=runs)

def rel(p): return '../../../../' + str(p).replace('\\', '/').split('YamyamProduction/')[1]

def gpt(n):
    k = f'{n:03d}'; folder = GPT_OUT / k
    if not (folder / 'captioned.mp4').exists(): return None
    d = measure(folder); pl = json.loads((GPT_REC / 'plans' / f'{k}.json').read_text(encoding='utf-8')); dv = json.loads((GPT_REC / 'delivery' / f'{k}.json').read_text(encoding='utf-8'))
    d.update(n=n, side='gpt', game=pl.get('game', ''), gameShare=round(dv['gameFrames'] / dv['frames'], 4) if dv.get('frames') else None, **shots(pl),
             lines=len(pl.get('lines', [])), docs=len(pl.get('docs', [])), reviewPasses=len(dv.get('reviews', [])), humanListening=bool(dv.get('humanListening')), status='완성', video=rel(folder / 'captioned.mp4'), cover=rel(folder / 'cover.jpg'))
    return d

def claude(n):
    k = str(n); folder = CL_OUT / k; rec = CL_REC / 'records' / f'{k}.json'
    if not (folder / 'captioned.mp4').exists() or not rec.exists(): return dict(n=n, side='claude', status='없음')
    d = measure(folder); r = json.loads(rec.read_text(encoding='utf-8')); pl = json.loads((CL_REC / 'plans' / f'{k}.json').read_text(encoding='utf-8'))
    d.update(n=n, side='claude', game=pl.get('gameKo') or r.get('game', ''), gameShare=r.get('gameShare'), **shots(pl), lines=len(pl.get('lines', [])), docs=len(pl.get('description', {}).get('tech', [])),
             reviewPasses=1, humanListening=False, status='완성', video=rel(folder / 'captioned.mp4'), cover=rel(folder / 'cover.jpg'))
    return d

def main():
    PAGE.mkdir(parents=True, exist_ok=True)
    G = [x for x in (gpt(n) for n in GPT_EPS) if x]; C = [claude(n) for n in CL_EPS]
    data = dict(generated=time.strftime('%Y-%m-%d %H:%M'), gpt=G, claude=C)
    (PAGE / 'data.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    tpl = (Path(__file__).parent / 'compare.html').read_text(encoding='utf-8')
    (PAGE / 'index.html').write_text(tpl.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False)), encoding='utf-8', newline='\n')
    done = [c for c in C if c['status'] == '완성']
    for x in G + done: print(x['side'], x['n'], x['seconds'], 's', x['cues'], 'cues', x['lufs'], 'LUFS', 'sd', x['lvSd'], 'spread', x['lvSpread'], 'n', x['lvN'], 'game', x['gameShare'], 'G', x['gameShots'], 'D', x['demoShots'], 'runs', x['shotRuns'], 'docs', x['docs'], 'passes', x['reviewPasses'], x['mb'], 'MB', x['w'], x['h'], x['fps'])
    print(PAGE / 'index.html')

if __name__ == '__main__': main()
