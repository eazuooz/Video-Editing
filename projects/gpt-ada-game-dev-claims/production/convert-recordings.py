"""Convert our own browser screencasts to 1920x1080/60fps H.264 sources and record
the inventory (url, hash, duration, and the on-screen rectangles of each quoted sentence)."""
from pathlib import Path
import json, hashlib, subprocess, datetime, sys
R = Path(__file__).resolve().parents[3]; P = R / 'projects/gpt-ada-game-dev-claims'
REC = P / 'production/local/recordings'; OUT = P / 'sources/recordings.json'
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def probe(p):
    v = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames:format=duration', '-of', 'json', str(p)]))
    s = v['streams'][0]; return {'width': s['width'], 'height': s['height'], 'fps': s['r_frame_rate'], 'frames': int(s.get('nb_frames') or 0), 'duration': float(v['format']['duration'])}
prev = json.loads(OUT.read_text(encoding='utf8')) if OUT.exists() else {}
inv = prev.get('recordings', {}); skipped = prev.get('skipped', {})
only = set(sys.argv[1:])
for meta_path in sorted(REC.glob('*.json')):
    if only and meta_path.stem not in only: continue
    meta = json.loads(meta_path.read_text(encoding='utf8')); webm = meta_path.with_suffix('.webm')
    if meta.get('blocked') or meta.get('error') or not webm.exists() or webm.stat().st_size < 100000:
        skipped[meta_path.stem] = (meta.get('blockedReason') or 'blocked by a bot check or sign-in wall; not recorded') if meta.get('blocked') else (meta.get('error') or 'no recording'); inv.pop(meta_path.stem, None); continue
    skipped.pop(meta_path.stem, None)
    mp4 = webm.with_suffix('.mp4'); src_sha = sha(webm); rec = inv.get(webm.stem, {})
    if not (mp4.exists() and rec.get('webmSha256') == src_sha):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(webm), '-vf', 'fps=60,setsar=1', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-video_track_timescale', '60000', str(mp4)], check=True)
    info = probe(mp4); assert (info['width'], info['height'], info['fps']) == (1920, 1080, '60/1'), (webm.name, info)
    inv[webm.stem] = {'file': mp4.relative_to(R).as_posix(), 'webmSha256': src_sha, 'sha256': sha(mp4), **info, 'url': meta.get('url'), 'urlAfterLoad': meta.get('urlAfterLoad'),
                      'pageTitle': meta.get('pageTitle'), 'recordedAt': meta.get('startedAt'), 'zoom': meta.get('zoom'), 'marks': meta.get('marks'), 'tidy': meta.get('tidy'), 'hiddenBlocks': meta.get('hiddenBlocks'),
                      'role': 'own-browser-recording', 'rights': 'Our own screen recording of a public web page; site UI and third-party marks preserved; shown as the quoted source with our highlights'}
    print(webm.stem, round(info['duration'], 1), 's', sum(1 for m in meta.get('marks', []) if m.get('found')), 'marks')
OUT.write_text(json.dumps({'updatedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'recorder': 'projects/gpt-ada-game-dev-claims/production/record-browser.cjs', 'recordings': inv, 'skipped': skipped}, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
print('inventory', len(inv), 'skipped', skipped)
