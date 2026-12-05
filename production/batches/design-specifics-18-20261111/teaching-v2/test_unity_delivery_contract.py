"""Synthetic editorial/evidence tests. No renderer, model or real media is run."""
from copy import deepcopy
from pathlib import Path
import tempfile
from unittest.mock import patch
import sequence
import unity_jobs
import unity_review
from config import HERE, load, save, sha


def fixture(root):
    source, project, output, work = (root/name for name in ('source', 'project', 'capture', 'work'))
    for directory in (source, project, output, work):
        directory.mkdir()
    code = project/'Stage.cs'; code.write_text('// Synthetic fixture\n', encoding='utf-8')
    scene = project/'Scene.unity'; scene.write_text('fixture: true\n', encoding='utf-8')
    movie = output/'unity.mp4'; movie.write_bytes(b'SYNTHETIC-NOT-A-VIDEO')
    narration = source/'narration.json'
    save(narration, {'testOnly': True, 'scenes': [
        {'id': '03', 'lines': ['먼저 동작을 봅니다. 이어서 결과를 봅니다.'],
         'en': 'Watch the action first. Then watch the result.'}]})
    native_plan = source/'unity-scene-plan.json'
    save(native_plan, {'episode': 'DS01', 'narrationLockSha256': sha(narration),
        'scenes': {'03': {'renderer': 'Unity'}}})
    blueprint = source/'edit-blueprint.json'
    save(blueprint, {'scenes': {'03': {'beats': [
        {'kind': 'unity', 'sentenceIndices': [0], 'actionId': 'action', 'unitySceneId': '03'},
        {'kind': 'unity', 'sentenceIndices': [1], 'actionId': 'result', 'unitySceneId': '03'}]}}})
    captions = work/'captions/captions.json'
    save(captions, {'cues': [
        {'scene': '03', 'start': 2, 'end': 4, 'ko': '먼저 동작을 봅니다.', 'en': 'Watch the action first.'},
        {'scene': '03', 'start': 4, 'end': 7, 'ko': '이어서 결과를 봅니다.', 'en': 'Then watch the result.'}]})
    save(work/'captions/caption-alignment.json', {'paragraphs': [
        {'scene': '03', 'originSeconds': 2, 'measuredPcmDuration': 5, 'audioHashVerification': 'pass'}]})
    with patch.object(unity_jobs, 'PROJECT', project):
        current = unity_jobs.source_hash([code])
    queue = output/'queue.json'
    save(queue, {'sourceHash': current, 'sourceFiles': ['Stage.cs'],
        'jobs': [{'slug': 'DS01', 'cutId': '03', 'command': 'render', 'output': str(output), 'frames': 240}]})
    receipt = output/'render-success.json'
    save(receipt, {'testOnly': True, 'command': 'render', 'status': 'complete', 'slug': 'DS01',
        'cutId': '03', 'width': 1920, 'height': 1080, 'fps': 60, 'completed': 240, 'totalFrames': 240,
        'sourceHash': current, 'scene': 'Scene.unity', 'sceneSha256': sha(scene), 'output': str(output)})
    review = output/'synthetic-review.json'
    save(review, {'testOnly': True, 'motionInspected': True, 'comprehensionCheckPassed': True,
        'captureReceiptSha256': sha(receipt), 'narrationLockSha256': sha(narration),
        'assetSha256s': [sha(movie)], 'nativeAnimationInspected': True, 'subtitleClearancePassed': True,
        'requiredNativeRanges': [{'startFrame': 0, 'endFrame': 240, 'purpose': 'Whole synthetic before/action/result.'}]})
    capture = {}
    for key, file in [('queue', queue), ('receipt', receipt), ('review', review), ('scene', scene)]:
        capture[key+'Path'] = str(file); capture[key+'Sha256'] = sha(file)
    def play(start, end):
        return {'mode': 'play', 'startFrame': start, 'endFrame': end, 'frames': end-start,
            'rate': 1, 'purpose': 'Observe the native action.', 'asset': str(movie), 'assetSha256': sha(movie)}
    hold = {'mode': 'hold', 'startFrame': 239, 'frames': 60, 'purpose': 'Read the observed result.',
        'asset': str(movie), 'assetSha256': sha(movie)}
    plan = {'unityScenePlanSha256': sha(native_plan), 'editBlueprintSha256': sha(blueprint), 'segments': [
        {'kind': 'brand', 'frames': 120},
        {'kind': 'unity', 'scene': '03', 'blueprintIndex': 0, 'sentenceIndices': [0], 'actionId': 'action',
         'frames': 120, 'unityCapture': capture, 'diagramSequence': [play(0, 120)]},
        {'kind': 'unity', 'scene': '03', 'blueprintIndex': 1, 'sentenceIndices': [1], 'actionId': 'result',
         'frames': 180, 'unityCapture': capture, 'diagramSequence': [play(120, 240), hold]},
        {'kind': 'member', 'frames': 600}]}
    return source, project, work, plan


