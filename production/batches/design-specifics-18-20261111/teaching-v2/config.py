"""Paths and small helpers for the separately versioned DS teaching revision."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = BASE.parents[2]
REVISION = HERE / 'revision.json'
EPISODES = tuple(f'DS{i:02d}' for i in range(1, 19))
FPS = 60

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.writing')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)

def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def paths(episode):
    assert episode in EPISODES
    revision = load(REVISION)
    assert not revision['youtubeAuthorized']
    work = Path(revision['workRoot']) / episode
    output = Path(revision['deliveryRoot']) / episode
    return HERE / episode, work, output

def run(command, **kwargs):
    return subprocess.run(list(map(str, command)), cwd=ROOT, check=True,
                          creationflags=subprocess.CREATE_NO_WINDOW, **kwargs)
