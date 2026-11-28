"""Read-only source/stem/encoded local levels; flags require contextual review."""
import argparse,json,math,sys
from pathlib import Path
import av,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from make_approved_voice_v2 import read,save,sha
RATE=48000

def decode(path):
    blocks=[];resampler=av.AudioResampler(format='fltp',rate=RATE)
    with av.open(str(path)) as c:
        s=c.streams.audio[0];s.thread_count=1
        for f in c.decode(s):
            blocks.extend(a.to_ndarray().mean(axis=0) for a in resampler.resample(f))
        blocks.extend(a.to_ndarray().mean(axis=0) for a in resampler.resample(None))
    return np.concatenate(blocks).astype(np.float64)

def db(x):return float(20*np.log10(max(1e-10,np.sqrt(np.mean(x*x))))) if len(x) else None

def longest(mask):
    positions=np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return int(max(positions[1::2]-positions[::2],default=0))

def main():
    p=argparse.ArgumentParser();p.add_argument('--edit',required=True,type=Path);p.add_argument('--render',required=True,type=Path);a=p.parse_args()
    plan=read(a.edit);proof=read(a.render/'render-proof.json');n=plan['episode'];root=Path(plan['voiceOutput'])
    assert proof['voiceLockSha256']==sha(Path(plan['lock']))
    mix=a.render/'captioned.mp4';assert sha(mix)==proof['captioned']['sha256']
    stem=a.render/'narration-timed.wav';encoded=decode(mix);timed=decode(stem)
    pins={str(p):sha(p) for p in [a.edit,a.render/'render-proof.json',mix,stem,Path(__file__)]};rows=[];offset=0;joins=[];prior=None
    for i,frames in enumerate(plan['voiceFrames']):
        wav=root/'approved-voice'/f'{n}-{i}.wav';qp=root/'voice-qa-source'/f'{n}-{i}.json';q=read(qp)
        assert sha(wav)==q['sha256'];pins.update({str(p):sha(p) for p in [wav,qp]})
        raw=decode(wav);start=round((offset/60+.13)*RATE);length=len(raw)
        words=[(float(w['start']),float(w['end'])) for w in q['timestamped'] if w['end']>w['start']]
        windows=[]
        for sample in range(0,max(0,length-int(.4*RATE))+1,int(.1*RATE)):
            t=sample/RATE;end=t+.4
            overlap=sum(max(0,min(end,b)-max(t,a)) for a,b in words)
            # ASR timing, never an amplitude threshold; quiet syllables remain in scope.
            if overlap<.2:continue
            a0=start+sample;a1=a0+int(.4*RATE)
            if a1>len(timed) or a1>len(encoded):raise ValueError('Audio shorter than planned speech')
            windows.append(dict(sourceStart=round(t,3),timelineStart=round(a0/RATE,3),wordOverlap=round(overlap,3),
                sourceDbfs=db(raw[sample:sample+int(.4*RATE)]),stemDbfs=db(timed[a0:a1]),encodedMixedDbfs=db(encoded[a0:a1])))
        suspects=[]
        for index,w in enumerate(windows):
            neighbors=[v['sourceDbfs'] for v in windows if .4<=abs(v['sourceStart']-w['sourceStart'])<=1.5]
            baseline=float(np.median(neighbors)) if neighbors else w['sourceDbfs']
            w['neighborMedianDbfs']=baseline;w['relativeDb']=w['sourceDbfs']-baseline
            w['stemGainDb']=w['stemDbfs']-w['sourceDbfs']
            if w['relativeDb']<=-6:suspects.append(index)
        groups=[]
        for index in suspects:
            if groups and windows[index]['sourceStart']-windows[groups[-1][-1]]['sourceStart']<=.101:groups[-1].append(index)
            else:groups.append([index])
        flags=[]
        for g in groups:
            first,last=windows[g[0]],windows[g[-1]];span=last['sourceStart']+.4-first['sourceStart']
            if span<.5-1e-6:continue
            a0=max(0,first['sourceStart']-2);b0=min(length/RATE,last['sourceStart']+2.4)
            flags.append(dict(sourceRange=[first['sourceStart'],round(last['sourceStart']+.4,3)],timelineRange=[first['timelineStart'],round(last['timelineStart']+.4,3)],durationSeconds=round(span,3),minimumRelativeDb=min(windows[k]['relativeDb'] for k in g),contextRange=[a0,b0],contextStatus='pending actual contextual listening',words=[w['text'] for w in q['timestamped'] if w['end']>a0 and w['start']<b0]))
        gains=[w['stemGainDb'] for w in windows];median=float(np.median([w['stemDbfs'] for w in windows]))
        if prior is not None:joins.append(dict(left=i-1,right=i,timeSeconds=offset/60,medianDeltaDb=median-prior,attention=abs(median-prior)>=3))
        prior=median
        rows.append(dict(take=i,sourceSha256=sha(wav),seconds=length/RATE,sourcePeakDbfs=float(20*np.log10(max(abs(raw)))),sourceFullScaleSamples=int(np.sum(abs(raw)>=.999969)),sourceLongestFullScaleMilliseconds=longest(abs(raw)>=.999969)/RATE*1000,
          floatStemPeakDbfs=float(20*np.log10(max(abs(timed[start:start+length])))),stemGainMedianDb=float(np.median(gains)),stemGainSpreadDb=max(gains)-min(gains),windows=windows,suspectedDrops=flags))
        offset+=frames
    result=dict(episode=n,sourceInputs=pins,windowSeconds=.4,stepSeconds=.1,wordTimingSelected=True,amplitudeGateUsed=False,
        adjacentBaselineSeconds=[.4,1.5],takes=rows,joins=joins,encodedMixPeakDbfs=float(20*np.log10(max(abs(encoded)))),
        sourceStemGainPreserved=all(r['stemGainSpreadDb']<.2 for r in rows),
        unresolvedDropCount=sum(len(r['suspectedDrops']) for r in rows),unresolvedJoinCount=sum(j['attention'] for j in joins),
        encodedMixContainsMusic=True,encodedMixRmsIsNotIsolatedNarration=True,actualListeningPerformed=False,
        numericalScreenOnly=True,finalEpisodeComplete=False)
    result['channelMeasurement']='Arithmetic mean of decoded channels; no +3 dB stereo-to-mono downmix boost. Prior v1 encoded mono peak is not comparable.'
    destination=a.render/'local-audio-review-v2.json'
    if destination.exists():
        old=read(destination)
        if old['sourceInputs']==pins:print('Exact local levels preserved');return
        raise FileExistsError('Existing evidence has a different identity')
    save(destination,result);print(json.dumps({k:result[k] for k in ['episode','sourceStemGainPreserved','unresolvedDropCount','unresolvedJoinCount','encodedMixPeakDbfs']}))
if __name__=='__main__':main()
