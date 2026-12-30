"""D12 only. Build a seekable Unity input *in memory*. No staging or execution.

Use unity_source() with the unchanged Hourglass115.cs. Drop115.cs.txt is a
template: its two markers import the pinned drawing primitives and capture
loop. A guarded caller must provide DROP115_KEY and immutable drop115-KEY
.txt/.jsonl inputs under the existing v1/work root. No previous cue IDs enter
this clock, even though the old D4 also used lines 12 to 15.
"""
from hashlib import sha256
import json
import math
from pathlib import Path

import hourglass115 as lab
from score115 import ease, project


P = Path(__file__).resolve().parent
DRAFT = P / 'drafts/115-revision-20261230.json'
DRAFT_SHA = 'df1d49c3f4bb4d57876266fbb841b42b631f7cb9124f0c2467391a396f683b6f'
LAB_SHA = 'f5358e25666279d88c45d0e7ba6c156421e4e84773ab03821dc63aae322a2f6b'
CUES = (12, 13, 14, 15)
STARTS = ((4, 4), (4, 3), (4, 2), (4, 1))
KINDS = (lab.SAND, lab.WATER)


def _states(kind):
    world = lab.Hourglass((kind, pos) for pos in STARTS)
    yield STARTS
    world.open_gate()
    for _ in range(8):
        result = world.step(full=True, top_down=False, stamp=True)
        yield tuple(xy for uid, material, xy in result['after']['particles'])


STATES = {kind: tuple(_states(kind)) for kind in KINDS}


def pose(i, tick):
    """Integer editorial ticks 0..60. Movement starts only after removing the gate."""
    if type(i) is not int or i not in CUES or type(tick) is not int or not 0 <= tick <= 60:
        raise ValueError('Use D12 revision cues 12..15 with integer ticks 0..60')
    door, turn, phase = 1., 0, 0.
    if i == 12:
        door = 0.
    elif i == 13:
        door = ease(tick / 12)
        turn, remainder = divmod(max(0, min(tick-12, 45)), 9)
        phase = remainder / 9
    elif i == 14:
        index, remainder = divmod(min(tick, 48), 16)
        turn, phase = 5+index, remainder / 16
    else:
        turn = 8
    return dict(id=i, view=12, tick=tick, door=round(door, 6), turn=turn, phase=round(phase, 6))


def pilot():
    """Seek directly to motion, corner and settling boundaries for a future trial."""
    for t in (0, 12, 24, 36, 48, 60):
        yield pose(12, t)
    for t in sorted({0, 4, 8, 11, 12, 13, 60, *(12+9*j+k for j in range(5) for k in (4, 8, 9))}):
        yield pose(13, t)
    for t in sorted({0, 60, *(16*j+k for j in range(3) for k in (1, 4, 8, 12, 15, 16))}):
        yield pose(14, t)
    for t in (0, 12, 24, 36, 48, 60):
        yield pose(15, t)


def _positions(kind, turn, phase):
    # Endpoints are the actual grid steps. Drawing horizontal departures first
    # keeps a turning grain from cutting through its stationary neighbour.
    before, after = STATES[kind][turn], STATES[kind][min(turn+1, 8)]
    dx = ease(phase*2)
    dy = ease(phase if turn < 5 else phase*2-1)
    return [[x+(u-x)*dx, y+(v-y)*dy] for (x,y), (u,v) in zip(before, after, strict=True)]


