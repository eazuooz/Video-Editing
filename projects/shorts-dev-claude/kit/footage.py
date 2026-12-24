"""Independent gameplay candidates (Creative Commons leads). Local review use; each source is rechecked before adoption."""
import re, sys, yt_dlp
from urllib.parse import quote_plus
from common import *
def ydl(**kw): return yt_dlp.YoutubeDL(dict(cachedir=False, noplaylist=True, no_warnings=True, quiet=True, noprogress=True, socket_timeout=20, retries=2, **kw))
def find(tag, term, cc=True):
    f = GAME / 'leads' / f"{tag}-{hashlib.sha256((term + str(cc)).encode()).hexdigest()[:12]}.json"
    if not f.exists():
        url = 'https://www.youtube.com/results?search_query=' + quote_plus(term) + ('&sp=EgIwAQ%253D%253D' if cc else '')
        with ydl(extract_flat=True, playlistend=20) as y: items = y.extract_info(url, download=False)['entries']
        store(f, dict(tag=tag, query=term, cc=cc, url=url, items=[{k: i.get(k) for k in ('id', 'channel', 'title', 'duration')} for i in items if i and i.get('id') and len(i['id']) == 11]))
    return read(f)['items']
def inspect(key):
    assert re.fullmatch('[A-Za-z0-9_-]{11}', key); f = GAME / 'leads' / f'{key}.json'
    if not f.exists():
        with ydl() as y: info = y.extract_info('https://www.youtube.com/watch?v=' + key, download=False)
        fm = [{k: z.get(k) for k in ('format_id', 'vcodec', 'ext', 'fps', 'filesize', 'filesize_approx')} for z in info['formats'] if z.get('width') == 1920 and z.get('height') == 1080 and z.get('acodec') == 'none']
        store(f, dict(id=key, url='https://www.youtube.com/watch?v=' + key, title=info.get('title'), author=info.get('uploader'), channel=info.get('channel_url'), license=info.get('license'), duration=info.get('duration'), upload_date=info.get('upload_date'), description=(info.get('description') or '')[:1500], formats=fm))
    return read(f)
def fetch(key):
    check_storage(); i = inspect(key); dest = GAME / key
    assert 'Creative Commons Attribution' in (i['license'] or ''), ('not CC-BY', i['license'])
    assert i['duration'] <= int(os.environ.get('FOOTAGE_MAX_SECONDS', 3000)) and i['formats'], (i['duration'], len(i['formats']))
    if (dest / 'evidence.json').exists():
        e = read(dest / 'evidence.json'); assert sha(dest / e['name']) == e['sha256']; return e
    dest.mkdir(parents=True, exist_ok=True)
    with ydl(format=os.environ.get('FOOTAGE_FORMAT', '299/137/303/248/399/bv[width=1920][height=1080][format_note!*=Premium]'), outtmpl=str(dest / 'game.%(ext)s')) as y:
        info = y.extract_info(i['url'], download=False); assert info['id'] == key and info.get('acodec') == 'none'
        y.process_info(info); p = Path(y.prepare_filename(info))
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate', '-of', 'json', str(p)]))
    assert len(probe['streams']) == 1 and (probe['streams'][0]['width'], probe['streams'][0]['height']) == (1920, 1080)
    e = dict(id=key, url=i['url'], title=i['title'], author=i['author'], channel=i['channel'], license=i['license'], name=p.name, sha256=sha(p), probe=probe, silentVideoOnly=True, localReviewOnly=True, publicUseConfirmed=False)
    store(dest / 'evidence.json', e); return e
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'find':
        for i in find(sys.argv[2], sys.argv[3], cc=(sys.argv[4:] != ['all'])): print(i['id'], i['duration'], '|', (i['channel'] or '')[:22], '|', (i['title'] or '')[:80])
    elif cmd == 'inspect':
        for k in sys.argv[2:]:
            try: x = inspect(k)
            except Exception as e: print(k, '| ERROR', str(e)[:90]); continue
            print(k, '|', x['license'], '|', x['duration'], 's |', [(v['format_id'], v['fps'], v['vcodec'][:4]) for v in x['formats']][:4], '|', x['author'], '|', x['title'][:70])
    elif cmd == 'fetch':
        for k in sys.argv[2:]:
            try: e = fetch(k); print(k, e['name'], e['probe']['streams'][0]['avg_frame_rate'], e['probe']['format']['duration'], flush=True)
            except Exception as ex: print(k, 'FAILED', str(ex)[:120], flush=True)
