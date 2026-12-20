"""Blind readback of every cue in the decoded 103 mix, on the edit clock."""
import math
import os
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np

import listen103 as listen
from listen103 import COUNT, RATE, STEP, require
from series import P, R, read, reserve, sha
from speech_review import clean, model

RUNNER = R/'qwen3-tts/review_project_narration.py'
RUNNER_SHA = '49cc78bb7ae7b0888789a1f096448c809624f81b7a2e1501c852604c7fd182ce'
BLOCK = 480


def rms(values):
    return float(10*np.log10(max(1.e-10,np.mean(values.astype(np.float64)**2))))


def levels(voice, mixed, start, end):
    """Select speech-active 20 ms blocks using the isolated edited voice."""
    require(voice.ndim == mixed.ndim == 1 and len(voice) == len(mixed)
            and 0 <= start < end <= len(voice) and end-start >= BLOCK, 'Bad cue span')
    v, m = voice[start:end].astype(np.float64), mixed[start:end].astype(np.float64)
    require(np.isfinite(v).all() and np.isfinite(m).all(), 'Nonfinite audio')
    n = len(v)//BLOCK*BLOCK
    speech = v[:n].reshape(-1,BLOCK)
    combined = m[:n].reshape(-1,BLOCK)
    db = 10*np.log10(np.mean(speech**2,axis=1)+1.e-10)
    mask = db > max(-48,db.max()-25)
    require(mask.any(), 'No active voice')
    gain = float(np.sum(v*m)/np.sum(v*v))
    require(math.isfinite(gain) and gain > 0, 'Missing or inverted voice')
    residual = (m-gain*v)[:n].reshape(-1,BLOCK)
    ratio = rms(speech[mask]*gain)-rms(residual[mask])
    join = None
    if start:
        require(start >= BLOCK, 'Incomplete join')
        transition = mixed[start-BLOCK:start+BLOCK]
        require(len(transition) == 2*BLOCK, 'Incomplete join')
        join = round(float(np.max(np.abs(np.diff(transition)))),5)
    return dict(voiceOverResidual=round(ratio,3), activeDb=round(rms(combined[mask]),3),
                joinMaxStep=join, peak=round(float(np.max(np.abs(m))),5))


def paths(e):
    key = e.qa.name.removeprefix('edition-')
    require(e.qa.name == 'edition-'+key and key, 'Missing 103 edition key')
    return e.qa/'mix-readback', P/'voice-settings'/('103-final-'+key+'.json')


def blind(root, ids):
    script = dict(scenes=[dict(id=f'm{i:03}',lines=['']) for i in ids])
    manifest = dict(slug=P.name,paths=dict(script=(root/'input.json').as_posix()),
                    tts=dict(outputDir=root.as_posix(),filenameStem='mix',
                             tailRatioThreshold=.07,tailDecayMsThreshold=70))
    return script, manifest


def check_runner(e):
    raw = read(e.root/('blind-'+e.pins['voice'][:20])/'audit.json')
    require(sha(RUNNER) == raw['runner'] == RUNNER_SHA and raw['model'] == model.name
            and sha(P/'speech_review.py') == read(P/'trials/remaining98-programs.json')['speech_review.py'],
            'Review runner or model changed')


