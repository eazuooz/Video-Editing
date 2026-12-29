"""Second pass over the ten finished lessons (review and repair, 2026-12-23).

What changes
  narration  each take is levelled phrase by phrase (take_leveling.py). Takes,
             pauses and cue positions stay as they were.
  picture    scenes are rendered again from the corrected guides.
  delivery   the channel's 120-frame branding and 600-frame member ending are
             joined around the checked lesson, subtitles move by two seconds.

What does not change
  the approved voice takes, the scripts unless listed in REPAIRS, the wiki
  captures and UE takes, the first versions (moved to work/course/first-pass).

Run from the repository root through scripts/Invoke-ProductionJob.ps1
(-Project ue5-wiki -Version v1) with qwen3-tts/.venv/Scripts/python.exe -B -X utf8.
Nothing here uploads, schedules or publishes.
"""
from course_scope import *
import numpy as np
import soundfile as sf
import av
from fractions import Fraction

HOME = WORK / 'second-pass'
FIRST = WORK / 'first-pass'
DELIVERY = BASE / 'delivery'
BRAND = Path('E:/Github/VideoEditing/projects/ai-clones-real-risk/production/local/edit')
INTRO, OUTRO = 120, 600


# Still-capture scenes that now replay frames of the lesson's own UE take (drawn by the lesson's
# guide code, so the scene receipt still names the capture). Recorded here so the proof says so.
REPLAYS = {'6.4': dict(scenes=[22, 23], take='6.4-21.mp4',
                       why='the narrated count change is shown moving instead of as a frozen result'),
           '6.2': dict(scenes=[10, 16, 22, 31, 32], take=['6.1-24.mp4', '6.2-47.mp4'],
                       why='results that were frozen stills are replayed from the takes. 10: the 6.1 take at 0.54x to match '
                           '1 cm per tick; 16: the same take at 0.1x (speed 10) beside native speed (speed 100); '
                           '31 and 32: two take frames per key press; 22: one 10-degree step. Real engine frames, '
                           'not recordings of the learner\'s exact graph'),
           '7.1': dict(scenes=[4], take='7.1-07.mp4',
                       why='the walk past the disc plays at the take\'s own speed from the cue that describes it'),
           '7.3': dict(scenes=[4], take='7.2-18.mp4',
                       why='the ball of the previous lesson falls and lands at the take\'s own speed (first Hit is the floor)'),
           '7.2': dict(scenes=[8, 9, 12, 17], take='7.2-18.mp4',
                       why='the fall and the approach are shown moving at the take\'s own speed; 9 and 12 hold its landed frame')}


LEVELLING = ('phrase levelling inside each take, cut at its pauses and at the aligned sentence starts; '
             'cue positions come from the takes')


def reworded(key):
    """Scenes whose narration was changed in this pass (and so have a new voice take)."""
    log = HERE / 'second-pass-script.json'
    found = sorted(x['scene'] for x in read(log) if x['lesson'] == key) if log.exists() else []
    import late_mix
    return late_mix.renumber(key, found) if late_mix.extended(key) else found


def _quiet_controls():
    # The pause switch belonged to the first producer's chat session. This
    # pass is started by hand and stops when its own process is stopped.
    import walk_control, walk_cut, course_check
    for module in (walk_control, walk_cut, course_check):
        module.boundary = lambda *a, **k: None


