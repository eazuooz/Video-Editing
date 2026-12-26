"""Bind the local review list to the actual follow-along exports, never the first cut."""
from collections import Counter
import hashlib
import json
import re
import sys

from course_scope import ALL, BASE, EARLY, dest, now, read, rootcheck, save, sha, plan
from course_titles import catalog
from course_finish import sealed
from course_check import rate
from course_listen import write_listening
from walk_cut import current, lines, voice_items
import early_pass
import late_mix
from walk_control import boundary
import course_render
import qa61
import timeline61


def inspect(key):
    assert key in ALL and sealed(key)
    path = dest(key)
    # Lessons for the sections the first uploads covered carry their own tables.
    script = early_pass.current(key) if key in EARLY else current(key)
    longer = late_mix.extended(key)
    source_of = early_pass.source if key in EARLY else late_mix.source if longer else course_render.source
    used = early_pass.takes_of(key) if key in EARLY else {name + '.mp4' for name in course_render.TAKES.get(key, [])}
    actual = read(path / 'script.json')
    for field in ('key', 'bookTitle', 'chapter', 'title', 'videoTitle', 'scenes'):
        assert actual[field] == script[field], (key, field)
    proof = read(path / 'verification.json')
    rows = read(path / 'timeline.json')
    qa = read(path / 'decoded-qa.json')
    asr = read(path / 'asr.json')
    assert proof['episode'] == key and proof['followAlong'] and proof['allTimestamps']
    assert len(rows) == len(script['scenes']) == proof['shots'] == proof['carryLinks'] + 1
    assert len(rows) == len(asr['items']) == len(qa['audio']['scenes']) == len(proof['scenes'])
    files = proof['files']
    assert set(files) == {f'{key}.{ext}' for ext in ('clean.mp4', 'captioned.mp4', 'ko.srt', 'en.srt')}
    hashes = {name: sha(path / name) for name in files}
    assert hashes == {name: rec['sha256'] for name, rec in files.items()}
    assert qa['sha256'] == asr['sourceSha256'] == hashes[f'{key}.captioned.mp4']
    if key != '6.1':
        ready = read(path / 'review-ready.json')
        assert ready['autoQaPassed'] and ready['sourceSha256'] == qa['sha256']
        assert ready['files'] == files and not ready['publish']
    frames = proof['frames']
    for kind in ('clean', 'captioned'):
        filename = f'{key}.{kind}.mp4'
        rec = files[filename]
        v, a = rec['streams']
        assert rec['fullDecode'] and v['codec_name'] == 'h264'
        assert (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_frames'])) == (1920, 1080, '60/1', frames)
        assert a['codec_name'] == 'aac' and int(a['sample_rate']) == 48000
        assert abs(float(a['duration']) - frames / 60) < .05
        assert hashlib.sha256(qa61.audio_stream(path / filename)).hexdigest() == qa['audio']['identicalAacSha256']
    meter = qa['audio']['meter']
    assert abs(meter['lufs'] + 16) < .5 and meter['truePeakDbtp'] <= -1
    qa61.D = path
    count = sum(len(row['cues']) for row in rows)
    times = qa61.timeline_check(rows, proof, key, len(rows), count)
    assert min(b - a for a, b in times) == qa['shortestMs'] >= 740
    assert qa['cueCount'] == count == len(qa['video']['samples'])
    assert not qa['video']['blankFrames'] and not qa['video']['anomalies']
    for lang, field in [('ko', 1), ('en', 2)]:
        text = (path / f'{key}.{lang}.srt').read_text(encoding='utf-8-sig').strip()
        assert text == timeline61._srt(rows, field).strip(), (key, lang, 'export text differs')
    # The approved 6.1 cue sheet includes written numerals and an English
    # translation segmented for reading. The 6.2 correction is in lines().
    approved = json.loads(json.dumps(lines(key)))
    takes = plan(key) if key == '6.1' else voice_items(key)
    moving = []
    listen = []
    kinds = Counter()
    for row, cue, scene, src, take, level, words in zip(
            rows, approved, script['scenes'], proof['scenes'], takes,
            qa['audio']['scenes'], asr['items'], strict=True):
        num = row['scene']
        assert num == src['scene'] == level['scene'] == words['scene']
        assert [c[1:] for c in row['cues']] == cue, (key, num, 'bilingual cues')
        assert src['frames'] == row['frames']
        source, length, digest = source_of(key, scene)
        assert (source.name, length, digest) == (src['source'], src['sourceFrames'], src['sha256'])
        kinds[src['type']] += 1
        if length:
            assert 1 < src['uniqueSourceTimes'] <= length
            moving.append(dict(scene=num, source=source.name, sampled=src['uniqueSourceTimes'], kind=src['type']))
        spoken, wav = take
        assert spoken == words['expected'] and wav.name == level['file'] and sha(wav) == level['sha256']
        recognized = words['recognized'].strip()
        score = rate(key, words)
        assert recognized and score >= .5, (key, num, 'check speech')
        repeated = re.search(r'([가-힣]{1,6})\1{3,}', re.sub(r'\s+', '', recognized))
        if repeated or score < .83 or level.get('effectiveSyllablesPerSecond', 0) > 8:
            listen.append(dict(scene=num, start=round(row['start']/60, 3), score=round(score, 3),
                               repetition=repeated.group() if repeated else None))
    moved = {s['source'] for s in moving if s['kind'] == 'UE5.8 C++'}
    if key in EARLY:          # a scene of these lessons may play several films; its record names only the one that fills it
        assert moved <= used, (key, sorted(moved - used))
        early_pass.films(key, (path / 'verification.json').stat().st_mtime)
    elif longer:              # finished scenes play the old takes, added ones their own
        assert used <= moved <= used | late_mix.takes_of(key), (key, sorted(moved ^ used))
    else:
        assert moved == used
    write_listening(path, actual, rows, asr)
    return dict(title=script['videoTitle'], chapter=script['chapter'], frames=frames, scenes=len(rows),
                cues=count, shortestMs=qa['shortestMs'], meter=meter, visuals=dict(kinds),
                motion=moving, compareByEar=listen, files=hashes, checked=now(), humanApproval=False)


def audit(keys, require_all=False):
    rootcheck()
    book = catalog()
    target = BASE / 'delivery-audit.json'
    records = read(target)['lessons'] if target.exists() else {}
    for k in keys:
        boundary()
        if not sealed(k):
            records.pop(k, None)
            print(k, 'pending')
            continue
        result = inspect(k)
        print(k, result['frames'], result['cues'], result['compareByEar'], flush=True)
        records[k] = result
    if require_all:
        records = {k: records[k] for k in keys}
        complete = read(BASE / 'course-complete.json')
        assert not complete['published'] and set(complete['lessons']) == set(keys)
        for k in keys:
            assert records[k]['files'] == {f: v['sha256'] for f, v in complete['lessons'][k]['files'].items()}
    save(target, dict(bookTitle=book['bookTitle'], auditTime=now(), allChecked=require_all,
                      lessons={k: records[k] for k in (*book['sections'], *EARLY) if k in records}))


if __name__ == '__main__':
    if sys.argv[1:] == ['--final']:
        audit(ALL, require_all=True)
    else:
        audit(sys.argv[1:] or ALL)
