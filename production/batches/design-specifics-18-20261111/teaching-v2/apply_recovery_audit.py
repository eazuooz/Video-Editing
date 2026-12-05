"""Apply current-source sampled-window evidence; final playback/audio stay separate."""
import argparse
from pathlib import Path
from config import HERE, load, save, sha
from rebind_recovered_sources import canonical


def patch_windows(value, source_key, corrections, source_file):
    count = 0
    if isinstance(value, list):
        return sum(patch_windows(v, source_key, corrections, source_file) for v in value)
    if not isinstance(value, dict):
        return 0
    if value.get('sourceFile') and canonical(value['sourceFile']) == canonical(source_file):
        value['sourceRecoveryReviewPending'] = False
    if value.get('source') == source_key:
        for correction in corrections:
            before = correction.get('oldWindow')
            after = correction.get('recommendedWindow')
            if not before or not after:
                continue
            if value.get('window') == before:
                value['window'] = after
                value['recoveryWindowCorrection'] = correction['reason']
                count += 1
            if [value.get('start'), value.get('end')] == before:
                value.update(start=after[0], end=after[1])
                value['recoveryWindowCorrection'] = correction['reason']
                count += 1
    for child in value.values():
        count += patch_windows(child, source_key, corrections, source_file)
    return count


def apply(audit_path):
    audit_path = Path(audit_path).resolve()
    assert audit_path.is_relative_to(HERE)
    audit = load(audit_path)
    updates = []
    for evidence in audit['sources']:
        if not evidence.get('sha256') or not evidence.get('eligibleWindows'):
            continue
        assert sha(evidence['file']) == evidence['sha256'], 'Audit source changed.'
        for target in evidence['episodeKeys']:
            ep, key = target['episode'], target['sourceKey']
            folder = HERE / ep
            registry = load(folder / 'source-review.json')
            item = registry[key]
            assert canonical(item['file']) == canonical(evidence['file']), (ep, key, 'Rebind first.')
            assert item['sha256'] == evidence['sha256']
            eligibility = evidence.get('episodeWindowEligibility', {})
            if isinstance(eligibility, list):
                match = next((x for x in eligibility if x['episode'] == ep and x.get('sourceKey', key) == key), None)
                assert match, (ep, key, 'No reviewed episode-specific window set.')
                windows = match['eligibleWindows']
            else:
                windows = eligibility.get(ep, evidence['eligibleWindows'])
            assert windows and all(0 <= a < b <= item['durationSeconds'] + .01 for a, b, *_ in windows)
            item['verifiedWindows'] = windows
            item['v2VisualAudit'] = {'status': 'sampled-current-source-windows-reviewed',
                'sourceSha256': evidence['sha256'], 'observedByAgent': True,
                'continuousPlaybackClaimed': False, 'finalEncodedReviewed': False,
                'evidence': str(audit_path), 'evidenceSha256': sha(audit_path)}
            item['sourceRecovery']['sourceWindowReviewPending'] = False
            item['sourceRecovery']['currentWindowEvidence'] = str(audit_path)
            cautions = evidence.get('corrections', [])
            corrections = [c for c in cautions if isinstance(c, dict) and c.get('episode', ep) == ep]
            item['sourceRecovery']['editorialCautions'] = corrections
            item['sourceRecovery']['sourceCautions'] = cautions
            save(folder / 'source-review.json', registry)
            counts = {}
            for filename in ('edit-blueprint.json', 'teaching-plan.json'):
                data = load(folder / filename)
                counts[filename] = patch_windows(data, key, corrections, evidence['file'])
                save(folder / filename, data)
            updates.append({'episode': ep, 'source': key, 'windows': len(windows), 'corrected': counts})
    print(updates)
    return updates


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('audit')
    apply(parser.parse_args().audit)
