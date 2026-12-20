"""Exercise actual control requests and worker boundaries in an isolated folder."""
import http.client
from contextlib import closing
import json
import os
import tempfile
import threading
import time
import subprocess
import sys
from pathlib import Path

from course_scope import BASE, HERE, rootcheck
from walk_control import TTL, boundary, serve, state


def test(folder):
    pulse = folder / 'chat-goal.txt'
    assert not state(folder)['running']
    pulse.write_text('active')
    old = time.time() - TTL - 3
    os.utime(pulse, (old, old))
    assert not state(folder)['running']
    pulse.touch()
    with serve(0, folder) as server:
        runner = threading.Thread(target=server.serve_forever, daemon=True)
        runner.start()
        def request(method, url, origin='http://127.0.0.1:9395', token=True, expected=200):
            headers = {'Origin': origin}
            if token:
                headers['X-UE-Course'] = '1'
            with closing(http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=4)) as client:
                client.request(method, url, headers=headers)
                response = client.getresponse()
                assert response.status == expected, (method, url, response.status)
                if expected == 200:
                    assert response.getheader('Access-Control-Allow-Origin') == origin
                    return json.loads(response.read())
        try:
            assert request('GET', '/state')['running']
            request('POST', '/pause', origin='https://example.org', expected=403)
            request('POST', '/pause', token=False, expected=403)
            request('GET', '/pause', expected=403)
            request('POST', '/other', expected=403)
            assert request('OPTIONS', '/pause')['running']
            assert not request('POST', '/pause')['running']
            pulse.touch()
            assert not state(folder)['running']
            try:
                boundary(True, folder)
            except SystemExit as exc:
                assert exc.code == 75
            else:
                raise AssertionError('Paused worker tried to claim GPU')
            job = threading.Thread(target=boundary, args=(False, folder), daemon=True)
            job.start()
            time.sleep(.2)
            assert job.is_alive()
            pulse.write_text('stopped')
            assert not request('POST', '/play')['running']
            assert job.is_alive()
            pulse.write_text('active')
            assert request('GET', '/state')['running']
            job.join(5)
            assert not job.is_alive()
            boundary(True, folder)
            if '--browser' in sys.argv:
                subprocess.run(['node', str(HERE / 'course_web_test.cjs')], check=True,
                               env={**os.environ, 'UE_TEST_SWITCH': str(server.server_port)}, timeout=90)
                assert state(folder)['running']
        finally:
            server.shutdown()
            runner.join(3)


if __name__ == '__main__':
    rootcheck()
    with tempfile.TemporaryDirectory(dir=BASE / 'temp') as path:
        test(Path(path))
    print('PASS: local switch, chat expiry, resume, GPU yield, origin and action restrictions')
