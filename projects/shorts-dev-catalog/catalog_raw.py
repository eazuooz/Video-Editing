"""Match original catalog takes against the blind report and listening PCM, without changing either."""
import statistics

import speech_review
import rawcheck106 as checks
from rawcheck106 import require, checked, pcm, flags, digest, RATE, RUNNER
from series import A, P, Q, R, sha


def sources():
    expected={
        'rawcheck106.py':'5ca98fea18b1f7c67ae2028519560b2a9528b4b3b3421e3714948c7475ad5522',
        'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
        'catalog_monitor.py':'90e0bb8b1cdfcadca6b2ad0fc68f2b61987ddcd4e77a3f62e4f4f00abd40ad9c',
    }
    require(__debug__ and all(sha(P/file)==h for file,h in expected.items())
            and sha(R/'qwen3-tts/review_project_narration.py')==RUNNER,'Review audio checks')


def blind(n,gate,plan,voice):
    """Match each dry take, blind transcript, acoustic flags and raw PCM."""
    sources()
    count=len(plan['lines'])
    require(n==voice['n']==plan['n'] and count==len(voice['items'])>0,'Wrong episode')
    prefix=gate['voice'][:20]
    folder=Q/str(n)/('blind-'+prefix)
    audit=checked(folder/'audit.json',gate['audit'])
    manifest=checked(P/'voice-settings'/(str(n)+'-'+prefix+'.json'),audit['settings'])
    require(manifest==dict(slug=P.name,paths=dict(script=(folder/'input.json').as_posix()),
            tts=dict(outputDir=folder.as_posix(),filenameStem='voice',tailRatioThreshold=.07,
                     tailDecayMsThreshold=70)), 'Changed blind input settings')
    require(audit['plan']==gate['plan'] and audit['voice']==gate['voice']
            and audit['model']==speech_review.model.name and audit['runner']==RUNNER
            and audit['listening'] is audit['accepted'] is False,'Wrong ASR provenance')
    files=audit['files']
    tags=[f'c{i:03}' for i in range(1,count+1)]
    require(set(files)=={'input.json','voice.asr-review.json'}|{f'asr/{s}.json' for s in tags},
            'Incomplete blind input set')
    script=checked(folder/'input.json',files['input.json'])
    report=checked(folder/'voice.asr-review.json',files['voice.asr-review.json'])
    require(script==dict(scenes=[dict(id=s,lines=['']) for s in tags])
            and report['complete'] is True and report['sceneCount']==count,'Expected a blind report')
    parts,words,issues=[],[],{}
    rows=zip(tags,voice['items'],plan['lines'],audit['items'],report['scenes'],strict=True)
    for i,(tag,take,line,review,result) in enumerate(rows,1):
        key=f'asr/{tag}.json'
        text=checked(folder/key,files[key])
        h=take['sha256']
        text_hash=digest(line['ko'].encode())
        filename=f'{n}-{i:03}-{text_hash[:18]}.wav'
        require(type(take['id']) is type(review['id']) is int
                and take['id']==line['id']==review['id']==i and take['shot']==line['shot']
                and take['file']==filename and take['textSha']==text_hash
                and type(take['samples']) is int and take['samples']>0 and take['sampleRate']==RATE
                and text['scene']==result['scene']==tag and result['expected']==''
                and result['audio_sha256']==text['audio_sha256']==review['sha256']==h
                and review['expected']==line['ko'] and review['recognized']==text['text']==result['recognized']
                and review['seconds']==take['samples']/RATE, (i,'Wrong take or transcript'))
        path=A/str(n)/filename
        parts.append(pcm(path,h,take['samples']))
        ac=result['acousticChecks']
        measured=speech_review.flags(path,text)
        match=speech_review.clean(text['text'])==speech_review.clean(line['ko'])
        require(all(review[k]==v for k,v in measured.items()) and review['normalizedMatch'] is match
                and ac['sampleRate']==RATE and round(ac['duration']*RATE)==take['samples']
                and type(review['tailOk']) is bool and review['tailOk'] is ac['endingHeuristicPassed']
                and flags(review)==review['check'],(i,'Changed blind checks'))
        if review['check']:
            issues[str(i)]=review['check']
        words.append(text)
    middle=statistics.median(v['activeMedianDb'] for v in audit['items'])
    require(all(v['relativeDb']==round(v['activeMedianDb']-middle,2) for v in audit['items'])
            and all(type(i) is int for i in audit['needsListening'])
            and audit['needsListening']==list(map(int,issues)),
            'Incomplete flagged-take review')
    return audit,words,parts,issues



def verify_copy(n,gate,voice,parts):
    folder=Q/str(n)/('monitor-'+gate['voice'][:20])
    monitor=checked(folder/'inputs.json',gate['monitor'])
    samples=voice['samples']+(len(parts)-1)*checks.GAP
    data=pcm(folder/'line-monitor.wav',gate['rawMonitor'],samples)
    checks.listening(gate,monitor,data,parts)
    return monitor
