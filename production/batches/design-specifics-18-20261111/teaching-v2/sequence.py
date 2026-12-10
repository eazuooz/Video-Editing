"""Render explicitly planned observation beats without automatic clip looping.

Every interval carries a viewing purpose and a declared playback rate. The caller
must plan the complete native action before a slow replay. A still comparison is
classified as explanation, not gameplay, and source-lesson footage is rejected.
"""
from pathlib import Path
import sys
from config import BASE, FPS, ROOT, load, run, sha

sys.path.insert(0, str(BASE / 'DS01'))
import assemble_review as shared

# Override only this revision's encoder thread argument; leave shared defaults alone.
VENC = list(shared.VENC)
if '-threads' in VENC:
    VENC[VENC.index('-threads') + 1] = '2'
else:
    VENC += ['-threads', '2']

def windows(source):
    rows = source.get('verifiedWindows') or source.get('clipWindows', [])
    return [(float(row[0]), float(row[1])) for row in rows]

def verify_media(path, expected_sha256, cache=None):
    """Verify reviewed bytes, reusing a hash only while file metadata is unchanged."""
    path = Path(path).resolve()
    assert isinstance(expected_sha256, str) and len(expected_sha256) == 64, ('Missing reviewed media hash', path)
    assert path.is_file(), path
    stat = path.stat()
    fingerprint = (stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
    key = str(path).casefold()
    previous = cache.get(key) if cache is not None else None
    if previous and previous['fingerprint'] == fingerprint:
        assert previous['sha256'] == expected_sha256, ('Conflicting reviewed media hash', path)
    else:
        actual = sha(path)
        assert actual == expected_sha256, ('Reviewed media changed', path)
        assert fingerprint == (path.stat().st_size, path.stat().st_mtime_ns, path.stat().st_ctime_ns), ('Media changed while hashing', path)
        if cache is not None:
            cache[key] = {'sha256': actual, 'fingerprint': fingerprint}
    return path

def verify_source(source, start, end, media_cache=None):
    assert source['classification'] in ('independent-gameplay', 'publisher-gameplay-excerpts')
    path = verify_media(source['file'], source['sha256'], media_cache)
    video = next(s for s in shared.probe(path)['streams'] if s['codec_type'] == 'video')
    assert min(video['width'], video['height']) >= 1080, path
    assert any(a <= start and end <= b + 0.001 for a, b in windows(source)), (path, start, end)

def validate_unity_playback(row):
    """Native studies already contain their teaching timing; never speed-fit them.

    Purposeful holds retain an explicit editorial-still badge in diagram(). A
    future slow-motion mode needs its own reviewed normal-first/label contract.
    """
    if row['kind'] != 'unity':
        return
    assert float(row.get('rate', 1)) == 1, 'Unity playback must remain at its captured native rate.'
    assert row.get('diagramSequence'), 'Unity output needs the actual captured sequence.'
    for step in row['diagramSequence']:
        assert float(step.get('rate', 1)) == 1, 'Unity clips cannot silently change speed.'
        assert step['mode'] in ('play', 'hold')
        if step['mode'] == 'play':
            assert type(step.get('startFrame')) is int and type(step.get('endFrame')) is int
            assert step['endFrame'] > step['startFrame']
            assert step['frames'] == step['endFrame'] - step['startFrame'], 'Unity playback cannot stretch or pad an action.'

def validate(segments, sources, media_cache=None):
    media_cache = {} if media_cache is None else media_cache
    native_seen = {}
    for row in segments:
        assert row['frames'] > 0 and row.get('purpose'), row
        if row['kind'] == 'game':
            rate = float(row.get('rate', 1))
            assert rate in (0.25, 0.5, 1), row
            start, end = row['offset'], row['offset'] + row['frames'] / FPS * rate
            source = sources[row['source']]
            verify_source(source, start, end, media_cache)
            action = (row['source'], row.get('nativeActionId', row['actionId']))
            if rate != 1:
                assert action in native_seen and row.get('slowDetail'), row
                assert any(a <= start + 0.001 and end <= b + 0.001
                           for a, b in native_seen[action]), 'Slow replay exceeds the previously seen normal action.'
            else:
                native_seen.setdefault((row['source'], row['actionId']), []).append((start, end))
            assert row.get('label'), row
        elif row['kind'] in ('diagram', 'unity'):
            validate_unity_playback(row)
            assert row.get('diagramSequence'), row
            assert sum(step['frames'] for step in row['diagramSequence']) == row['frames']
            for step in row['diagramSequence']:
                assert step['mode'] in ('play', 'hold') and step.get('purpose')
                assert step['asset'] and step['startFrame'] >= 0
                verify_media(ROOT / step['asset'], step.get('assetSha256'), media_cache)
                if step['mode'] == 'play':
                    assert step['rate'] in (0.5, 1)
                    assert step['endFrame'] > step['startFrame']
        else:
            assert row['kind'] in ('brand', 'member', 'plate'), row

def game(row, sources, destination, media_cache=None):
    rate = row.get('rate', 1)
    source = sources[row['source']]
    verify_media(source['file'], source['sha256'], media_cache)
    filters = f'setpts=(PTS-STARTPTS)/{rate},fps=60,setsar=1'
    filters += ',scale=1920:880:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1920:1080:(ow-iw)/2:12:color=0x0a110d'
    # The playback label is an editorial statement, never a claim about engine timing.
    label = row['label'].replace("'", '').replace(':', ' · ')
    label += ' · ' + ('기본 속도 1.0×' if rate == 1 else f'느린 관찰 {rate:g}×')
    filters += shared.game_badge(label)
    marks = [(key, row['offset'] + (a-row['offset'])/rate,
              row['offset'] + (b-row['offset'])/rate, x, y, w, h)
             for key, a, b, x, y, w, h in row.get('marks', [])]
    filters += shared.gameplay_marks(row, marks)
    shared.ff('-threads', 2, '-filter_threads', 2, '-ss', row['offset'], '-i', source['file'],
              '-an', '-vf', filters, '-frames:v', row['frames'], *VENC, destination)
    shared.check_picture(destination, row['frames'])

def diagram(row, destination, work, media_cache=None):
    # Defend direct callers too, before any encoder or media read is launched.
    validate_unity_playback(row)
    parts = []
    for index, step in enumerate(row['diagramSequence']):
        asset = verify_media(ROOT / step['asset'], step.get('assetSha256'), media_cache)
        path = work / f'{destination.stem}-step-{index:02}.mp4'
        offset = step['startFrame'] / FPS
        if step['mode'] == 'hold':
            filters = f'trim=duration={1/FPS},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={step["frames"]/FPS},fps=60'
            # A long editorial hold must not look like the native duration of
            # the hit stop, jump squat, or other brief event being explained.
            filters += (",drawtext=fontfile='C\\:/Windows/Fonts/malgunbd.ttf':"
                        "text='설명용 정지 화면':fontsize=30:fontcolor=0xf5f4ec:"
                        "box=1:boxborderw=10:boxcolor=0x0a110d@0.92:x=w-tw-50:y=140")
        else:
            length = (step['endFrame'] - step['startFrame']) / FPS
            filters = f'trim=duration={length},setpts=(PTS-STARTPTS)/{step["rate"]},fps=60'
            assert abs(step['frames'] - (step['endFrame'] - step['startFrame']) / step['rate']) <= 1
        if row.get('nativeCanvasInset'):
            inset = row['nativeCanvasInset']
            assert row['kind'] == 'unity' and inset == {'width':1728,'height':972,'x':96,'y':12}
            # Keep the entire native canvas, including its causal footer. The
            # selected 90% inset puts that footer above the final caption box.
            filters += ',scale=1728:972,pad=1920:1080:96:12:color=0x0a110d,setsar=1'
        shared.ff('-threads', 2, '-filter_threads', 2, '-ss', offset, '-i', asset,
                  '-an', '-vf', filters, '-frames:v', step['frames'], *VENC, path)
        shared.check_picture(path, step['frames'])
        parts.append(path)
    listing = work / f'{destination.stem}-concat.txt'
    listing.write_text(''.join(f"file '{p.as_posix()}'\n" for p in parts), encoding='utf-8')
    shared.ff('-f', 'concat', '-safe', 0, '-i', listing, '-c', 'copy', destination)
    shared.check_picture(destination, row['frames'])
