"""Map locked editorial beats to existing ASR captions; write a draft, never render.

Only timeline-draft.json is written. No ASR, synthesis, renderer, subprocess,
source trimming, loop, speed fitting, or render-plan promotion exists here.
"""
import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction
import math
from pathlib import Path
import re
import unicodedata

from config import FPS, load, paths, save, sha


def fraction(value):
    return value if isinstance(value, Fraction) else Fraction(str(value))


def frame(seconds):
    """Quantize an absolute clock boundary, never an individual row duration."""
    return round(fraction(seconds) * FPS)


def canonical(text):
    return re.sub(r'\s+', '', unicodedata.normalize('NFC', text))


def sentences(text):
    return re.split(r'(?<=[.!?])\s+', text.strip())


def display_text(text, spellings):
    for spoken, written in spellings.items():
        text = text.replace(spoken, written)
    return text


def primary_coverage(beats, count):
    """Do not resolve overlapping alternative states by choosing one silently."""
    issues, flattened = [], []
    for index, beat in enumerate(beats):
        ids = beat.get('sentenceIndices', [])
        if not ids or any(type(i) is not int or not 0 <= i < count for i in ids):
            issues.append({'beatIndex': index, 'problem': 'invalid-sentence-indices', 'indices': ids})
            continue
        if ids != list(range(ids[0], ids[-1]+1)):
            issues.append({'beatIndex': index, 'problem': 'noncontiguous-or-duplicate-indices', 'indices': ids})
        flattened.extend(ids)
    counts = Counter(flattened)
    duplicates = sorted(i for i, n in counts.items() if n > 1)
    missing = sorted(set(range(count)) - set(flattened))
    if duplicates:
        issues.append({'problem': 'overlapping-primary-beats', 'sentenceIndices': duplicates})
    if missing:
        issues.append({'problem': 'unassigned-sentences', 'sentenceIndices': missing})
    if not issues and flattened != list(range(count)):
        issues.append({'problem': 'primary-beats-out-of-narration-order', 'actual': flattened})
    return {'valid': not issues, 'issues': issues, 'expectedSentences': count}


def map_sentences(narration, captions, timing_proof):
    """Match caption text in order. A cue crossing a sentence needs manual ASR work."""
    scene_order = [str(s['id']) for s in narration['scenes']]
    assert len(scene_order) == len(set(scene_order))
    assert set(timing_proof['scenes']) == set(scene_order)
    grouped = {sid: [] for sid in scene_order}
    observed_order, previous_end = [], 2.0
    for cue in captions['cues']:
        sid = str(cue['scene'])
        assert sid in grouped, ('Caption scene absent from narration', sid)
        if not observed_order or observed_order[-1] != sid:
            assert sid not in observed_order, ('Caption scene appears twice', sid)
            observed_order.append(sid)
        start, end = float(cue['start']), float(cue['end'])
        assert math.isfinite(start) and math.isfinite(end) and start >= previous_end-.001 and end > start
        pcm = timing_proof['scenes'][sid]
        assert start >= 2 + pcm['start'] - .011 and end <= 2 + pcm['end'] + .011
        grouped[sid].append(cue)
        previous_end = end
    assert observed_order == scene_order, (observed_order, scene_order)
    spellings = narration.get('captionDisplay', {})
    result = {}
    for scene in narration['scenes']:
        sid = str(scene['id']); cues = grouped[sid]
        ko = sentences(display_text(' '.join(scene['lines']), spellings))
        spoken = sentences(' '.join(scene['lines']))
        en = sentences(scene['en'])
        assert len(ko) == len(en) == len(spoken), (sid, 'Sentence counts differ after display spelling')
        cursor, mapped = 0, []
        for index, (korean, english) in enumerate(zip(ko, en, strict=True)):
            selected, accumulated = [], ''
            while accumulated != canonical(korean):
                assert cursor < len(cues), (sid, index, 'Caption text ends before sentence')
                cue = cues[cursor]; cursor += 1
                accumulated += canonical(cue['ko'])
                assert canonical(korean).startswith(accumulated), (
                    sid, index, 'Caption text mismatch or cue crosses a sentence boundary; do not interpolate a split', cue)
                selected.append(cue)
            assert canonical(''.join(c['en'] for c in selected)) == canonical(english), (sid, index, 'English caption differs')
            start, end = selected[0]['start'], selected[-1]['end']
            mapped.append({'sentenceIndex': index, 'spokenText': spoken[index], 'captionText': korean,
                'englishText': english, 'cueIds': [c.get('cue', grouped[sid].index(c)+1) for c in selected],
                'startSeconds': start, 'endSeconds': end,
                'startFrame': frame(start), 'endFrameExclusive': frame(end),
                'visibleCaptionStartFrame': math.ceil(fraction(start)*FPS),
                'visibleCaptionEndFrameExclusive': math.ceil(fraction(end)*FPS),
                'textMatched': True})
        assert cursor == len(cues), (sid, 'Extra caption cues after final sentence')
        result[sid] = mapped
    return result


