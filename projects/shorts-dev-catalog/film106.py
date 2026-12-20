"""Episode 106. Bind every 60 Hz demonstration frame to a measured native pose.

Only run() starts a guarded job. The frozen two-view pilot and editor assets
are read-only. A new batch contains just the missing native draw states.
"""
import csv
import io
import json
import math
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageStat

import flight106
import guide106 as guide
import pilot106 as native
import score106 as score
from pilot106 import digest, require
from series import D, P, Q, R, W, guard, read, reserve, sha, store

ROOT = Q/'106'
GATE = P/'trials/106-voice-gate.json'
PILOT = W/guide.STEM
# signature() is specific to this exact C# implementation.
SOURCE = 'e37a6991950939865d46980fde01284dbb894dbf900c7a72163f217e1988b17f'
INSERTS = {i: name for name,ids in flight106.INSERTS.items() for i in ids}
SAMPLES = 24000//score.FPS


def check_gate(gate, job, path, timing_hash, samples):
    if (gate['n'] != 106 or gate['reviewed'] != list(range(1,63)) or gate['holds'] != []
            or gate['listened'] is not True or gate['acceptedRaw'] is not True
            or gate['rate'] != 24000 or gate['timingPath'] != path.name
            or gate['timing'] != timing_hash or gate['samples'] != samples
            or len(job['cues']) != 62 or samples != sum(c['samples'] for c in job['cues'])
            or any(gate[k] != job[k] for k in ('voice','audit','plan','scoreSha'))
            or any(gate[k] != job[k] for k in
                   ('frames','nativeImages','engineFrames','gameFrames','uniqueGameFrames') if k in gate)):
        raise ValueError('Complete the listening review for this clock and all 62 takes')


def check_clock(job, rows):
    """One score row for every local demonstration tick, including both endpoints."""
    if (job['shortages'] or len(job['cues']) != 62 or len(rows) != job['nativeImages']
            or job['frames'] > 10800):
        raise ValueError('Incomplete 106 timeline')
    flight106.validate(job['cues'])
    shown = cursor = 0
    for i,c in enumerate(job['cues'], 1):
        count, shot = c['count'], c['shot']
        if (any(type(c[k]) is not int for k in ('id','start','count','lead','samples','silence'))
                or c['id'] != i or count < 1 or c['start'] != cursor or c['samples'] <= 0
                or c['samples']+c['silence'] != count*SAMPLES or not 0 <= c['lead']*SAMPLES <= c['silence']):
            raise ValueError((i, 'bad audio or frame placement'))
        cursor += count
        if i in INSERTS:
            if shot != INSERTS[i] or 'views' in c or 'clockFrames' in c:
                raise ValueError((i, 'wrong game insert'))
            continue
        if (shot != f'D{score.VIEWS[i]}' or 'sourcePts' in c or count < 2
                or c['clockFrames'] != list(range(count))
                or c['views'] != [[shot,j,shown+j] for j in range(count)]
                or shown+count > len(rows)):
            raise ValueError((i,'missing or reordered demonstration ticks'))
        for j in range(count):
            row = rows[shown+j]
            if row != score.pose(i,j,count-1):
                raise ValueError((i,j,'pose drift on the actual cue clock'))
            guide.layout(row)
        shown += count
    if (cursor != job['frames'] or shown != job['engineFrames'] or shown != len(rows)
            or cursor-shown != job['gameFrames'] or cursor-shown != sum(flight106.TOTALS.values())
            or cursor-shown != job['uniqueGameFrames']):
        raise ValueError('Unexpected frame coverage')


