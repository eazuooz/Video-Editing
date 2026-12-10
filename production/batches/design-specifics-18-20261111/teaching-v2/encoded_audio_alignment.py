"""Measure narration timing inside the actual decoded delivery, not metadata."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ.setdefault(name,'2')
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate
from config import load,save,sha
from sequence import shared


def measure(master,work,receipt):
    qa=work/'qa';proof=qa/'encoded-audio-alignment.json'
    voice=Path(receipt['narrationLevelPreparation']['output'])
    manifest=load(work/'tts-manifest.json')
    timing_path=work/'voice'/(manifest['tts']['filenameStem']+'.timing.json')
    identity=dict(masterSha256=sha(master),voiceSha256=sha(voice),timingSha256=sha(timing_path))
    if proof.exists():
        cached=load(proof)
        if all(cached.get(k)==v for k,v in identity.items()) and cached.get('passed'):
            return cached
    arrays=[];rate=16000
    for name,path in [('encoded',master),('reference',voice)]:
        target=qa/f'alignment-{name}.wav'
        shared.ff('-threads',2,'-filter_threads',2,'-i',path,'-vn','-af','aresample=16000,asetpts=N/SR/TB',
                  '-ar',rate,'-ac',1,'-c:a','pcm_f32le','-threads',2,target)
        x,r=sf.read(target,dtype='float32');assert r==rate and x.ndim==1
        arrays.append(x)
    encoded,reference=arrays;rows=[]
    for entry in load(timing_path)['entries']:
        start=round(entry['start']*rate)
        length=min(round(6*rate),round((entry['end']-entry['start'])*rate))
        assert length>=rate
        needle=reference[start:start+length]
        expected=start+2*rate
        search_start=max(0,expected-round(.35*rate));search_end=min(len(encoded),expected+length+round(.35*rate))
        haystack=encoded[search_start:search_end]
        matches=correlate(haystack,needle,mode='valid',method='fft')
        i=int(np.argmax(matches));aligned=haystack[i:i+len(needle)]
        score=float(matches[i]/np.sqrt(np.sum(needle.astype('float64')**2)*np.sum(aligned.astype('float64')**2)))
        observed=(search_start+i)/rate;error=observed-expected/rate
        passed=abs(error)<=.04 and score>=.65
        rows.append(dict(scene=entry['scene_id'],lineIndex=entry.get('line_index'),
            referenceStartSeconds=start/rate,expectedEncodedSeconds=expected/rate,
            observedEncodedSeconds=observed,errorSeconds=error,correlation=score,
            comparisonSeconds=len(needle)/rate,passed=passed))
    result=dict(**identity,method='Decoded final PCM versus preserved balanced narration; every measured paragraph.',
        nominalBrandingSeconds=2,maximumAllowedErrorSeconds=.04,minimumCorrelation=.65,
        passed=all(row['passed']for row in rows),paragraphs=rows,humanListened=False)
    save(proof,result)
    assert result['passed'],[r for r in rows if not r['passed']]
    return result
