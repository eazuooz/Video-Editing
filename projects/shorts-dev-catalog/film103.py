"""Shoot only missing 103 sky poses after the voice review and pilot checks."""
import csv
import io
import json
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageStat

import cue103 as cue
import flight103
import lock103 as lock
import pilot103 as native
import score103
from series import D, P, Q, R, W, guard, read, reserve, sha, store

ROOT = Q/'103'
GATE = P/'trials/103-voice-gate.json'
PILOT = W/lock.STEM
# These are the exact methods whose static sections signature() recognises.
SECTION = 'cf9be9d5f421af16fb45c21f32881828fbbfd12e193d9ca657dc9f203f0d15d1'
CAMERA = '7d6a272d1403e8bc55b1ec95a5b7f9444cd86cafc85ddf29433eedd12fbdff8a'
HEADER = 'frame,id,view,tick,panel,x,y,r,g,b,expectedR,expectedG,expectedB,error'.split(',')


def check_gate(gate, job, path, timing_hash, samples):
    if (gate['n'] != 103 or gate['reviewed'] != list(range(1,56)) or gate['holds'] != []
            or gate['listened'] is not True or gate['acceptedRaw'] is not True
            or gate['rate'] != 24000 or gate['timingPath'] != path.name
            or gate['timing'] != timing_hash or gate['samples'] != samples
            or len(job['cues']) != 55 or samples != sum(c['samples'] for c in job['cues'])
            or any(gate[k] != job[k] for k in ('voice','audit','plan','scoreSha'))
            or any(gate[k] != job[k] for k in
                   ('frames','nativeImages','engineFrames','gameFrames','uniqueGameFrames') if k in gate)):
        raise ValueError('Complete the listening review for this clock and all 55 takes')


def check_clock(job, rows, limits):
    expected = [(i,t) for i in score103.VIEWS for t in cue.ticks(i)]
    if (len(rows) != job['nativeImages'] or len(rows) != len(expected)
            or any(r != score103.pose(*k) for r,k in zip(rows, expected))
            or len(job['cues']) != 55 or job['shortages']):
        raise ValueError('Changed score or incomplete timeline')
    flight = {}
    for name in cue.GAMES:
        shot = limits['shots'][name]
        flight[name] = [shot['pts'][j] for j in flight103.indices(name, shot)]
    offsets = dict.fromkeys(cue.GAMES, 0)
    shown = cursor = 0
    used = set()
    for i,c in enumerate(job['cues'], 1):
        count, shot = c['count'], c['shot']
        if (type(count) is not int or count <= 0 or c['start'] != cursor or c['id'] != i
                or c['samples']+c['silence'] != count*cue.SAMPLES
                or not 0 <= c['lead']*cue.SAMPLES <= c['silence']):
            raise ValueError((i, 'bad audio or frame placement'))
        cursor += count
        if shot in flight:
            off = offsets[shot]
            if (i not in cue.INSERTS[shot] or c['sourceOffset'] != off or count%2
                    or c['scale'] != '1/90000' or len(c['sourcePts']) != count
                    or c['sourcePts'] != flight[shot][off:off+count] or 'views' in c):
                raise ValueError((i, 'broken flight cadence'))
            offsets[shot] += count
            continue
        if (shot != f'D{score103.VIEWS.get(i)}' or 'sourcePts' in c
                or count != len(c['views']) or count != len(c['clockFrames'])):
            raise ValueError((i, 'missing or mislabeled sky frames'))
        for f,(name,local,index) in enumerate(c['views']):
            tick = cue.tick_for(i, f, count, c['edges'])
            if (name != shot or local != f or c['clockFrames'][f] != tick
                    or type(index) is not int or not 0 <= index < len(rows)
                    or expected[index] != (i,tick)):
                raise ValueError((i,f,'wrong sky exposure'))
            used.add(index)
            shown += 1
    if (cursor != job['frames'] or shown != job['engineFrames'] or len(used) != len(rows)
            or offsets != cue.TOTALS or cursor-shown != job['gameFrames'] or cursor-shown != 630
            or job['uniqueGameFrames'] != 315):
        raise ValueError('Unexpected frame coverage')


