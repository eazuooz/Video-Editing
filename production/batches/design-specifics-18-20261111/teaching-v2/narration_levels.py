"""Balance measured narration paragraphs without changing their PCM clock."""
from pathlib import Path
import math
import numpy as np
import soundfile as sf
from config import load, save, sha


def prepare(source, timing_path, destination):
    source=Path(source);destination=Path(destination);before_hash=sha(source)
    samples, rate=sf.read(source,dtype='float32')
    assert samples.ndim==1 and np.isfinite(samples).all()
    timing=load(timing_path)
    assert timing['sample_rate']==rate
    assert abs(len(samples)/rate-timing['duration_seconds'])<.002
    output=samples.copy();window=round(rate*.05);report=[];last=0;measured=[]
    for entry in timing['entries']:
        start,end=round(entry['start']*rate),round(entry['end']*rate)
        assert last<=start<end<=len(samples)
        last=end;part=samples[start:end]
        blocks=part[:len(part)//window*window].reshape(-1,window)
        db=20*np.log10(np.maximum(np.sqrt(np.mean(blocks*blocks,axis=1)),1e-10))
        assert db.size and db.max()>-65, 'Narration paragraph is unexpectedly silent.'
        median=float(np.median(db[db>db.max()-25]))
        source_peak=float(np.max(np.abs(part)))
        measured.append((entry,start,end,median,source_peak))
    # One common target preserves relative speech loudness without clipping a
    # high-crest paragraph or applying different per-paragraph peak limiters.
    target=min(-22,min(median+20*math.log10(.85/peak)for _,_,_,median,peak in measured))
    for entry,start,end,median,source_peak in measured:
        gain=max(-12,min(12,target-median))
        output[start:end]*=10**(gain/20)
        peak=float(np.max(np.abs(output[start:end])))
        assert math.isfinite(peak) and peak<1, 'Review gain if a paragraph exceeds full scale.'
        report.append(dict(scene=entry['scene_id'],startSample=start,endSampleExclusive=end,
            sourceMedianDbfs=median,gainDb=gain,resultMedianDbfs=median+gain,resultPeak=peak))
    assert output.shape==samples.shape and sha(source)==before_hash
    destination.parent.mkdir(parents=True,exist_ok=True)
    sf.write(destination,output,rate,subtype='FLOAT')
    reread,sr=sf.read(destination,dtype='float32')
    assert sr==rate and np.array_equal(output,reread)
    receipt=dict(source=str(source),sourceSha256=before_hash,timingPath=str(timing_path),
        timingSha256=sha(timing_path),output=str(destination),outputSha256=sha(destination),
        sampleCount=len(samples),sampleRate=rate,sourcePreserved=True,
        targetMedianDbfs=target,timeStretch=False,trimmedSamples=0,insertedSamples=0,paragraphs=report,
        humanListened=False)
    save(destination.with_suffix('.json'),receipt)
    return receipt
