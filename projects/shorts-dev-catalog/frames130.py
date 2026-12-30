"""Reuse a measured Unity frame only when the entire rendered state matches.

Pilot130 renders with time=clock/60. Scene130.Draw reads view, clock, and
Measure(pose). The local stage affects only Measure and the label switch.
Consequently the two lane readings, geometry parameters, and labels must
match even when the soundtrack assigns a different local tick.
"""
from pathlib import Path

import guide130 as guide
import score130 as score
from series import D, P, Q, R, W, read, sha

PLAN = P/'plans/130.json'
PIN = '5d4c38c4778cf31b45a785a14a169344bf1fd0e7bddd38c3dbd664da98443906'
PILOT = Q/'130/tap130-bba6dcdd10239b14-check.json'
PILOT_SHA = '09cb57891a4fd70cb4084996f9d18df2b760182adf3b791a3d1678bbbff36b51'
CAPTURE = W/'tap130-bba6dcdd10239b14'


def key(row):
    if row != score.pose(row['id'], row['tick']):
        raise ValueError('Inconsistent line or clock')
    return (row['view'], row['clock'], tuple(sorted(score.expected(row).items())),
            guide.titles(row), guide.titles(row, 'en'))


def catalogue(proof):
    index = {}
    poses = score.poses()
    if proof['flags'] or len(poses) != 180 or len(proof['frames']) != len(poses):
        raise ValueError('Incomplete pilot')
    for i, (row, check) in enumerate(zip(poses, proof['checks'], strict=True)):
        state = key(row)
        if (check['frame'] != i or check['pose'] != row or check['state'] != score.expected(row)
                or check['captions'] != {'ko': list(state[3]), 'en': list(state[4])}):
            raise ValueError(f'Mismatched reading {i}')
        name = f'{i:05}.png'
        value = i, proof['frames'][name]
        first = index.setdefault(state, value)
        if value[1] != first[1]:
            raise ValueError(f'Unity image conflict at {first[0]} and {i}')
    return index


def lookup(rows, index):
    result = []
    for row in rows:
        state = key(row)
        if state not in index:
            raise ValueError(f'Unmeasured pose {row}')
        result.append(index[state])
    return result


def source():
    if sha(PLAN) != PIN or sha(PILOT) != PILOT_SHA:
        raise ValueError('Different plan or Unity review')
    proof = read(PILOT)
    trial = read(Q/'130/pilot.json')
    inputs = proof['inputs']
    if (trial['planSha'] != PIN or trial['originalPilotPlan'] != inputs['plan']
            or len(trial['experiments']) != 18 or
            any(x['capture']['sha256'] != PILOT_SHA for x in trial['experiments'].values())):
        raise ValueError('Pilot not linked to plan')
    if Path(proof['capture']) != CAPTURE or CAPTURE.resolve() != D.resolve()/'work'/CAPTURE.name:
        raise ValueError('Capture path changed')
    files = {P/'pilot130.py': inputs['driver'], P/'remote130.py': inputs['model'],
             guide.FONT: inputs['font'], CAPTURE/'trace.jsonl': proof['trace'],
             CAPTURE/'geometry.txt': proof['geometry']}
    files.update({R/k:v for k,v in inputs['assets'].items()})
    files.update({P/k:v for k,v in inputs['support'].items()})
    files.update({P/(k+'.txt'):v for k,v in inputs['unity'].items()})
    files.update({CAPTURE/k:v for k,v in proof['frames'].items()})
    for path, expected in files.items():
        if sha(path) != expected:
            raise ValueError(f'Changed input {path.name}')
    return catalogue(proof)


def resolve(rows):
    """Pairs of (captured frame number, SHA) in the order used by clock130."""
    return lookup(rows, source())


if __name__ == '__main__':
    states = source()
    rows = [score.pose(i,t) for i in score.VIEWS for t in range(61)]
    used = lookup(rows, states)
    print(len(used), 'poses', len(states), 'states', len(set(used)), 'distinct source frames')
