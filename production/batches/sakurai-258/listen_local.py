"""Private listening check. Use 9367 so the 9357 production review can stay live."""
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit
from review_local import BASE, Review
from inventory import load,HERE
import json,sys
from hashlib import sha256

GROUPS = {'01-06':'1~6편 · 박자와 타격', '07-10':'7~10편 · 음악과 동작', '11-14':'11~14편 · 공간과 단서'}


def checked_pages():
    pages, movies = {}, {}
    for key in GROUPS:
        folder = BASE/'review'/f'audio-{key}-v1'
        movie = folder/f'audio-{key}.mp4'
        proof = load(folder/'proof.json')
        with movie.open('rb') as f:
            digest = sha256()
            for block in iter(lambda:f.read(1048576), b''):
                digest.update(block)
        if proof['kind']!='examples-only' or proof['sha256']!=digest.hexdigest():
            raise ValueError(f'Check this listening reel again: {key}')
        movies['/'+movie.name] = movie
        page = (folder/'index.html').read_text('utf8')
        links = ''.join(f'<a href="/{k}"'+(' aria-current="page"' if key==k else '')+f'>{name}</a>'
                        for k,name in GROUPS.items())
        switch = f'<div class="sets" role="navigation" aria-label="오디오 비교 영상">{links}</div>'
        css = """.sets{display:flex;flex-wrap:wrap;gap:6px 18px;margin:15px 0 0;border-bottom:1px solid #33433e}
.sets a{color:#bbccc4;text-decoration:none;padding:5px 0 8px}
.sets a[aria-current]{border-bottom:3px solid #f1d284;color:#f1d284}
.sets a:hover{text-decoration:underline}"""
        pages['/'+key] = page.replace('</header>','</header>'+switch,1).replace('</style>',css+'</style>',1).encode()
    pages['/'] = pages['/01-06']
    return pages,movies


class Listen(Review):
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        key = urlsplit(self.path).path
        if key in movies:
            return self.send_media(movies[key])
        if key not in pages:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(pages[key])))
        self.end_headers()
        if self.command=='GET':
            self.wfile.write(pages[key])


def ui_check():
    dest=BASE/'review'/'ui-01-05-v1'
    proof=load(dest/'proof.json')
    movie=dest/'ui-01-05.mp4'
    if proof['kind']!='silent-ui-examples-only' or proof['sha256']!=sha256(movie.read_bytes()).hexdigest():
        raise ValueError('Check UI examples before serving')
    page=(HERE/'game-ui'/'visual_check.html').read_bytes()
    items=json.loads(page.decode().split('const scenes=',1)[1].split(';',1)[0])
    if [at*60 for at,_ in items]!=[cut['at'] for cut in proof['cuts']] or proof['frames']!=6480:
        raise ValueError('UI example index changed')
    return {'/':page},{'/'+movie.name:movie}


if __name__ == '__main__':
    if sys.argv[1:]==['--ui']:
        pages,movies=ui_check()
        port=9368
    else:
        pages,movies=checked_pages()
        port=9367
    ThreadingHTTPServer(('127.0.0.1',port),Listen).serve_forever()