def mixed_phrase_case(root):
    root.mkdir()
    source, project, work, plan = fixture(root)
    bp_path = source/'edit-blueprint.json'; bp = load(bp_path)
    bp['scenes']['03']['beats'][1]['visualSubbeats'] = [
        {'kind': 'game', 'source': 'observed-game', 'window': [20, 21], 'rate': 1,
         'actionId': 'observed-action', 'sentenceIndex': 1, 'phraseAnchor': '이어서',
         'phraseEndExclusive': '결과를 봅니다.', 'selectionRequired': True},
        {'kind': 'unity', 'unitySceneId': '03', 'actionId': 'result', 'sentenceIndex': 1,
         'phraseAnchor': '결과를 봅니다.', 'selectionRequired': True}]
    save(bp_path, bp); plan['editBlueprintSha256'] = sha(bp_path)
    asr = work/'asr/03.json'
    save(asr, {'audio_sha256': 'a'*64, 'words': [
        {'text': '먼저 동작을 봅니다.', 'timestamp': [0, 2]},
        {'text': '이어서', 'timestamp': [2, 3]},
        {'text': '결과를', 'timestamp': [3, 4]}, {'text': '봅니다.', 'timestamp': [4, 5]}]})
    alignment_path = work/'captions/caption-alignment.json'; alignment = load(alignment_path)
    alignment['paragraphs'][0].update(asrFile=str(asr), asrSha256=sha(asr), audioSha256='a'*64)
    save(alignment_path, alignment)
    timing_path = work/'phrase-review.json'
    timing = {'reviewedAgainstActualAsr': True, 'boundaryMethod': 'reviewed-actual-ASR-words',
        'narrationSha256': sha(source/'narration.json'), 'captionDataSha256': sha(work/'captions/captions.json'),
        'captionAlignmentSha256': sha(alignment_path), 'entries': [
            {'scene': '03', 'blueprintIndex': 1, 'visualSubbeatIndex': 0, 'sentenceIndex': 1,
             'phraseAnchor': '이어서', 'asrWordStart': 1, 'asrWordEndExclusive': 2, 'startFrame': 240},
            {'scene': '03', 'blueprintIndex': 1, 'visualSubbeatIndex': 1, 'sentenceIndex': 1,
             'phraseAnchor': '결과를 봅니다.', 'asrWordStart': 2, 'asrWordEndExclusive': 4, 'startFrame': 300}]}
    save(timing_path, timing); plan['unityPhraseTiming'] = {'path': str(timing_path), 'sha256': sha(timing_path)}
    plan['segments'][2].update(frames=120, visualSubbeatIndex=1)
    plan['segments'][2]['diagramSequence'].pop()
    plan['segments'].insert(2, {'kind': 'game', 'scene': '03', 'blueprintIndex': 1, 'visualSubbeatIndex': 0,
        'sentenceIndices': [1], 'actionId': 'observed-action', 'source': 'observed-game',
        'offset': 20, 'frames': 60, 'rate': 1})
    capture = plan['segments'][1]['unityCapture']; review = load(capture['reviewPath'])
    review['requiredNativeRanges'] = [
        {'startFrame': 0, 'endFrame': 120, 'purpose': 'First complete action.'},
        {'startFrame': 120, 'endFrame': 240, 'purpose': 'Second complete result.'}]
    save(capture['reviewPath'], review); capture['reviewSha256'] = sha(capture['reviewPath'])
    with patch.object(unity_jobs, 'PROJECT', project), patch.object(unity_review, 'PROJECT', project), \
         patch.object(unity_review, 'paths', return_value=(source, work, root/'delivery')):
        unity_review.validate_unity_usage(source, plan)
        def reject(label, candidate):
            try:
                unity_review.validate_unity_usage(source, candidate)
            except AssertionError:
                return label
            raise AssertionError('Unsafe phrase edit accepted: '+label)
        rejected = []
        altered = deepcopy(plan); altered.pop('unityPhraseTiming')
        rejected.append(reject('missing-measured-phrase-review', altered))
        altered = deepcopy(plan); altered['segments'][2]['kind'] = 'plate'
        rejected.append(reject('game-phrase-replaced-by-old-plate', altered))
        altered = deepcopy(plan); altered['segments'][2]['offset'] = 20.1
        rejected.append(reject('observed-game-window-exceeded', altered))
        altered = deepcopy(plan); altered['segments'][3]['kind'] = 'plate'
        rejected.append(reject('required-native-subbeat-missing', altered))
        altered = deepcopy(plan); altered['segments'][2].pop('visualSubbeatIndex')
        rejected.append(reject('unbound-game-phrase', altered))
        altered = deepcopy(plan); altered['segments'][3]['visualSubbeatIndex'] = 0
        rejected.append(reject('wrong-subbeat-identity', altered))
        bad = deepcopy(timing); bad['entries'][1]['startFrame'] = 270
        save(timing_path, bad); altered = deepcopy(plan); altered['unityPhraseTiming']['sha256'] = sha(timing_path)
        rejected.append(reject('invented-evenly-split-phrase-time', altered))
        bad = deepcopy(timing); bad['entries'][1]['asrWordStart'] = 1
        save(timing_path, bad); altered['unityPhraseTiming']['sha256'] = sha(timing_path)
        rejected.append(reject('wrong-ASR-word-selection', altered))
        save(timing_path, timing)
        assert sha(timing_path) == plan['unityPhraseTiming']['sha256']

        # All-Unity state subbeats preserve distinct measured phrase anchors too.
        bp['scenes']['03']['beats'][1]['visualSubbeats'][0].update(kind='unity', unitySceneId='03')
        save(bp_path, bp); native = deepcopy(plan); native['editBlueprintSha256'] = sha(bp_path)
        native['segments'][2] = deepcopy(native['segments'][3])
        native['segments'][2].update(actionId='observed-action', visualSubbeatIndex=0, frames=60)
        native['segments'][2]['diagramSequence'][0].update(startFrame=120, endFrame=180, frames=60)
        native['segments'][3]['diagramSequence'][0].update(startFrame=180, endFrame=240, frames=60)
        movie = native['segments'][3]['diagramSequence'][0]
        native['segments'][3]['diagramSequence'].append({'mode': 'hold', 'startFrame': 239, 'frames': 60,
            'purpose': 'Inspect the already observed final state.', 'asset': movie['asset'], 'assetSha256': movie['assetSha256']})
        unity_review.validate_unity_usage(source, native)
        print('Synthetic ASR phrase contract passed; rejected:', ', '.join(rejected))
        print('Accepted: declared game/Unity mixed sentence and separately timed all-Unity states.')


