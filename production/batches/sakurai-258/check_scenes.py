"""Check the script, selected engine, clip boundaries and both languages before assembly."""
from inventory import HERE, load
from pathlib import Path
import hashlib, sys

ROOT = HERE.parents[2]


def normalized(s):
    return ' '.join(s.split())


def pending_retakes(work, script):
    """A listening rejection belongs to a particular audio file, not future takes."""
    path = work/'listening-rejects.json'
    if not path.is_file():
        return []
    scenes = {s['id'] for s in script['scenes']}
    failed = set()
    for row in load(path):
        sid = row['scene']
        if sid not in scenes or not row['reason'].strip() or len(row['sha256']) != 64:
            raise ValueError(f"Invalid listening note: {row}")
        wav = work/'voice'/'chunks'/(sid+'-scene.wav')
        if hashlib.sha256(wav.read_bytes()).hexdigest() == row['sha256']:
            failed.add(sid)
    return sorted(failed)


def check(code, *, files=False, subtitles=False):
    state = load(HERE/'state.json')
    row = next(x for x in load(HERE/'queue.json') if x['id'] == code)
    folder = HERE/state['draftRoot'][row['category']]/code
    script, board, ref = [load(folder/(p+'.json')) for p in ('narration','edit-blueprint','source-review')]
    assert script['boardId'] == board['boardId'] == ref['boardId'] == code
    assert ref['reference']['url'] == row['source']
    decision = board['nativeDecision']
    assert decision['alternative'] and decision['pilot']
    if decision['selected'] == 'gameplay':
        # A live play example can carry the lesson without an engine recreation.
        assert decision.get('used') is False
        samples = [(ref['media'][c['media']], c) for s in board['scenes'] for c in s['clips']]
        assert not any(src.get('kind', '').startswith('native-') for src, _ in samples)
        assert any('gameplay' in src.get('kind', '') and src.get('fps') and
                   clip['endSec'] - clip['startSec'] >= .5 for src, clip in samples)
    else:
        assert decision['selected'] in ('Unity','Unreal') and decision.get('used', True)
    scenes = script['scenes']
    assert len(set(s['id'] for s in scenes)) == len(scenes) > 0
    for s, plan in zip(scenes, board['scenes'], strict=True):
        assert s['id'] == plan['id'] and s['en'] and plan['anchor'] in ' '.join(s['lines']), s['id']
        route = plan['route']
        if route not in ('diagram', 'recap', 'cut'):
            assert decision[route], (s['id'],route)
        for clip in plan['clips']:
            src = ref['media'][clip['media']]
            assert (ROOT/src['file']).is_file(), clip
            if src.get('fps'):
                assert src['size'][1] >= 1080, clip
                assert 0 <= clip['startSec'] < clip['endSec'] <= src['seconds']+.001, clip
    if files:
        for key, src in ref['media'].items():
            with (ROOT/src['file']).open('rb') as f:
                assert hashlib.file_digest(f,'sha256').hexdigest() == src['sha256'], key
    if subtitles:
        pairs = load(folder/'subtitle-pairs.json')
        assert pairs['episode'] == script['episode']
        for s, block in zip(scenes, pairs['scenes'], strict=True):
            assert block['id'] == s['id'] and block['cues']
            for lang, text, limit in [('ko',' '.join(s['lines']),24),('en',s['en'],43)]:
                parts = [cue[lang] for cue in block['cues']]
                assert all(1<=len(p.splitlines())<=2 and all(0<len(line)<=limit for line in p.splitlines()) for p in parts),(code,s['id'],lang)
                assert normalized(' '.join(parts)) == normalized(text),(code,s['id'],lang)
        print(code, len(scenes), decision['selected'], len(ref['media']),'inputs', sum(len(x['cues']) for x in pairs['scenes']), 'cue pairs')
    return folder/'narration.json', script


if __name__ == '__main__':
    for code in sys.argv[1:]:
        check(code, files=True, subtitles=True)
