"""Read-only partial review, separate from the all-18 final delivery gate."""
import argparse
import html
import mimetypes
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from config import EPISODES, load, paths, sha

STYLE = 'body{background:#0a110d;color:#f5f4ec;font:17px/1.65 system-ui,sans-serif;max-width:1180px;margin:32px auto;padding:0 20px}h1{color:#f2d786}a{color:#79d2ca}table{width:100%;border-collapse:collapse}td,th{padding:12px;border-bottom:1px solid #304239;text-align:left}video{width:100%;background:black}nav{display:flex;gap:20px;flex-wrap:wrap}.note{padding:16px;background:#122019}button{font:inherit;background:#122019;color:#f5f4ec;padding:8px;border:1px solid #79d2ca;cursor:pointer}'


def page(title, body):
    return ('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + html.escape(title) + '</title><style>' + STYLE + '</style><body>' + body + '</body></html>').encode('utf8')


def catalog():
    rows, pages, media = [], {}, {}
    ready_count = 0
    for ep in EPISODES:
        source, _, out = paths(ep)
        title = html.escape(load(source / 'narration.json')['title'])
        ready = False
        if (out / 'delivery.json').exists():
            receipt = load(out / 'delivery.json')
            ready = (receipt.get('stage') == 'local-final-review-ready'
                     and receipt.get('revision') == 'teaching-v2'
                     and receipt.get('narrationSha256') == sha(source / 'narration.json')
                     and receipt.get('teachingPlanSha256') == sha(source / 'teaching-plan.json')
                     and all(receipt.get('qa', {}).get(key) for key in ('fullDecode', 'visualReviewed', 'finalMixAsrReviewed', 'ptsAndEndpointsPassed')))
            expected = {f'{ep}.{ext}' for ext in ('captioned.mp4', 'clean.mp4', 'ko.srt', 'en.srt')}
            entries = receipt.get('files', [])
            ready = ready and len(entries) == len(expected) and {Path(x['path']).name for x in entries} == expected
            if ready:
                ready = all((out / name).is_file() and sha(out / name) == entry['sha256'] for entry in entries for name in [Path(entry['path']).name])
        if not ready:
            rows.append(f'<tr><td>{ep}</td><td>{title}</td><td>—</td><td>새 검수본 준비 중</td></tr>')
            continue
        ready_count += 1
        minutes, seconds = divmod(round(receipt['durationSeconds']), 60)
        duration = f'{minutes}분 {seconds:02}초'
        rows.append(f'<tr><td>{ep}</td><td><a href="/{ep}/index.html">{title}</a></td><td>{duration}</td><td>검수 가능 · 사용자 검수 대기</td></tr>')
        links = ''.join(f'<a href="/{ep}/{ep}.{ext}">{label}</a>' for ext, label in [('captioned.mp4', '한글 자막 영상'), ('clean.mp4', '무자막 영상'), ('ko.srt', '한국어 자막'), ('en.srt', '영어 자막')])
        points = ''.join(f'<li><button data-time="{float(p["seconds"])}">{html.escape(p["label"])}</button></li>' for p in receipt.get('reviewPoints', []))
        pages[f'/{ep}/index.html'] = page(title, f'<nav><a href="/">18편 진행·검수표</a></nav><h1>{title}</h1><p>{ep} · 설명 보강 v2 · {duration} · 1080p 60fps</p><video controls playsinline preload="metadata" src="/{ep}/{ep}.captioned.mp4"></video><ul>{points}</ul><nav>{links}</nav><p class="note">내부 검수 기록과 동일한 파일입니다. 사용자 검수는 대기 상태입니다.</p><script>document.querySelectorAll("[data-time]").forEach(b=>b.onclick=()=>{{const v=document.querySelector("video");v.currentTime=Number(b.dataset.time);v.play()}})</script>')
        for name in expected:
            media[f'/{ep}/{name}'] = out / name
    title = '디자인 세부 18편 · 진행·검수표'
    pages['/'] = pages['/index.html'] = page(title, f'<h1>{title}</h1><p>설명 보강 v2 · 검수 가능 {ready_count}/18편</p><p class="note">완성된 새 검수본만 연결했습니다. 나머지 {18-ready_count}편은 아직 검수본 준비 중이며, 전체 18편 완성본이 아닙니다. 이전 짧은 버전은 이 표에 연결하지 않았습니다.</p><nav><a href="http://127.0.0.1:9347/">셰이더 영상 검수표</a></nav><table><thead><tr><th>편</th><th>주제 / 영상 보기</th><th>길이</th><th>상태</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')
    return pages, media, ready_count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=9306)
    args = ap.parse_args()
    pages, media, count = catalog()

    class Handler(BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.respond(False)

        def do_GET(self):
            self.respond(True)

        def respond(self, body):
            if self.headers.get('Host') not in (f'127.0.0.1:{args.port}', f'localhost:{args.port}'):
                self.send_error(403)
                return
            path = urlsplit(self.path).path
            if path in pages:
                data = pages[path]
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(data)))
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                if body:
                    self.wfile.write(data)
                return
            if path not in media:
                self.send_error(404)
                return
            file = media[path]
            size = file.stat().st_size
            start, end, status = 0, size - 1, 200
            if self.headers.get('Range'):
                match = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers['Range'])
                if not match or not any(match.groups()):
                    self.send_error(416)
                    return
                left, right = match.groups()
                start = int(left) if left else max(0, size - int(right))
                end = min(size - 1, int(right)) if left and right else size - 1
                if start > end or start >= size:
                    self.send_error(416)
                    return
                status = 206
            self.send_response(status)
            self.send_header('Content-Type', mimetypes.guess_type(file)[0] or 'application/octet-stream')
            self.send_header('Content-Length', str(end - start + 1))
            self.send_header('Accept-Ranges', 'bytes')
            if status == 206:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            if body:
                try:
                    with file.open('rb') as stream:
                        stream.seek(start)
                        remaining = end - start + 1
                        while remaining:
                            chunk = stream.read(min(262144, remaining))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            remaining -= len(chunk)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    pass

        def log_message(self, *args):
            pass

    print(f'http://127.0.0.1:{args.port}/ ({count}/18 ready)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', args.port), Handler).serve_forever()


if __name__ == '__main__':
    main()