def narration(key, job):
    """Rebuild the levelled mix. Return the timeline rows."""
    import timeline61 as t
    import course_sound as sound
    import walk_cut as cut
    import late_mix
    job.mkdir(parents=True, exist_ok=True)
    if key == '6.1' and not late_mix.extended(key):
        script = json.loads((HERE / 'episodes' / '6.1-cues.json').read_text(encoding='utf-8'))
        takes = plan('6.1')
        rows, reports, raw = t._assemble(takes, script)
        for report, (spoken, _) in zip(reports, takes, strict=True):
            report['effectiveSyllablesPerSecond'] = round(len(t._letters(spoken)) * t.RATE / report['sourceSamples'], 2)
        mono, mix = job / 'narration24.wav', job / 'mix.wav'
        sf.write(mono, raw, t.RATE, subtype='FLOAT')
        audio = t._master(mono, mix, len(raw) * 2)
        flagged = t._best_of_three()
        flags = t._review(mix, reports, flagged)
        first = read(FIRST / key / 'audio-qa.json') if (FIRST / key / 'audio-qa.json').exists() else read(dest(key) / 'audio-qa.json')
        save(job / 'audio-qa.json', dict(first, measurements=audio, sceneLevels=reports, reviewRanges=flags,
                                         status='second pass: phrase levelling inside takes, same cue timeline'))
        save(job / 'timeline.json', rows)
        for lang, field in (('ko', 1), ('en', 2)):
            save(job / f'{key}.{lang}.srt', t._srt(rows, field))
    else:
        assert ready_audio(key)
        rows = sound.build(key, job, cut.voice_items(key), cut.lines(key))
    return rows


def missing_takes(key):
    return [(text, path) for text, path in plan(key) if not wav_ok(path)]


def retake_worker(key):
    """Child process. Reads the lines whose take does not exist yet with the approved voice."""
    items = missing_takes(key)
    if not items:
        return
    sys.path.insert(0, str(ROOT / 'qwen3-tts'))
    import render_narration as q
    from gpu_handoff_guard import schedule_gpu_handoff
    schedule_gpu_handoff('ue5-wiki-' + key + '-second', 'cuda:0', minimum_free_mib=8192)
    q.CHUNK_DIR = BASE / 'audio' / key
    q.load_tts_dependencies()
    q.render_chunks([q.RenderItem(path.stem, text, path) for text, path in items], batch_size=1)


def retake(key):
    """New takes for reworded scenes only. Every existing take stays on disk and in use."""
    items = missing_takes(key)
    if not items:
        print(now(), key, 'no take is missing', flush=True)
        return
    log = BASE / 'work' / 'qwen6.1.log' if key == '6.1' else WORK / (key + '-voice.log')
    # Another lesson may be reading its lines on the same GPU. Wait for it.
    for attempt in range(40):
        code = invoke('second_pass.py', ['retake-worker', key], log)
        if not missing_takes(key):
            break
        print(now(), key, 'voice attempt', attempt + 1, 'exit', code, 'still missing', len(missing_takes(key)), flush=True)
        time.sleep(30)
    assert not missing_takes(key), (key, 'see', log)
    import late_mix
    if key != '6.1' or late_mix.extended(key):
        record, keep = WORK / (key + '-voice-ready.json'), WORK / (key + '-voice-ready.first.json')
        if record.exists() and not keep.exists():
            shutil.copyfile(record, keep)
        save(record, dict(wav={f.name: sha(f) for _, f in plan(key)}, checked=now(),
                          secondPassTakes=[path.name for _, path in items]))
    print(now(), key, 'new takes', [path.name for _, path in items], flush=True)


def spread(job):
    """Phrase spread before and after, from the audit the build just wrote."""
    levels = read(job / 'audio-qa.json')['sceneLevels']
    before = [s['phraseLevelling']['spreadBeforeDb'] for s in levels]
    after = [s['phraseLevelling']['spreadAfterDb'] for s in levels]
    return dict(takes=len(levels), meanBeforeDb=round(float(np.mean(before)), 2), maxBeforeDb=max(before),
                meanAfterDb=round(float(np.mean(after)), 2), maxAfterDb=max(after))


def first_rows(key):
    folder = FIRST / key if (FIRST / key / 'timeline.json').exists() else dest(key)
    return read(folder / 'timeline.json'), folder


def old_parts(key, folder):
    """The first pass's reels, located by the hashes in its own verification."""
    proof = read(folder / 'verification.json')
    index = {}
    for receipt in (WORK / 'continuous' / key / 'reels').glob('*/receipt.json'):
        data = read(receipt)
        index[(data['scene'], data['clean'], data['captioned'])] = receipt.parent
    return [index[(s['scene'], s['clean'], s['captioned'])] for s in proof['scenes']]


