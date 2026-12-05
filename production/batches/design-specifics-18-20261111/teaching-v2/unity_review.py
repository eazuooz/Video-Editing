"""Keep the user's Unity correction enforceable in the actual delivery render.

An executable scene or screenshot alone is not a motion/comprehension review.
This gate consumes the actual saved capture and separately recorded inspection.
"""
from pathlib import Path
import re
from config import FPS, ROOT, load, paths, sha
from timing_draft import canonical, display_text, frame, map_sentences, primary_coverage
from unity_jobs import PROJECT, source_hash


def _covers(start, end, intervals):
    cursor = start
    for a, b in sorted(intervals):
        if b <= cursor:
            continue
        if a > cursor:
            return False
        cursor = max(cursor, b)
        if cursor >= end:
            return True
    return False


def _speech_key(text):
    return re.sub(r'[\W_]+', '', canonical(text))


def _phrase_starts(source, render_plan, selected, matched, paragraphs, caption_path, alignment_path):
    """Read inspected ASR-word anchors; never interpolate a missing phrase cut."""
    if not selected:
        return {}, {}
    ref = render_plan.get('unityPhraseTiming', {})
    path = ROOT/ref.get('path', '__missing_reviewed_unity_phrase_timing__')
    assert path.is_file() and ref.get('sha256') == sha(path), 'Required Unity subbeats need reviewed actual-ASR phrase boundaries.'
    document = load(path)
    assert document.get('reviewedAgainstActualAsr') is True
    assert document.get('boundaryMethod') == 'reviewed-actual-ASR-words'
    assert document.get('narrationSha256') == sha(Path(source)/'narration.json')
    assert document.get('captionDataSha256') == sha(caption_path)
    assert document.get('captionAlignmentSha256') == sha(alignment_path)
    entries = document.get('entries', [])
    by_key = {(str(e['scene']), e['blueprintIndex'], e['visualSubbeatIndex']): e for e in entries}
    assert len(by_key) == len(entries) and set(by_key) == set(selected), 'Phrase review must cover exactly the selected required subbeats.'
    paragraph_map = {str(p['scene']): p for p in paragraphs}
    inputs = {'unityPhraseTiming': {'path': str(path), 'sha256': sha(path)}}
    starts, asr_cache = {}, {}
    for key, subbeat in selected.items():
        entry = by_key[key]; sid = key[0]
        sentence_index = subbeat['sentenceIndex']; sentence = matched[sid][sentence_index]
        anchor, occurrence = subbeat['phraseAnchor'], subbeat.get('phraseOccurrence', 0)
        assert entry.get('sentenceIndex') == sentence_index and entry.get('phraseAnchor') == anchor
        assert entry.get('phraseOccurrence', 0) == occurrence and type(occurrence) is int and occurrence >= 0
        assert sentence['spokenText'].count(anchor) > occurrence, (key, 'Phrase is not an exact locked narration anchor.')
        paragraph = paragraph_map[sid]
        asr_path = ROOT/paragraph['asrFile']
        if sid not in asr_cache:
            assert asr_path.is_file() and sha(asr_path) == paragraph['asrSha256'], (key, 'ASR evidence changed')
            asr_cache[sid] = load(asr_path)
            assert asr_cache[sid]['audio_sha256'] == paragraph['audioSha256'], (key, 'ASR belongs to another voice chunk')
            inputs['unityPhraseAsr_'+sid] = {'path': str(asr_path), 'sha256': paragraph['asrSha256']}
        words = asr_cache[sid]['words']
        begin, end = entry.get('asrWordStart'), entry.get('asrWordEndExclusive')
        assert type(begin) is int and type(end) is int and 0 <= begin < end <= len(words)
        assert _speech_key(''.join(w['text'] for w in words[begin:end])) == _speech_key(anchor), (key, 'ASR word selection differs from the exact phrase')
        origin = paragraph['originSeconds']
        preceding = ''.join(w['text'] for w in words[:begin]
            if origin+w['timestamp'][1] > sentence['startSeconds']+.001)
        assert _speech_key(preceding).count(_speech_key(anchor)) == occurrence, (key, 'Wrong repeated ASR phrase occurrence')
        start = frame(origin+words[begin]['timestamp'][0])
        anchor_end = frame(origin+words[end-1]['timestamp'][1])
        assert sentence['startFrame']-1 <= start < anchor_end <= sentence['endFrameExclusive']+1, (key, 'ASR phrase lies outside this sentence')
        start = max(sentence['startFrame'], start)
        assert entry.get('startFrame') == start, (key, 'Phrase boundary is not the measured ASR word start')
        starts[key] = start
    return starts, inputs