def capture_records(e, root, pcm, write):
    # Rebuild the full voice track using the original takes and per-take gains.
    speech, takes = listen.verifier.narration()
    mixed = np.frombuffer(pcm,'<i2').astype(np.float64)/32768
    require(len(mixed) == len(speech) == e.timeline['frames']*STEP, 'Edited voice length')
    listen.verifier.compare_speech(mixed,speech,takes)
    voice = speech.astype(np.float64)
    records = []
    for c,(start,end) in zip(e.cues,listen.spans(e.cues,e.timeline['frames']),strict=True):
        scene = f"m{c['id']:03}"
        path = root/'chunks'/(scene+'-scene.wav')
        packet = pcm[2*start:2*end]
        if write:
            with path.open('xb') as file, wave.open(file,'wb') as w:
                w.setparams((1,2,RATE,0,'NONE','not compressed'))
                w.writeframes(packet)
        require(listen.pcm(path,c['count']) == packet, (scene,'Wrong readback slice'))
        records.append(dict(scene=scene,audio=sha(path),frames=[c['start'],end//STEP],
                            **levels(voice,mixed,start,end)))
    return records


def recognition(record, line, summary, item):
    acoustics = summary['acousticChecks']
    require(item['audio_sha256'] == summary['audio_sha256'] == record['audio']
            and item['scene'] == summary['scene'] == record['scene'] == f"m{line['id']:03}"
            and summary['expected'] == '' and summary['recognized'] == item['text']
            and isinstance(item['words'],list) and acoustics['sampleRate'] == RATE
            and round(acoustics['duration']*RATE) == (record['frames'][1]-record['frames'][0])*STEP
            and type(acoustics['endingHeuristicPassed']) is bool,
            (line['id'],'Blind recognition changed'))
    return dict(record,text=item['text'],same=clean(line['ko']) == clean(item['text']))


def report_for(e, monitor, records):
    root, manifest = paths(e)
    script, config = blind(root,range(1,COUNT+1))
    require(read(root/'input.json') == script and read(manifest) == config, 'Non-blind ASR inputs')
    result = read(root/'mix.asr-review.json')
    require(result['complete'] is True and result['sceneCount'] == len(records) == COUNT,
            'Incomplete mixed ASR')
    files = {name:sha(root/name) for name in ('input.json','mix.asr-review.json')}
    full = []
    for line,record,summary in zip(e.plan['lines'],records,result['scenes'],strict=True):
        tag = record['scene']
        path = root/'asr'/(tag+'.json')
        require(sha(root/'chunks'/(tag+'-scene.wav')) == record['audio'], 'ASR input changed')
        full.append(recognition(record,line,summary,read(path)))
        files[path.relative_to(root).as_posix()] = sha(path)
    return dict(audio=monitor['aac'],copy=monitor['pcm'],plan=e.h,frames=e.timeline['frames'],
                files=files,method=sha(Path(__file__)),manifest=sha(manifest),runner=sha(RUNNER),
                records=full,humanListening=False,validation=sha(e.qa/'validation.json'),
                voice=e.pins['voice'],voiceGate=e.pins['voiceGate'],timing=e.pins['timing'],
                mixRecheck=read(e.GATE)['mixRecheck'])


def checked_audit(e, monitor, pcm):
    check_runner(e)
    root, _ = paths(e)
    audit = read(root/'audit.json')
    records = capture_records(e,root,pcm,False)
    require(audit == report_for(e,monitor,records), 'Mixed audio evidence changed')
    return audit


def check_mix():
    with reserve('asr'):
        e, key = listen.configure()
        monitor, pcm = listen.checked_copy(e)
        root, manifest = paths(e)
        audit = root/'audit.json'
        if audit.exists():
            checked_audit(e,monitor,pcm)
            print('Verified existing mixed ASR',sha(audit))
            return
        check_runner(e)
        if root.exists() or manifest.exists():
            raise FileExistsError('Inspect partial 103 mixed ASR before reuse')
        require(model.is_dir(), 'Local ASR model missing')
        (root/'chunks').mkdir(parents=True)
        records = capture_records(e,root,pcm,True)
        script, config = blind(root,range(1,COUNT+1))
        e.film103.once(root/'input.json',script)
        e.film103.once(manifest,config)
        require(not (root/'asr').exists() and not (root/'mix.asr-review.json').exists(),
                'Existing ASR outputs')
        listen.unchanged(e,key)
        subprocess.run([sys.executable,'-B','-u','-X','utf8',RUNNER,'--project',P.name,
                        '--manifest',manifest.relative_to(R),'--device','cuda','--model',model],
                       cwd=R,env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
        check_runner(e)
        listen.unchanged(e,key)
        require(listen.checked_copy(e) == (monitor,pcm), 'Changed listening copy')
        doc = report_for(e,monitor,records)
        for i,r in enumerate(doc['records'],1):
            if not r['same']:
                print('Review',i,r['text'])
        e.film103.once(audit,doc)
        print(len(records),'mix units',sha(audit))


if __name__ == '__main__':
    if len(sys.argv) != 1 or not __debug__:
        raise SystemExit('Use mix103.py with no arguments and checks enabled')
    check_mix()