def inputs():
    if not __debug__:
        raise RuntimeError('Enable catalog source checks')
    gate_hash = sha(GATE)
    gate = read(GATE)
    import cue106 as cue
    import lock106 as lock
    from narrate import proofpath
    path, job = cue.make()
    h = sha(path)
    assert path.parent == ROOT and read(path) == job
    voice = proofpath(106, job['plan'])
    recorded = read(voice)
    check_gate(gate, job, path, h, recorded['samples'])
    for c,item in zip(job['cues'], recorded['items'], strict=True):
        assert all(c[k] == item[k] for k in ('id','samples','file','sha256'))
    blind = ROOT/('blind-'+job['voice'][:20])
    audit = blind/'audit.json'
    assert sha(voice) == job['voice'] and sha(audit) == job['audit']
    assert all(sha(blind/name) == sig for name,sig in read(audit)['files'].items())
    docs = lock.documents()
    assert all(sha(file) == lock.digest(value) for file,value in docs.items())
    proof = ROOT/(guide.STEM+'.json')
    record = docs[proof]
    cfg = record['inputs']
    assert docs[ROOT/'pilot.json']['planSha'] == job['plan']
    assert record['report'] == guide.CHECK_SHA == sha(guide.REVIEW)
    assert cfg['source'] == SOURCE and cfg['motion'] == job['motion']
    assert cfg['driver'] == job['pilotRunner'] and job['guide'] == sha(P/'guide106.py')
    assert sha(P/'cue106.py') == job['implementation']
    assert sha(P/'flight106.py') == job['flight'] and sha(P/'cue100.py') == job['clock']
    assert sha(lock.STUDY) == lock.STUDY_SHA == job['study'] == record['contactStudy']
    detail = read(lock.STUDY)['frameReview']
    log = ROOT/detail['path']
    assert sha(log) == detail['sha256'] == job['fullFrameLog']
    assert job['score'] == 'score-'+job['scoreSha'][:20]+'.jsonl'
    score_file = W/job['score']
    assert sha(score_file) == job['scoreSha']
    rows = [json.loads(line) for line in score_file.read_bytes().splitlines()]
    check_clock(job, rows)
    assert sha(GATE) == gate_hash
    meta = dict(plan=job['plan'], timing=h, pilot=sha(proof), voiceGate=gate_hash,
                runner=sha(Path(__file__)))
    return job, rows, record, meta


def signature(row):
    """All native draw inputs, irrespective of the narration clock or reader labels.

    RecoveryLab106 uses id only for the command table, score bars and drop
    arrow. The travelling light is hidden on unmeasured posts and clipped
    to five centimetres on active ones. The computed camera packet is kept.
    """
    s = native.scene(row)
    for key in ('tick','seconds','lastTick','u','stage','eye','aim','ortho','reward','cost'):
        del s[key]
    i, view = s.pop('id'), s.pop('view')
    # Motion names never enter Walkers. Its body, joints, foot lights and
    # previous silhouette are already explicit in the native packet.
    del s['motion']
    marks = s.pop('marks')
    if s['mode']:
        s['history'] = view == 13
    else:
        s['colours'] = marks & (score.LEFT|score.RIGHT) if view == 2 else score.LEFT|score.RIGHT
        s['level'] = view == 1 or bool(marks & score.LEVEL)
        s['heightLine'] = bool(marks & score.HEIGHT)
    s['table'] = view == 3 and i >= 12
    s['bars'] = view == 5 and i >= 20
    if not s['bars']:
        del s['qNext'], s['qNew'], s['qTarget']
    elif i == 20:
        del s['qNext']
    else:
        del s['qTarget']
    if i != 36 or s['drop'] <= .1:
        del s['drop']
    if view not in (9,10):
        del s['lookupL'], s['lookupR']
    if not (marks & score.COMMAND or s['table']):
        del s['commandL'], s['commandR']
    sensors = s.pop('sensor')
    for field in ('scanL','scanR'):
        s[field] = [max(5.,pos) if on > 0 else None
                    for pos,on in zip(s[field], sensors, strict=True)]
    return json.dumps(s, sort_keys=True, separators=(',',':'), allow_nan=False)


def partition(rows, pilot, hashes):
    available, exact = {}, {}
    if len(hashes) != len(pilot):
        raise ValueError('Incomplete pilot')
    for j,row in enumerate(pilot):
        key = signature(row)
        _, first = available.setdefault(key, ('pilot',j))
        if hashes[f'{first:05}.png'] != hashes[f'{j:05}.png']:
            raise ValueError('Identical native inputs produced different pilot images')
        exact[row['id'],row['tick'],row['lastTick']] = j
    missing, sources = [], []
    for row in rows:
        # Equal local tick numbers at different durations do not imply equal scenes.
        key = signature(row)
        j = exact.get((row['id'],row['tick'],row['lastTick']))
        if j is not None:
            sources.append(('pilot',j))
        else:
            if key not in available:
                available[key] = ('batch',len(missing))
                missing.append(row)
            sources.append(available[key])
    return missing, sources


def batch_spec(record, missing):
    body = ''.join(json.dumps(native.scene(r), allow_nan=False, separators=(',',':'))+'\n'
                   for r in missing).encode()
    cfg = dict(record['inputs'], kind='full-missing', count=len(missing), score=digest(body))
    key = digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    return W/('recovery106-'+key), cfg, body