def _editorial_coverage(source, current, blueprint, render_plan):
    """Bind whole spoken sentences to their selected native demonstration.

    Caption text is matched to locked KO/EN narration. Absolute 60fps boundaries
    come from the existing ASR alignment, not estimated words or evenly split
    durations. Non-speech gaps are not invented as extra coverage requirements.
    """
    narration = load(Path(source)/'narration.json')
    _, work, _ = paths(current['episode'])
    caption_path = work/'captions/captions.json'
    alignment_path = work/'captions/caption-alignment.json'
    captions, alignment = load(caption_path), load(alignment_path)
    paragraphs = alignment['paragraphs']
    ids = [str(scene['id']) for scene in narration['scenes']]
    assert len(paragraphs) == len(ids) and {str(p['scene']) for p in paragraphs} == set(ids)
    assert set(blueprint['scenes']) == set(ids), 'Editorial scenes differ from the locked narration.'
    proof = {'scenes': {}}
    for paragraph in paragraphs:
        assert paragraph.get('audioHashVerification') == 'pass', 'Caption PCM identity was not verified.'
        start = float(paragraph['originSeconds']) - 2
        duration = float(paragraph['measuredPcmDuration'])
        assert start >= 0 and duration > 0
        proof['scenes'][str(paragraph['scene'])] = {'start': start, 'end': start+duration}
    matched = map_sentences(narration, captions, proof)
    required, subbeats = {}, {}
    for sid, spec in blueprint['scenes'].items():
        primary = spec.get('primaryBeats', spec.get('beats', []))
        coverage = primary_coverage(primary, len(matched[sid]))
        assert coverage['valid'], (sid, 'Primary sentence coverage is ambiguous', coverage['issues'])
        for sentence, text in spec.get('sentenceTexts', {}).items():
            assert canonical(display_text(text, narration.get('captionDisplay', {}))) == canonical(
                matched[sid][int(sentence)]['captionText']), (sid, 'Stale editorial sentence')
        for index, beat in enumerate(primary):
            if beat['kind'] == 'unity':
                assert beat.get('actionId'), (sid, index, 'Unity action needs a stable identity.')
                required[(sid, index)] = beat
                for subindex, subbeat in enumerate(beat.get('visualSubbeats', [])):
                    if subbeat.get('required') or subbeat.get('selectionRequired'):
                        assert subbeat.get('sentenceIndex') in beat['sentenceIndices'] and subbeat.get('phraseAnchor')
                        assert subbeat['kind'] in ('unity', 'game', 'plate'), 'Unsupported selected Unity subbeat.'
                        if subbeat['kind'] == 'plate':
                            assert subbeat.get('classification') == 'observed-game-frame-explanation', 'An authored static plate cannot replace required native Unity.'
                        subbeats[(sid, index, subindex)] = subbeat
    assert required, 'The selected game-design episode needs actual Unity explanations.'
    starts, phrase_inputs = _phrase_starts(source, render_plan, subbeats, matched, paragraphs, caption_path, alignment_path)
    units = {}
    def require(key, beat, sentence_indices, begin, end):
        if begin == end:
            return
        assert begin < end
        unit = units.setdefault(key, {'beat': beat, 'sentenceIndices': sentence_indices, 'ranges': []})
        unit['ranges'].append((begin, end))
    for (sid, index), beat in required.items():
        for sentence_index in beat['sentenceIndices']:
            sentence = matched[sid][sentence_index]
            children = [(key, sub) for key, sub in subbeats.items()
                if key[:2] == (sid, index) and sub['sentenceIndex'] == sentence_index]
            if not children:
                require((sid, index, None), beat, beat['sentenceIndices'], sentence['startFrame'], sentence['endFrameExclusive'])
                continue
            # Declaration order and measured ASR order must both agree.
            boundaries = [starts[key] for key, _ in children]
            assert boundaries == sorted(set(boundaries)), (sid, index, 'Subbeat ASR anchors are not in strict spoken order')
            require((sid, index, None), beat, beat['sentenceIndices'], sentence['startFrame'], boundaries[0])
            for child_index, (key, child) in enumerate(children):
                end = boundaries[child_index+1] if child_index+1 < len(children) else sentence['endFrameExclusive']
                if child.get('phraseEndExclusive'):
                    assert child_index+1 < len(children) and child['phraseEndExclusive'] == children[child_index+1][1]['phraseAnchor'], (key, 'Phrase end is not the selected next ASR anchor')
                require(key, child, [sentence_index], starts[key], end)
    intervals = {key: [] for key in units}
    cursor = 0
    rows = render_plan['segments']
    assert rows and rows[0]['kind'] == 'brand' and rows[0]['frames'] == 2*FPS
    assert rows[-1]['kind'] == 'member' and rows[-1]['frames'] == 10*FPS
    clocks = {}
    for index, row in enumerate(rows):
        assert type(row['frames']) is int and row['frames'] > 0, 'Invalid output frame count.'
        begin, end = cursor, cursor+row['frames']; cursor = end
        parent_key = (str(row.get('scene')), row.get('blueprintIndex'))
        if row['kind'] != 'unity' and not (parent_key in required and 'visualSubbeatIndex' in row):
            continue
        key = (*parent_key, row.get('visualSubbeatIndex'))
        assert type(key[1]) is int and key in units, (key, 'Unselected Unity beat/subbeat or missing blueprintIndex')
        unit = units[key]; beat = unit['beat']
        assert row['kind'] == beat['kind'], (key, 'Selected phrase was replaced by a different presentation')
        expected = str(beat.get('unitySceneId', key[0]))
        if row['kind'] == 'unity':
            assert str(row.get('unitySceneId', key[0])) == expected, (key, 'Wrong native demonstration for this sentence')
            assert float(row.get('rate', 1)) == 1, (key, 'Native Unity output is normal speed only.')
        elif row['kind'] == 'game':
            assert row.get('source') == beat['source'] and row.get('rate', 1) == beat.get('rate', 1)
            source_start, source_end = beat['window']
            assert source_start <= row['offset'] and row['offset']+row['frames']/FPS*row.get('rate', 1) <= source_end+.001, (key, 'Game subbeat exceeds its declared observed window')
        else:
            evidence = row.get('observedSource', {})
            assert evidence.get('source') == beat['source'] and evidence.get('sourceFrame') == beat['assetFrame']
            assert evidence.get('sourceSha256') == beat.get('sourceSha256'), (key, 'Observed game still provenance differs')
            assert evidence.get('sourceSha256'), (key, 'Observed game still has no current source identity')
        assert row.get('sentenceIndices') == unit['sentenceIndices'], (key, 'Unity sentence binding changed')
        assert row.get('actionId') == beat['actionId'], (key, 'Unity action binding changed')
        for sentence in matched[key[0]]:
            if sentence['sentenceIndex'] not in unit['sentenceIndices']:
                assert end <= sentence['startFrame'] or begin >= sentence['endFrameExclusive'], (
                    key, 'Unity beat replaces another primary beat during its spoken sentence')
        for other_key, other in units.items():
            if other_key != key and other_key[0] == key[0]:
                assert all(end <= a or begin >= b for a, b in other['ranges']), (key, 'Output replaces a different required spoken subbeat')
        intervals[key].append((begin, end))
        if row['kind'] == 'unity':
            clocks[index] = (begin, end)
    for key, unit in units.items():
        for begin, end in unit['ranges']:
            assert _covers(begin, end, intervals[key]), (
                key, 'Selected Unity/game explanation does not cover its actual spoken phrase; no static fallback.')
    native_units = {key: unit['beat'] for key, unit in units.items() if unit['beat']['kind'] == 'unity'}
    return native_units, clocks, {**phrase_inputs,
        'unityCaptionData': {'path': str(caption_path), 'sha256': sha(caption_path)},
        'unityCaptionAlignment': {'path': str(alignment_path), 'sha256': sha(alignment_path)}}


