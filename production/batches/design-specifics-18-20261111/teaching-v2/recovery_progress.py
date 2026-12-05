"""Snapshot current D recovery without rewriting the original missing-file evidence."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from config import EPISODES, HERE, load, save


def snapshot():
    rows = load(HERE / 'source-recovery-manifest.json')['files']
    recovered, missing, failed, episodes = [], [], [], []
    for row in rows:
        path = Path(row['destination'])
        receipt = path.with_suffix('.recovery.json')
        status = load(receipt).get('status') if receipt.exists() else None
        if path.is_file() and (status == 'acquired-pending-window-review' or row['id'] in ('R01', 'R02', 'R04')):
            recovered.append({'id': row['id'], 'file': str(path), 'bytes': path.stat().st_size})
        else:
            missing.append(row['id'])
            if status == 'recovery-failed':
                failed.append({'id': row['id'], 'receipt': str(receipt), 'error': load(receipt)['error']})
    missing_paths = set()
    for ep in EPISODES:
        registry = load(HERE / ep / 'source-review.json')
        missing_keys, pending, linked = [], [], []
        for key, item in registry.items():
            if not isinstance(item, dict) or 'file' not in item:
                continue
            path = Path(item['file'])
            if not path.is_file():
                missing_keys.append(key)
                missing_paths.add(str(path).lower())
            if item.get('sourceRecovery'):
                linked.append(key)
                if item['sourceRecovery'].get('sourceWindowReviewPending'):
                    pending.append(key)
        episodes.append({'episode': ep, 'missingSourceKeys': missing_keys,
            'reboundSourceKeys': linked, 'recoveredWindowReviewPending': pending})
    report = {'updatedKst': datetime.now(timezone(timedelta(hours=9))).isoformat(),
        'stage': 'acquisition-in-progress' if missing else 'all-original-gameplay-recovered-to-d-current-editing-pending',
        'totalRequestedFiles': len(rows), 'acquiredFiles': len(recovered), 'acquiredBytes': sum(r['bytes'] for r in recovered),
        'remainingIds': missing, 'failed': failed, 'uniqueMissingActiveSources': len(missing_paths),
        'files': recovered, 'episodes': episodes, 'gpuNarrationStillWaiting': True,
        'finalVideosReady': False, 'integratedReviewReady': False}
    save(HERE / 'source-recovery-progress.json', report)
    print(f"Recovered {len(recovered)}/{len(rows)}; missing active inputs {len(missing_paths)}; failures {len(failed)}")
    return report


if __name__ == '__main__':
    snapshot()
