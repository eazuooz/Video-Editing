"""Check source access and plate geometry at estimated cue boundaries before synthesis."""
import importlib.util
import sys
from itertools import accumulate
from PIL import Image

from check_scenes import check
from cue_clock import minimum_frames
from inventory import HERE, load
from lesson_sound import windows
from lesson_video import bind


def probe(code):
    path, script = check(code, subtitles=True)
    ref = load(path.parent / 'source-review.json')['media']
    blocks = load(path.parent / 'subtitle-pairs.json')['scenes']
    spec = importlib.util.spec_from_file_location('test_' + code, path.parent / 'plates.py')
    plates = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plates)
    board = load(path.parent / 'edit-blueprint.json')
    clips = {s['id']: s['clips'] for s in board['scenes']}
    limits = minimum_frames(path.parent, script)
    defaults = dict(plates.REFERENCE_SECONDS)
    if any(block['id'] not in defaults for block in blocks):
        # The pilot only estimated clips with production sound. Recover the
        # remaining durations from the take linked by its review receipt.
        delivery = load(path.parent / 'delivery.json')
        previous = load(HERE / delivery['folder'] / 'clock/clock.json')
        assert previous['episode'] == script['episode']
        for s in previous['scenes']:
            defaults.setdefault(s['id'], (s['actionEndFrameExclusive'] - s['startFrame']) / 60)
    count = 0
    test_images = {}
    seen = set()

    def sample(key, t):
        source = ref[key]
        assert 0 <= t < source['seconds'], (code, sid, key, t, source['seconds'])
        # Grab times may fall on either side of a frame boundary at 29.97 Hz.
        if not any(clip['media']==key and clip['startSec']-.04 <= t <= clip['endSec']+.04
                   for clip in clips[sid]):
            raise ValueError((code, sid, 'frame outside storyboard', key, round(t,4)))
        if key not in test_images:
            test_images[key] = Image.new('RGB', tuple(source['size']))
        seen.add((sid, key))
        return test_images[key]

    for scale in (.83, 1., 1.2):
        head = 120
        clock = dict(scenes=[], cues=[])
        tests = []
        for block in blocks:
            sid = block['id']
            length = max(round(defaults[sid] * scale * 60), limits.get(sid, 0))
            weights = [len(c['ko'].replace(' ', '')) for c in block['cues']]
            starts = [round(t * length / sum(weights)) for t in accumulate([0] + weights[:-1])]
            clock['cues'].extend(dict(scene=sid, startFrame=head + t) for t in starts)
            end = head + length
            clock['scenes'].append(dict(id=sid, startFrame=head, endFrameExclusive=end, actionEndFrameExclusive=end))
            tests.append((sid, length, sorted({0, length//2, length-1, *starts, *(t-1 for t in starts if t)})))
            head = end
        clock['bodyFrames'] = head - 120
        bind(plates, clock)
        for sid, key, a, b, x, y in windows(plates, clock):
            assert y <= ref[key]['seconds'] + .001, (code, sid, key, y)
        for sid, length, frames in tests:
            for frame in frames:
                out = plates.render(sid, frame/length, sample)
                assert out.size == (1920, 1080) and out.mode == 'RGB', (code, sid, frame)
                count += 1
    for s in board['scenes']:
        if s['route'] not in ('diagram', 'recap', 'cut'):
            assert s['clips'] and any((s['id'], c['media']) in seen for c in s['clips']), (code, s['id'], 'missing demonstration')
    print(code, count, 'synthetic boundary checks;', len(seen), 'scene/source pairs', flush=True)


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        probe(arg)