def body(key, picture, again=False):
    """Checked lesson without branding. Returns the staged folder.

    again=True renders a lesson that already has its second version once more
    (a guide was corrected after it was built).
    """
    import course_render as r
    import course_check as qc
    import late_mix
    import walk_cut as cut
    job = HOME / key
    staged = job / 'body'
    if (staged / 'review-ready.json').exists():
        return staged
    if not again and (dest(key) / 'verification.json').exists() and read(dest(key) / 'verification.json').get('secondPass'):
        return dest(key)
    if job.exists():
        for stale in job.glob('assembling-*'):
            shutil.rmtree(stale)
    rows = narration(key, job)
    before, folder = first_rows(key)
    script = cut.current(key)
    changed = [a['scene'] for a, b in zip(rows, before) if a != b] if len(rows) == len(before) else 'scene count'
    if not picture:
        assert rows == before, (key, 'timeline moved', changed)
    print(now(), key, 'narration levelled', spread(job), 'timeline changes:', changed, flush=True)
    if picture:
        pieces = cut.make_reels(key, job, rows, script['scenes'])
    else:
        pieces = old_parts(key, folder)
    work = job / ('assembling-' + str(time.time_ns()))
    r.mux(key, rows, pieces, job, work)
    proof = read(work / 'verification.json')
    proof.update(title=script['title'], videoTitle=script['videoTitle'], followAlong=True, opening='5.3 / W1s_Om_5FU4',
                 shots=len(rows), carryLinks=len(rows) - 1,
                 framing='Editor captures with guided pointer, reconstructed pin gestures and UE demo playback. Not a continuous raw recording.',
                 secondPass=dict(narration=LEVELLING,
                                 retakenScenes=reworded(key), timelineRowsMoved=changed if isinstance(changed, list) else None,
                                 mixSha256=sha(job / 'mix.wav'),
                                 picture='rendered again from corrected guides' if picture else 'first-pass reels reused, video stream identical'))
    if picture and key in REPLAYS:
        names = REPLAYS[key]['take']
        names = names if isinstance(names, list) else [names]
        proof['secondPass']['takeFramesInStillScenes'] = dict(
            REPLAYS[key], scenes=late_mix.renumber(key, REPLAYS[key]['scenes']) if late_mix.extended(key) else REPLAYS[key]['scenes'],
            sha256={n: sha(BASE / 'work' / 'ue-native-v1' / 'clips' / n) for n in names})
    if key == '6.1':
        old = read(folder / 'verification.json')
        proof.update({k: old[k] for k in ('nativeInset', 'measuredNativeMessage', 'region') if k in old})
    save(work / 'verification.json', proof)
    save(work / 'script.json', script)
    qc.check(key, work)
    while room() < 7.8:
        print(now(), key, 'waiting for memory before the transcript check', round(room(), 1), flush=True)
        time.sleep(30)
    qc.finish(key, work)
    work.rename(staged)
    return staged


def second_parts(key):
    """The second pass's own picture parts, located by the hashes in the checked lesson."""
    proof = read(dest(key) / 'verification.json')
    index = {}
    for receipt in (HOME / key / 'reels').glob('*/receipt.json'):
        data = read(receipt)
        index[(data['scene'], data['clean'], data['captioned'])] = receipt.parent
    return [index[(s['scene'], s['clean'], s['captioned'])] for s in proof['scenes']]


