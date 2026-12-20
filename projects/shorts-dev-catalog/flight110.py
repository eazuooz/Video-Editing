"""Read-only clocks for the 110 attic. No edits, audio access, staging or approvals.

packets() and poses() enumerate candidates, not a timed movie. The edit supplies
the display frame of each native tick, after aligning the actual narration.
reviewed() is the only entry for consuming a saved timeline. It checks the
existing full listening record, not whether a new listener has heard the audio.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

from flight106 import word_edges
import pilot110_v2 as attic
from series import P, Q, read, sha


FPS, SCALE, STEP, RATE = 60, 15360, 256, 24000
SAMPLES = RATE // FPS
ROOT = Q / '110'
STUDY = P / 'trials/110-observation-v1.json'
STUDY_SHA = '3ac410c8f3eaedd861b29dc556e04545f23bfbbb826bbf6168cdffe3ed617098'
LOG = ROOT / 'contact-ccac53581f35edb7/frames.json'
LOG_SHA = '1b019ceb781d76278ebfb1c632ca0cf6463cf617a483496dc40465d748dd1486'
GATE = P / 'trials/110-voice-gate.json'
GAMES = ('G1', 'G2')
INSERTS = {'G1': (1, 2), 'G2': (30, 31, 32)}
TOTALS = {'G1': 204, 'G2': 360}
VIEWS = attic.v1.VIEWS
MOVING = frozenset(attic.v1.MOVING)
HOLDS = frozenset(VIEWS) - MOVING
LINES = {**{i: name for name, ids in INSERTS.items() for i in ids},
         **{i: f'D{v}' for i, v in VIEWS.items()}}
NATIVE_SHA = 'd4d2c4bbc56e5bd9f54cc724f32844b4170e2716148d77af0c37194adf6c1150'


def require(ok, why):
    if not ok:
        raise ValueError(why)


def _same(a, b):
    # JSON records must distinguish true, 1 and 1.0 on the picture clock.
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True, allow_nan=False)


def _pinned(path, pin):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == pin, ('Changed record', path.name))
    return json.loads(raw)


def _records():
    study, log = _pinned(STUDY, STUDY_SHA), _pinned(LOG, LOG_SHA)
    evidence = study['frameReview']
    require(ROOT / evidence['path'] == LOG and evidence['sha256'] == LOG_SHA
            and study['n'] == log['n'] == 110 and study['draft'] == log['plan']
            and all(log[k] == study[k] for k in ('source', 'clip', 'evidence'))
            and all(log[k] == evidence[k] for k in ('method', 'survey', 'rate'))
            and (log['scale'], log['step'], log['rate']) == (SCALE, STEP, FPS)
            and evidence['count'] == sum(TOTALS.values()) and log['sourceAudio'] is False
            and log['decoded'] and log['guardFrames'] == 6, 'Changed silent source')
    return evidence['shots'], log


def _window(name, shot, observed, excluded):
    first, stop = observed['first'], observed['stop']
    pts = shot['pts']
    require((shot['firstFrame'], shot['endExclusive']) == (first, stop)
            and stop - first == TOTALS[name] and shot['shot'] == name
            and tuple(shot['cues']) == INSERTS[name] and shot['viewport'] == observed['crop']
            and (observed['beginPts'], observed['endPts']) == (first * STEP, stop * STEP)
            and _same(pts, list(range(first * STEP, stop * STEP, STEP)))
            and all(pts[x['index']] == x['pts'] for x in observed['anchors'])
            and all(stop + 6 <= lo or first - 6 >= hi for lo, hi in (e['frames'] for e in excluded))
            and [s['pts'] for s in shot['context']] == [
                i * STEP for i in (*range(first - 6, first), *range(stop, stop + 6))],
            (name, 'Changed 60 Hz source window or guard frames'))
    return pts


def packets():
    """Every original timestamp once, in the two independent candidate windows."""
    observed, log = _records()
    result = {k: _window(k, log['shots'][k], observed[k], log['excluded']) for k in GAMES}
    require(result['G1'][-1] + 13 * STEP <= result['G2'][0], 'Overlapping context')
    return result


def timeline_clips(name, take, limits):
    """Validate a future locked one-cut take without guessing the split between lines."""
    observations, log = _records()
    require(name in GAMES and _same(limits, log), 'Unknown or altered game clock')
    shot = log['shots'][name]
    pts = _window(name, shot, observations[name], log['excluded'])
    cut, = take['cuts']
    require(take['clip'] == log['clip'] and take['sha256'] == log['source']
            and take['sourceAudio'] is False and take['confirmed'] is True
            and take['localScopeChecked'] is True and take['frames'] == len(pts)
            and (take['start'], take['end']) == (shot['start'], shot['end'])
            and cut['window'] == name and _same(cut['pts'], pts)
            and _same(cut['viewport'], shot['viewport'])
            and _same(cut['anchors'], observations[name]['anchors']), (name, 'Changed game take'))
    return pts


def ticks(i):
    require(type(i) is int and i in VIEWS, 'Expected an attic line')
    return range(61) if i in MOVING else (30,)


def poses():
    """One existing V2 pose per (line, tick), independent of speech duration."""
    rows = [attic.pose(i, t) for i in VIEWS for t in ticks(i)]
    data = ''.join(json.dumps(r, separators=(',', ':'), allow_nan=False) + '\n' for r in rows)
    require(sha256(data.encode()).hexdigest() == NATIVE_SHA, 'Revisit the native pose sequence')
    return rows


def clock_frames(i, count, changes=()):
    """changes[t-1] is the first local display frame for tick t (1..60).

    The caller supplies all 60 boundaries for a moving line. A long vowel,
    pause or final inspection can hold the current pose for extra frames.
    No theoretical narration rate, curve fitting or synthetic native frames.
    """
    native = ticks(i)
    require(type(count) is int and 0 < count <= 10800, 'Invalid cue length')
    edges = [0, *changes, count]
    require(len(edges) == len(native) + 1 and all(type(t) is int for t in edges)
            and all(a < b for a, b in zip(edges, edges[1:])),
            (i, 'Supply one ordered boundary for every native transition'))
    return [tick for tick, a, b in zip(native, edges[:-1], edges[1:], strict=True)
            for _ in range(b - a)]


def events():
    """Measure the changes on the CPU model. No visual pass is inferred."""
    ray = attic.ref.view_ray(attic.ref.pixel_uv(539, 539))

    def transitions(i, probe):
        out = []
        for t in ticks(i):
            value = probe(attic.pose(i, t))
            if not out or out[-1][1] != value:
                out.append([t, value])
        return out

    def bits(s):
        return attic.along(ray, s['dust'], s['board'], 6.)[0]

    return dict(insertBits=transitions(25, bits), removeBits=transitions(56, bits),
                windowVisible=transitions(37, lambda s: attic.ref.mask_pixels(s['yaw']) > 0),
                rows=transitions(52, lambda s: s['rows']))


def check_clock(job):
    """Structural validation only. Never upgrades a candidate into a reviewed edit."""
    clips = packets()
    offsets = dict.fromkeys(GAMES, 0)
    cursor = native = shown = 0
    require(len(job['cues']) == 59 and not job['shortages'] and job['fullFrameLog'] == LOG_SHA
            and job['scoreSha'] == NATIVE_SHA, 'Incomplete native or source clock')
    for i, cue in enumerate(job['cues'], 1):
        name, count, lead = LINES[i], cue['count'], cue['lead']
        require(all(type(cue[k]) is int for k in ('id','count','start','lead','samples','silence'))
                and cue['id'] == i and cue['shot'] == name and cue['start'] == cursor
                and 0 < count <= 10800 - cursor and cue['samples'] > 0
                and count * SAMPLES == cue['samples'] + cue['silence']
                and 0 <= lead * SAMPLES <= cue['silence'] and not cue.get('crossfade', 0)
                and cue.get('sourceAudio', False) is False, (i, 'Wrong placement or mixed source'))
        cursor += count
        if name in clips:
            off = offsets[name]
            require(type(cue['sourceOffset']) is int and cue['sourceOffset'] == off
                    and cue['scale'] == '1/15360' and off + count <= TOTALS[name]
                    and _same(cue['sourcePts'], clips[name][off:off + count])
                    and 'views' not in cue and 'clockFrames' not in cue, (i, 'Broken game cadence'))
            offsets[name] += count
            continue
        clock = cue['clockFrames']
        require('sourcePts' not in cue and 'sourceOffset' not in cue and len(clock) == count
                and all(type(t) is int for t in clock) and clock == sorted(clock)
                and list(dict.fromkeys(clock)) == list(ticks(i)), (i, 'Missing or reversed pose'))
        lookup = {t: native + j for j, t in enumerate(ticks(i))}
        require(_same(cue['views'], [[name,j,lookup[t]] for j,t in enumerate(clock)]),
                (i, 'Display points to a different pose'))
        native += len(lookup)
        shown += count
    require(offsets == TOTALS and native == job['nativeImages'] == len(poses())
            and shown == job['engineFrames'] and cursor == job['frames']
            and cursor - shown == job['gameFrames'] == job['uniqueGameFrames'] == 564,
            'Incomplete timeline coverage')


def _listening(gate, job, monitor, voice):
    require(gate['n'] == voice['n'] == 110 and gate['listened'] is True
            and gate['acceptedRaw'] is True and gate['holds'] == []
            and _same(gate['reviewed'], list(range(1,60)))
            and gate['rate'] == monitor['rate'] == RATE and monitor['processed'] is False
            and gate['samples'] == voice['samples'] == sum(c['samples'] for c in job['cues'])
            and all(gate[k] == job[k] for k in ('voice','plan','audit','scoreSha'))
            and all(gate[k] == job[k] for k in ('frames','engineFrames','nativeImages','gameFrames',
                                                    'uniqueGameFrames') if k in gate)
            and gate['voice'] == monitor['voice'] and gate['plan'] == monitor['plan'] == voice['planSha']
            and gate['rawMonitor'] == monitor['monitor'] and gate['listen'] == monitor['starts'],
            'Require the exact monitored narration and all 59 reviewed takes')
    end = 0
    for i, (segment, item, cue) in enumerate(zip(monitor['segments'], voice['items'], job['cues'],
                                                strict=True), 1):
        require(segment['id'] == item['id'] == cue['id'] == i and item['sampleRate'] == RATE
                and segment['start'] == (end + monitor['betweenTakes'] if i > 1 else 0)
                and segment['end'] == segment['start'] + item['samples']
                and all(item[k] == cue[k] for k in ('file','samples','sha256','shot')),
                (i, 'Wrong take in listening reel'))
        end = segment['end']
    starts = gate['listen']
    require(len(voice['items']) == 59 and monitor['betweenTakes'] >= 0 and starts and starts[0] == 0
            and all(0 < b-a <= 10 for a,b in zip(starts, starts[1:]))
            and starts[-1]*RATE < end <= (starts[-1]+10)*RATE, 'Incomplete listening coverage')


def reviewed():
    """Validate existing JSON receipts only. A later capture must also verify PCM and pilot media."""
    gate = read(GATE)
    for k in ('plan','voice','audit','monitor','rawMonitor','timing','scoreSha'):
        require(re.fullmatch('[0-9a-f]{64}', gate[k]), 'Bad listening receipt')
    suffix = gate['voice'][:20]
    require(re.fullmatch('timing-' + suffix + '-[0-9a-f]{12}[.]json', gate['timingPath'])
            and Path(gate['timingPath']).name == gate['timingPath'], 'Unknown timing filename')
    job = _pinned(ROOT / gate['timingPath'], gate['timing'])
    key = sha256(json.dumps(job, sort_keys=True, allow_nan=False).encode()).hexdigest()[:12]
    require(gate['timingPath'] == f'timing-{suffix}-{key}.json'
            and job['score'] == 'score-' + NATIVE_SHA[:20] + '.jsonl', 'Changed timing or score key')
    check_clock(job)
    plan = _pinned(P / 'plans/110.json', gate['plan'])
    voice = _pinned(ROOT / ('voice-' + gate['plan'] + '.json'), gate['voice'])
    monitor = _pinned(ROOT / ('monitor-' + suffix) / 'inputs.json', gate['monitor'])
    blind = ROOT / ('blind-' + suffix)
    audit = _pinned(blind / 'audit.json', gate['audit'])
    _listening(gate, job, monitor, voice)
    limits = _pinned(LOG, LOG_SHA)
    require(plan['n'] == 110 and plan['status'] == 'locked' and plan['clip'] == limits['clip']
            and audit['plan'] == gate['plan']
            and audit['voice'] == gate['voice'] and set(plan['gameShots']) == set(GAMES)
            and job['flight'] == sha(Path(__file__)), 'Wrong script, source or blind audit')
    for name in GAMES:
        timeline_clips(name, plan['gameShots'][name], limits)
    for i, (line, item, check, c) in enumerate(zip(plan['lines'], voice['items'], audit['items'],
                                                   job['cues'], strict=True), 1):
        key = f'asr/c{i:03}.json'
        raw = _pinned(blind / key, audit['files'][key])
        edges, _ = word_edges(raw, c['samples'], c['lead'])
        require(line['id'] == check['id'] == i and line['shot'] == c['shot']
                and check['expected'] == line['ko'] and sha256(line['ko'].encode()).hexdigest() == item['textSha']
                and check['sha256'] == raw['audio_sha256'] == c['sha256'] and raw['scene'] == f'c{i:03}'
                and all(c['edges'][k] == v for k,v in edges.items())
                and edges['release'] <= c['count'], (i, 'Changed take, utterance or word timing'))
        if i in MOVING:
            clock = c['clockFrames']
            require(clock.index(1) < edges['release'] and clock.index(60) >= edges['start'],
                    (i, 'Movement falls entirely outside the spoken phrase'))
    require(gate == read(GATE), 'Listening receipt changed during validation')
    return job


def report():
    return dict(candidateOnly=True, sourceAudio=False, framesSha=LOG_SHA,
                gameFrames={name:len(pts) for name,pts in packets().items()},
                nativePoses=len(poses()), holdLines=sorted(HOLDS), movingLines=sorted(MOVING),
                events=events())


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