def expected(row):
    """One close-up and two overview boards. All anchors are panel-local pixels."""
    if row != pose(row['id'], row['tick']):
        raise ValueError('Unexpected D12 timing')
    turn, phase, door = row['turn'], row['phase'], row['door']
    positions = {k: _positions(k, turn, phase) for k in KINDS}
    ys = [y for group in positions.values() for x,y in group]
    # Avoid cutting off the drawer while the camera follows the group.
    focus = max(3., min(7.4, (min(ys)+max(ys))/2))
    dx, z = -2.62*ease((door-.33)/.67), -1.18*ease(door/.33)

    def board(kind, detail):
        cam = (dict(yaw=9, pitch=8, focus=focus, px=695, scale=88) if detail else
               dict(yaw=0, pitch=0, focus=5, px=803 if kind==lab.WATER else 277, scale=45))
        points = positions[kind]
        cells = [x+9*y for x,y in STATES[kind][turn]]
        return dict(detail=detail, water=kind==lab.WATER, open=door==1, cells=cells,
                    floorCount=sum(c//9==9 for c in cells),
                    x=[p[0] for p in points], y=[p[1] for p in points],
                    columns=[project(cam, x, y)[0] for x,y in points],
                    rows=[project(cam, x, y)[1] for x,y in points],
                    gate=project(cam, 4, 5), drawer=project(cam, 4+dx, 5, z) if detail else [],
                    scale=cam['scale'])

    top = lab.WATER if row['id'] in (13,15) else lab.SAND
    return [board(top, True), board(lab.SAND, False), board(lab.WATER, False)]


def match(row, frame, trace):
    """Compare the native trace with the CPU simulation, never with another frame."""
    want = expected(row)
    if trace['frame']!=frame or len(trace['boards'])!=3:
        raise ValueError('Wrong D12 sample')
    for key, target in row.items():
        actual = trace['pose'][key]
        if key in ('door','phase'):
            if math.isclose(target, actual, abs_tol=.000001):
                continue
        elif target==actual:
            continue
        raise ValueError(('D12 clock', key, actual, target))
    for board, actual in zip(want, trace['boards'], strict=True):
        for key, target in board.items():
            v = actual[key]
            if isinstance(target, list) and key!='cells':
                tolerance = .0001 if key in ('x','y') else .05
                if len(v)==len(target) and all(math.isclose(a,b,abs_tol=tolerance) for a,b in zip(v,target)):
                    continue
            elif v==target:
                continue
            raise ValueError((frame, key, v, target))


def captions(row, lang='ko'):
    """One header (860px) and two column labels (395px each) for the v2 layout."""
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    top, left, right = expected(row)
    ko = lang=='ko'
    names = ('모래','물') if ko else ('Sand','Water')
    name = names[int(top['water'])]
    turn = row['turn'] + int(row['phase']>0)
    if turn==0:
        state = ('문을 여는 중' if ko else 'Opening') if row['door'] else ('같은 구멍' if ko else 'Equal openings')
        if row['door']==1:
            state = '문이 열렸어요' if ko else 'Gate open'
    elif row['turn']==8:
        state = '여덟 차례 뒤' if ko else 'After eight turns'
    else:
        state = f'{turn}번째 차례' if ko else f'Turn {turn}'
    header = f'{name} 확대   ·   {state}' if ko else f'{name} close-up   ·   {state}'
    if row['id']==15:
        labels = [f'{n}   바닥에 {b["floorCount"]}개' if ko else f'{n}   {b["floorCount"]} on floor'
                  for n,b in zip(names,(left,right),strict=True)]
    else:
        labels = ['모래 네 알','물 네 방울'] if ko else ['4 grains of sand','4 drops of water']
    return header, *labels


def unity_source():
    """Reuse the exact v1 mesh, shape, shader, drawer and output path checks.

    This builds one new class, never changes SandLab115 or its staged version.
    The render loop keeps the original create-new checks and texture handling.
    """
    src = (P/'SandLab115.cs.txt').read_bytes()
    if sha256(src).hexdigest()!=LAB_SHA:
        raise ValueError('Check the original SandLab115 renderer before adapting it')
    lab_source = src.decode('utf8').replace('\r\n','\n')
    helpers = lab_source[lab_source.index('    [Serializable] sealed class Prop'):
                         lab_source.index('    static void Board(')]
    run = lab_source[lab_source.index('    public static void Run()'):]
    run = run.replace('SAND115_KEY','DROP115_KEY').replace('/sand115-','/drop115-')
    run = run[:run.index('                    Pose115 s=')] + (
        '                    var s=ReadClock(line);\n') + run[run.index('                    RenderTexture.active=target;'):]
    run = run[:run.index('                        for(int panel=')] + (
        '                        log.WriteLine(JsonUtility.ToJson(Draw(s,frame)));\n') + run[run.index('                    } finally {'):]
    template = (P/'Drop115.cs.txt').read_text('utf8')
    if not template.endswith('// CAPTURE_LOOP\n') or template.count('// DRAW_HELPERS')!=1:
        raise ValueError('Missing D12 source marker')
    return template.replace('// DRAW_HELPERS',helpers).replace('// CAPTURE_LOOP\n',run)


def prepare():
    """Validate pinned identities and return only the in-memory trial inputs."""
    raw = DRAFT.read_bytes()
    if sha256(raw).hexdigest()!=DRAFT_SHA:
        raise ValueError('Check the current 115 revision before making trial poses')
    draft = json.loads(raw)
    selected, = (e for e in draft['experiments'] if e['shot']=='D12')
    if selected['cues']!=list(CUES) or selected['initialXY']!=list(map(list, STARTS)):
        raise ValueError('D12 inputs changed')
    for k, states in STATES.items():
        measured = [dict(turn=i, xyByParticleId=list(map(list,points)),
                         floor=sum(y==9 for x,y in points)) for i,points in enumerate(states[1:],1)]
        if measured!=selected['cpu'][k]:
            raise ValueError('D12 trace changed for '+k)
    previous = json.loads((P/'trials/115-pilot-review-v1.json').read_bytes())['evidence']
    for name in ('hourglass115.py', 'Hourglass115.cs.txt', 'score115.py'):
        if sha256((P/name).read_bytes()).hexdigest()!=previous['inputsByBasename'][name]:
            raise ValueError('Review changes to '+name)
    asset, = draft['assetSelection']['active']
    settings = Path(asset).relative_to('unity/VideoEditing').as_posix()+'\n'
    rows = list(pilot())
    return dict(source=unity_source(), settings=settings, count=len(rows),
                score=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows))
