"""One new Zelda comparison take; preserve the four existing Elden Ring WAVs."""
import argparse
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import voice

LOCK = HERE / '06-lock-with-prototype-v1.json'
LOCK_SHA = '4d4e800600e8f3a519f6c41a63d5df66435e0e295dce18d65cf91c50ad55aec2'


def prepare(execute=False):
    a = voice.approved
    assert a.sha(LOCK) == LOCK_SHA
    lock = a.read(LOCK)
    assert lock['id'] == '06' and len(lock['narrationKo']) == 5
    for source in lock['inputs']:
        assert a.sha(Path(source['path'])) == source['sha256'], source['path']
    output = voice.WORK / '06' / LOCK_SHA[:12]
    approved_reference = a.read(a.APPROVED)['inputs']
    rows = []
    for row in lock['reuseRemappedVoice']:
        for key in ('lock', 'wav', 'qa'):
            assert a.sha(Path(row[key]['path'])) == row[key]['sha256']
        prior = a.read(Path(row['lock']['path']))
        assert prior['narrationKo'][row['previousTake']] == lock['narrationKo'][row['take']]
        wav = Path(row['wav']['path'])
        identity = a.read(wav.parent.parent / 'voice-identity-v2.json')
        assert identity['planSha256'] == row['lock']['sha256']
        assert identity['referenceSha256'] == approved_reference['reference']
        assert identity['referenceTextSha256'] == approved_reference['referenceText']
        qa = a.read(Path(row['qa']['path']))
        assert qa['sha256'] == row['wav']['sha256']
        assert qa['expected'] == lock['narrationKo'][row['take']]
        a.pcm(wav)
        for key, directory, suffix in [('wav', 'approved-voice', '.wav'), ('qa', 'voice-qa-source', '.json')]:
            target = output / directory / f"06-{row['take']}{suffix}"
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                assert a.sha(target) == row[key]['sha256']
            else:
                shutil.copyfile(row[key]['path'], target)
                assert a.sha(target) == row[key]['sha256']
        rows.append(row)
    assert {r['take'] for r in rows} == {0, 1, 3, 4}
    a.save(output / 'reuse-remapped-proof.json', dict(
        lockSha256=LOCK_SHA, launcherSha256=a.sha(Path(__file__)),
        byteExact=True, reused=rows, onlyNewTake=2,
        note='Renamed take IDs preserve complete WAV and source-ASR bytes; no audio processing.'))
    voice.run('06', execute, LOCK)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute', action='store_true')
    prepare(parser.parse_args().execute)
