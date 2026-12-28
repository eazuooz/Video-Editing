"""Render the cuts at native speed, draw the explanation layers over the body, then
encode the clean/captioned pair with the original branding and membership clips.

stages: cuts -> overlay -> pair   (audio: remux a new mix into the existing pair)
"""
from pathlib import Path
import json, subprocess, hashlib, shutil, sys
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; O = P / 'production/local/edit'; C = O / 'cuts'; C.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
BRAND = Path('E:/Github/VideoEditing/projects/ai-clones-real-risk/production/local/edit')  # unchanged original 120-frame branding and 600-frame membership clips
PREFIX = 'ai-era-otaku-'
def read(p): return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def run(cmd, name):
    with (O / (name + '.log')).open('w', encoding='utf8') as f: r = subprocess.run(cmd, cwd=R, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode: raise RuntimeError((O / (name + '.log')).read_text(encoding='utf8', errors='replace')[-2500:])
def frames(p):
    v = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames', '-of', 'json', str(p)]))['streams'][0]
    assert (v['width'], v['height'], v['r_frame_rate']) == (1920, 1080, '60/1'), v
    return int(v['nb_frames'])
enc = ['-c:v', 'libx264', '-threads', '8', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-video_track_timescale', '60000']
plan = read(O / 'edit-plan.json'); assert plan['timing'] == 'measured-and-asr-aligned'
stage = sys.argv[1] if len(sys.argv) > 1 else 'cuts'
if stage == 'cuts':
    from concurrent.futures import ThreadPoolExecutor
    if 'footage-only' in sys.argv: plan['cuts'] = [c for c in plan['cuts'] if c['footage'] != 'own-unity-demo']   # early pass while the demos are still being captured
    hashes = {}
    for f in {c['sourceFile'] for c in plan['cuts']}: hashes[f] = None
    with ThreadPoolExecutor(6) as ex: hashes = dict(zip(hashes, ex.map(lambda f: sha(R / f), hashes)))
    def one(c):
        src = R / c['sourceFile']; out = C / (c['id'] + '.mp4'); receipt = C / (c['id'] + '.json')
        assert c['footage'] == 'own-unity-demo' or hashes[c['sourceFile']] == c['sourceSha256'], ('source changed', c['sourceFile'])
        shown = c['frames'] - c['holdFrames']; vf = c['filter']
        if c['holdFrames'] > 0: vf += f",tpad=stop_mode=clone:stop_duration={c['holdFrames'] / 60 + 1}"
        sig = {'sourceSha256': hashes[c['sourceFile']], 'frames': c['frames'], 'holdFrames': c['holdFrames'], 'sourceStart': c['sourceStart'], 'filter': vf, 'codec': enc}
        if not (out.exists() and receipt.exists() and read(receipt) == sig):
            run(['ffmpeg', '-hide_banner', '-y', '-loglevel', 'warning', '-ss', str(c['sourceStart']), '-t', str(shown / 60 + 0.05), '-i', str(src), '-an', '-vf', vf, '-frames:v', str(c['frames']), *enc, str(out)], 'cuts/' + c['id'])
            receipt.write_text(json.dumps(sig, indent=2) + '\n')
        assert frames(out) == c['frames'], (c['id'], frames(out), c['frames']); return c['id']
    with ThreadPoolExecutor(3) as ex: print('Rendered', len(list(ex.map(one, plan['cuts']))), 'cuts', flush=True)
    if 'footage-only' in sys.argv: raise SystemExit(0)
elif stage == 'overlay':
    # One clean and one captioned file per scene, three scenes at a time; a scene whose cuts and cards did not change (only moved in time) is kept.
    from concurrent.futures import ThreadPoolExecutor
    import overlay_render as ov
    code = sha(P / 'production/overlay_render.py'); D = O / 'scenes'; D.mkdir(exist_ok=True)
    ass = O / 'captions.ko.ass'; head, events = ass.read_text(encoding='utf8').split('[Events]'); clock = lambda x: sum(float(v) * m for v, m in zip(x.split(':'), (3600, 60, 1)))
    lines = [(clock(q[1]), clock(q[2]), q[3:]) for q in (l.split(',', 9) for l in events.splitlines() if l.startswith('Dialogue:'))]
    def scene(s):
        a, b = s['startFrame'], s['endFrame']; n = b - a; cuts = [c for c in plan['cuts'] if a <= c['startFrame'] < b]; assert cuts[0]['startFrame'] == a and sum(c['frames'] for c in cuts) == n, s['id']
        specs = [{**l, 'tIn': l['tIn'] - a / 60, 'tOut': l['tOut'] - a / 60} for l in plan['layers'] if l['tOut'] > a / 60 and l['tIn'] < b / 60]
        sig = {'code': code, 'codec': enc, 'cuts': [sha(C / (c['id'] + '.mp4')) for c in cuts], 'layers': [[l['fn'], l['a'], l['k'], round(l['tIn'], 3), round(l['tOut'], 3)] for l in specs], 'captions': [head, [[round(x - a / 60, 1), round(y - a / 60, 1), z] for x, y, z in lines if y > a / 60 and x < b / 60]]}; sig = hashlib.sha256(json.dumps(sig, ensure_ascii=False).encode()).hexdigest()
        out = D / (s['id'] + '.clean.mp4'); cap = D / (s['id'] + '.captioned.mp4'); receipt = D / (s['id'] + '.sha')
        if out.exists() and cap.exists() and receipt.exists() and receipt.read_text() == sig and frames(out) == frames(cap) == n: return s['id'] + ' kept'
        (D / (s['id'] + '.txt')).write_text('\n'.join("file '" + (C / (c['id'] + '.mp4')).as_posix() + "'" for c in cuts) + '\n', encoding='utf8'); layers = [x for l in specs for x in ov.build(l)]
        with (D / (s['id'] + '.log')).open('w', encoding='utf8') as log:
            p = subprocess.Popen(['ffmpeg', '-hide_banner', '-y', '-loglevel', 'warning', '-f', 'concat', '-safe', '0', '-i', str(D / (s['id'] + '.txt')), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-video_size', '1920x1080', '-framerate', '60', '-i', 'pipe:0',
                                  '-filter_complex', '[0:v]settb=expr=1/60,setpts=N,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p,split=2[v][q];[q]setpts=N+' + str(a) + ',ass=' + ass.relative_to(R).as_posix() + ',setpts=N[c]',
                                  *(z for m, f in (('[v]', out), ('[c]', cap)) for z in ('-map', m, '-frames:v', str(n), '-r', '60', '-fps_mode', 'cfr', *enc, str(f)))], cwd=R, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
            for frame in ov.frames(layers, 0, n): p.stdin.write(frame)
            p.stdin.close(); done = p.wait()
        assert done == 0 and frames(out) == frames(cap) == n, (D / (s['id'] + '.log')).read_text(encoding='utf8', errors='replace')[-2000:]
        receipt.write_text(sig); return s['id'] + ' rendered'
    with ThreadPoolExecutor(3) as ex:
        for x in ex.map(scene, sorted(plan['scenes'], key=lambda s: s['startFrame'] - s['endFrame'])): print(x, flush=True)
    for name, count in [('branding', 120), ('membership', 600)]:
        assert frames(BRAND / (name + '.mp4')) == count
        run(['ffmpeg', '-hide_banner', '-y', '-loglevel', 'warning', '-i', str(BRAND / (name + '.mp4')), '-an', '-vf', 'settb=expr=1/60,setpts=N,setsar=1,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709', '-frames:v', str(count), '-r', '60', '-fps_mode', 'cfr', *enc, str(O / (name + '.mp4'))], 'piece-' + name)
    header = lambda f: subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_data', '-show_entries', 'stream=extradata', '-of', 'default=nw=1', str(f)])
    assert len({header(f) for f in [O / 'branding.mp4', O / 'membership.mp4', *D.glob('??.clean.mp4'), *D.glob('??.captioned.mp4')]}) == 1, 'the pieces must share one stream header to be joined'
    for kind in ['clean', 'captioned']:
        pieces = [(O / 'branding.mp4', 120), *((D / f"{s['id']}.{kind}.mp4", s['endFrame'] - s['startFrame']) for s in plan['scenes']), (O / 'membership.mp4', 600)]; assert sum(n for _, n in pieces) == plan['totalFrames']
        (O / f'concat.{kind}.txt').write_text(''.join(f"file '{p.as_posix()}'\nduration {n / 60:.6f}\n" for p, n in pieces), encoding='utf8')   # exact lengths keep the frame times even across the joins
elif stage in ('pair', 'audio'):
    mix = O / 'final-mix.wav'; aac = O / 'final-mix.m4a'; sig = sha(mix); receipt = O / 'aac-source.json'
    if not (aac.exists() and receipt.exists() and read(receipt).get('sha256') == sig):
        run(['ffmpeg', '-hide_banner', '-y', '-i', str(mix), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', str(aac)], 'audio-encode'); receipt.write_text(json.dumps({'sha256': sig}) + '\n')
    if stage == 'audio':
        for kind in ['clean', 'captioned']:
            old = O / f'{PREFIX}{kind}.mp4'; new = O / f'{PREFIX}{kind}.audio-updated.mp4'
            run(['ffmpeg', '-v', 'error', '-y', '-i', str(old), '-i', str(aac), '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-t', str(plan['totalFrames'] / 60), '-movflags', '+faststart', str(new)], 'audio-remux-' + kind)
            assert frames(new) == plan['totalFrames']; new.replace(old)
        raise SystemExit(0)
    for kind in ['clean', 'captioned']:   # the scene files are joined as they are, so the picture is encoded once
        run(['ffmpeg', '-hide_banner', '-y', '-f', 'concat', '-safe', '0', '-i', str(O / f'concat.{kind}.txt'), '-i', str(aac), '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-t', str(plan['totalFrames'] / 60), '-video_track_timescale', '60000', '-movflags', '+faststart', str(O / f'{PREFIX}{kind}.mp4')], 'pair-join-' + kind)
        assert frames(O / f'{PREFIX}{kind}.mp4') == plan['totalFrames']
    print('pair joined', plan['totalFrames'], 'frames')
else: raise ValueError(stage)