def check_editor(cfg):
    native.active()
    require(cfg['source'] == SOURCE == sha(native.editor/native.file) == digest(native.stage_source())
            and cfg['shader'] == native.SHADER == sha(native.editor/'DevSpatial.shader')
            and all(sha(R/k) == v for k,v in cfg['assets'].items()), 'Changed 106 editor inputs')


def once(path, data):
    if not path.exists():
        store(path, data)
    if read(path) != data:
        raise ValueError('Review existing evidence '+str(path))


def put(path, data, expected):
    if digest(data) != expected:
        raise ValueError('Source changed for '+str(path))
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    if sha(path) != expected:
        raise ValueError('Existing output differs at '+str(path))


def capture(folder, cfg, body, meta, ticket, worker):
    attempt = ROOT/(folder.name+'-attempt.json')
    setup, score, log = [folder.with_suffix(k) for k in ('.txt','.jsonl','.log')]
    done = folder/'done.txt'
    assert cfg['count'] and folder.name == 'recovery106-'+digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    check_editor(cfg)
    assert meta['voiceGate'] == sha(GATE) and digest(body) == cfg['score']
    if not done.exists():
        if any(p.exists() for p in (folder, log, attempt, setup, score)):
            raise FileExistsError(f'Inspect incomplete recovery batch {folder}')
        project = R/cfg['engine']['project']
        assert not (project/'Temp/UnityLockfile').exists()
        settings = PILOT.with_suffix('.txt').read_bytes()
        assert digest(settings) == cfg['settings']
        cache = json.loads(subprocess.check_output(
            ['node','scripts/production-storage.cjs','--job',P.name,'v1'], cwd=R))['unityGiCache']
        assert Path(cache).resolve().is_relative_to(D.resolve())
        once(attempt, cfg)
        put(setup, settings, cfg['settings'])
        put(score, body, cfg['score'])
        cmd = [cfg['engine']['editor'], '-batchmode', '-quit', '-projectPath', str(project),
               '-executeMethod', 'Yamyam106.RecoveryLab106.Run', '-giCustomCacheLocation', cache,
               '-logFile', str(log)]
        env = dict(os.environ, RECOVERY106_KEY=folder.name.removeprefix('recovery106-'))
        print('Missing 106 poses',cfg['count'],folder,flush=True)
        proc = subprocess.Popen(cmd, env=env, cwd=R, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            ticket.update(child=worker.identity(proc.pid))
        finally:
            rc = proc.wait()
        if rc:
            raise RuntimeError((rc,log))
    assert read(attempt) == cfg and sha(setup) == cfg['settings'] and sha(score) == cfg['score']
    check_editor(cfg)
    assert done.read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"


def trace_rows(folder, rows):
    raw = (folder/'trace.csv').read_bytes()
    text = raw.decode('utf-8-sig')
    margin = native.check_trace(io.StringIO(text), rows)
    table = list(csv.reader(io.StringIO(text)))[1:]
    return digest(raw), margin, table


def validate_batch(folder, cfg, rows, mesh):
    if cfg['count'] != len(rows) or len(list(folder.glob('*.png'))) != len(rows):
        raise ValueError('Incomplete recovery batch')
    if sha(folder/'mesh.csv') != mesh:
        raise ValueError('Cargo mesh changed')
    trace, margin, table = trace_rows(folder, rows)
    path = ROOT/(folder.name+'-record.json')
    prior = read(path) if path.exists() else None
    hashes, checks = {}, []
    for i in range(len(rows)):
        name = f'{i:05}.png'
        frame = folder/name
        hashes[name] = sha(frame)
        if prior is None:
            with Image.open(frame) as image:
                require(image.format == 'PNG' and image.size == (1080,1080)
                        and image.mode == 'RGB', (i,'unexpected native format'))
                values = [ImageStat.Stat(image.crop((0,y,1080,y+540)).convert('L')).stddev[0]
                          for y in (0,540)]
        else:
            if hashes[name] != prior['frames'][name]:
                raise ValueError((i,'changed native image'))
            values = prior['contrast'][i]
        require(len(values) == 2 and all(math.isfinite(x) and x >= 5 for x in values),
                (i,'low contrast or empty panel'))
        checks.append(values)
    once(path, dict(config=cfg, frames=hashes, trace=trace, minEdge=margin,
                    contrast=checks, assetReport=mesh))
    return hashes, table, sha(path)


def timeline_trace(rows, sources, origins):
    """Keep Unity's measured coordinates. Only the timeline indices are reassigned."""
    stream = io.StringIO()
    writer = csv.writer(stream,lineterminator='\n')
    writer.writerow(native.HEADER)
    for i,(row,(origin,j)) in enumerate(zip(rows,sources,strict=True)):
        poses, table = origins[origin]
        if type(j) is not int or not 0 <= j < len(poses) or signature(poses[j]) != signature(row):
            raise ValueError((i, 'mismatched draw state'))
        for panel in (0,1):
            sample = table[2*j+panel]
            if len(sample) != len(native.HEADER) or list(map(int,sample[:5])) != [
                    j, poses[j]['id'], poses[j]['view'], poses[j]['tick'], panel]:
                raise ValueError((i, 'mismatched source projection'))
            writer.writerow([i,row['id'],row['view'],row['tick'],panel,*sample[5:]])
    stream.seek(0)
    return stream.getvalue().encode(), native.check_trace(stream, rows)


def assemble(job, rows, record, meta, pilot, missing, sources, batch, cfg):
    require(sha(guide.REVIEW) == record['report'] == guide.CHECK_SHA, 'Changed recovery pilot')
    review = read(guide.REVIEW)
    old, margin, table = trace_rows(PILOT, pilot)
    require(old == review['trace'] and margin == review['minEdge']
            and sha(PILOT/'mesh.csv') == review['assetReport'], 'Changed pilot measurements')
    if missing:
        fresh, new_table, logged = validate_batch(batch,cfg,missing,review['assetReport'])
    else:
        fresh, new_table, logged = {}, [], None
    origins = {'pilot':(pilot,table), 'batch':(missing,new_table)}
    trace, edge = timeline_trace(rows,sources,origins)
    paths = {'pilot':(PILOT,record['frames']), 'batch':(batch,fresh)}
    config = dict(cfg, kind='full', score=job['scoreSha'], count=len(rows), guide=job['guide'])
    key = digest(json.dumps([config,meta['pilot'],sources],sort_keys=True).encode())[:16]
    folder = W/('film106-'+key)
    require(folder.resolve().parent == W.resolve(), 'Keep 106 on the guarded volume')
    folder.mkdir(exist_ok=True)
    hashes, same, provenance = {}, [], []
    created = {}
    for i,(row,(origin,j)) in enumerate(zip(rows,sources,strict=True)):
        pose = origins[origin][0][j]
        if origin == 'pilot' and pose == row:
            same.append(j)
        src, digests = paths[origin]
        name, source = f'{i:05}.png', f'{j:05}.png'
        sig = hashes[name] = digests[source]
        dest = folder/name
        # Link duplicates only to new, verified files created in this run's
        # immutable work folder. Never link to an editor or pilot original.
        if dest.exists():
            require(sha(dest) == sig, ('Preserve existing frame', name))
        elif sig in created:
            os.link(created[sig],dest)
            require(sha(dest) == sig, ('Unexpected duplicate', name))
        else:
            put(dest,(src/source).read_bytes(),sig)
            created[sig] = dest
        provenance.append([origin,j,pose['tick']])
    assert len(list(folder.glob('*.png'))) == len(rows)
    put(folder/'trace.csv',trace,digest(trace))
    assert sha(GATE) == meta['voiceGate']
    done = f"{cfg['engine']['version']} {len(rows)}".encode()
    put(folder/'done.txt',done,digest(done))
    proof = dict(inputs=meta, config=config, folder=folder.as_posix(), trace=digest(trace),
                 hashes=hashes, validatedRecord=logged, uniqueImages=len(set(hashes.values())),
                 shown=job['engineFrames'], identicalPilots=same, minEdge=edge,
                 projectionChecks=6*len(rows), assetReport=review['assetReport'],
                 batch=batch.as_posix() if missing else None, sourceRows=provenance,
                 visualReview=False, final=False)
    dest = ROOT/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
    once(dest,proof)
    print(dest,sha(dest),len(rows),'new',len(missing),'unique',proof['uniqueImages'])
    return dest, proof


def run():
    if not GATE.is_file():
        raise FileNotFoundError(GATE)
    worker = guard()
    ticket = worker.SingleWorker(path=W/'recovery106-worker.json')
    ticket.acquire()
    try:
        with reserve('recovery106-full'):
            job, rows, record, meta = inputs()
            pilot = native.frames('pilot')
            missing, sources = partition(rows,pilot,record['frames'])
            batch, cfg, body = batch_spec(record,missing)
            if missing:
                capture(batch,cfg,body,meta,ticket,worker)
            return assemble(job,rows,record,meta,pilot,missing,sources,batch,cfg)
    finally:
        ticket.close()


if __name__ == '__main__':
    run()
