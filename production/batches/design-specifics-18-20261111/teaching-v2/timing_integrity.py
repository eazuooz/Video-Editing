"""Cross-check scene timing against the actual current PCM, without a model."""
from collections import defaultdict
from pathlib import Path
import math
import soundfile as sf
from config import sha


def validate_voice_timing(timing, narration, voice_path, chunks_dir):
    info = sf.info(str(voice_path))
    sample_rate = info.samplerate
    duration = info.frames / sample_rate
    # Assembly rounds each gap to samples; allow one sample per scene.
    tolerance = max(0.002, len(narration['scenes']) / sample_rate)
    assert timing.get('render_mode') == 'scene', 'This revision expects whole-scene audio.'
    assert sample_rate == timing['sample_rate']
    assert abs(duration - timing['duration_seconds']) <= tolerance
    grouped = defaultdict(list)
    last_end = 0.0
    order = []
    for entry in timing['entries']:
        start, end = float(entry['start']), float(entry['end'])
        assert all(math.isfinite(v) for v in (start, end))
        assert -tolerance <= start < end <= duration + tolerance
        assert start >= last_end - tolerance, 'Overlapping narration timing entries.'
        sid = entry['scene_id']
        if not order or order[-1] != sid:
            assert sid not in order, 'Scene timing is not contiguous.'
            order.append(sid)
        grouped[sid].append(entry)
        last_end = end
    expected = [scene['id'] for scene in narration['scenes']]
    assert order == expected, (order, expected)
    result = {}
    for scene in narration['scenes']:
        sid = scene['id']
        rows = grouped[sid]
        assert len(rows) == len(scene['lines']), (sid, 'Line count differs.')
        assert [r['text'] for r in rows] == scene['lines'], (sid, 'Timing belongs to different text.')
        start = min(float(r['start']) for r in rows)
        end = max(float(r['end']) for r in rows)
        chunk = Path(chunks_dir) / f'{sid}-scene.wav'
        chunk_info = sf.info(str(chunk))
        assert chunk_info.samplerate == sample_rate
        chunk_duration = chunk_info.frames / sample_rate
        assert abs(end - start - chunk_duration) <= tolerance, (sid, 'Chunk and timing lengths differ.')
        result[sid] = {'start': start, 'end': end, 'duration': chunk_duration,
                       'chunkSha256': sha(chunk)}
    assert abs(last_end - duration) <= tolerance, 'Final spoken scene does not cover final PCM.'
    return {'duration': duration, 'sampleRate': sample_rate, 'scenes': result,
            'voiceSha256': sha(voice_path)}
