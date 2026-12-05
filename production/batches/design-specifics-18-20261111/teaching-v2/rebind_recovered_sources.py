"""Bind acquired D files only in this revision; keep visual/audio rechecks open."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
from config import EPISODES, HERE, load, save, sha

RECOVERY = Path('D:/YamyamProduction/design-specifics-18-teaching-v2/recovered-footage')


def canonical(value):
    return str(Path(value).resolve()).casefold()


def acquired(row):
    dest = Path(row['destination']).resolve()
    assert dest.is_relative_to(RECOVERY.resolve())
    if not dest.is_file():
        return None
    if row['id'] in ('R01', 'R02'):
        evidence = RECOVERY / 'DS01/recovery-receipt.json'
        entries = load(evidence)['files'] if evidence.exists() else []
        entry = next((x for x in entries if canonical(x['path']) == canonical(dest)), None)
        if not entry or entry['downloadExitCode'] != 0:
            return None
        digest = entry['sha256']
    elif row['id'] == 'R04':
        evidence = HERE / 'source-recovery-celeste-receipt.json'
        if not evidence.exists():
            return None
        entry = load(evidence)
        assert canonical(entry['copyPath']) == canonical(dest)
        digest = entry['copySha256']
    else:
        evidence = dest.with_suffix('.recovery.json')
        if not evidence.exists():
            return None
        entry = load(evidence)
        if entry.get('status') != 'acquired-pending-window-review':
            return None
        assert canonical(entry['file']) == canonical(dest)
        digest = entry['sha256']
    assert sha(dest) == digest, f'Changed recovered source: {dest}'
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-threads', '2',
        '-show_streams', '-show_format', '-of', 'json', str(dest)],
        creationflags=subprocess.CREATE_NO_WINDOW))
    video = next(s for s in probe['streams'] if s['codec_type'] == 'video')
    assert min(video['width'], video['height']) >= 1080
    assert float(probe['format']['duration']) + .1 >= row['currentEditorialNeeds']['maxLocalEndSeconds']
    return {'file': str(dest), 'sha256': digest, 'probe': probe, 'video': video,
            'evidence': str(evidence), 'evidenceSha256': sha(evidence)}


def repin_blueprint(value, mapping):
    if isinstance(value, list):
        for child in value:
            repin_blueprint(child, mapping)
    elif isinstance(value, dict):
        for field in ('assetPath', 'path', 'sourcePath'):
            old_asset = value.get(field)
            if isinstance(old_asset, str) and canonical(old_asset) in mapping:
                item = mapping[canonical(old_asset)]
                value[field] = item['file']
                if 'sourceSha256' in value:
                    value['sourceSha256'] = item['sha256']
        old = value.get('sourceFile')
        if old and canonical(old) in mapping:
            item = mapping[canonical(old)]
            value['sourceFile'] = item['file']
            value['sourceSha256'] = item['sha256']
            value['sourceRecoveryReviewPending'] = True
            if 'mediaAvailable' in value:
                value['mediaAvailable'] = True
        for child in value.values():
            repin_blueprint(child, mapping)


def rebind(apply=False, episodes=EPISODES):
    manifest = load(HERE / 'source-recovery-manifest.json')
    ready, waiting = {}, []
    for row in manifest['files']:
        result = acquired(row)
        if result:
            ready[canonical(row['oldExpectedPath'])] = (row, result)
        else:
            waiting.append(row['id'])
    records = []
    for episode in episodes:
        folder = HERE / episode
        registry = load(folder / 'source-review.json')
        mapping = {}
        for key, item in registry.items():
            if not isinstance(item, dict) or 'file' not in item:
                continue
            old = canonical(item['file'])
            if old not in ready:
                previous = item.get('sourceRecovery', {}).get('oldFile')
                if previous and canonical(previous) in ready:
                    _, new = ready[canonical(previous)]
                    assert old == canonical(new['file']) and item['sha256'] == new['sha256']
                    mapping[canonical(previous)] = new
                continue
            row, new = ready[old]
            assert item['sha256'] == row['oldExpectedSha256'], (episode, key, 'unexpected old source')
            video = new['video']
            item['sourceRecovery'] = {
                'id': row['id'], 'oldFile': item['file'], 'oldSha256': item['sha256'],
                'oldVisualAudit': item.get('v2VisualAudit'),
                'acquisitionEvidence': new['evidence'], 'acquisitionEvidenceSha256': new['evidenceSha256'],
                'byteIdenticalToOld': item['sha256'] == new['sha256'],
                'sourceWindowReviewPending': True,
                'note': 'Paths are restored; old timecodes and observations remain editorial candidates until the current-media window audit is applied.'}
            item.update(file=new['file'], sha256=new['sha256'],
                dimensions=[video['width'], video['height']], decodedDimensions=[video['width'], video['height']],
                frameRate=video['avg_frame_rate'], durationSeconds=float(new['probe']['format']['duration']))
            item['v2VisualAudit'] = {'observedByAgent': False, 'sourceSha256': new['sha256'],
                'status': 'recovered-media-current-window-review-pending', 'continuousPlaybackClaimed': False}
            item['nativeAudioReview'] = {'sourceSha256': new['sha256'], 'status': 'pending',
                'audioPresent': any(s['codec_type'] == 'audio' for s in new['probe']['streams']),
                'humanListened': False}
            mapping[old] = new
            records.append({'episode': episode, 'source': key, 'id': row['id'],
                'file': new['file'], 'sha256': new['sha256'], 'visualReviewPending': True})
        if mapping and apply:
            save(folder / 'source-review.json', registry)
            for filename in ('edit-blueprint.json', 'teaching-plan.json'):
                path = folder / filename
                data = load(path)
                repin_blueprint(data, mapping)
                save(path, data)
    report = {'updatedUtc': datetime.now(timezone.utc).isoformat(), 'applied': apply,
        'acquiredFiles': len(ready), 'awaitingAcquisitionIds': waiting, 'reboundRegistrations': records,
        'historicalReceiptsModified': False, 'videoRendered': False, 'gpuUsed': False}
    if apply:
        save(HERE / 'source-recovery-rebinding.json', report)
    print(json.dumps({'applied': apply, 'acquiredFiles': len(ready), 'reboundRegistrations': len(records),
                      'waiting': waiting}, ensure_ascii=False))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--episodes', nargs='+', choices=EPISODES, default=EPISODES)
    args = parser.parse_args()
    rebind(args.apply, args.episodes)
