"""Local UE5 queue control. No ability to launch a command or modify any other project."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import sys
import time

from course_scope import WORK, hold, now, read, rootcheck, save

PORT = 9396
HOST = '127.0.0.1'
ORIGINS = {'http://127.0.0.1:9395', 'http://localhost:9395'}
TTL = 60


def state(directory=WORK):
    # Only the active chat can renew this short-lived permission. The web
    # player can inhibit it, but cannot renew the chat or fake a resume.
    pulse = directory / 'chat-goal.txt'
    switch = directory / 'local-run.json'
    local = True
    active = False
    try:
        if switch.exists():
            local = read(switch)['play'] is True
        age = time.time() - pulse.stat().st_mtime
        active = 0 <= age < TTL and pulse.read_text(encoding='ascii').strip() == 'active'
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return dict(local=local, chat=active, running=local and active)


def boundary(voice=False, directory=WORK):
    if state(directory)['running']:
        return
    # Never hold a GPU slot while waiting. The parents treat 75 as a
    # temporary yield and resume using the completed WAV receipts.
    if voice:
        print(now(), 'UE5 narration yielded at a scene boundary', flush=True)
        raise SystemExit(75)
    print(now(), 'UE5 waiting at a safe boundary', flush=True)
    while not state(directory)['running']:
        time.sleep(2)
    print(now(), 'UE5 continuing from saved work', flush=True)


def change(play, directory=WORK):
    save(directory / 'local-run.json', dict(play=play, updated=now()))


class Handler(BaseHTTPRequestHandler):
    timeout = 4

    def log_message(self, *args):
        pass

    def allowed(self):
        return (self.headers.get('Host') == f'{HOST}:{self.server.server_port}'
                and self.headers.get('Origin') in ORIGINS)

    def respond(self):
        raw = json.dumps(state(self.server.directory)).encode()
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', self.headers['Origin'])
        self.send_header('Vary', 'Origin')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST')
        self.send_header('Access-Control-Allow-Headers', 'X-UE-Course')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        if not self.allowed() or self.path not in ('/play', '/pause'):
            return self.send_error(403)
        self.respond()

    def do_GET(self):
        if not self.allowed() or self.path != '/state':
            return self.send_error(403)
        self.respond()

    def do_POST(self):
        if (not self.allowed() or self.path not in ('/play', '/pause')
                or self.headers.get('X-UE-Course') != '1'
                or self.headers.get('Transfer-Encoding') or self.headers.get('Content-Length') != '0'):
            return self.send_error(403)
        change(self.path == '/play', self.server.directory)
        self.respond()


def serve(port=PORT, directory=WORK):
    server = HTTPServer((HOST, port), Handler)
    server.directory = directory
    return server


if __name__ == '__main__':
    rootcheck()
    if sys.argv[1:] == ['--run']:
        with hold('control'), serve() as server:
            print('UE5 controls on loopback', PORT, flush=True)
            server.serve_forever()
    else:
        print(state())