def available_source(beat, registry, inventory=None):
    """Return the already planned native capacity; do not trim or stretch it."""
    inventory = inventory or {}
    kind = beat['kind']; rate = fraction(beat.get('rate', 1))
    assert rate in (Fraction(1, 4), Fraction(1, 2), Fraction(1)), ('Unsupported rate', rate)
    record = {'rate': float(rate), 'automaticLoop': False, 'automaticStretch': False,
              'automaticTrim': False, 'availablePlaybackFrames': None}
    if kind == 'game':
        start, end = map(fraction, beat['window'])
        assert 0 <= start < end
        source = registry.get(beat['source'], {})
        source_file = str(source.get('file') or beat.get('sourcePath') or beat.get('sourceFile') or '')
        windows = source.get('verifiedWindows') or source.get('clipWindows') or []
        verified = any(fraction(window[0]) <= start and end <= fraction(window[1]) for window in windows)
        if source:
            assert source.get('classification') in ('independent-gameplay', 'publisher-gameplay-excerpts') or (
                source.get('classification')=='official-game-native-controls-video' and
                source.get('sha256')=='9471e8da6befebb2155454ea625df486f7fe3ad46117b2859dd46072f7349280')
            assert verified, ('Game window is not in the verified registry', beat['source'], beat['window'])
        seconds = (end-start)/rate
        record.update(mode='native-gameplay-window', sourceWindowVerified=verified,
            sourceFile=source_file, fileStatus=inventory.get(source_file,'not-checked'),
            verificationStatus='registered-window' if verified else 'source-registry-unavailable-pending',
            nativeSourceSeconds=float(end-start), availablePlaybackSeconds=float(seconds),
            availablePlaybackFrames=math.floor(seconds*FPS), reviewPending=True)
        return record
    if kind=='unity':
        record.update(mode='native-unity-placement-pending',
            unitySceneId=beat['unitySceneId'],scenePath=beat['unityScenePath'],
            assetRequiresRender=True,reviewPending=True,
            pendingReason='Use the current complete native capture, inspect its motion, and align the action to measured speech. No static fallback or automatic duration fitting.')
        return record
    assert kind in ('diagram', 'plate'), kind
    asset = str(beat.get('assetPath', ''))
    suffix = Path(asset).suffix.lower()
    record.update(assetPath=asset, fileStatus=inventory.get(asset,'not-checked'), assetRequiresRender=False)
    if suffix == '.py':
        record.update(mode='unrendered-authored-diagram', assetRequiresRender=True,
                      reviewPending=True, pendingReason='Render the authored scene before its motion duration can be assigned.')
    elif kind == 'plate':
        record.update(mode='purposeful-explanation-hold', reviewPending=True,
            stillExtractionRequired=suffix in ('.mp4', '.mov', '.mkv', '.webm'),
            pendingReason='Review this still and hold against the spoken explanation; it is never actual gameplay time.')
        assert beat.get('holdPurpose') or beat.get('purpose')
    elif 'assetFrames' in beat and 'assetFrame' in beat and beat.get('holdPurpose'):
        # DS13–18 explicitly select one frame from a model clip for reading.
        record.update(mode='explicit-model-state-hold', selectedFrame=beat['assetFrame'],
                      stillExtractionRequired=True, reviewPending=True)
    else:
        if 'assetFrames' in beat:
            start, end = map(fraction, beat['assetFrames'])
        elif 'assetEndFrame' in beat:
            start, end = fraction(beat.get('assetFrame', 0)), fraction(beat['assetEndFrame'])
        else:
            record.update(mode='motion-capacity-unmeasured', reviewPending=True,
                          pendingReason='No reviewed frame window supplied; metadata inspection or rendering is required.')
            return record
        assert 0 <= start < end
        native_fps = fraction(beat.get('sourceFPS', FPS))
        assert native_fps > 0
        seconds = (end-start)/native_fps/rate
        record.update(mode='authored-motion-once', sourceFPS=float(native_fps),
            availablePlaybackSeconds=float(seconds), availablePlaybackFrames=math.floor(seconds*FPS),
            reviewPending=True, pendingReason='Play the existing change once; any state hold needs editorial review.')
    return record


