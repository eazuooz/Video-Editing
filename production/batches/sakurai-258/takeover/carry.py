"""After a wording change, keep the good recordings: carry.py CODE OLD_IDENTITY16 scene [scene ...]

The changed script gets its own take folder. Every scene except the listed ones is copied from the old
take, so the next voice job records only the listed scenes. A copied scene must still say the new text;
the read-back of the new take checks that.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from inventory import load
from prepare_voice import setup


def main():
    code, old, again = sys.argv[1], sys.argv[2], set(sys.argv[3:])
    state = load(HERE / 'state.json')
    code, manifest, identity, work = setup(code if code != state['next'] else None)
    source = manifest.parent.with_name(old) / 'voice/chunks'
    target = manifest.parent / 'voice/chunks'
    takes = sorted(source.glob('[0-9][0-9]-scene.wav'))
    assert takes and manifest.parent.name != old and not any(target.glob('*-scene.wav'))
    assert again <= {p.name[:2] for p in takes}
    target.mkdir(parents=True, exist_ok=True)
    kept = [p for p in takes if p.name[:2] not in again]
    for p in kept:
        shutil.copy2(p, target / p.name)
    print(code, identity, 'kept', len(kept), 'record', sorted(again), work.relative_to(HERE).as_posix())


if __name__ == '__main__':
    main()