def _native_range_coverage(sid, steps, required_ranges):
    """Require the inspected action at native speed before an editorial hold.

    The reviewer chooses meaningful action bounds from the actual capture. This
    gate does not infer motion quality from screenshots or invent minimum times.
    Adjacent native pieces can form one continuous action; a cut/hold cannot.
    """
    assert required_ranges, (sid, 'Review must identify the complete native action ranges.')
    plays = []
    for step in sorted(steps, key=lambda x: x['outputStart']):
        if step['mode'] != 'play':
            continue
        assert step['rate'] == 1, (sid, 'Native Unity slow motion requires a separate approved contract.')
        if plays and plays[-1]['outputEnd'] == step['outputStart'] and plays[-1]['sourceEnd'] == step['startFrame']:
            plays[-1]['outputEnd'] = step['outputEnd']
            plays[-1]['sourceEnd'] = step['endFrame']
        else:
            plays.append({'outputStart': step['outputStart'], 'outputEnd': step['outputEnd'],
                          'sourceStart': step['startFrame'], 'sourceEnd': step['endFrame']})
    witnesses = []
    for item in required_ranges:
        start, end = item.get('startFrame'), item.get('endFrame')
        assert type(start) is int and type(end) is int and 0 <= start < end-1 and item.get('purpose'), (
            sid, 'A native action is more than a token frame and needs an observation purpose.')
        matches = [play for play in plays if play['sourceStart'] <= start and end <= play['sourceEnd']]
        assert matches, (sid, start, end, 'The complete reviewed native action was never played at normal speed.')
        witnesses.extend((start, end, play['outputStart']+end-play['sourceStart']) for play in matches)
    for step in steps:
        if step['mode'] == 'hold':
            assert step.get('purpose') and any(a <= step['startFrame'] < b and finished <= step['outputStart']
                for a, b, finished in witnesses), (sid, 'Show the relevant full native action before holding its state.')