def make_draft(episode, narration, blueprint, captions, timing_proof, registry=None, inventory=None):
    """Pure timing transform, suitable for tiny in-memory tests."""
    registry = registry or {}; inventory = inventory or {}
    ids = [str(s['id']) for s in narration['scenes']]
    assert set(blueprint['scenes']) == set(ids)
    sentence_rows = map_sentences(narration, captions, timing_proof)
    body_start = 2*FPS
    body_end = body_start + frame(timing_proof['duration'])
    out = {'episode': episode, 'stage': 'sentence-timing-draft-awaiting-editorial-review',
        'isRenderPlan': False, 'renderAuthorized': False, 'humanReviewed': False,
        'sceneOrder': ids, 'scenes': {}, 'primaryCoverage': {'valid': True, 'issues': []},
        'clock': {'fps': FPS, 'brandFrames': 120, 'memberFrames': 600, 'bodyStartFrame': body_start,
                  'bodyEndFrameExclusive': body_end, 'bodyFrames': body_end-body_start,
                  'framePolicy': 'Round absolute boundaries once; subtract boundaries for every interval. Never accumulate rounded row durations.',
                  'gapPolicy': 'Keep the actual PCM scene gaps in the preceding scene; do not insert or remove 0.28s.'},
        'observedSplitCandidates': deepcopy(blueprint.get('observedSplitCandidates', [])),
        'splitCandidatePolicy': 'Preserved and unselected. Review the actual ASR phrase before choosing a within-sentence split.',
        'pendingActions': []}
    proposed_game = capped_game = shortfall = unknown_game = missing_game = 0
    for scene_index, scene in enumerate(narration['scenes']):
        sid = str(scene['id']); spec = blueprint['scenes'][sid]
        primary = spec.get('primaryBeats', spec.get('beats', []))
        sentences_here = sentence_rows[sid]
        coverage = primary_coverage(primary, len(sentences_here))
        pcm = timing_proof['scenes'][sid]
        end_seconds = fraction(2) + fraction(timing_proof['scenes'][ids[scene_index+1]]['start']) if scene_index+1 < len(ids) else fraction(2)+fraction(timing_proof['duration'])
        start_frame = body_start if scene_index == 0 else frame(fraction(2)+fraction(pcm['start']))
        end_frame = frame(end_seconds)
        gap_seconds = float(end_seconds - fraction(2) - fraction(pcm['end']))
        assert gap_seconds >= -.002
        row = {'title': scene.get('title', sid), 'frameRange': [start_frame, end_frame],
            'pcmSceneStartSeconds': 2+pcm['start'], 'pcmSceneEndSeconds': 2+pcm['end'],
            'gapAfterSeconds': max(0, gap_seconds),
            'gapAfterFrames': max(0, end_frame-frame(fraction(2)+fraction(pcm['end']))),
            'sentences': sentences_here, 'primaryCoverage': coverage, 'beats': [],
            'constraints': deepcopy(spec.get('constraints', [])),
            'observedSplitCandidates': deepcopy(spec.get('observedSplitCandidates', [])),
            'splitCandidatesSelected': False}
        for key, expected in spec.get('sentenceTexts', {}).items():
            assert canonical(display_text(expected,narration.get('captionDisplay',{}))) == canonical(sentences_here[int(key)]['captionText']), (sid,key,'Blueprint sentence text is stale')
        if not coverage['valid']:
            out['primaryCoverage']['valid'] = False
            out['primaryCoverage']['issues'].append({'scene': sid, 'issues': coverage['issues']})
            row['beats'] = [{'blueprintIndex': i, 'blueprintBeat': deepcopy(b),
                             'timingStatus': 'blocked-primary-coverage', 'draftTiming': None}
                            for i,b in enumerate(primary)]
            out['pendingActions'].append({'scene': sid, 'action': 'Resolve primary overlap/missing/order; preserve extra states as unselected split candidates.'})
        else:
            for index, beat in enumerate(primary):
                selected = beat['sentenceIndices']
                first, last = sentences_here[selected[0]], sentences_here[selected[-1]]
                begin = start_frame if index == 0 else frame(first['startSeconds'])
                end = (frame(sentences_here[primary[index+1]['sentenceIndices'][0]]['startSeconds'])
                       if index+1 < len(primary) else end_frame)
                assert start_frame <= begin < end <= end_frame
                speech_frames = frame(last['endSeconds']) - frame(first['startSeconds'])
                capacity = available_source(beat, registry, inventory)
                available = capacity['availablePlaybackFrames']
                needed = end-begin
                shortage = max(0, needed-available) if available is not None else None
                if capacity['mode'] in ('purposeful-explanation-hold','explicit-model-state-hold'):
                    shortage = 0
                timed = {'blueprintIndex': index, 'blueprintBeat': deepcopy(beat),
                    'timingStatus': 'editorial-decision-pending', 'sourceAvailability': capacity,
                    'draftTiming': {'startFrame': begin, 'endFrameExclusive': end, 'frames': needed,
                        'startSeconds': begin/FPS, 'endSeconds': end/FPS,
                        'spokenStartFrame': frame(first['startSeconds']),
                        'spokenEndFrameExclusive': frame(last['endSeconds']), 'spokenSpanFrames': speech_frames,
                        'cueIds': [cue for i in selected for cue in sentences_here[i]['cueIds']]},
                    'sourceShortfallFrames': shortage,
                    'spokenSpanShortfallFrames': max(0,speech_frames-available) if available is not None else None,
                    'sourceExcessFrames': max(0,available-needed) if available is not None else None,
                    'observedSplitCandidates': deepcopy(beat.get('observedSplitCandidates', [])),
                    'automaticFitApplied': False}
                row['beats'].append(timed)
                if beat.get('visualSubbeats'):
                    for subbeat in beat['visualSubbeats']:
                        sub_index=subbeat.get('sentenceIndex',selected[0] if len(selected)==1 else None)
                        assert sub_index in selected, (sid,index,'Visual subbeat has no unambiguous sentence')
                        anchor=subbeat['phraseAnchor']; assert anchor
                        sentence=sentences_here[sub_index]['spokenText']
                        assert sentence.count(anchor)>subbeat.get('phraseOccurrence',0), (sid,sub_index,'Phrase anchor is not exact',anchor)
                    timed['visualSubbeatsTiming']='unselected-until-manual-ASR-phrase-review'
                    out['pendingActions'].append({'scene':sid,'beatIndex':index,
                        'action':'Place required visualSubbeats only after reading actual ASR phrase timestamps. Never divide the sentence equally.'})
                if beat['kind'] == 'game':
                    proposed_game += needed
                    if available is None or not capacity.get('sourceWindowVerified') or capacity['fileStatus']!='present':
                        unknown_game += needed
                    else:
                        capped_game += min(available,needed)
                    if capacity['fileStatus']=='missing':missing_game+=needed
                    shortfall += shortage or 0
                if capacity.get('fileStatus')=='missing':
                    out['pendingActions'].append({'scene':sid,'beatIndex':index,
                        'action':'Source/asset file is missing. Restore the verified file or review a replacement; no substitute was selected.',
                        'path':capacity.get('sourceFile') or capacity.get('assetPath')})
                if shortage or capacity.get('assetRequiresRender') or available is None and capacity['mode']=='motion-capacity-unmeasured':
                    out['pendingActions'].append({'scene': sid, 'beatIndex': index,
                        'action': 'Resolve source capacity or render prerequisite; no automatic loop, stretch or new speech.',
                        'sourceShortfallFrames': shortage, 'assetRequiresRender': capacity.get('assetRequiresRender',False)})
                elif available is not None and available > needed:
                    out['pendingActions'].append({'scene': sid,'beatIndex': index,
                        'action': 'Selected full action is longer than the assigned speech interval; review an intact action, do not auto-trim it.',
                        'sourceExcessFrames': available-needed})
            assert row['beats'][0]['draftTiming']['startFrame'] == start_frame
            assert row['beats'][-1]['draftTiming']['endFrameExclusive'] == end_frame
            assert all(a['draftTiming']['endFrameExclusive']==b['draftTiming']['startFrame'] for a,b in zip(row['beats'],row['beats'][1:]))
        out['scenes'][sid] = row
    body = body_end-body_start; target = round(Fraction(body)*Fraction(3,5))
    valid = out['primaryCoverage']['valid']
    out['ratioReview'] = {'contract': 'body actual gameplay 60 / explanation 40',
        'status': 'measured-speech-draft-not-final-media' if valid else 'blocked-primary-coverage',
        'bodyFrames': body, 'targetGameFrames': target, 'actualEncodedGameFrames': None,
        'proposedGameFrames': proposed_game if valid else None,
        'proposedExplanationFrames': body-proposed_game if valid else None,
        'proposedGameShare': proposed_game/body if valid and body else None,
        'targetMinusProposedGameFrames': target-proposed_game if valid else None,
        'verifiedWindowCapacityUpperBoundFrames': capped_game if valid else None,
        'targetMinusCapacityUpperBoundFrames': target-capped_game if valid else None,
        'gameSourceShortfallFrames': shortfall if valid else None,
        'unverifiedGameFrames': unknown_game if valid else None,
        'missingGameSourceFrames': missing_game if valid else None,
        'note': 'Capacity is only an upper bound, not an executed cut. Frozen game frames count as explanation. Gaps are included. No quota fitting is performed.'}
    out['editorialStatus'] = 'pending' if valid else 'blocked-primary-coverage'
    return out