def inputs():
    if not __debug__:
        raise RuntimeError('Enable catalog source checks')
    gate_hash = sha(GATE)
    gate = read(GATE)
    path, job = cue.make()
    h = sha(path)
    voice = cue.proofpath(103, job['plan'])
    check_gate(gate, job, path, h, read(voice)['samples'])
    blind = ROOT/('blind-'+job['voice'][:20])
    audit = blind/'audit.json'
    assert sha(voice) == job['voice'] and sha(audit) == job['audit']
    assert all(sha(blind/name) == sig for name,sig in read(audit)['files'].items())
    trial = read(P/'trials/103.json')
    proof = ROOT/(lock.STEM+'.json')
    assert trial['proof'] == proof.name and trial['sha256'] == sha(proof)
    assert trial['pilotSha'] == sha(ROOT/'pilot.json')
    assert read(ROOT/'pilot.json')['planSha'] == trial['lockedPlan'] == job['plan']
    assert trial['plan'] == sha(lock.DRAFT)
    assert sha(lock.STUDY) == lock.STUDY_SHA == job['study']
    study = read(lock.STUDY)
    record, _ = lock.experiment(study)
    assert record == read(proof)
    cfg = record['inputs']
    assert cfg['unity']['SectionLab103.cs'] == SECTION and cfg['unity']['SkyLab103.cs'] == CAMERA
    assert cfg['scripts']['pilot103.py'] == job['pilotRunner']
    assert cfg['scripts']['score103.py'] == job['motion']
    assert study['guide']['driver'] == job['guide'] and study['flightDriver'] == job['flight']
    assert sha(lock.LOG) == job['fullFrameLog'] == record['contact']
    score = W/job['score']
    assert sha(score) == job['scoreSha']
    rows = [json.loads(r) for r in score.read_bytes().splitlines()]
    check_clock(job, rows, read(lock.LOG))
    assert sha(GATE) == gate_hash
    meta = dict(plan=job['plan'], timing=h, pilot=sha(proof), voiceGate=gate_hash,
                runner=sha(Path(__file__)))
    return job, rows, record, meta


def signature(row):
    """Same native draw inputs only. Reader captions are added per actual tick in editing."""
    i, t = row['id'], row['tick']
    if row != score103.pose(i,t):
        raise ValueError('Pose drift')
    v, phase = row['view'], row['phase']
    if v in (4,6,7):
        # Scatter uses stage and count. Both ascent views use only height and view.
        phase = None
    else:
        low, high = {1:(.24,.92), 2:(0,.43), 3:(0,.68), 5:(.36,.76), 8:(0,.34)}[v]
        if v == 5 and row['stage'] == 0:
            low, high = 0, .22
        phase = min(high, max(low, phase))
    return i, v, row['stage'], row['height'], row['count'], phase


def partition(rows, pilot, hashes):
    exact, available = {}, {}
    for j,row in enumerate(pilot):
        key = signature(row)
        _, first = available.setdefault(key, ('pilot',j))
        if hashes[f'{first:05}.png'] != hashes[f'{j:05}.png']:
            raise ValueError('Pilot differs within a stationary section')
        exact[row['id'],row['tick']] = j
    missing, sources = [], []
    for row in rows:
        key = signature(row)
        j = exact.get((row['id'],row['tick']))
        if j is not None:
            sources.append(('pilot',j))
            continue
        if key not in available:
            available[key] = ('batch',len(missing))
            missing.append(row)
        sources.append(available[key])
    return missing, sources