def run():
    parent = HERE/'local/tests'; parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='synthetic-unity-contract-', dir=parent) as tmp:
        root = Path(tmp).resolve(); assert root.is_relative_to(parent.resolve())
        source, project, work, plan = fixture(root)
        with patch.object(unity_jobs, 'PROJECT', project), patch.object(unity_review, 'PROJECT', project), \
             patch.object(unity_review, 'paths', return_value=(source, work, root/'delivery')):
            inputs = unity_review.validate_unity_usage(source, plan)
            assert inputs['unityCaptionData']['sha256'] == sha(work/'captions/captions.json')
            rejected = []
            def reject(label, candidate):
                try:
                    unity_review.validate_unity_usage(source, candidate)
                except AssertionError:
                    rejected.append(label)
                else:
                    raise AssertionError('Unsafe binding accepted: '+label)
            code = project/'Stage.cs'
            code.write_text('// Changed after capture\n', encoding='utf-8')
            reject('changed-runtime-source', plan)
            code.write_text('// Synthetic fixture\n', encoding='utf-8')
            altered = deepcopy(plan); altered['segments'][1]['diagramSequence'][0]['asset'] = str(root/'other.mp4')
            reject('substituted-media', altered)
            altered = deepcopy(plan); altered['editBlueprintSha256'] = '0'*64
            reject('stale-editorial-selection', altered)
            altered = deepcopy(plan); altered['segments'][1] = {'kind': 'plate', 'scene': '03', 'frames': 120}
            reject('missing-selected-native-beat', altered)
            altered = deepcopy(plan)
            altered['segments'][1]['frames'] = 1
            altered['segments'].insert(2, {'kind': 'plate', 'scene': '03', 'frames': 119})
            reject('one-frame-token-with-static-remainder', altered)
            altered = deepcopy(plan); altered['segments'][2]['blueprintIndex'] = 0
            altered['segments'][2]['sentenceIndices'] = [0]; altered['segments'][2]['actionId'] = 'action'
            reject('duplicate-beat-instead-of-second-sentence', altered)
            altered = deepcopy(plan); altered['segments'][1]['sentenceIndices'] = [1]
            reject('false-sentence-declaration', altered)
            altered = deepcopy(plan); altered['segments'][1]['actionId'] = 'wrong-action'
            reject('wrong-action-identity', altered)
            altered = deepcopy(plan); altered['segments'][1]['unitySceneId'] = '05'
            reject('wrong-native-scene-for-speech', altered)
            altered = deepcopy(plan); altered['segments'][0]['frames'] = 121
            reject('wrong-brand-clock', altered)
            altered = deepcopy(plan); altered['segments'][1]['diagramSequence'][0]['rate'] = .5
            reject('unlabeled-unity-half-speed', altered)
            altered = deepcopy(plan); altered['segments'][1]['rate'] = .5
            reject('row-level-unity-half-speed', altered)
            altered = deepcopy(plan); altered['segments'][1]['diagramSequence'][0]['endFrame'] = 60
            reject('native-action-stretched-to-speech', altered)
            altered = deepcopy(plan); altered['segments'][1]['diagramSequence'][0].update(mode='hold', startFrame=0)
            reject('all-static-first-beat', altered)
            altered = deepcopy(plan)
            first = altered['segments'][1]['diagramSequence'][0]
            token_hold = deepcopy(first); token_hold.update(mode='hold', startFrame=0, frames=119)
            first.update(endFrame=1, frames=1)
            altered['segments'][1]['diagramSequence'].append(token_hold)
            reject('token-native-frame-followed-by-static-hold', altered)
            altered = deepcopy(plan); altered['segments'][2]['diagramSequence'].reverse()
            reject('hold-before-complete-native-action', altered)
            altered = deepcopy(plan)
            altered['segments'][1]['diagramSequence'][0].update(startFrame=1, endFrame=121)
            reject('native-action-start-frame-missing', altered)
            capture = plan['segments'][1]['unityCapture']; review_path = Path(capture['reviewPath'])
            original_review = load(review_path); bad_review = deepcopy(original_review)
            bad_review.pop('requiredNativeRanges'); save(review_path, bad_review)
            altered = deepcopy(plan)
            altered['segments'][1]['unityCapture']['reviewSha256'] = sha(review_path)
            reject('native-action-range-never-reviewed', altered)
            save(review_path, original_review)

            caption_path = work/'captions/captions.json'; original = load(caption_path)
            bad = deepcopy(original); bad['cues'][0]['ko'] = '다른 대본입니다.'; save(caption_path, bad)
            reject('stale-caption-text', plan); save(caption_path, original)
            bad = deepcopy(original); bad['cues'][0]['end'] = 4.02; bad['cues'][1]['start'] = 4.02
            save(caption_path, bad); reject('real-sentence-extends-past-selected-native-beat', plan)
            save(caption_path, original)

            # Reviewed observation may span adjacent output rows without changing speed.
            split = deepcopy(plan); first = split['segments'][1]
            half = deepcopy(first); first['frames'] = half['frames'] = 60
            first['diagramSequence'][0].update(endFrame=60, frames=60)
            half['diagramSequence'][0].update(startFrame=60, frames=60)
            split['segments'].insert(2, half)
            unity_review.validate_unity_usage(source, split)

            # A reused native cut is distinct from its narration scene identity.
            blueprint_path = source/'edit-blueprint.json'; bp = load(blueprint_path)
            for beat in bp['scenes']['03']['beats']:
                beat['unitySceneId'] = '05'
            save(blueprint_path, bp)
            native_path = source/'unity-scene-plan.json'; native = load(native_path)
            native['scenes']['05'] = native['scenes'].pop('03'); save(native_path, native)
            override = deepcopy(plan); override['unityScenePlanSha256'] = sha(native_path)
            override['editBlueprintSha256'] = sha(blueprint_path)
            for row in override['segments'][1:-1]:
                row['unitySceneId'] = '05'
            capture = override['segments'][1]['unityCapture']
            queue = load(capture['queuePath']); queue['jobs'][0]['cutId'] = '05'; save(capture['queuePath'], queue)
            receipt = load(capture['receiptPath']); receipt['cutId'] = '05'; save(capture['receiptPath'], receipt)
            review = load(capture['reviewPath']); review['captureReceiptSha256'] = sha(capture['receiptPath'])
            save(capture['reviewPath'], review)
            for key in ('queue', 'receipt', 'review'):
                capture[key+'Sha256'] = sha(capture[key+'Path'])
            unity_review.validate_unity_usage(source, override)

            # Direct sequence callers fail before any media/encoder operation.
            for row in (plan['segments'][1], plan['segments'][2]):
                sequence.validate_unity_playback(row)
            unsafe = deepcopy(plan['segments'][1]); unsafe['diagramSequence'][0]['rate'] = .5
            with patch.object(sequence.shared, 'ff', side_effect=RuntimeError('Encoder must not execute')):
                try:
                    sequence.diagram(unsafe, root/'never.mp4', root)
                except AssertionError:
                    rejected.append('direct-render-slow-rate-bypass')
                else:
                    raise AssertionError('Direct diagram caller accepted Unity slow playback.')
            print('Synthetic Unity contract passed; rejected:', ', '.join(rejected))
            print('Accepted: full sentence coverage, continuous native split, reviewed hold, explicit cross-scene reuse.')
        mixed_phrase_case(root/'mixed')


if __name__ == '__main__':
    run()
