"""Read-only evidence binding for the first 106 raw-voice review.

verify(gate, job) checks the existing gate, monitor PCM and the unmodified cue
clock. It does not write timing, grant acceptance, run ASR, play audio or claim
that file hashes establish who listened. Re-recording changes the launch lineage.
"""
import hashlib
import json
from pathlib import Path
import statistics
import wave

import cue106
import film106
import flight106
import speech_review
from series import A, P, Q, R, W, read, sha


ROOT = Q/'106'
AUDIO = A/'106'
PLAN = P/'plans/106.json'
GATE = P/'trials/106-voice-gate.json'
SOURCE = P/'trials/106-voice-source-v1.json'
SOURCE_SHA = '58e9b1974b88a591cbc96f1c354e01a9163f8e71079d6821232704fc1e1e014a'
PROFILE = '25302104126dba09426d15b3af7dcbd9675983ea0364983c132b92efca467d74'
PROGRAMS = '8e9eaa602286fa35e74cbb046ef9c2a424b2029be2acf3f06344b16a63ce7a41'
RUNNER = '49cc78bb7ae7b0888789a1f096448c809624f81b7a2e1501c852604c7fd182ce'
CLOCK = '473a8b9f384431ed1dd868edb4c2dd86e86c4f94182af62407309d5c165fa2ea'
RATE, COUNT = 24000, 62
GAP, EXTRA, SLICE = 6000, 7200, RATE*10
FRAMES = ('frames','nativeImages','engineFrames','gameFrames','uniqueGameFrames')


