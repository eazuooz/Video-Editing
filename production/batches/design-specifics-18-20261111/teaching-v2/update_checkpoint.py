"""Write an explicit one-shot checkpoint; never start jobs or change GPU consent."""
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from config import BASE, EPISODES, HERE, REVISION, load, paths, save, sha


def update(cpu_status):
    revision = load(REVISION)
    availability = load(HERE / 'source-availability.json')
    from recovery_progress import snapshot
    recovery = snapshot()
    missing = {row['episode']: row['missingSourceKeys'] for row in recovery['episodes']}
    missing_count = recovery['uniqueMissingActiveSources']
    episodes = []
    for episode in EPISODES:
        source, work, output = paths(episode)
        narration = load(source / 'narration.json')
        manifest = load(work / 'tts-manifest.json')
        stem = manifest['tts']['filenameStem']
        full_voice = work / 'voice' / (stem + '.wav')
        ledger_path = work / 'voice/chunk-inputs.json'
        ledger = load(ledger_path) if ledger_path.exists() else {'scenes': {}}
        verified_chunks = 0
        for sid, entry in ledger['scenes'].items():
            audio = work / 'voice/chunks' / f'{sid}-scene.wav'
            if audio.is_file() and sha(audio) == entry['audioSha256']:
                verified_chunks += 1
        detail_path = work / 'details/manifest.json'
        details = load(detail_path).get('scenes', {}) if detail_path.exists() else {}
        recap = load(work / 'summary/recap-evidence.json')
        recap_current = recap.get('visualReviewed') and sha(recap['image']) == recap['imageSha256']
        captions = work / 'captions/captions.json'
        delivery = output / 'delivery.json'
        result = load(delivery) if delivery.exists() else {}
        episodes.append({
            'episode': episode,
            'narrationSha256': sha(source / 'narration.json'),
            'teachingPlanSha256': sha(source / 'teaching-plan.json'),
            'blueprintSha256': sha(source / 'edit-blueprint.json'),
            'sceneCount': len(narration['scenes']),
            'koreanCharacters': sum(len(' '.join(s['lines'])) for s in narration['scenes']),
            'summaryImageReviewed': bool(recap_current),
            'detailStateImages': sum(len(d.get('assets', [])) for d in details.values()),
            'verifiedVoiceChunks': verified_chunks,
            'newFullVoiceReady': full_voice.is_file() and verified_chunks == len(narration['scenes']),
            'asrSceneReports': len(list((work / 'asr').glob('*.json'))),
            'alignedBilingualCaptionsCreated': captions.is_file(),
            'missingSourceKeys': missing.get(episode, []),
            'newFinalReady': result.get('stage') == 'local-final-review-ready',
            'humanReviewed': False, 'youtubeChanged': False,
        })
    current = episodes[0]
    unity_selected = revision.get('latestUserCorrection', {}).get('primaryRenderer') == 'Unity'
    unity_stage = ('unity-scenes-sampled-final-edit-gpu-voice-wait'
        if revision.get('unityProduction', {}).get('allSelectedPreflightSamplesReviewed')
        else 'unity-game-behavior-explanations-rebuild-in-progress-gpu-voice-wait')
    revision['stage'] = (unity_stage
        if unity_selected else ('d-drive-footage-recovery-and-editing-in-progress-gpu-voice-wait'
        if missing_count else 'd-drive-sources-restored-editing-in-progress-gpu-voice-wait'))
    for item in episodes:
        unity_plan = HERE / item['episode'] / 'unity-scene-plan.json'
        item['unityExplanationPlanPresent'] = unity_plan.is_file()
        if unity_plan.is_file():
            current_plan = load(unity_plan)
            item['unityExplanationPlanStatus'] = current_plan.get('status', 'planned-not-built')
            item['unityPlanSha256'] = sha(unity_plan)
            unity_scenes = [s for s in current_plan['scenes'].values()
                            if s.get('buildRequired', s.get('renderer') == 'Unity')]
            item['plannedUnityScenes'] = len(unity_scenes)
            item['nativeUnityPreflightCaptures'] = sum(
                bool(s.get('nativeCaptureEvidence')) for s in unity_scenes)
            item['unityMotionAndFinalCompositionReviewed'] = False
    revision['cpuNarrationStatus'] = {
        'episode': 'DS01', 'completedChunks': current['verifiedVoiceChunks'],
        'status': 'cpu-generation-complete' if current['newFullVoiceReady'] else 'voice-incomplete', 'rawChunksPreserved': True,
        'newFullMixCreated': current['newFullVoiceReady'],
        'asrStatus': cpu_status, 'humanListened': False,
    }
    revision['sourceAvailability'] = {
        'status': recovery['stage'], 'missingFiles': missing_count,
        'evidence': 'source-recovery-progress.json',
        'originalMissingSnapshot': 'source-availability.json',
        'recoveredFiles': recovery['acquiredFiles'],
        'userLocationQuestionPending': availability.get('userLocationQuestionPending', False),
        'recoveryAuthorized': bool(availability.get('recoveryAuthorized')),
        'rootAgentMovedOrDeletedTheseFiles': False,
    }
    baseline_root = Path('C:/Users/1/Videos/YamyamCoding/design-specifics-18-review')
    old_media_present = all(any((baseline_root/ep).glob('*.mp4')) for ep in EPISODES)
    revision['baselineAvailability'] = {
        'originalCodeAndPlansPresent': (BASE / 'batch.json').is_file(),
        'oldMediaAtRecordedPath': old_media_present,
        'rootAgentOverwroteOrDeletedBaseline': False,
        'note': 'Root made no baseline overwrite/deletion; old file availability is checked separately. Never present the old review URL as this new revision.',
    }
    save(REVISION, revision)
    checkpoint = {
        'revision': 'teaching-v2',
        'updatedKst': datetime.now(timezone(timedelta(hours=9))).isoformat(),
        'scope': 'DS01–DS18 full teaching expansion; one integrated local review, no platform mutations',
        'stage': revision['stage'],
        'latestGpuInstruction': revision['latestGpuInstruction']['userAnswer'],
        'gpuNarrationStarted': False,
        'cpuNarration': {'episode': 'DS01', 'threads': 2, 'generation': revision['cpuNarrationStatus']['status'], 'readback': cpu_status},
        'sourceAvailability': revision['sourceAvailability'],
        'baselineAvailability': revision['baselineAvailability'],
        'integratedReviewReady': False, 'newIntegratedReviewUrl': None,
        'nextSteps': [
            'Build actual Unity game-behavior explanations for all18; native asset animation, before/action/result, saved editable scenes and current captures. Diagrams only support the demonstration.',
            f'Reuse recovered and checked D sources; {recovery["acquiredFiles"]}/37 recovered, {missing_count} missing active inputs. Preserve historical receipts.',
            'Keep GPU narration blocked until the user explicitly confirms the current screen share has ended.',
            'Finish/read current DS01 CPU ASR and captions, then use measured speech to select the provisional observation cuts.',
            'Generate remaining voices when the resource condition is satisfied; preserve successful same-input chunks.',
            'Resolve meaningful source durations and phrase-level comparisons at actual60/explanation40, without loops or filler.',
            'Review synchronized native game audio; do not carry blanket mute flags forward without specific evidence.',
            'Render and inspect all18 exact1080p60 deliveries, final audio, captions and cuts.',
            'Create one integrated review only when all18 are ready; leave human review separate.',
        ],
        'episodes': episodes,
    }
    save(HERE / 'checkpoint.json', checkpoint)
    print('Checkpoint:', len(episodes), 'scripts; DS01 voice', current['newFullVoiceReady'],
          'captions', current['alignedBilingualCaptionsCreated'], 'missing sources', missing_count)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cpu-readback', choices=('running', 'captions-created-not-listened', 'failed'), required=True)
    update(p.parse_args().cpu_readback)
