"""Validate the archived 106 plan and all changed and unchanged speech before rendering."""
from pathlib import Path

import match106
import narrate
import flight106
from rawcheck106 import checked, GATE, COUNT, RATE, GAP, pcm, listening, timing

import pickup106 as pickup
import rawcheck106 as raw
from series import A, P, Q, read, sha

ROOT=Q/'106'
SOURCE_SHA=raw.SOURCE_SHA
require=raw.require


def original_documents():
    import lock106
    docs=lock106.documents()
    bridge=ROOT/'pilot.json'
    trial=P/'trials/106.json'
    saved={bridge:ROOT/'bridge-voice-1.json',trial:ROOT/'trial-voice-1.json',raw.PLAN:pickup.OLD}
    for path,data in docs.items():
        require(sha(saved.get(path,path))==lock106.digest(data),'Check original pilot and plan')
    require(sha(saved[trial])==pickup.TRIAL and sha(pickup.OLD)==pickup.PLAN,'Wrong original lock')
    return docs


def revised_plan():
    spec=read(pickup.LISTEN)
    edit=read(pickup.EDIT)
    old=raw.checked(pickup.OLD,pickup.PLAN)
    require(edit==dict(spec,firstListening=sha(pickup.LISTEN))
            and spec['test']==sha(P/'test_pickup106.py') and spec['driver']==sha(P/'pickup106.py')
            and spec['plan']==spec['priorPlan']==pickup.PLAN
            and spec['acceptedRaw'] is spec['humanApproved'] is False and spec['listened'] is True
            and all(sha(P/name)==h for name,h in pickup.PINS.items()), 'Changed original review')
    h=spec['newPlan']
    require(raw.checked(raw.PLAN,h)==pickup.proposal(old,spec['lines']),'Unexpected script edit')
    ids=list(map(int,spec['lines']))
    rev=read(ROOT/'pickup-voice-1.json')
    require(rev['priorPlan']==pickup.PLAN and rev['ids']==ids and rev['firstVoice']==spec['voice']
            and rev['audit']==spec['audit'] and rev['listened']['monitor']==spec['monitor'],
            'Changed pickup history')
    pilot=ROOT/'pilot.json'
    require(read(pilot)==dict(read(ROOT/'bridge-voice-1.json'),planSha=h,revision=rev)
            and read(P/'trials/106.json')==dict(raw.checked(ROOT/'trial-voice-1.json',pickup.TRIAL),
                         lockedPlan=h,pilotSha=sha(pilot),revision=rev),'Changed pilot or trial')
    return h

def reuse(old,new,ids,prior,audit):
    unchanged={}
    for i,(a,b) in enumerate(zip(old,new,strict=True),1):
        require(a['id']==b['id']==i and a['shot']==b['shot'],'Take or shot moved')
        if i in ids:
            require(a['textSha']!=b['textSha'] and a['sha256']!=b['sha256'],'Retake missing')
        else:
            name=f'c{i:03}'
            file='asr/'+name+'.json'
            require(a==b and prior['files'][file]==audit['files'][file],'Changed carried take or ASR')
            unchanged[name]=prior['files'][file]
    return unchanged


def launch(gate):
    require(revised_plan()==gate['plan'] and pickup.first.sources(SOURCE_SHA)==pickup.PLAN,
            'Wrong original or current scope')
    spec=read(pickup.LISTEN)
    original=checked(match106.AUDITION,match106.SHA)
    require(spec['audition']==match106.SHA and all(spec[k]==v for k,v in original.items()),
            'First listening changed')
    old=checked(pickup.OLD,pickup.PLAN)
    original_voice=checked(narrate.proofpath(106,pickup.PLAN),spec['voice'])
    prior,_,parts=raw.raw(spec,old,original_voice)
    folder=ROOT/('monitor-'+spec['voice'][:20])
    mon=checked(folder/'inputs.json',spec['monitor'])
    data=pcm(folder/'line-monitor.wav',spec['rawMonitor'],spec['samples']+61*GAP)
    match106.compare(spec,mon,data)
    listening(spec,mon,data,parts)
    ids=list(map(int,spec['lines']))
    rec=read(pickup.START)
    require(rec['ids']==ids==gate['retakes'] and gate['reused']==62-len(ids)
            and gate['revisions']==[sha(pickup.EDIT)] and rec['source']==spec['driver']
            and rec['input']==sha(pickup.LISTEN),'Wrong pickup set')
    plan=read(raw.PLAN)
    voice=checked(narrate.proofpath(106,gate['plan']),gate['voice'])
    require(voice==narrate.verify(106,gate['plan']) and voice['samples']==gate['samples']
            and voice['profile']==original_voice['profile']==pickup.first.profile()
            and len(voice['items'])==62 and all(voice[k] is False for k in ('approved','asrChecked','listened')),
            'Wrong voice, profile or approval')
    folder=ROOT/('blind-'+gate['voice'][:20])
    audit=checked(folder/'audit.json',gate['audit'])
    unchanged=reuse(original_voice['items'],voice['items'],ids,prior,audit)
    path=folder/'reuse.json'
    require(read(path)==dict(firstBlind=spec['audit'],plan=gate['plan'],voice=gate['voice'],
                            unchanged=unchanged,newIds=ids)
            and read(pickup.DONE)==dict(plan=gate['plan'],voice=gate['voice'],retakes=ids,
                         reused=len(unchanged),original=spec['voice'],reuse=sha(path),
                         edit=sha(pickup.EDIT),acceptedRaw=False,humanApproved=False),
            'Wrong recognition provenance')
    return plan,voice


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
    audit,words,parts=raw.raw(gate,plan,voice)
    folder=ROOT/('monitor-'+gate['voice'][:20])
    monitor=checked(folder/'inputs.json',gate['monitor'])
    data=pcm(folder/'line-monitor.wav',gate['rawMonitor'],gate['samples']+(COUNT-1)*GAP)
    listening(gate,monitor,data,parts)
    timing(gate,job,plan,voice,audit,words)
    require(sha(GATE)==pin,'Review changed during validation')
    return dict(driver=sha(Path(__file__)),source=SOURCE_SHA,voiceGate=pin,
                monitor=gate['monitor'],rawMonitor=gate['rawMonitor'],
                voice=gate['voice'],audit=gate['audit'],timing=gate['timing'])
