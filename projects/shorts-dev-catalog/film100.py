"""Shoot the missing mail van poses, then index all poses on the approved clock."""
import csv
import io
import json
import math
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageStat

import cue100 as cue
import lock100 as lock
import pilot100 as native
import score100
from series import D, P, Q, R, W, guard, read, reserve, sha


ROOT = Q/'100'
GATE = P/'trials/100-voice-gate.json'
HEADER = 'frame,id,view,tick,panel,pX,pY,qX,qY,rX,rY'.split(',')
# The saturation rules below refer to these exact VanLab100 / TyreLab100 methods.
SOURCE = 'eb9cb0b8fe996ada19c28114b087db27cc2e2a6c8b839424b66adf09d76fd2ec'


def check_gate(gate, job, path, timing_hash, samples):
    if (gate['n'] != 100 or gate['reviewed'] != list(range(1, 71)) or gate['holds'] != []
            or gate.get('rate', 24000) != 24000 or gate.get('timingPath', path.name) != path.name
            or gate['timing'] != timing_hash or gate['samples'] != samples
            or samples != sum(c['samples'] for c in job['cues'])
            or any(gate[k] != job[k] for k in ('voice', 'audit', 'plan', 'scoreSha'))):
        raise ValueError('Voice review does not cover this timing and all 70 lines')


def check_clock(job, rows):
    expected = [(i, t) for i in score100.VIEWS
                for t in ([30] if i in cue.HOLDS else range(61))]
    if (len(rows) != job['nativeImages'] or len(rows) != len(expected)
            or any(r != score100.pose(*key) for r, key in zip(rows, expected))):
        raise ValueError('Unity score differs from the seekable poses')
    used = set()
    shown = 0
    for c in job['cues']:
        if 'views' not in c:
            continue
        if c['count'] != len(c['views']) or c['count'] != len(c['clockFrames']):
            raise ValueError('Incomplete view clock')
        for f, (shot, local, index) in enumerate(c['views']):
            tick = cue.tick_for(c['id'], f, c['count'], c['edges'])
            if (shot != c['shot'] or local != f or c['clockFrames'][f] != tick
                    or not 0 <= index < len(rows) or expected[index] != (c['id'], tick)
                    or shot != f"D{rows[index]['view']}"):
                raise ValueError((c['id'], f, 'bad pose reference'))
            used.add(index)
            shown += 1
    if shown != job['engineFrames'] or len(used) != len(rows):
        raise ValueError('Unexpected unused or missing views')


def inputs():
    if not __debug__:
        raise RuntimeError('The catalog checks require Python assertions')
    gate_hash = sha(GATE)
    gate = read(GATE)
    path, job = cue.make()
    timing_hash = sha(path)
    voice = cue.proofpath(100, job['plan'])
    check_gate(gate, job, path, timing_hash, read(voice)['samples'])
    blind = ROOT/('blind-'+job['voice'][:20])
    audit = blind/'audit.json'
    assert sha(voice) == job['voice'] and sha(audit) == job['audit']
    assert all(sha(blind/name) == sig for name, sig in read(audit)['files'].items())
    trial = read(P/'trials/100.json')
    proof = ROOT/(lock.stem+'.json')
    assert trial['proof'] == proof.name and trial['sha256'] == sha(proof)
    assert trial['pilotSha'] == sha(ROOT/'pilot.json')
    assert read(ROOT/'pilot.json')['planSha'] == trial['lockedPlan'] == job['plan']
    assert trial['plan'] == sha(lock.draft)
    record, _ = lock.experiment()
    assert record == read(proof)
    cfg = record['inputs']
    assert cfg['source'] == SOURCE == job['nativeSource']
    assert cfg['driver'] == job['pilotRunner']
    assert all(cfg[key] == job[key] for key in ('shader', 'model', 'detail', 'motion'))
    score = W/job['score']
    assert sha(score) == job['scoreSha']
    rows = [json.loads(line) for line in score.read_bytes().splitlines()]
    check_clock(job, rows)
    assert sha(GATE) == gate_hash
    meta = dict(plan=job['plan'], timing=timing_hash, pilot=sha(proof),
                voiceGate=gate_hash, runner=sha(Path(__file__)))
    return job, rows, record, meta


def signature(row):
    """Only collapse stationary markers. Compare every other input field exactly."""
    i, tick = row['id'], row['tick']
    if i == 7:
        tick = tick*37//600  # FloorToInt(p*3.7f), four discrete probe counts
    elif i in (6, 25, 36, 39):
        # Clamp01(t*1.45), Clamp01(tick/42), Clamp01(1.5*t), Clamp01(1.75*t).
        tick = min(tick, {6: 42, 25: 42, 36: 40, 39: 35}[i])
    return json.dumps(dict(row, tick=tick), sort_keys=True, allow_nan=False)


