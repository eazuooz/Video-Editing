"""Serve only known review cuts on loopback. No directory or arbitrary file access."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import sys

BATCH = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BATCH))
from review_local import Review

ROOT = BATCH.parents[2]
CACHE = Path('D:/YamyamProduction/sakurai-audit-20261230')


def known_files():
    rows = json.loads((BATCH / 'existing.json').read_text(encoding='utf-8-sig'))['rows']
    selected = {}
    for row in rows:
        code = row['id']
        ids = row.get('videoIds') or [row.get('videoId')]
        if not re.fullmatch('[CG][0-9]{2}', code):
            continue
        if code == 'C13':
            selected[code] = CACHE / 'c13-cut/C13.captioned.mp4'
        elif code in {'C07', 'C08', 'C09', 'C19', 'C23', 'C24'}:
            tag = 'C19pub' if code == 'C19' else code
            selected[code] = CACHE / 'studio' / (tag + '.mp4')
        else:
            vid = ids[-1]
            if re.fullmatch(r'[-\w]{11}', vid or ''):
                library = ('inflearn-animation-346114/youtube-media' if code[0] == 'G'
                           else 'inflearn-game-design-345428/videos')
                selected[code] = ROOT / 'output' / library / (vid + '.mp4')
    selected['C19local'] = ROOT / 'output/making-game-sequels/making-game-sequels.captioned.mp4'
    return selected


FILES = known_files()


class Player(BaseHTTPRequestHandler):
    send_media = Review.send_media

    def do_GET(self):
        if self.headers.get('Host') not in ('127.0.0.1:9358', 'localhost:9358'):
            return self.send_error(403)
        path = urlsplit(self.path).path
        if path == '/health':
            self.send_response(200)
            self.end_headers()
            if self.command == 'GET':
                self.wfile.write(b'sakurai-review-20261230')
            return
        route = re.fullmatch(r'/([CG]\d\d(?:local)?)\.mp4', path)
        video = FILES.get(route[1]) if route else None
        if not video or not video.is_file():
            return self.send_error(404)
        return self.send_media(video)

    do_HEAD = do_GET


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 9358), Player).serve_forever()
