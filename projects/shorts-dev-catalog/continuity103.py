"""Compare raw, edited and decoded 103 lines and all 54 adjacent level changes."""
import math
from pathlib import Path
import statistics
import sys

import numpy as np
import soundfile as sf

import listen103 as listen
from listen103 import COUNT, RATE, STEP, require
import mix103
from series import A, read, reserve, sha

WINDOW = 9600  # 400 ms at 24 kHz
HOP = 2400     # 100 ms


def rms(samples):
    return round(float(10*np.log10(max(1.e-12,np.mean(samples*samples)))),3)


def windows(i, raw, edited, mixed, origin):
    require(raw.ndim == edited.ndim == mixed.ndim == 1 and len(edited) == len(mixed)
            and len(raw) >= WINDOW+HOP and 0 <= origin <= len(edited)-len(raw),
            (i,'Incompatible window clocks'))
    require(all(np.isfinite(x).all() for x in
                (raw,edited[origin:origin+len(raw)],mixed[origin:origin+len(raw)])),
            (i,'Nonfinite window'))
    rows, review = [], []
    for start in range(0,len(raw)-WINDOW+1,HOP):
        s = origin+start
        rows.append(dict(sample=s, raw=rms(raw[start:start+WINDOW]),
                         edit=rms(edited[s:s+WINDOW]),mix=rms(mixed[s:s+WINDOW])))
    run = 0
    for j,row in enumerate(rows):
        others = rows[max(0,j-10):j]+rows[j+1:j+11]
        before = statistics.median(v['edit'] for v in others)
        row['difference'] = round(row['edit']-before,2)
        run = run+1 if row['difference'] <= -6 else 0
        if run >= 5:
            review.append([i,round((row['sample']-4*HOP)/RATE,3),
                           round((row['sample']+WINDOW)/RATE,3)])
    offsets = [w['raw']-w['edit'] for w in rows]
    require(max(offsets)-min(offsets) < .01, (i,'Gain changes within the take'))
    return rows, review


def join_rows(cues, records):
    prev, joins = None, []
    require(len(cues) == COUNT, 'Wrong cue count')
    for i,(c,item) in enumerate(zip(cues,records,strict=True),1):
        level = item['activeDb']
        require(c['id'] == i and item['scene'] == f'm{i:03}' and math.isfinite(level)
                and item['frames'] == [c['start'],c['start']+c['count']], (i,'Mixed record order'))
        if prev is not None:
            delta = round(level-prev,3)
            joins.append(dict(cue=i,sec=round((c['start']+c['lead'])*STEP/RATE,4),
                              db=delta,flag=abs(delta) >= 3))
        prev = level
    require(len(joins) == COUNT-1, 'Missing cue joins')
    return joins


def measure_lines():
    with reserve('levels-103'):
        e, key = listen.configure()
        monitor, pcm = listen.checked_copy(e)
        audit_file = e.qa/'mix-readback/audit.json'
        sig = sha(audit_file)
        audit = mix103.checked_audit(e,monitor,pcm)
        mixed = np.frombuffer(pcm,'<i2').astype(np.float64)/32768
        voice, rate = sf.read(e.media/'voice.wav',dtype='float64')
        require(rate == RATE and len(mixed) == len(voice) == e.timeline['frames']*STEP,
                'Changed voice or monitoring clock')
        out, review = [], []
        joins = join_rows(e.cues,audit['records'])
        for c,item in zip(e.cues,audit['records'],strict=True):
            path = A/'103'/c['file']
            require(sha(path) == c['sha256'], (c['id'],'Changed raw take'))
            original,sr = sf.read(path,dtype='float64')
            require(sr == RATE and len(original) == c['samples'], (c['id'],'Wrong take length'))
            origin = (c['start']+c['lead'])*STEP
            rows, issues = windows(c['id'],original,voice,mixed,origin)
            review.extend(issues)
            out.append(dict(id=c['id'],windows=rows,activeDb=item['activeDb']))
        result = dict(driver=sha(Path(__file__)),monitor=monitor,frameMs=400,hopMs=100,
                      voice=e.pins['voice'],rawTimeBase=rate,mix=sig,readings=out,joins=joins,
                      review=review,automatic=True,humanListening=False,validation=key,
                      voiceGate=e.pins['voiceGate'],timing=e.pins['timing'],
                      mixRecheck=audit['mixRecheck'])
        listen.unchanged(e,key)
        require(sig == sha(audit_file) and listen.checked_copy(e) == (monitor,pcm),
                'Mixed audio changed during level checks')
        f = e.qa/'continuity.json'
        e.film103.once(f,result)
        require(read(f) == result, 'Changed continuity report')
        print(sha(f),review,[j for j in joins if j['flag']])


if __name__ == '__main__':
    if len(sys.argv) != 1 or not __debug__:
        raise SystemExit('Use continuity103.py with no arguments and checks enabled')
    measure_lines()