def main(episode):
    # Import the PCM validator only here. No GPU/model or media process is used.
    from timing_integrity import validate_voice_timing
    source, work, _ = paths(episode)
    manifest_path=work/'tts-manifest.json'; manifest=load(manifest_path)
    stem=manifest['tts']['filenameStem']; voice=work/'voice'/(stem+'.wav')
    timing_path=work/'voice'/(stem+'.timing.json')
    caption_path=work/'captions/captions.json'; alignment_path=work/'captions/caption-alignment.json'
    blueprint_path=source/'edit-blueprint.json'; narration_path=source/'narration.json'
    registry_path=source/'source-review.json'
    inputs=[manifest_path,voice,timing_path,caption_path,alignment_path,blueprint_path,narration_path,registry_path]
    hashes={str(p):sha(p) for p in inputs}
    narration=load(narration_path); blueprint=load(blueprint_path)
    assert blueprint['narrationSha256']==hashes[str(narration_path)], 'Blueprint belongs to another script.'
    proof=validate_voice_timing(load(timing_path),narration,voice,work/'voice/chunks')
    aligned=load(alignment_path)['paragraphs']
    assert len(aligned)==len(proof['scenes']) and {str(p['scene']) for p in aligned}==set(proof['scenes'])
    for paragraph in aligned:
        scene=proof['scenes'][str(paragraph['scene'])]
        assert paragraph['audioSha256']==scene['chunkSha256'], 'Stale ASR caption take.'
        assert abs(paragraph['originSeconds']-2-scene['start'])<.001
        assert abs(paragraph['measuredPcmDuration']-scene['duration'])<.001
    registry=load(registry_path)
    media_paths={str(v['file']) for v in registry.values() if isinstance(v,dict) and v.get('file')}
    def collect_media(value):
        if isinstance(value,dict):
            if value.get('active') is False: return
            for key,item in value.items():
                if key in ('assetPath','sourcePath','sourceFile') and isinstance(item,str):media_paths.add(item)
                else:collect_media(item)
        elif isinstance(value,list):
            for item in value:collect_media(item)
    collect_media(blueprint)
    inventory={p:('present' if Path(p).is_file() else 'missing') for p in media_paths}
    draft=make_draft(episode,narration,blueprint,load(caption_path),proof,registry,inventory)
    draft['sourceFileInventory']=[{'path':p,'status':status,'shaRevalidated':False} for p,status in sorted(inventory.items())]
    draft['missingSourceFiles']=[p for p,status in sorted(inventory.items()) if status=='missing']
    draft['inputs']=[{'path':p,'sha256':h} for p,h in hashes.items()]
    draft['voiceSha256']=proof['voiceSha256']
    draft['configuredSceneGapSeconds']=manifest['tts'].get('sceneGapSeconds')
    for path,digest in hashes.items():
        assert sha(path)==digest, ('Input changed during draft mapping',path)
    target=work/'timeline-draft.json'
    save(target,draft)
    print(episode,draft['editorialStatus'],'timing draft only:',target,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episode')
    main(parser.parse_args().episode)