def require(ok,why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(path,pin):
    data=path.read_bytes()
    require(digest(data)==pin,'Changed '+path.name)
    return json.loads(data)


def pcm(path,pin,count):
    require(sha(path)==pin,'Changed WAV '+path.name)
    with wave.open(str(path),'rb') as wav:
        require(wav.getparams()[:5]==(1,2,RATE,count,'NONE'), 'Expected mono 24 kHz PCM')
        data=wav.readframes(count)
    require(len(data)==2*count,'Truncated WAV')
    return data


def launch(gate):
    source=checked(SOURCE,SOURCE_SHA)
    programs=checked(P/'trials/remaining98-programs.json',PROGRAMS)
    for pins in (source['programs'],programs,{'cue100.py':CLOCK}):
        for name,pin in pins.items():
            require(sha(P/name)==pin,'Changed source '+name)
    require(sha(R/'qwen3-tts/review_project_narration.py')==RUNNER,'Changed blind reviewer')
    start=read(ROOT/'voice-start-1.json')
    profile=checked(AUDIO/'profile.json',PROFILE)
    require(source['n']==start['n']==106 and source['plan']==start['plan']==gate['plan']
            and start['source']==SOURCE_SHA and start['driver']==source['programs']['voice106.py']
            and start['engine']==profile['engine'],'Wrong narration launch')
    plan=checked(PLAN,source['plan'])
    voice=checked(ROOT/('voice-'+source['plan']+'.json'),gate['voice'])
    require(plan['n']==voice['n']==106 and plan['status']=='locked'
            and plan['contactStudy']==flight106.STUDY_SHA
            and voice['planSha']==gate['plan'] and voice['profile']==profile
            and all(voice[k] is False for k in ('listened','asrChecked','approved'))
            and len(plan['lines'])==len(voice['items'])==COUNT,'Wrong raw voice inputs')
    require(gate['retakes']==gate['revisions']==[] and type(gate['reused']) is int and gate['reused']==0,
            'A revised recording needs its own lineage check')
    return plan,voice


def flags(row):
    return [key for key,bad in [('words',not row['normalizedMatch']),
            ('boundary',row['overlapsOrInvalid']),('tail',not row['tailOk']),
            ('decline',row['secondMinusFirst'] < -5),('level',abs(row['relativeDb'])>5),
            ('clip',row['clip'])] if bad]


def raw(gate,plan,voice):
    """Match each dry take, blind transcript, acoustic flags and raw PCM."""
    prefix=gate['voice'][:20]
    folder=ROOT/('blind-'+prefix)
    audit=checked(folder/'audit.json',gate['audit'])
    manifest=checked(P/'voice-settings'/('106-'+prefix+'.json'),audit['settings'])
    require(manifest==dict(slug=P.name,paths=dict(script=(folder/'input.json').as_posix()),
            tts=dict(outputDir=folder.as_posix(),filenameStem='voice',tailRatioThreshold=.07,
                     tailDecayMsThreshold=70)), 'Changed blind input settings')
    require(audit['plan']==gate['plan'] and audit['voice']==gate['voice']
            and audit['model']==speech_review.model.name and audit['runner']==RUNNER
            and audit['listening'] is audit['accepted'] is False,'Wrong ASR provenance')
    files=audit['files']
    tags=[f'c{i:03}' for i in range(1,COUNT+1)]
    require(set(files)=={'input.json','voice.asr-review.json'}|{f'asr/{s}.json' for s in tags},
            'Incomplete blind input set')
    script=checked(folder/'input.json',files['input.json'])
    report=checked(folder/'voice.asr-review.json',files['voice.asr-review.json'])
    require(script==dict(scenes=[dict(id=s,lines=['']) for s in tags])
            and report['complete'] is True and report['sceneCount']==COUNT,'Expected a blind report')
    parts,words,issues=[],[],{}
    rows=zip(tags,voice['items'],plan['lines'],audit['items'],report['scenes'],strict=True)
    for i,(tag,take,line,review,result) in enumerate(rows,1):
        key=f'asr/{tag}.json'
        text=checked(folder/key,files[key])
        h=take['sha256']
        text_hash=digest(line['ko'].encode())
        filename=f'106-{i:03}-{text_hash[:18]}.wav'
        require(type(take['id']) is type(review['id']) is int
                and take['id']==line['id']==review['id']==i and take['shot']==line['shot']
                and take['file']==filename and take['textSha']==text_hash
                and type(take['samples']) is int and take['samples']>0 and take['sampleRate']==RATE
                and text['scene']==result['scene']==tag and result['expected']==''
                and result['audio_sha256']==text['audio_sha256']==review['sha256']==h
                and review['expected']==line['ko'] and review['recognized']==text['text']==result['recognized']
                and review['seconds']==take['samples']/RATE, (i,'Wrong take or transcript'))
        path=AUDIO/filename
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
            and gate['flags']==issues and flight106._exact(audit['needsListening'],list(map(int,issues))),
            'Incomplete flagged-take review')
    return audit,words,parts