def validate_unity_usage(source, render_plan):
    path = Path(source)/'unity-scene-plan.json'
    assert path.is_file(), 'Unity explanation plan is required for this selected revision.'
    current = load(path)
    assert render_plan.get('unityScenePlanSha256') == sha(path), 'Edit does not implement the current Unity scene plan.'
    locked = current.get('narrationLockSha256', current.get('lockedNarrationSha256', current.get('narrationLock', {}).get('sha256')))
    assert locked == sha(Path(source)/'narration.json'), 'Unity demonstration belongs to an older narration.'
    scenes = current['scenes']
    assert isinstance(scenes, dict)
    planned = {sid for sid, scene in scenes.items()
                if scene.get('buildRequired', scene.get('renderer') == 'Unity')}
    blueprint_path=Path(source)/'edit-blueprint.json'
    blueprint=load(blueprint_path)
    assert render_plan.get('editBlueprintSha256')==sha(blueprint_path), 'Render plan must match the current gameplay/Unity editorial selection.'
    editorial, clocks, caption_inputs = _editorial_coverage(source, current, blueprint, render_plan)
    required={str(beat.get('unitySceneId', key[0])) for key,beat in editorial.items()}
    assert required <= planned
    assert required, 'The selected game-design episode needs actual Unity explanations.'
    used = set()
    inputs = {'unityScenePlan': dict(path=str(path), sha256=sha(path)),
              'editBlueprint': dict(path=str(blueprint_path),sha256=sha(blueprint_path))}
    inputs.update(caption_inputs)
    native_steps, native_ranges, movie_hashes = {}, {}, {}
    for index, row in enumerate(render_plan['segments']):
        if row['kind'] != 'unity': continue
        sid = str(row.get('unitySceneId', row['scene']))
        assert sid in planned, ('Unexpected demonstration', sid)
        capture = row.get('unityCapture', {})
        for key in ('receipt', 'review', 'scene', 'queue'):
            file = ROOT/capture.get(key+'Path', '__missing_unity_input__')
            expected = capture.get(key+'Sha256')
            assert file.is_file() and expected == sha(file), (sid, key, 'Missing or changed Unity evidence')
            inputs[f'unity{index}_{key}'] = dict(path=str(file), sha256=expected)
        receipt = load(ROOT/capture['receiptPath'])
        review = load(ROOT/capture['reviewPath'])
        queue = load(ROOT/capture['queuePath'])
        assert queue['sourceHash'] == receipt['sourceHash'] == source_hash(
            [PROJECT/name for name in queue['sourceFiles']]), (sid, 'Unity implementation changed after capture')
        matching = [job for job in queue['jobs'] if job['slug'] == current['episode'] and job['cutId'] == sid]
        assert len(matching) == 1 and matching[0]['command'] == 'render', sid
        assert Path(matching[0]['output']).resolve() == Path(receipt['output']).resolve(), sid
        assert (PROJECT/receipt['scene']).resolve() == (ROOT/capture['scenePath']).resolve(), sid
        movie = (Path(receipt['output'])/'unity.mp4').resolve()
        assert all((ROOT/step['asset']).resolve() == movie for step in row['diagramSequence']), (sid, 'Edit must use the actual captured Unity movie')
        assert receipt['command'] == 'render' and receipt['status'] == 'complete', sid
        assert receipt['slug'] == current['episode'] and receipt['cutId'] == sid, sid
        assert (receipt['width'], receipt['height'], receipt['fps']) == (1920,1080,60), sid
        assert receipt['completed'] == receipt['totalFrames'], sid
        assert receipt['totalFrames'] == matching[0]['frames'], sid
        assert receipt.get('sceneSha256') == capture['sceneSha256'], (sid, 'Saved scene differs from the capture receipt')
        assert review.get('motionInspected') is True and review.get('comprehensionCheckPassed') is True, sid
        assert review.get('captureReceiptSha256') == capture['receiptSha256'], sid
        assert review.get('narrationLockSha256') == locked, sid
        if str(movie) not in movie_hashes:
            movie_hashes[str(movie)] = sha(movie)
        actual_hash = movie_hashes[str(movie)]
        assert review.get('assetSha256s') == [actual_hash], (sid, 'Review must pin the actual captured movie.')
        assert all(step.get('assetSha256') == actual_hash for step in row['diagramSequence']), sid
        assert review.get('nativeAnimationInspected') is True or review.get('noCharacterAnimationRequiredReason'), sid
        assert review.get('subtitleClearancePassed') is True, sid
        required_ranges = review.get('requiredNativeRanges', [])
        if sid in native_ranges:
            assert native_ranges[sid] == required_ranges, (sid, 'Conflicting required action ranges')
        native_ranges[sid] = required_ranges
        at, stop = clocks[index]
        assert row.get('diagramSequence'), (sid, 'Missing native sequence')
        for step in row['diagramSequence']:
            assert type(step['frames']) is int and step['frames'] > 0 and step.get('purpose'), sid
            assert step['mode'] in ('play', 'hold') and type(step['startFrame']) is int
            assert 0 <= step['startFrame'] < receipt['totalFrames'], sid
            assert float(step.get('rate', 1)) == 1, (sid, 'Native Unity footage cannot be speed-fitted.')
            if step['mode'] == 'play':
                assert type(step.get('endFrame')) is int and step['startFrame'] < step['endFrame'] <= receipt['totalFrames'], sid
                assert step['frames'] == step['endFrame']-step['startFrame'], (sid, 'Native playback duration changed')
            native_steps.setdefault(sid, []).append(dict(step, rate=1, outputStart=at, outputEnd=at+step['frames']))
            at += step['frames']
        assert at == stop, (sid, 'Native steps do not fill the assigned output interval')
        used.add(sid)
    assert required <= used, ('Unity scenes absent from actual edit', sorted(required-used))
    for sid in used:
        _native_range_coverage(sid, native_steps[sid], native_ranges[sid])
    return inputs
