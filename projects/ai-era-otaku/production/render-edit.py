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
    (O / 'body-concat.txt').write_text('\n'.join("file '" + (C / (c['id'] + '.mp4')).as_posix() + "'" for c in plan['cuts']) + '\n', encoding='utf8')
    run(['ffmpeg', '-hide_banner', '-y', '-loglevel', 'warning', '-f', 'concat', '-safe', '0', '-i', str(O / 'body-concat.txt'), '-vf', 'settb=expr=1/60,setpts=N,setsar=1', '-r', '60', '-fps_mode', 'cfr', *enc, str(O / 'body-footage.mp4')], 'body-concat')
    assert frames(O / 'body-footage.mp4') == plan['bodyFrames']; print('body-footage', plan['bodyFrames'], 'frames')
elif stage == 'overlay':
    import overlay_render as ov
    layers = [built for spec in plan['layers'] for built in ov.build(spec)]
    out = O / 'body-overlaid.mp4'; log = (O / 'body-overlay.log').open('w', encoding='utf8')
    p = subprocess.Popen(['ffmpeg', '-hide_banner', '-y', '-loglevel', 'warning', '-i', str(O / 'body-footage.mp4'), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-video_size', '1920x1080', '-framerate', '60', '-i', 'pipe:0',
                          '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '-map', '[v]', '-frames:v', str(plan['bodyFrames']), '-r', '60', '-fps_mode', 'cfr', *enc, str(out)], cwd=R, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
    drawn = 0; previous = None
    for n, frame in enumerate(ov.frames(layers, 120, plan['bodyFrames'])):  # the body starts after the 120-frame branding
        p.stdin.write(frame)
        if frame is not previous: drawn += 1; previous = frame
        if n % 3000 == 0: print('overlay frame', n, '/', plan['bodyFrames'], flush=True)
    p.stdin.close(); code = p.wait(); log.close()
    if code: raise RuntimeError((O / 'body-overlay.log').read_text(encoding='utf8', errors='replace')[-2500:])
    assert frames(out) == plan['bodyFrames']; print('layers', len(layers), 'distinct drawn frames', drawn)
    for name, count in [('branding', 120), ('membership', 600)]:
        assert frames(BRAND / (name + '.mp4')) == count; shutil.copy2(BRAND / (name + '.mp4'), O / (name + '.mp4'))
    (O / 'concat.txt').write_text('\n'.join("file '" + p.as_posix() + "'" for p in [O / 'branding.mp4', O / 'body-overlaid.mp4', O / 'membership.mp4']) + '\n', encoding='utf8')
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
    graph = '[0:v]settb=expr=1/60,setpts=N,setsar=1,split=2[clean][capin];[capin]ass=' + (O / 'captions.ko.ass').relative_to(R).as_posix() + '[captioned]'
    args = ['ffmpeg', '-hide_banner', '-y', '-reinit_filter', '0', '-f', 'concat', '-safe', '0', '-i', str(O / 'concat.txt'), '-i', str(aac), '-filter_complex', graph]
    for kind in ['clean', 'captioned']: args += ['-map', f'[{kind}]', '-map', '1:a', '-frames:v', str(plan['totalFrames']), '-t', str(plan['totalFrames'] / 60), '-r', '60', '-fps_mode', 'cfr', '-enc_time_base', '1:60', *enc, '-c:a', 'copy', '-movflags', '+faststart', str(O / f'{PREFIX}{kind}.mp4')]
    run(args, 'pair-encode')
    for kind in ['clean', 'captioned']: assert frames(O / f'{PREFIX}{kind}.mp4') == plan['totalFrames']
    print('pair encoded', plan['totalFrames'], 'frames')
else: raise ValueError(stage)
