"""118 D8/D9. Keep the desk pilot and original speech anchors unchanged.

Only the guide text may wait for a later word on the same completed pose.
No arguments to inspect the proposal. --pilot DIGEST writes a new QA set.
"""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import guide_inset118 as base
from scene_windows import digest, require
from series import D, P, read, sha


SOURCE = P/'guide_inset118.py'
REVIEW = P/'trials/118-inset-pilot-review-v1.json'
PRIOR = base.binding.Q/'inset118-3f8b2cf0cd2a33be/proof.json'
DRIVER = P/'guide_inset118_v2.py'
PINS = {
    SOURCE:'5f89ee64df1e0a633895983aeb5e80a76dc2e0ba2fe44b672a8d00e3eac1e473',
    REVIEW:'8ca5c659b764dc0f6689197daa66dc856202c710e0d1322317b0e5d6da054b60',
    PRIOR:'3ac7c4a7eabdb218a0f3124adef0a8892b83527ab295de096e4d0de87996c3e0',
}
PREDICATE = {32:'놓치니까',35:'살아나요'}
RESULT = {
    36:('5점 × 6바이트 = 30바이트','5 points × 6 bytes = 30 bytes'),
    38:('1초 · 60점 · 120 → 360바이트','1 s · 60 points · 120 → 360 bytes'),
}


def marks(cue):
    """Ordered whole-word display events, not additional camera keyframes."""
    first = base.marks(cue)
    if cue not in PREDICATE:
        return first
    words = base._lines()[cue]['ko'].rstrip(',.?').split()
    (noun,tick), = first
    verb = PREDICATE[cue]
    require(tick==60 and words.count(noun)==words.count(verb)==1
            and words.index(noun)<words.index(verb),'Review the locked sentence')
    return first+((verb,tick),)


def labels(cue,tick,arrived=(),lang='ko'):
    expected = tuple(w for w,_ in marks(cue))
    require(isinstance(arrived,(tuple,list)) and tuple(arrived)==expected[:len(arrived)],
            'Expected complete words in the current cue, in order')
    row = base.labels(cue,tick,arrived[:1],lang)
    if not row['reached']:
        return row
    if len(arrived)<len(expected):
        # The noun may identify the target. Do not announce the outcome yet.
        row.update(reached=False,caption=base.labels(cue,tick,(),lang)['caption'])
    elif cue in RESULT:
        row['caption'] = RESULT[cue][int(lang=='en')]
    return row


def samples(rows):
    # The last contact sheet probes the nearest pre-result moment. For the two
    # delayed verdicts a word has arrived, but the predicate is still absent.
    out = []
    for serial,arrived in base.samples(rows):
        cue = rows[serial]['id']
        if cue in PREDICATE and rows[serial]['tick']==60:
            words = tuple(w for w,_ in marks(cue))
            arrived = words if arrived else words[:1]
        out.append((serial,arrived))
    return out


def sources():
    require(__debug__ and Path(base.__file__).resolve()==SOURCE and Path(__file__).resolve()==DRIVER
            and all(base.binding.local(p,D if p==PRIOR else P)==p and not p.is_symlink()
                    and sha(p)==pin for p,pin in PINS.items()),'Review prior guide or binding evidence')


def proposal():
    sources()
    info = base.proposal()
    prior = read(PRIOR)
    require(base.binding.local(base.binding.PLAN,P).is_file()
            and sha(base.binding.PLAN)==info['plan'] and prior['inputs']==info
            and read(REVIEW)['evidence']['proofSha']==PINS[PRIOR],'Old pilot or plan changed')
    for pair in RESULT.values():
        for line in pair:
            base._box(line,1016)
    return dict(info,sources={**info['sources'],DRIVER.name:sha(DRIVER)},
                priorPilot=PINS[PRIOR],review=PINS[REVIEW],
                displayGates={str(i):[list(e) for e in marks(i)] for i in range(31,40)},
                preResultSheet='04: 95 and 108 have the noun only. Word is not the verdict. See words.reached.')


def _private():
    # Keep the first pilot's module untouched. Reuse the same per-cell proof,
    # original trace checks, reservation, ownership checks and exclusive writer.
    sources()
    spec = spec_from_file_location('_guide118_predicates',SOURCE)
    driver = module_from_spec(spec)
    spec.loader.exec_module(driver)
    driver.labels,driver.samples,driver.proposal = labels,samples,proposal
    return driver


_driver = _private()
panel = _driver.panel
pilot = _driver.pilot


if __name__=='__main__':
    if len(sys.argv)==1:
        print('Corrected guide proposal',digest(proposal()))
    elif len(sys.argv)==3 and sys.argv[1]=='--pilot':
        print(*pilot(sys.argv[2]))
    else:
        raise SystemExit('Preview, then --pilot DIGEST')