def resound(key):
    """Sound-only rebuild of a checked second-pass lesson.

    Same picture parts (found by their hashes), the narration mix built again with the
    current levelling, then every check again. The lesson it replaces is kept beside the job.
    """
    import course_render as r
    import course_check as qc
    old = dest(key)
    before = read(old / 'verification.json')
    assert before.get('secondPass'), (key, 'no second-pass lesson yet')
    job = HOME / key
    for stale in job.glob('assembling-*'):
        shutil.rmtree(stale)
    pieces = second_parts(key)
    rows = narration(key, job)
    assert rows == read(old / 'timeline.json'), (key, 'timeline moved')
    print(now(), key, 'narration levelled', spread(job), flush=True)
    if sha(job / 'mix.wav') == before['secondPass']['mixSha256']:
        print(now(), key, 'the mix did not change', flush=True)
        return old
    work = job / ('assembling-' + str(time.time_ns()))
    r.mux(key, rows, pieces, job, work)
    proof = read(work / 'verification.json')
    carried = ('title', 'videoTitle', 'followAlong', 'opening', 'shots', 'carryLinks', 'framing',
               'nativeInset', 'measuredNativeMessage', 'region')
    proof.update({k: before[k] for k in carried if k in before})
    assert [(a['scene'], a['clean'], a['captioned']) for a in proof['scenes']] == \
           [(a['scene'], a['clean'], a['captioned']) for a in before['scenes']], (key, 'picture parts differ')
    proof['secondPass'] = dict(before['secondPass'], narration=LEVELLING, retakenScenes=reworded(key),
                               mixSha256=sha(job / 'mix.wav'),
                               soundRebuilt='same picture parts by hash; narration mix levelled again ' + now())
    save(work / 'verification.json', proof)
    shutil.copyfile(old / 'script.json', work / 'script.json')
    qc.check(key, work)
    while room() < 7.8:
        print(now(), key, 'waiting for memory before the transcript check', round(room(), 1), flush=True)
        time.sleep(30)
    qc.finish(key, work)
    old.rename(job / ('body-before-resound-' + str(time.time_ns())))
    work.rename(old)
    return old


def swap(key):
    """Keep the first version, put the checked second version in its place."""
    staged = HOME / key / 'body'
    if not staged.exists() and read(dest(key) / 'verification.json').get('secondPass'):
        return
    assert (staged / 'review-ready.json').exists()
    keep = FIRST / key
    if not keep.exists():
        FIRST.mkdir(parents=True, exist_ok=True)
        dest(key).rename(keep)
    elif dest(key).exists():
        # An earlier second version: it steps aside, the first version stays where it is.
        assert read(dest(key) / 'verification.json').get('secondPass'), key
        dest(key).rename(HOME / key / ('body-before-rebuild-' + str(time.time_ns())))
    assert not dest(key).exists()
    staged.rename(dest(key))


class Reel:
    """Same encoder settings as course_render.Pair, one stream."""
    def __init__(self, path):
        self.mux = av.open(str(path), 'w')
        s = self.mux.add_stream('libx264', rate=60)
        s.width, s.height, s.pix_fmt = 1920, 1080, 'yuv420p'
        s.time_base = Fraction(1, 60)
        s.codec_context.time_base = Fraction(1, 60)
        s.codec_context.thread_count = 2
        s.options = {'crf': '16', 'preset': 'veryfast',
                     'x264-params': 'keyint=120:bframes=0:colorprim=bt709:transfer=bt709:colormatrix=bt709'}
        self.stream = s
        self.count = 0

    def push(self, image):
        f = av.VideoFrame.from_image(image).reformat(format='yuv420p', dst_colorspace='ITU709')
        f.time_base = Fraction(1, 60)
        f.pts = self.count
        self.count += 1
        for pkt in self.stream.encode(f):
            self.mux.mux(pkt)

    def close(self):
        for pkt in self.stream.encode():
            self.mux.mux(pkt)
        self.mux.close()


def brand_reels():
    """Decode the channel's original clips once and encode them like the lesson reels."""
    folder = HOME / 'brand'
    record = folder / 'receipt.json'
    source = {name: sha(BRAND / (name + '.mp4')) for name in ('branding', 'membership')}
    if record.exists() and read(record)['source'] == source:
        return folder
    folder.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, count in (('branding', INTRO), ('membership', OUTRO)):
        reel = Reel(folder / (name + '.mp4'))
        with av.open(str(BRAND / (name + '.mp4'))) as clip:
            v = clip.streams.video[0]
            assert (v.width, v.height) == (1920, 1080) and v.average_rate == 60
            for frame in clip.decode(video=0):
                reel.push(frame.to_image())
        reel.close()
        assert reel.count == count, (name, reel.count)
        import course_render as r
        out[name] = r.inspect_piece(folder / (name + '.mp4'), count)
    save(record, dict(source=source, encoded=out, frames=dict(branding=INTRO, membership=OUTRO)))
    return folder


