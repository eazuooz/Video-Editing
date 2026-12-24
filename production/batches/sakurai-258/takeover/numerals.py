"""Add caption numerals: numerals.py CODE 'scene:cue:spoken=written' ... (the narration itself is untouched)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def main():
    code, state = sys.argv[1], json.loads((HERE / 'state.json').read_text(encoding='utf-8'))
    path = HERE / state['draftRoot'][code[0]] / code / 'subtitle-pairs.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    scenes = {s['id']: s['cues'] for s in data['scenes']}
    for entry in sys.argv[2:]:
        scene, n, pair = entry.split(':', 2)
        spoken, written = pair.split('=', 1)
        cue = scenes[scene][int(n)]
        assert spoken in cue['ko'], (entry, cue['ko'])
        cue.setdefault('figures', {})[spoken] = written
        text = cue['ko']
        for a, b in sorted(cue['figures'].items(), key=lambda p: -len(p[0])):
            text = text.replace(a, b)
        print(scene, n, text.replace('\n', ' / '))
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
