"""Shared paths and helpers for the Claude-produced game-dev Shorts 101-110 (local review only)."""
import json, hashlib, os, subprocess, sys, tempfile
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-claude/v1')
WORK, CAP, AUD, REV, OUT, GAME = [D / k for k in ('work', 'captures', 'audio', 'review', 'output', 'game')]
GPT = Path('D:/YamyamProduction/shorts-dev-catalog/v1')  # earlier batch: read-only inputs
PY = R / 'qwen3-tts/.venv/Scripts/python.exe'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def store(p, v):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
def plan(n): return read(P / 'plans' / f'{int(n):03}.json')
def check_storage():
    """Media and temp live on E: since 2026-12-22 (old D: paths are junctions into it); never fall back to C:."""
    import shutil
    assert str(Path(tempfile.gettempdir()).resolve()).upper()[:2] in ('E:', 'D:'), 'run through run.sh so TEMP leaves C:'
    assert shutil.disk_usage(D.resolve()).free > 24 * 1024 ** 3, 'keep 24 GiB free on the media drive'