def batch_spec(record, missing):
    # The camera reads PathData as a nested "sky" field. The timeline only needs the pose.
    body = ''.join(json.dumps(score103.scene(row), allow_nan=False, separators=(',',':'))+'\n'
                   for row in missing).encode()
    cfg = dict(record['inputs'], kind='full-missing', count=len(missing), score=cue.digest(body))
    key = cue.digest(json.dumps(cfg, sort_keys=True).encode())[:16]
    return W/('sky103-'+key), cfg, body


def once(path, data):
    if not path.exists():
        store(path, data)
    if read(path) != data:
        raise ValueError('Review existing evidence '+str(path))


def put(path, data, expected):
    if cue.digest(data) != expected:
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
    assert all(sha(native.editor/name) == h for name,h in cfg['unity'].items())
    assert meta['voiceGate'] == sha(GATE) and cue.digest(body) == cfg['score']
    if not done.exists():
        if any(p.exists() for p in (folder, log, attempt, setup, score)):
            raise FileExistsError(f'Inspect incomplete sky batch {folder}')
        project = R/cfg['engine']['project']
        assert not (project/'Temp/UnityLockfile').exists()
        settings = PILOT.with_suffix('.txt').read_bytes()
        assert cue.digest(settings) == cfg['settings']
        cache = json.loads(subprocess.check_output(
            ['node','scripts/production-storage.cjs','--job',P.name,'v1'], cwd=R))['unityGiCache']
        assert Path(cache).resolve().is_relative_to(D.resolve())
        once(attempt, cfg)
        put(setup, settings, cfg['settings'])
        put(score, body, cfg['score'])
        cmd = [cfg['engine']['editor'], '-batchmode', '-quit', '-projectPath', str(project),
               '-executeMethod', 'Yamyam103.SkyLab103.Run', '-giCustomCacheLocation', cache,
               '-logFile', str(log)]
        env = dict(os.environ, SKY103_KEY=folder.name.removeprefix('sky103-'))
        print('Missing sky poses',cfg['count'],folder,flush=True)
        proc = subprocess.Popen(cmd, env=env, cwd=R, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            ticket.update(child=worker.identity(proc.pid))
        finally:
            rc = proc.wait()
        if rc:
            raise RuntimeError((rc,log))
    assert read(attempt) == cfg and sha(setup) == cfg['settings'] and sha(score) == cfg['score']
    assert all(sha(native.editor/name) == h for name,h in cfg['unity'].items())
    assert done.read_text('utf8').strip() == f"{cfg['engine']['version']} {cfg['count']}"


def probes(row):
    sky = score103.data(row['height'], row['count'])
    yield 540, 164, sky['rgbA']
    if not sky['hitB']:
        yield 540, 444, sky['rgbB']
    if row['view'] == 6:
        yield 540, 704, score103.data(2.,32)['rgbA']
    if row['view'] == 4:
        yield 909, 644, sky['rgb']


def verify_probes(row, checks):
    for (x,y,target),(u,v,actual,expected,err) in zip(probes(row),checks,strict=True):
        if ((u,v) != (x,y) or expected != target or len(actual) != 3
                or any(type(k) is not int or not 0 <= k <= 255 for k in actual)
                or err != max(abs(a-b) for a,b in zip(actual,target,strict=True)) or err > 2):
            raise ValueError((row['id'],row['tick'],x,y,'recheck sky colour and orientation'))


def validate_batch(folder, cfg, rows, lens):
    if len(list(folder.glob('*.png'))) != len(rows) or sha(folder/'lens.txt') != lens:
        raise ValueError('Wrong capture length or camera lens changed')
    path = ROOT/(folder.name+'-record.json')
    prior = read(path) if path.exists() else None
    hashes, checks = {}, []
    for j,row in enumerate(rows):
        name = f'{j:05}.png'
        frame = folder/name
        hashes[name] = sha(frame)
        if prior is None:
            values = []
            with Image.open(frame) as im:
                if im.format != 'PNG' or im.size != (1080,1080) or im.mode not in ('RGB','RGBA'):
                    raise ValueError((j,'unexpected camera output'))
                for x,y,target in probes(row):
                    actual = list(im.getpixel((x,y))[:3])
                    err = max(abs(a-b) for a,b in zip(actual,target,strict=True))
                    values.append([x,y,actual,target,err])
                for top in (0,540):
                    panel = im.crop((0,top,1080,top+540))
                    if ImageStat.Stat(panel.convert('L')).stddev[0] < 5:
                        raise ValueError((j,top,'low contrast or empty panel'))
        else:
            values = prior['checks'][j]
        verify_probes(row,values)
        checks.append(values)
    once(path, dict(config=cfg, frames=hashes, lens=lens, checks=checks))
    return hashes, checks, sha(path)


def assemble(job, rows, record, meta, pilot, missing, sources, batch, cfg):
    fresh, checks, logged = validate_batch(batch, cfg, missing, record['lens'])
    raw = ROOT/(lock.STEM+'-check.json')
    assert sha(raw) == record['report']
    pilot_checks = [p['checks'] for p in read(raw)['checks']]
    origins = {'pilot':(PILOT, pilot, record['frames'], pilot_checks),
               'batch':(batch, missing, fresh, checks)}
    config = dict(cfg, kind='full', score=job['scoreSha'], count=len(rows))
    key = cue.digest(json.dumps([config,meta['pilot'],sources],sort_keys=True).encode())[:16]
    folder = W/('film103-'+key)
    folder.mkdir(exist_ok=True)
    stream = io.StringIO()
    writer = csv.writer(stream,lineterminator='\n')
    writer.writerow(HEADER)
    hashes, same, provenance = {}, [], []
    errors = []
    for i,(row,(origin,j)) in enumerate(zip(rows,sources,strict=True)):
        src, poses, digests, tests = origins[origin]
        assert signature(poses[j]) == signature(row)
        if origin == 'pilot' and poses[j] == row:
            same.append(j)
        name, source = f'{i:05}.png', f'{j:05}.png'
        hashes[name] = digests[source]
        put(folder/name, (src/source).read_bytes(), hashes[name])
        provenance.append([origin,j,poses[j]['tick']])
        verify_probes(row,tests[j])
        for x,y,actual,target,error in tests[j]:
            errors.append(error)
            writer.writerow([i,row['id'],row['view'],row['tick'],y//540,x,y,*actual,*target,error])
    assert len(list(folder.glob('*.png'))) == len(rows)
    trace = stream.getvalue().encode()
    put(folder/'trace.csv',trace,cue.digest(trace))
    assert sha(GATE) == meta['voiceGate']
    done = f"{cfg['engine']['version']} {len(rows)}".encode()
    put(folder/'done.txt',done,cue.digest(done))
    proof = dict(inputs=meta,config=config,folder=folder.as_posix(),trace=cue.digest(trace),
                 hashes=hashes,validatedRecord=logged,uniqueImages=len(set(hashes.values())),
                 shown=job['engineFrames'],identicalPilots=same,pixelChecks=len(errors),
                 maxError=max(errors),batch=batch.as_posix(),sourceRows=provenance,
                 visualReview=False,final=False)
    dest = ROOT/('capture-'+folder.name+'-'+meta['timing'][:12]+'.json')
    once(dest,proof)
    print(dest,sha(dest),len(rows),'shown',job['engineFrames'],'exact pilots',len(same))
    return dest, proof


def run():
    if not GATE.is_file():
        raise FileNotFoundError(GATE)
    worker = guard()
    ticket = worker.SingleWorker(path=W/'sky103-worker.json')
    ticket.acquire()
    try:
        with reserve('sky103-full'):
            job, rows, record, meta = inputs()
            pilot = list(score103.pilot())
            missing, sources = partition(rows,pilot,record['frames'])
            batch, cfg, body = batch_spec(record,missing)
            capture(batch,cfg,body,meta,ticket,worker)
            return assemble(job,rows,record,meta,pilot,missing,sources,batch,cfg)
    finally:
        ticket.close()


if __name__ == '__main__':
    run()
