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


STYLE += """
:root{color-scheme:dark}body{word-break:keep-all;letter-spacing:-.02em}
h1{font-size:clamp(26px,4vw,38px);line-height:1.3;margin:.3em 0}
h2{font-size:21px;margin:30px 0 6px}a{text-underline-offset:4px}
.brand,th,.secondary,.duration{color:#aabeb4}th{font-weight:500;font-size:15px}
.duration,td:first-child{white-space:nowrap;font-variant-numeric:tabular-nums}
.ready a{font-weight:650}.ready td:last-child{white-space:nowrap}
.secondary{font-size:15px}.note{border-left:3px solid #f2d786;font-size:16px}
nav{margin:16px 0}button{border-color:#405b4f;text-align:left}
a:focus-visible,button:focus-visible{outline:2px solid #f2d786}
ul{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}
@media(max-width:680px){body{margin:18px auto;padding:0 14px;font-size:16px}
thead{display:none}tr{display:grid;grid-template-columns:1fr auto;gap:4px 8px;
border-bottom:1px solid #304239;padding:14px 0}td{border:none;padding:0}
td:first-child{font-size:14px;color:#aabeb4}td:nth-child(2){grid-column:1/-1}
.duration{grid-column:2;grid-row:1;font-size:14px}td:last-child{grid-column:1/-1}
button{font-size:15px}}
"""


def page(title, body):
    return ('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + html.escape(title) + '</title><style>' + STYLE + '</style><body>' + body + '</body></html>').encode('utf8')


def narration_status(source, work):
    audit = work / 'voice-audit.json'
    manifest = work / 'tts-manifest.json'
    if not audit.exists() or not manifest.exists():
        return '음성 확인 대기', False
    voice = work / 'voice' / (load(manifest)['tts']['filenameStem'] + '.wav')
    proof = load(audit)
    if not (voice.is_file() and proof.get('technicalScreenComplete')
            and proof.get('voiceSha256') == sha(voice)
            and proof.get('narrationSha256') == sha(source / 'narration.json')):
        return '음성 확인 대기', False
    candidate = work / 'opening-repair-v3/candidate-review.json'
    if candidate.exists() and not load(candidate).get('adopted'):
        return '음성 수정본 확인 대기', True
    if any(s.get('invalidTimestamps') for s in proof['scenes']):
        return '음성 생성 완료 · 자막 시점 확인 필요', True
    return '음성 생성 완료 · 영상 준비 중', True


def catalog():
    ready_rows, pending_rows, pages, media = [], [], {}, {}
    voice_count, total_seconds = 0, 0
    for ep in EPISODES:
        source, work, out = paths(ep)
        title = html.escape(load(source / 'narration.json')['title'])
        status, voice_ready = narration_status(source, work)
        voice_count += int(voice_ready)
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
            pending_rows.append(f'<tr><td>{ep}</td><td>{title}</td><td class="secondary">{status}</td></tr>')
            continue
        total_seconds += receipt['durationSeconds']
        minutes, seconds = divmod(round(receipt['durationSeconds']), 60)
        duration = f'{minutes}분 {seconds:02}초'
        ready_rows.append(f'<tr><td>{ep}</td><td><a href="/{ep}/index.html">{title}</a></td><td class="duration">{duration}</td><td><a href="/{ep}/{ep}.captioned.mp4" aria-label="{ep} 자막 영상 바로 재생">바로 재생</a></td></tr>')
        links = ''.join(f'<a href="/{ep}/{ep}.{ext}">{label}</a>' for ext, label in [('captioned.mp4', '한글 자막 영상'), ('clean.mp4', '무자막 영상'), ('ko.srt', '한국어 자막'), ('en.srt', '영어 자막')])
        points = ''.join(f'<li><button data-time="{float(p["seconds"])}">{html.escape(p["label"])}</button></li>' for p in receipt.get('reviewPoints', []))
        pages[f'/{ep}/index.html'] = page(title, f'<nav><a href="/">18편 진행·검수표</a></nav><h1>{title}</h1><p>{ep} · 설명 보강 v2 · {duration} · 1080p 60fps</p><video controls playsinline preload="metadata" src="/{ep}/{ep}.captioned.mp4"></video><ul>{points}</ul><nav>{links}</nav><p class="note">내부 검수 기록과 동일한 파일입니다. 사용자 검수는 대기 상태입니다.</p><script>document.querySelectorAll("[data-time]").forEach(b=>b.onclick=()=>{{const v=document.querySelector("video");v.currentTime=Number(b.dataset.time);v.play()}})</script>')
        for name in expected:
            media[f'/{ep}/{name}'] = out / name
    ready_count = len(ready_rows)
    minutes, seconds = divmod(round(total_seconds), 60)
    title = '디자인 세부 18편 · 통합 검수표'
    pending = (f'<h2>영상 준비 중 · {len(pending_rows)}편</h2>'
               '<table><thead><tr><th>편</th><th>주제</th><th>진행 상태</th></tr></thead>'
               f'<tbody>{"".join(pending_rows)}</tbody></table>') if pending_rows else ''
    pages['/'] = pages['/index.html'] = page(title, f"""
      <div class="brand">얌얌코딩 · 게임 디자인</div><h1>{title}</h1>
      <p>설명 보강판 · 영상 검수 가능 {ready_count}/{len(EPISODES)}편 · 내레이션 생성 {voice_count}/{len(EPISODES)}편</p>
      <h2>지금 볼 수 있는 영상 · 총 {minutes}분 {seconds:02}초</h2>
      <p class="secondary">제목을 누르면 장면별 이동과 한영 자막을 볼 수 있어요. 바로 재생은 자막이 들어간 영상으로 연결됩니다.</p>
      <table class="ready"><thead><tr><th>편</th><th>제목과 검수 구간</th><th>길이</th><th>1080p · 60fps</th></tr></thead>
      <tbody>{''.join(ready_rows)}</tbody></table>
      <nav><a href="http://127.0.0.1:9348/">별도 검수 · 셰이더 언리얼 수정본</a></nav>
      {pending}""")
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