def partition(rows, pilot, hashes):
    """Prefer the exact reviewed exposure, even when a neighbouring tick is equal."""
    exact = {}
    available = {}
    for j, row in enumerate(pilot):
        key = signature(row)
        _, first = available.setdefault(key, ('pilot', j))
        if hashes[f'{first:05}.png'] != hashes[f'{j:05}.png']:
            raise ValueError('Pilot pixels disagree for a stationary marker')
        exact[row['id'], row['tick']] = j
    missing, sources = [], []
    for row in rows:
        j = exact.get((row['id'], row['tick']))
        if j is not None:
            if row != pilot[j]:
                raise ValueError('Pilot and score disagree for the same tick')
            sources.append(('pilot', j))
            continue
        key = signature(row)
        if key not in available:
            available[key] = ('batch', len(missing))
            missing.append(row)
        sources.append(available[key])
    return missing, sources


def batch_spec(record, missing):
    body = ''.join(json.dumps(r, allow_nan=False, separators=(',', ':'))+'\n'
                   for r in missing).encode()
    cfg = dict(record['inputs'], kind='full-missing', count=len(missing), score=native.digest(body))
    key = native.digest(json.dumps(cfg, sort_keys=True).encode())[:16]
    return W/('van100-'+key), cfg, body


def capture(folder, cfg, body, meta, ticket, worker):
    """Use the existing verified editor script. Never replace a prior attempt."""
    attempt = ROOT/(folder.name+'-attempt.json')
    log = folder.with_suffix('.log')
    setup = folder.with_suffix('.txt')
    score = folder.with_suffix('.jsonl')
    if not (folder/'done.txt').exists():
        if any(p.exists() for p in (folder, log, attempt, setup, score)):
            raise FileExistsError(f'Inspect incomplete attempt and log for {folder}')
        project = R/cfg['engine']['project']
        assert not (project/'Temp/UnityLockfile').exists()
        settings = lock.folder.with_suffix('.txt').read_bytes()
        assert native.digest(settings) == cfg['settings'] and native.digest(body) == cfg['score']
        cache = json.loads(subprocess.check_output(
            ['node', 'scripts/production-storage.cjs', '--job', P.name, 'v1'], cwd=R))['unityGiCache']
        assert Path(cache).resolve().is_relative_to(D.resolve())
        assert sha(native.editor/native.file) == cfg['source'] == SOURCE
        assert sha(native.editor/'DevSpatial.shader') == cfg['shader']
        assert meta['voiceGate'] == sha(GATE)
        lock.once(attempt, cfg)
        for path, data in ((setup, settings), (score, body)):
            with path.open('xb') as f:
                f.write(data)
        cmd = [cfg['engine']['editor'], '-batchmode', '-quit', '-projectPath', str(project),
               '-executeMethod', 'Yamyam100.VanLab100.Run', '-giCustomCacheLocation', cache,
               '-logFile', str(log)]
        env = dict(os.environ, VAN100_KEY=folder.name.removeprefix('van100-'), VAN100_STAGE='full')
        print('Missing poses', cfg['count'], folder, flush=True)
        proc = subprocess.Popen(cmd, env=env, cwd=R, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            ticket.update(child=worker.identity(proc.pid))
        finally:
            rc = proc.wait()
        if rc:
            raise RuntimeError((rc, log))
    assert read(attempt) == cfg and sha(setup) == cfg['settings'] and sha(score) == cfg['score']
    assert sha(native.editor/native.file) == cfg['source'] == SOURCE
    assert sha(native.editor/'DevSpatial.shader') == cfg['shader']
    assert (folder/'done.txt').read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"


def read_trace(stream, rows):
    reader = csv.reader(stream)
    if next(reader, None) != HEADER:
        raise ValueError('Unexpected projection trace format')
    margin = 540
    panels = []
    for j, row in enumerate(rows):
        for panel in (0, 1):
            entry = next(reader, [])
            if (len(entry) != len(HEADER) or list(map(int, entry[:5])) !=
                    [j, row['id'], row['view'], row['tick'], panel]):
                raise ValueError((j, panel, 'incorrect projection'))
            for col in (5, 7, 9):
                x, y = float(entry[col]), float(entry[col+1])-panel*540
                if not math.isfinite(x) or not math.isfinite(y):
                    raise ValueError('Invalid projection')
                margin = min(margin, x, 1080-x, y, 540-y)
                if margin < 12:
                    raise ValueError((j, panel, 'marker too close to an edge'))
            panels.append(entry)
    if next(reader, None) is not None:
        raise ValueError('Extra projection')
    return panels, margin


def validate_batch(folder, cfg, rows, margin):
    if len(list(folder.glob('*.png'))) != len(rows):
        raise ValueError('Wrong batch length')
    path = ROOT/(folder.name+'-record.json')
    hashes = {}
    for j in range(len(rows)):
        frame = folder/f'{j:05}.png'
        hashes[frame.name] = sha(frame)
        if not path.exists():
            with Image.open(frame) as pic:
                if pic.format != 'PNG' or pic.size != (1080, 1080):
                    raise ValueError((frame, 'unexpected frame'))
                for panel in (0, 1):
                    sample = pic.crop((0, 540*panel, 1080, 540*(panel+1)))
                    if ImageStat.Stat(sample.convert('L')).stddev[0] < 5:
                        raise ValueError((frame, panel, 'low contrast'))
    data = dict(config=cfg, frames=hashes, trace=sha(folder/'trace.csv'), minEdge=margin)
    lock.once(path, data)
    return hashes, sha(path)


def put(path, data, expected):
    if native.digest(data) != expected:
        raise ValueError(f'Changed source for {path}')
    if not path.exists():
        with path.open('xb') as out:
            out.write(data)
    if sha(path) != expected:
        raise ValueError(f'Existing output differs at {path}')


def assemble(job, rows, record, meta, pilot, missing, sources, batch, cfg):
    traces = {}
    for origin, src, poses in [('pilot', lock.folder, pilot), ('batch', batch, missing)]:
        with (src/'trace.csv').open(encoding='utf-8-sig') as stream:
            traces[origin], margin = read_trace(stream, poses)
    fresh, logged = validate_batch(batch, cfg, missing, margin)
    assert sha(lock.folder/'trace.csv') == record['trace']
    config = dict(cfg, kind='full', score=job['scoreSha'], count=len(rows))
    key = native.digest(json.dumps([config, meta['pilot'], sources], sort_keys=True).encode())[:16]
    folder = W/('film100-'+key)
    folder.mkdir(exist_ok=True)
    origins = {'pilot': (lock.folder, pilot, record['frames']), 'batch': (batch, missing, fresh)}
    output = io.StringIO()
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(HEADER)
    hashes, same, provenance = {}, [], []
    for i, (row, (origin, j)) in enumerate(zip(rows, sources, strict=True)):
        src, poses, digests = origins[origin]
        assert signature(poses[j]) == signature(row)
        if origin == 'pilot' and poses[j] == row:
            same.append(j)
        name, source = f'{i:05}.png', f'{j:05}.png'
        hashes[name] = digests[source]
        # Independent copies keep the locked pilot safe from edits to the film.
        put(folder/name, (src/source).read_bytes(), hashes[name])
        provenance.append([origin, j, poses[j]['tick']])
        for panel in (0, 1):
            entry = traces[origin][j*2+panel].copy()
            entry[0], entry[3] = str(i), str(row['tick'])
            writer.writerow(entry)
    assert len(list(folder.glob('*.png'))) == len(rows)
    trace = output.getvalue().encode()
    _, edge = read_trace(io.StringIO(output.getvalue()), rows)
    put(folder/'trace.csv', trace, native.digest(trace))
    done = f"{cfg['engine']['version']} {len(rows)}".encode()
    assert meta['voiceGate'] == sha(GATE)
    put(folder/'done.txt', done, native.digest(done))
    proof = dict(inputs=meta, config=config, folder=folder.as_posix(), trace=native.digest(trace),
                 hashes=hashes, validatedRecord=logged, uniqueImages=len(set(hashes.values())),
                 shown=job['engineFrames'], identicalPilots=same, minEdge=edge,
                 batch=batch.as_posix(), sourceRows=provenance, visualReview=False, final=False)
    dest = ROOT/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
    lock.once(dest, proof)
    print(dest, sha(dest), len(hashes), 'shown', proof['shown'], 'exact pilots', len(same))
    return dest, proof


def run():
    if not GATE.is_file():
        raise FileNotFoundError(GATE)
    worker = guard()
    ticket = worker.SingleWorker(W/'van100-worker.json')
    ticket.acquire()
    try:
        with reserve('van100-full'):
            job, rows, record, meta = inputs()
            pilot = native.frames('pilot')
            missing, sources = partition(rows, pilot, record['frames'])
            batch, cfg, body = batch_spec(record, missing)
            capture(batch, cfg, body, meta, ticket, worker)
            return assemble(job, rows, record, meta, pilot, missing, sources, batch, cfg)
    finally:
        ticket.close()


if __name__ == '__main__':
    run()
