"""Read-only post-master transfer measurements; never a listening verdict."""
from pathlib import Path
import json
import sys
import numpy as np
import psutil

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from local_audio_review import decode,db
from collect_pc_review_v11 import read,sha,pin,save

ROOT=Path('C:/Users/1/Videos/YamyamProduction/elden-ring-development-36/pc-review-v11')
OUT=Path('D:/YamyamProduction/elden-ring-development-36-causal-v11/audio-followup-20261130')
BASELINE='2b92c492eef071667f8e32d482d3c3f1003677dd919129e5a775cc2010731e48'


def main():
    assert sha(ROOT/'manifest.json')==BASELINE
    m=read(ROOT/'manifest.json');assert m['count']==35
    OUT.mkdir(parents=True,exist_ok=True)
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    rows=[]
    for e in m['episodes']:
        target=OUT/f"{e['id']}.json"
        evidence=ROOT/e['files']['audioEvidence']['path'];assert sha(evidence)==e['files']['audioEvidence']['sha256']
        levels=read(evidence);movie=ROOT/e['files']['captioned']['path'];assert sha(movie)==e['files']['captioned']['sha256']
        stem=next(Path(p) for p in levels['sourceInputs'] if p.endswith('narration-timed.wav'))
        raw=stem.parent/'mix-unmastered.wav'
        pins=[pin(evidence),pin(movie),pin(raw)]
        if target.exists():
            result=read(target);assert result['inputs']==pins
            rows.append(dict(episode=e['id'],report=pin(target)));continue
        before=decode(raw);after=decode(movie)
        assert abs(len(before)-len(after))<=2048
        windows=[]
        for take in levels['takes']:
            for w in take['windows']:
                lo=round(w['timelineStart']*48000);hi=lo+19200
                x=before[lo:hi];y=after[lo:hi];assert len(x)==len(y)==19200
                # Elementwise sums avoid loading the host's optional BLAS DLL.
                xx=float(np.sum(x*x));yy=float(np.sum(y*y));xy=float(np.sum(x*y))
                gain=xy/xx if xx>0 else 0
                correlation=xy/np.sqrt(xx*yy) if xx>0 and yy>0 else 0
                windows.append(dict(take=take['take'],start=w['timelineStart'],end=round(w['timelineStart']+.4,3),
                    sourceRelativeDb=w['relativeDb'],transferGainDb=float(20*np.log10(max(gain,1e-12))),
                    waveformCorrelation=float(correlation),preMasterDbfs=db(x),encodedDbfs=db(y)))
        candidates=[]
        for take in levels['takes']:
            own=[x for x in windows if x['take']==take['take']]
            for w in own:
                neighbors=[v['transferGainDb'] for v in own if .4<=abs(v['start']-w['start'])<=1.5 and v['waveformCorrelation']>=.95]
                w['neighborGainMedianDb']=float(np.median(neighbors)) if neighbors else w['transferGainDb']
                w['relativeTransferDb']=w['transferGainDb']-w['neighborGainMedianDb']
            flagged=[x for x in own if x['waveformCorrelation']>=.95 and x['relativeTransferDb']<=-3]
            groups=[]
            for x in flagged:
                if groups and x['start']-groups[-1][-1]['start']<=.101:groups[-1].append(x)
                else:groups.append([x])
            for group in groups:
                if group[-1]['end']-group[0]['start']>=.5-1e-6:
                    candidates.append(dict(take=take['take'],start=group[0]['start'],end=group[-1]['end'],
                        minimumRelativeGainDb=min(x['relativeTransferDb'] for x in group),
                        verdict='technical candidate only; listening is unavailable'))
        result=dict(episode=e['id'],captionedSha256=e['files']['captioned']['sha256'],inputs=pins,
            method='Least-squares whole-mix gain from pre-master float PCM to final decoded audio, on the existing 400ms/100ms ASR-word-overlap windows. Includes limiter and codec; not an isolated final narration measurement.',
            threshold='At least3dB relative transfer reduction for0.5s, waveform correlation>=0.95; diagnostic candidate, not an automatic repair or perceptual pass.',
            sourceDropCandidates=levels['unresolvedDropCount'],priorJoinCandidates=levels['unresolvedJoinCount'],
            sourceToStemConstantGain=levels['sourceStemGainPreserved'],postMasterCandidates=candidates,
            lowCorrelationWindows=sum(x['waveformCorrelation']<.95 for x in windows),windowCount=len(windows),windows=windows,
            actualListeningPerformed=False,humanApproval=False,mediaChanged=False,
            limitation='Audio tool output was not available to this model. Neither a player launch nor numerical/ASR inspection is recorded as listening.')
        save(target,result);rows.append(dict(episode=e['id'],report=pin(target)))
        print(e['id'],len(candidates),'post-master candidates',flush=True)
    summary=dict(baselineManifest=dict(path=str(ROOT/'manifest.json'),sha256=BASELINE),reports=rows,
                 episodes=35,sourceDropCandidates=sum(read(x['report']['path'])['sourceDropCandidates'] for x in rows),
                 postMasterCandidates=sum(len(read(x['report']['path'])['postMasterCandidates']) for x in rows),
                 actualListeningPerformed=False,humanApproval=False,mediaChanged=False)
    save(HERE/'audit-summary.json',summary);print(json.dumps({k:v for k,v in summary.items() if k not in ['reports','baselineManifest']}),flush=True)


if __name__=='__main__':main()
