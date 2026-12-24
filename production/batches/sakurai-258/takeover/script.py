"""Print one draft for reading: script.py CODE (title, storyboard ranges, every caption with its numerals)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def main():
    code, state = sys.argv[1], json.loads((HERE / 'state.json').read_text(encoding='utf-8'))
    folder = HERE / state['draftRoot'][code[0]] / code
    read = lambda name: json.loads((folder / name).read_text(encoding='utf-8'))
    board, pairs, media = read('edit-blueprint.json'), read('subtitle-pairs.json'), read('source-review.json')['media']
    print(board['episode'], board['title'], board.get('minActionFrames'))
    for key, item in media.items():
        print('  media', key, item['file'], item.get('size'), item.get('fps'), item.get('seconds'))
    scenes = {s['id']: s for s in board['scenes']}
    for block in pairs['scenes']:
        s = scenes[block['id']]
        clips = ' '.join(f"{c['media']}[{c['startSec']}-{c['endSec']}]" for c in s['clips'])
        print(f"## {block['id']} ({s['route']}) {clips}\n   board: {s['board']}")
        for n, cue in enumerate(block['cues']):
            print(f"   {n} {cue['ko'].replace(chr(10), ' / ')} | {cue['en'].replace(chr(10), ' / ')}", cue.get('figures', ''))


if __name__ == '__main__':
    main()
