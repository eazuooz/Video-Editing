"""Official trailers from a game's public Steam store page, quoted without sound in short excerpts for commentary.
usage: trailer.py list <appid> [...] | trailer.py fetch <appid> <movie id>   (stored like the other recordings: game/steam-<movie id>/game.mp4 + evidence.json)"""
import re, sys, urllib.request
from common import *
def app(i):
    r = urllib.request.Request(f'https://store.steampowered.com/api/appdetails?appids={i}&l=english', headers={'User-Agent': 'Mozilla/5.0'}); d = json.load(urllib.request.urlopen(r, timeout=20))[str(i)]
    return d['data'] if d.get('success') else {}
def sizes(url):
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=index,codec_type,codec_name,width,height,avg_frame_rate:format=duration', '-of', 'json', url], capture_output=True, text=True, timeout=60)
    d = json.loads(p.stdout or '{}'); return [(s['index'], s['width'], s['height'], s['avg_frame_rate'], s['codec_name']) for s in d.get('streams', []) if s['codec_type'] == 'video'], float(d.get('format', {}).get('duration', 0))
def show(i):
    d = app(i); print(i, d.get('name'), d.get('publishers'))
    for m in d.get('movies', []): v, t = sizes(m['hls_h264']); print('   ', m['id'], m['name'], round(t, 1), 's', max(v, key=lambda s: s[2]) if v else 'no video')
def fetch(i, movie):
    check_storage(); d = app(i); m = next(m for m in d['movies'] if str(m['id']) == str(movie)); v, t = sizes(m['hls_h264']); best = max(v, key=lambda s: (s[2], s[1])); dest = GAME / f'steam-{movie}'
    if (dest / 'evidence.json').exists(): print('already stored', dest); return
    assert best[2] >= 1080 or best[1] >= 1920, ('smaller than FHD', best); dest.mkdir(parents=True, exist_ok=True); f = dest / 'game.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', m['hls_h264'], '-map', f'0:{best[0]}', '-c', 'copy', '-an', str(f)], check=True)
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate', '-of', 'json', str(f)]))
    store(dest / 'evidence.json', dict(id=f'steam-{movie}', url=f'https://store.steampowered.com/app/{i}/', title=m['name'], author=', '.join(d.get('publishers') or d.get('developers') or []), channel=f'https://store.steampowered.com/app/{i}/', game=d['name'], license='Official store trailer, short excerpts without sound for commentary (no licence obtained)', name='game.mp4', sha256=sha(f), probe=probe, silentVideoOnly=True, localReviewOnly=True, publicUseConfirmed=False))
    print('stored', dest, probe['streams'][0], probe['format']['duration'])
if __name__ == '__main__':
    if sys.argv[1] == 'list': [show(i) for i in sys.argv[2:]]
    else: fetch(sys.argv[2], sys.argv[3])
