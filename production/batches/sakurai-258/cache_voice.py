"""Optional one-time verified copy for the channel's model on the external disk."""
from pathlib import Path
import hashlib
import json
import shutil

from inventory import HERE, load


def build():
    source = Path(load(HERE.parents[2] / 'voxcpm-tts/voice.json')['model'])
    base = Path('D:/YamyamProduction/sakurai-voice-cache/quality-20261220/cache')
    target = base / source.name
    if target.resolve().drive.upper() != 'D:' or target.exists() or (base / 'verified.json').exists():
        raise RuntimeError('Check D drive and existing cache before creating a new one.')
    assets = [p for p in source.iterdir() if not p.name.startswith('.')]
    if any(not p.is_file() for p in assets) or not {'model.safetensors','audiovae.pth'} <= {p.name for p in assets}:
        raise ValueError('Recheck model layout.')
    if shutil.disk_usage('D:/').free < sum(p.stat().st_size for p in assets) + 12 * 1024**3:
        raise OSError('Keep 12 GiB of working space on D.')
    target.mkdir(parents=True)
    files = {}
    for path in assets:
        before = path.stat()
        output = target / path.name
        expected = hashlib.sha256()
        with path.open('rb') as src, output.open('xb') as dst:
            while data := src.read(8 * 1024 * 1024):
                expected.update(data)
                dst.write(data)
        with output.open('rb') as buf:
            actual = hashlib.file_digest(buf, 'sha256')
        if before.st_mtime_ns != path.stat().st_mtime_ns or expected.digest() != actual.digest():
            raise ValueError(f'Copy changed for {path.name}. Leaving original active.')
        files[path.name] = [before.st_size, before.st_mtime_ns, output.stat().st_mtime_ns, actual.hexdigest()]
    with (base / 'verified.json').open('x', encoding='utf8') as receipt:
        json.dump(dict(source=str(source), files=files), receipt, indent=2)
    print(f'Verified {len(files)} cached files. Originals retained.')


if __name__ == '__main__':
    build()