def listening(gate,monitor,data,parts):
    """Independent monitor clock. SHA covers signed little-endian samples only."""
    pos=0
    segments=[]
    for i,part in enumerate(parts,1):
        require(len(part)>0 and len(part)%2==0,'Missing raw PCM')
        end=pos+len(part)//2
        segments.append(dict(id=i,start=pos,end=end))
        pos=end+GAP
    count=pos-GAP
    starts=list(range(0,count,SLICE))
    require(data==bytes(2*GAP).join(parts) and count==gate['samples']+(len(parts)-1)*GAP,
            'Wrong monitoring audio, order or 250 ms gap')
    require(monitor['plan']==gate['plan'] and monitor['voice']==gate['voice']
            and monitor['monitor']==gate['rawMonitor'] and flight106._exact(monitor['segments'],segments)
            and monitor['betweenTakes']==GAP and monitor['rate']==RATE
            and monitor['processed'] is monitor['heard'] is False,'Changed monitoring evidence')
    expected=[s//RATE for s in starts]
    require(all(type(v) in (float,int) for v in gate['listen']+monitor['starts'])
            and gate['listen']==monitor['starts']==expected,'Missing ten-second interval')
    copies=gate['listeningCopies']
    require(copies['record']==gate['monitor'] and copies['samples']==count
            and copies['slices']==[digest(data[2*s:2*(s+SLICE)]) for s in starts],
            'Listening copies do not cover the complete monitor')
    extra=set()
    for row in gate['extraListens']:
        ids=row['ids']
        require(type(ids) is list and ids and all(type(i) is int and 1<=i<=len(parts) for i in ids),
                'Unknown rechecked take')
        # 103 replay format includes the final 300 ms separator.
        block=b''.join(parts[i-1]+bytes(EXTRA*2) for i in ids)
        require(digest(block)==row['pcm'],'Different additional listening copy')
        extra.update(ids)
    pending=gate['mixRecheck']
    require(gate['additionalChecks']==sorted(extra)
            and all(type(i) is int and 1<=i<=len(parts) for i in pending+gate['additionalChecks'])
            and pending==sorted(set(pending))
            and (extra|set(map(int,gate['flags']))|set(gate['retakes']))<=set(pending),
            'Missing follow-up cues')


def timing(gate,job,plan,voice,audit,transcripts):
    # Rebuild cue106.make() in memory. Do not run a writer from validation.
    expected,poses=cue106.build(plan,voice,audit,transcripts,checked(flight106.LOG,flight106.LOG_SHA))
    score=hashlib.sha256()
    for row in poses:
        score.update((json.dumps(row,separators=(',',':'),allow_nan=False)+'\n').encode())
    h=score.hexdigest()
    expected.update(plan=gate['plan'],voice=gate['voice'],audit=gate['audit'],
                    fullFrameLog=flight106.LOG_SHA,score='score-'+h[:20]+'.jsonl',scoreSha=h,
                    implementation=sha(P/'cue106.py'),guide=sha(P/'guide106.py'),clock=CLOCK,
                    flight=sha(P/'flight106.py'),pilotRunner=sha(P/'pilot106.py'),
                    motion=sha(P/'score106.py'),study=flight106.STUDY_SHA)
    key=digest(json.dumps(expected,sort_keys=True).encode())[:12]
    path=ROOT/('timing-'+gate['voice'][:20]+'-'+key+'.json')
    require(flight106._exact(job,expected) and sha(W/expected['score'])==h
            and flight106._exact(checked(path,gate['timing']),job)
            and all(type(gate.get(k)) is int and gate[k]==job[k] for k in FRAMES),
            'Changed timing, packet map or pose clock')
    film106.check_gate(gate,job,path,sha(path),voice['samples'])


def verify(gate,job):
    """Return compact file pins only if the complete existing 106 evidence agrees."""
    require(__debug__,'Enable source checks')
    pin=sha(GATE)
    require(flight106._exact(checked(GATE,pin),gate) and gate['n']==106 and gate['holds']==[]
            and gate['listened'] is gate['acceptedRaw'] is True
            and gate['humanApproved'] is gate['mixedListening'] is False
            and all(gate.get(k,False) is False for k in
                    ('humanListening','humanReviewed','humanListened','userApproved',
                     'releaseApproved','publicUseConfirmed','uploaded'))
            and type(gate['samples']) is int and gate['samples']>0
            and flight106._exact(gate['reviewed'],list(range(1,COUNT+1)))
            and gate['rate']==RATE and type(gate['notes']) is list and gate['notes']
            and all(isinstance(s,str) and s.strip() for s in gate['notes']),
            'Expected an existing, local-only raw review of all 62 takes')
    plan,voice=launch(gate)
    audit,words,parts=raw(gate,plan,voice)
    folder=ROOT/('monitor-'+gate['voice'][:20])
    monitor=checked(folder/'inputs.json',gate['monitor'])
    data=pcm(folder/'line-monitor.wav',gate['rawMonitor'],gate['samples']+(COUNT-1)*GAP)
    listening(gate,monitor,data,parts)
    timing(gate,job,plan,voice,audit,words)
    require(sha(GATE)==pin,'Review changed during validation')
    return dict(driver=sha(Path(__file__)),source=SOURCE_SHA,voiceGate=pin,
                monitor=gate['monitor'],rawMonitor=gate['rawMonitor'],
                voice=gate['voice'],audit=gate['audit'],timing=gate['timing'])