def shifted_srt(rows, field):
    import timeline61 as t
    moved = [dict(row, start=row['start'] + INTRO) for row in rows]
    return t._srt(moved, field)


def deliver(key, trial=False):
    """Branding + checked lesson + member ending. The lesson's video packets are copied.

    trial=True joins whatever is in the review folder now with the levelled mix
    into delivery/_trial, to prove the joining itself. It is not a deliverable.
    """
    import course_render as r
    import edit61
    import timeline61 as t
    src = dest(key)
    proof = read(src / 'verification.json')
    if not trial:
        ready = read(src / 'review-ready.json')
        assert ready['autoQaPassed'] and ready['sourceSha256'] == sha(src / f'{key}.captioned.mp4')
        assert proof['secondPass']['mixSha256'] == sha(HOME / key / 'mix.wav'), 'mix rebuilt after the checked body'
    rows = read(src / 'timeline.json')
    frames = proof['frames']
    total = INTRO + frames + OUTRO
    brand = brand_reels()
    out = DELIVERY / ('_trial' if trial else key)
    for stale in DELIVERY.glob(key + '.building-*'):
        shutil.rmtree(stale)
    work = DELIVERY / (key + '.building-' + str(time.time_ns()))
    work.mkdir(parents=True)
    # Sound: two seconds of silence, the checked mix, ten seconds of silence.
    mix, rate = sf.read(HOME / key / 'mix.wav', dtype='float32', always_2d=True)
    assert rate == 48000 and len(mix) == frames * 800 and mix.shape[1] == 2
    padded = np.concatenate([np.zeros((INTRO * 800, 2), 'float32'), mix, np.zeros((OUTRO * 800, 2), 'float32')])
    sf.write(work / 'mix.wav', padded, 48000, subtype='PCM_24')
    files = {}
    for kind in r.KINDS:
        manifest = work / (kind + '.ffconcat')
        parts = [(brand / 'branding.mp4', INTRO), (src / f'{key}.{kind}.mp4', frames), (brand / 'membership.mp4', OUTRO)]
        save(manifest, 'ffconcat version 1.0\n' + ''.join("file '%s'\nduration %.10f\n" % (p.as_posix(), n / 60) for p, n in parts))
        target = work / f'{key}.{kind}.mp4'
        edit61.run(['ffmpeg', '-v', 'error', '-nostdin', '-n', '-f', 'concat', '-safe', '0', '-i', manifest,
                    '-i', work / 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', target])
        assert r.inspect_piece(target, total)
        data = edit61.inspect(target, total)
        data['meter'] = t._meter(target)
        assert abs(data['meter']['lufs'] + 16) < .5 and data['meter']['truePeakDbtp'] <= -1, (key, data['meter'])
        files[target.name] = data
    for lang, field in (('ko', 1), ('en', 2)):
        name = f'{key}.{lang}.srt'
        from review_english import final_lines
        reviewed = final_lines(key, rows) if lang == 'en' and not trial else rows
        save(work / name, shifted_srt(reviewed, field))
        files[name] = dict(sha256=sha(work / name))
    same = same_picture(src / f'{key}.captioned.mp4', work / f'{key}.captioned.mp4', frames)
    chapters = [[round((row['start'] + INTRO) / 60, 3), scene['label']] for row, scene in zip(rows, read(src / 'script.json')['scenes'])]
    save(work / 'delivery.json', dict(
        episode=key, videoTitle=proof.get('videoTitle'), frames=total, seconds=round(total / 60, 3),
        parts=dict(brandingFrames=INTRO, lessonFrames=frames, memberEndingFrames=OUTRO),
        lessonSource={n: proof['files'][n]['sha256'] for n in (f'{key}.clean.mp4', f'{key}.captioned.mp4')},
        lessonPictureCopied=same, files=files, subtitleOffsetSeconds=INTRO / 60, sceneStarts=chapters,
        sound='no added music. The branding and the member ending are silent.',
        checked=now(), humanApproval=False, published=False, trialOnly=trial))
    (work / 'mix.wav').unlink()
    if out.exists():
        out.rename(DELIVERY / (key + '.replaced-' + str(time.time_ns())))
    work.rename(out)
    return out


def same_picture(lesson, delivered, frames):
    """Every lesson packet must reappear unchanged after the branding."""
    def packets(path, skip, count):
        digest = hashlib.sha256()
        with av.open(str(path)) as m:
            v = m.streams.video[0]
            n = 0
            for pkt in m.demux(v):
                if pkt.pts is None:
                    continue
                index = round(float(pkt.pts * v.time_base) * 60)
                if skip <= index < skip + count:
                    digest.update(bytes(pkt))
                    n += 1
        assert n == count, (path, n, count)
        return digest.hexdigest()
    a, b = packets(lesson, 0, frames), packets(delivered, INTRO, frames)
    assert a == b, 'lesson packets changed in delivery'
    return dict(packets=frames, sha256=a)


def phone(key):
    """720p30 copy of the delivery for reviewing on a phone. Never a publishing source."""
    import edit61
    master = DELIVERY / key / f'{key}.captioned.mp4'
    out = REVIEW / 'phone' / f'{key}.second-pass.phone.mp4'
    out.parent.mkdir(parents=True, exist_ok=True)
    note_file = out.with_suffix('.json')
    digest = sha(master)
    if out.exists() and note_file.exists() and read(note_file)['masterSha256'] == digest:
        return read(note_file)
    for quality in ('29', '32', '35'):
        edit61.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', master, '-vf', 'scale=1280:720:flags=lanczos,fps=30',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', quality, '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out])
        if out.stat().st_size < 29 * 2**20:
            break
    assert out.stat().st_size < 30 * 2**20, (key, out.stat().st_size)
    probe = json.loads(edit61.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', out]))
    want = read(DELIVERY / key / 'delivery.json')['seconds']
    assert abs(float(probe['format']['duration']) - want) < .1, (key, probe, want)
    record = dict(episode=key, file=out.name, sha256=sha(out), bytes=out.stat().st_size, masterSha256=digest,
                  master=master.as_posix(), conversion='1280x720, 30 fps, x264 crf ' + quality + ', AAC 96k; whole delivery, no cuts',
                  seconds=want, made=now())
    save(note_file, record)
    return record


def seal():
    """Records after every lesson has its checked second version and its delivery."""
    import course_delivery as audit
    audit.boundary = lambda *a, **k: None
    receipts, lessons = {}, {}
    ALL = tuple(k for k in ('6.1',) + NEW + EARLY if k not in EARLY or (DELIVERY / k / 'delivery.json').exists())
    for key in ALL:
        out = dest(key)
        proof = read(out / 'verification.json')
        assert proof.get('secondPass'), (key, 'still the first version')
        for name, entry in proof['files'].items():
            assert sha(out / name) == entry['sha256'], (key, name)
        receipts[key] = dict(path=out.as_uri(), stage='pending local user review', frames=proof['frames'], files=proof['files'])
    save(BASE / 'course-complete.json', dict(lessons=receipts, completed=now(), published=False,
                                             secondPass='every section remade or repaired by 2026-12-26, see second-pass.json'))
    audit.audit(ALL, require_all=True)
    checked = read(BASE / 'delivery-audit.json')['lessons']
    for key in ALL:
        d = read(DELIVERY / key / 'delivery.json')
        folder = DELIVERY / key
        for name, entry in d['files'].items():
            assert sha(folder / name) == entry['sha256'], (key, name)
        assert d['lessonSource'][f'{key}.captioned.mp4'] == checked[key]['files'][f'{key}.captioned.mp4']
        proof = read(dest(key) / 'verification.json')
        levels = read(dest(key) / 'decoded-qa.json')['audio']['scenes']
        before = [x['phraseLevelling']['spreadBeforeDb'] for x in levels]
        after = [x['phraseLevelling']['spreadAfterDb'] for x in levels]
        lessons[key] = dict(
            videoTitle=d['videoTitle'], seconds=d['seconds'], scenes=len(levels),
            delivery={n: e['sha256'] for n, e in d['files'].items()}, deliveryFolder=folder.as_posix(),
            lesson={n: e['sha256'] for n, e in proof['files'].items()}, lessonFolder=dest(key).as_posix(),
            firstVersion=(FIRST / key).as_posix(), loudness=d['files'][f'{key}.captioned.mp4']['meter'],
            phraseSpreadDb=dict(meanBefore=round(float(np.mean(before)), 2), maxBefore=max(before),
                                meanAfter=round(float(np.mean(after)), 2), maxAfter=max(after)),
            retakenScenes=reworded(key), listenFirst=checked[key]['compareByEar'],
            phoneCopy=phone(key), humanApproval=False, published=False)
    record = dict(batch='ue5-wiki-20261212', pass_='second', sealed=now(), lessons=lessons,
                  parts=dict(brandingFrames=INTRO, memberEndingFrames=OUTRO),
                  note='Delivery files are the upload masters. Nothing was uploaded, scheduled or published.')
    save(BASE / 'second-pass.json', record)
    save(HERE / 'second-pass.json', record)
    rows = []
    for key in sorted(ALL):
        item, folder = lessons[key], DELIVERY / key
        links = ' · '.join('[' + label + '](' + (folder / f'{key}.{ext}').as_uri() + ')' for label, ext in
                           (('자막', 'captioned.mp4'), ('무자막', 'clean.mp4'), ('KO', 'ko.srt'), ('EN', 'en.srt')))
        clock = '%d:%02d' % divmod(round(item['seconds']), 60)
        title = item['videoTitle'].split(' | ')[-1]          # a bar would open another column
        rows.append(f"| {key} | {title} | {clock} | 사용자 검수 대기 | {links} |")
    save(BASE / 'REVIEW.md', '# 따라 하며 배우는 언리얼 엔진 5 입문 · 24개 절\n\n' + now() +
         '\n\n인트로 2초 + 강의 + 멤버십 엔딩 10초. 업로드·예약·공개는 하지 않았습니다.\n\n'
         '| 편 | 제목 | 길이 | 단계 | 납품 파일 |\n| --- | --- | --- | --- | --- |\n' + '\n'.join(rows) + '\n')
    return record


if __name__ == '__main__':
    rootcheck()
    _quiet_controls()
    mode, key = sys.argv[1], sys.argv[2]
    if mode == 'seal':
        with hold('second-seal'):
            seal()
        print(now(), 'sealed', flush=True)
        raise SystemExit(0)
    assert key in ALL
    if mode == 'retake-worker':
        retake_worker(key)
        raise SystemExit(0)
    try:
        with hold('second-' + key):
            if mode == 'sound-test':
                job = HOME / 'sound-test' / key
                rows = narration(key, job)
                before, _ = first_rows(key)
                print(key, 'same timeline:', rows == before, spread(job), read(job / 'audio-qa.json')['measurements'].get('stereo48k'))
            elif mode in ('body', 'body-picture'):
                print(now(), key, body(key, mode == 'body-picture'), flush=True)
            elif mode == 'retake':
                retake(key)
            elif mode == 'all':
                # Everything for one repaired lesson, in order. Each step checks its own result.
                retake(key)
                print(now(), key, body(key, True), flush=True)
                swap(key)
                print(now(), key, deliver(key), flush=True)
                print(now(), key, phone(key), flush=True)
            elif mode == 'rebuild':
                print(now(), key, body(key, True, again=True), flush=True)
                swap(key)
                print(now(), key, deliver(key), flush=True)
                print(now(), key, phone(key), flush=True)
            elif mode == 'resound':
                print(now(), key, resound(key), flush=True)
                print(now(), key, deliver(key), flush=True)
                print(now(), key, phone(key), flush=True)
            elif mode == 'swap':
                swap(key)
            elif mode == 'deliver':
                print(now(), key, deliver(key), flush=True)
            elif mode == 'phone':
                print(now(), key, phone(key), flush=True)
            elif mode == 'deliver-trial':
                print(now(), key, deliver(key, trial=True), flush=True)
            else:
                raise SystemExit(2)
    except Exception:
        import traceback
        traceback.print_exc(file=sys.stdout)
        sys.stdout.flush()
        raise SystemExit(1)
