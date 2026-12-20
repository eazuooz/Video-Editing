"""Retake cut of 106. Reuse the original renderer, poses and saved pilot."""
import json
from pathlib import Path

import guide106 as guide
import revised106
from film106 import (GATE, ROOT, SOURCE, PILOT, native, partition, capture, assemble, check_gate,
                     check_clock, trace_rows, signature, batch_spec)
from series import P, W, guard, read, reserve, sha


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
    docs = revised106.original_documents()
    revised106.verify(gate,job)
    proof = ROOT/(guide.STEM+'.json')
    record = docs[proof]
    cfg = record['inputs']
    assert read(ROOT/'pilot.json')['planSha'] == job['plan']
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
