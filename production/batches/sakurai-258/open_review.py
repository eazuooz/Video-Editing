"""Restart only missing loopback viewers after reboot. No schedule or upload."""
import argparse
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parents[3]
BOARD = "http://127.0.0.1:9355/"
http = build_opener(ProxyHandler({}))


def ready(port, path, marker):
    try:
        with http.open(f"http://127.0.0.1:{port}/{path}", timeout=5) as response:
            return marker in response.read()
    except OSError:
        return False


def ensure(port, path, marker, args):
    with socket.socket() as sock:
        sock.settimeout(1)
        available = sock.connect_ex(("127.0.0.1", port)) != 0
    if available:
        subprocess.Popen([sys.executable, "-B", "-X", "utf8", *args], cwd=ROOT,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
    for _ in range(24):
        if ready(port, path, marker):
            return
        time.sleep(0.4)
    raise RuntimeError(f"로컬 검수 화면을 확인하지 못했습니다. 포트 {port}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not (Path(__file__).parent / "local").is_dir():
        sys.exit("외장하드를 E 드라이브로 연결한 뒤 검수표를 다시 열어 주세요.")
    ensure(9357, "index.json", b'"DS18"', ["production/batches/sakurai-258/review_local.py"])
    ensure(9355, "", b'yamyam.sakurai.position.v1',
           ["-m", "http.server", "9355", "--bind", "127.0.0.1",
            "--directory", "production/planning/sakurai-progress"])
    if (Path(__file__).parent / 'audit-20261230/archive_view.py').is_file():
        try:
            ensure(9358, 'health', b'sakurai-review-20261230',
                   ['production/batches/sakurai-258/audit-20261230/archive_view.py'])
        except RuntimeError as error:
            print(error)
    if (Path(__file__).parent / 'revision49/review.json').is_file():
        try:
            ensure(9374, 'health', b'yamyam-revision49',
                   ['production/batches/sakurai-258/revision49/review.py'])
        except RuntimeError as error:
            print(error)
    print(BOARD)
    if not args.no_browser:
        os.startfile(BOARD)
