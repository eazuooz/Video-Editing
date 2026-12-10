"""CPU source-audio evidence and measured-edit prerequisites for DS07--12.

This does not assert listening, final speech fit, motion comprehension or a ratio.
Game sound remains synchronized with the independently sourced game recording.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run(args):
    return subprocess.run([str(x) for x in args], check=True, capture_output=True).stdout


def main():
    verified_files = {}
    for number in range(7, 13):
        ep = f'DS{number:02}'
        folder, work = BASE / ep, BASE / 'local' / ep
        registry = load(folder / 'source-review.json')
        blueprint = load(folder / 'edit-blueprint.json')
        observation = load(folder / 'editorial-observation-20261211.json')
        audio_rows = []
        for key, source in registry.items():
            if 'file' not in source:
                continue  # Existing documentary metadata is not a media source.
            windows = [row['window'] for row in observation['sources'] if row['source'] == key]
            if not windows:
                continue  # New candidates belong to their own current visual audit.
            path = Path(source['file'])
            if str(path) not in verified_files:
                verified_files[str(path)] = sha(path)
            assert verified_files[str(path)] == source['sha256'], (ep, key, 'Changed source')
            assert source.get('rights') or source.get('recorderAndGameRights'), (ep, key, 'Missing rights record')
            destination = work / 'source-audio' / f'{key}-technical.json'
            if destination.exists():
                evidence = load(destination)
                assert evidence['sourceSha256'] == source['sha256'] and evidence['windows'] == windows
            else:
                probe = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path]))
                streams = [stream for stream in probe['streams'] if stream['codec_type'] == 'audio']
                measures = []
                for begin, end in windows:
                    if not streams:
                        break
                    raw = run(['ffmpeg', '-v', 'error', '-threads', '2', '-filter_threads', '2',
                               '-ss', begin, '-i', path, '-t', end-begin, '-map', '0:a:0',
                               '-ac', '1', '-ar', '16000', '-threads', '2', '-f', 'f32le', '-'])
                    samples = np.frombuffer(raw, dtype='<f4')
                    assert len(samples) > 0 and np.isfinite(samples).all()
                    measures.append({'window': [begin, end], 'decodedSampleCount': len(samples),
                                     'sampleRate': 16000,
                                     'peakDbfs': float(20*np.log10(max(float(np.max(np.abs(samples))), 1e-12))),
                                     'rmsDbfs': float(20*np.log10(max(float(np.sqrt(np.mean(samples.astype('float64')**2))), 1e-12)))})
                evidence = {'source': key, 'sourceFile': str(path), 'sourceSha256': source['sha256'],
                            'windows': windows, 'audioStreams': streams, 'measurements': measures,
                            'wholeSelectedWindowsDecoded': True, 'humanListened': False,
                            'asrSpeechScreened': False,
                            'limitations': 'Signal evidence establishes audio presence and decodability only. It does not identify music ownership, exclude spoken commentary, or verify a final mix.'}
                save(destination, evidence)
            present = bool(evidence['audioStreams'])
            source['useNativeAudio'] = present
            source['nativeAudioReview'] = {
                'sourceSha256': source['sha256'],
                'status': 'retain-synchronized-game-sound' if present else 'source-has-no-audio-stream',
                'audioPresent': present,
                'decisionBasis': 'Use the ordinary original-game-audio profile with the rights-audited recording, synchronized with its own visible action; do not extract or reuse its music independently.',
                'rightsEvidence': source.get('recorderAndGameRights', source.get('rights')),
                'technicalEvidence': {'path': str(destination), 'sha256': sha(destination)},
                'spokenGameDialogueMayRemain': True,
                'noCommentaryAbsenceClaim': True,
                'humanListened': False, 'finalEncodedListened': False,
                'finalMixAction': 'Keep effects/dialogue in the ordinary -23 LUFS game stem with speech-driven ducking; inspect actual encoded level continuity and listen before calling auditory quality passed.'}
            audio_rows.append({'source': key, 'evidence': str(destination), 'sha256': sha(destination),
                               'useNativeAudio': present})
        current_registry = load(folder / 'source-review.json')
        for item in audio_rows:
            key = item['source']
            assert current_registry[key]['sha256'] == registry[key]['sha256']
            for field in ['useNativeAudio', 'nativeAudioReview']:
                current_registry[key][field] = registry[key][field]
        save(folder / 'source-review.json', current_registry)
        binding = []
        for sid, scene in blueprint['scenes'].items():
            for index, beat in enumerate(scene.get('primaryBeats', scene['beats'])):
                row = {'scene': sid, 'blueprintIndex': index, 'kind': beat['kind'],
                       'sentenceIndices': beat['sentenceIndices'], 'purpose': beat['purpose'],
                       'requiresMeasuredPcmBoundary': True, 'selectedFinalFrames': None}
                if beat.get('source') in registry and beat.get('window'):
                    start, end = beat['window']
                    source = registry[beat['source']]
                    assert any(a <= start and end <= b + .001 for a, b, *_ in source['verifiedWindows']), (ep, sid, beat)
                    row.update(source=beat['source'], sourceSha256=source['sha256'], sourceWindow=[start, end],
                               rate=beat.get('rate', 1), availableSourceSeconds=end-start,
                               nominalOutputCapacitySeconds=(end-start)/beat.get('rate', 1),
                               ratioClassification=beat.get('ratioClassification', 'moving-gameplay'),
                               fullActionAndSlowPurposeReviewRequired=True)
                    if beat.get('comparison'):
                        row['comparison'] = beat['comparison']
                if beat['kind'] == 'unity':
                    row['unitySceneId'] = beat['unitySceneId']
                    row['nativeEventRequirement'] = load(folder / 'editorial-preparation-20261211.json')['nativeEventRequirements'][beat['unitySceneId']]
                binding.append(row)
        record = {'episode': ep, 'narrationSha256': sha(folder / 'narration.json'),
                  'sourceReviewSha256': sha(folder / 'source-review.json'),
                  'editBlueprintSha256': sha(folder / 'edit-blueprint.json'),
                  'sourceAudioDecisions': audio_rows, 'unselectedBindingCandidates': binding,
                  'bodyFrames': None, 'gameFrames': None, 'ratioMeasured': False,
                  'constraints': ['Wait for actual complete PCM and aligned captions before selecting cut boundaries.',
                                  'Retain a complete native action before purposeful slow observation.',
                                  'No duration padding, automatic looping, or static-source reclassification as moving gameplay.',
                                  'Keep displayed model values separate from unmeasured retail-game internals.',
                                  'Source window capacity is not a selected runtime or final ratio.'],
                  'nativeCaptureReviewPassed': False, 'finalComprehensionPassed': False, 'humanApproved': False}
        save(folder / 'audio-and-binding-preparation-20261211.json', record)
        print(ep, len(audio_rows), 'audio sources,', len(binding), 'pending PCM bindings', flush=True)


if __name__ == '__main__':
    main()
