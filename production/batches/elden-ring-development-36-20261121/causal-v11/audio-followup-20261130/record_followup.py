"""Record the technical-only audio follow-up without changing media or approvals."""
from pathlib import Path
import hashlib
import json

REPO = Path('D:/Github/VideoEditing')
V = REPO / 'production/batches/elden-ring-development-36-20261121/causal-v11'
A = V / 'audio-followup-20261130'
KEY = 'audioFollowup20261130'
DECODER = json.JSONDecoder()


def pin(path):
    return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def object_start(text, keys):
    start = 0
    for wanted in keys:
        i = start
        while text[i].isspace(): i += 1
        assert text[i] == '{'
        i += 1
        while True:
            while text[i].isspace(): i += 1
            key, i = DECODER.raw_decode(text, i)
            while text[i].isspace(): i += 1
            assert text[i] == ':'
            i += 1
            while text[i].isspace(): i += 1
            if key == wanted:
                start = i
                break
            _, i = DECODER.raw_decode(text, i)
            while text[i].isspace(): i += 1
            assert text[i] == ',', wanted
            i += 1
    while text[start].isspace(): start += 1
    assert text[start] == '{'
    return start


def add_owned_key(path, keys, value):
    before = path.read_bytes()
    text = before.decode('utf8')
    old = json.loads(text)
    target = old
    for key in keys: target = target[key]
    assert KEY not in target, 'Already recorded; inspect instead of repeating.'
    start = object_start(text, keys)
    newline = '\r\n' if '\r\n' in text else '\n'
    indent = ' ' * (2 * (len(keys) + 1))
    entry = json.dumps({KEY: value}, ensure_ascii=False, indent=2)[2:-2]
    entry = newline.join(indent + line[2:] for line in entry.splitlines())
    after = text[:start+1] + newline + entry + ',' + text[start+1:]
    parsed = json.loads(after)
    dst = parsed
    for key in keys: dst = dst[key]
    assert dst.pop(KEY) == value and parsed == old
    assert path.read_bytes() == before
    path.write_bytes(after.encode('utf8'))


def main():
    collection = json.loads((A/'collection.json').read_bytes())
    for key in ('page', 'manifest', 'audit'):
        item = collection[key]
        assert pin(Path(item['path']))['sha256'] == item['sha256']
    validation = V/'review-notes-20261129/review-code-validation.json'
    check = json.loads(validation.read_bytes())
    assert check['episodes'] == 35 and check['hashesChecked'] == 636
    status = dict(
        dateKst='2026-11-30', state='technical-audit-collected-direct-listening-unavailable',
        episodes=35, sourceCandidateRanges=324, postMasterCandidateRanges=7,
        actualListeningPerformed=False, perceptualFaultConfirmed=False,
        userRequestFullyCompleted=False, mediaChanged=False, humanApproval=False,
        collection=pin(A/'collection.json'), validation=pin(validation),
        pcReview=collection['page'], manifest=collection['manifest'],
        limitation='Audio tool explicitly returned unsupported audio input in this session. Numerical tests and ASR are not perceptual listening.',
        decision='Preserve all current media and existing listening holds. Seven limiter-transfer candidates are diagnostic marks, not confirmed audible defects.',
    )
    (A/'status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    add_owned_key(V/'checkpoint.json', [], status)
    add_owned_key(REPO/'shared/publishing/video-worklist.json',
                  ['eldenRingDevelopment36_20261121', 'causalRevisionV11'], status)
    path = REPO/'docs/VIDEO_WORKLIST.md'
    before = path.read_bytes()
    assert b'ELDEN-AUDIO-FOLLOWUP-20261130-START' not in before
    note = ('\n<!-- ELDEN-AUDIO-FOLLOWUP-20261130-START -->\n'
            '- 2026-11-30 Elden Ring v11 audio follow-up: all 35 current review entries received an additional read-only pre/post-mastering transfer audit. Seven limiter-transfer candidates are marked with seek controls in the same PC review. This is not an audible-fault finding or a listening pass. Direct audio input is unsupported in this session; actual listening and the requested perceptual correction remain incomplete. Media, voice identities, previous listening holds and human approvals are unchanged. Evidence: `production/batches/elden-ring-development-36-20261121/causal-v11/audio-followup-20261130/status.json`.\n'
            '<!-- ELDEN-AUDIO-FOLLOWUP-20261130-END -->\n')
    path.write_bytes(before + note.encode('utf8'))
    print(json.dumps(dict(recorded=True, mediaChanged=False, actualListeningPerformed=False)))


if __name__ == '__main__': main()
