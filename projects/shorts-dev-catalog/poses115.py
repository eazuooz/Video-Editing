"""Noita 115. Read-only coverage of the two Unity clocks, independent of audio.

build() reads pre-lock evidence only. No capture, PNG reads, media writes or
worker. These ticks are model states, never subtitle or playback timestamps.
Use the actual pose and trace at each bound frame when calling guide_drop115.
"""
from hashlib import sha256
import json
import re

import checks115
import drop115
import prep115
import score115
from prep115 import D, P, Q, R, document, require, sha

BANKS = {'sand115': 'sand115-fa3ffe0e0414cb7a', 'drop115': 'drop115-45fe601d7739c437'}
MODELS = {'sand115': score115, 'drop115': drop115}


def score_bytes(poses):
    return ''.join(json.dumps(p, separators=(',', ':'), allow_nan=False)+'\n' for p in poses).encode()


def visual_key(row):
    """The Unity draw inputs including view and cue. Never merge cues.

    SandLab logs tick but only draws its evaluated pose. Drop115 also uses
    tick to point to the next particle or reveal sand/water result markers.
    """
    marker = None
    if row['view'] == 12:
        t = row['tick']
        marker = {12: min(4, t//12), 13: None, 14: t >= 48, 15: min(3, t//12)}[row['id']]
    return tuple(sorted((k, v) for k, v in row.items() if k != 'tick')), marker


def pilot_bank(name, expected_sha):
    """Validate the recorded pose, source, input streams and CPU trace, without reading images."""
    label = BANKS[name]
    folder = D/'work'/label
    check, digest = document(Q/(label+'-check.json'))
    require(digest == expected_sha and folder.as_posix() == check['capture'] and
            folder.resolve() == D.resolve()/'work'/label and not check['flags'], label)
    cfg = check['inputs']
    if name == 'sand115':
        require(sha(P/'hourglass115.py') == cfg['model'] and
                sha(R/'unity/VideoEditing/Assets/Editor/DevSpatial.shader') == cfg['shader'] and
                all(sha(P/k) == v for k, v in cfg['support'].items()) and
                all(sha(P/(k+'.txt')) == v for k, v in cfg['unity'].items()), 'Sand draw code changed')
    else:
        require(sha256(drop115.unity_source().encode()).hexdigest() == cfg['source'], 'Drop draw code changed')
    poses = list(MODELS[name].pilot())
    trace = folder/'trace.jsonl'
    require(sha(folder.with_suffix('.txt')) == cfg['settings'] and
            sha(folder.with_suffix('.jsonl')) == cfg['score'] == sha256(score_bytes(poses)).hexdigest()
            and sha(trace) == check['trace'], label+' streams')
    native = [json.loads(line) for line in trace.read_bytes().splitlines()]
    stride = 2 if name == 'sand115' else 1
    require(len(native) == stride*len(poses) and len(check['frames']) == len(poses), label+' rows')
    frames = []
    for i, (row, sample) in enumerate(zip(poses, check['checks'], strict=True)):
        filename = f'{i:05}.png'
        pin = check['frames'][filename]
        require(sample['frame'] == i and sample['pose'] == row and re.fullmatch('[0-9a-f]{64}', pin)
                and (folder/filename).resolve() == folder.resolve()/filename, label+' sample')
        if stride == 2:
            checks115.match(row, i, native[2*i:2*i+2])
        else:
            drop115.match(row, i, native[i])
        frames.append(dict(pose=row, pngSha=pin))
    return dict(folder=folder.as_posix(), checkSha=digest, traceSha=check['trace'], stride=stride,
                settingsSha=cfg['settings'], propSha=check['prop'], frames=frames)


def cover(name, frames, requests):
    """Assign every (lesson cue, tick) to an original PNG index or missing-score index.

    Prefer exact native samples even among identical rendered states. A repeated
    state holds the original frame, without relabelling its trace or native tick.
    """
    exact, same, missing = {}, {}, []
    for i, frame in enumerate(frames):
        row = frame['pose']
        k = (row['id'], row['tick'])
        require(k not in exact and MODELS[name].pose(*k) == row, 'Unexpected pilot clock')
        exact[k] = i
        _, other = same.setdefault(visual_key(row), ('pilot', i))
        require(frames[other]['pngSha'] == frame['pngSha'], 'Pilot PNGs disagree at same visual state')
    mapping = {}
    held = 0
    for cue, model, view in requests:
        require(str(cue) not in mapping, 'Duplicate cue')
        route = mapping[str(cue)] = []
        for tick in range(61):
            row = MODELS[name].pose(model, tick)
            require(row['view'] == view, 'Wrong pose bank or view')
            source = exact.get((model, tick))
            if source is not None:
                route.append(('pilot', source))
                continue
            key = visual_key(row)
            if key not in same:
                same[key] = ('new', len(missing))
                missing.append(row)
            if same[key][0] == 'pilot':
                held += 1
            route.append(same[key])
    raw = 61*len(mapping)
    require(len({m for _, m, _ in requests}) == len(requests) and
            {m for _, m, _ in requests} == {m for m, _ in exact},
            'Unmapped pilot samples')
    counts = dict(requests=raw, exactPilots=len(exact), pilotHolds=held, new=len(missing),
                  newHolds=raw-len(exact)-held-len(missing))
    return dict(counts=counts, route=mapping, poses=missing, scoreSha=sha256(score_bytes(missing)).hexdigest())


def plan(pre):
    """Use prep115's reviewed mapping. No assumption about cue durations or the final cut."""
    require(pre['n'] == 115 and pre['lessonSha'] == prep115.PIN and pre['metadataChecked']
            and pre['draft'] == document(prep115.LESSON)[0], 'Expected 115 revision')
    pilots = pre['pilots']
    require(list(pilots) == [s for s in prep115.ORDER if s.startswith('D')], 'Shot order')
    banks = {}
    for name, shot in [('sand115', 'D1'), ('drop115', 'D12')]:
        bank = pilot_bank(name, pilots[shot]['checkSha'])
        inputs = []
        for shot, demo in pilots.items():
            if (name == 'drop115') != (shot == 'D12'):
                continue
            a, b = demo['samplesInclusive']
            rows = bank['frames'][a:b+1]
            ids = [r['id'] for r in pre['draft']['lines'] if r['shot'] == shot]
            models = [pre['draft']['cueActions'][str(i)].get('sourceCueId', i) for i in ids]
            require(bank['checkSha'] == demo['checkSha'] and demo['cues'] == ids and
                    list(dict.fromkeys(r['pose']['id'] for r in rows)) == demo['modelIds'] == models,
                    shot+' mapping')
            inputs.extend((i, m, int(shot[1:])) for i, m in zip(ids, models, strict=True))
        bank.update(cover(name, bank['frames'], inputs))
        banks[name] = bank
    sand, drop = banks.values()
    require(sand['settingsSha'] == drop['settingsSha'] and sand['propSha'] == drop['propSha'] and
            drop['route']['14'][48] == ('pilot', 46) and drop['route']['15'][36] == ('pilot', 51),
            'Hourglass or D12 reveal changed')
    # The other build has five flattened demonstrations and no native
    # two-camera hourglass or three-board particle trace for this guide.
    sibling = prep115.catalog.SIBLING
    prior, prior_sha = document(sibling/'plans/115.json')
    record, record_sha = document(sibling/'records/115.json')
    require(prior_sha == pre['protectedSibling'][(sibling/'plans/115.json').as_posix()] and
            record_sha == pre['protectedSibling'][(sibling/'records/115.json').as_posix()] and
            prior['engineChoice']['scene'] == 'Assets/Editor/ClaudeShorts/Ep115.cs' and
            record['demoShots'] == 5, 'Inspect changed sibling evidence')
    return dict(n=115, lessonSha=prep115.PIN, banks=banks, siblingPoses=0,
                protectedSibling=pre['protectedSibling'], mediaRehashed=False, voiceTimed=False,
                finalCapture=False, localReviewOnly=True)


def build():
    return plan(prep115.build())


if __name__ == '__main__':
    print({k: v['counts'] for k, v in build()['banks'].items()})
