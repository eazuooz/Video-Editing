"""Set minActionFrames for scenes that keep playing after the last word: tails.py CODE TAKE scene:frames ..."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import cue_clock  # noqa: E402


def main():
    code, take, wanted = sys.argv[1], (HERE / sys.argv[2]).resolve(), sys.argv[3:]
    path, script = cue_clock.check(code, subtitles=True)
    folder, stem = path.parent, 'sakurai-' + script['episode'].lower()
    blocks = json.loads((folder / 'subtitle-pairs.json').read_text(encoding='utf-8'))['scenes']
    board_path = folder / 'edit-blueprint.json'
    board = json.loads(board_path.read_text(encoding='utf-8'))
    clock, _ = cue_clock.build(take / 'voice', stem, script, blocks, .72, folder)
    spoken = {s['id']: s['voiceEndFrameExclusive'] - s['startFrame'] for s in clock['scenes']}
    board['minActionFrames'] = {**board.get('minActionFrames', {}),
                                **{sid: spoken[sid] + int(n) for sid, n in (w.split(':') for w in wanted)}}
    board_path.write_text(json.dumps(board, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    for sid, frames in board['minActionFrames'].items():
        print(sid, 'voice', spoken[sid], 'picture', frames)


if __name__ == '__main__':
    main()
