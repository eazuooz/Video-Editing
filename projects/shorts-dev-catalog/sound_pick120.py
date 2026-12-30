"""Tetris Effect #120. Text-only selection and edition checks for the catalog mix.

The assembly owns the resource lease. Only mix() and verify() access media.
A listening note may select a subset of the six new takes, never cue fragments.
"""
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import re

import clock120 as clock
from clock130 import RATE, digest, frame, require
from game120 import PLAN, binding
from heard130 import encode
import revised_sound as prior
from revised_sound import (CREDIT, CREDITS, LICENSE, M, MUSIC, audio_hash,
                           check_credits, pilot_ranges)
from series import D, P, R, W, guard, read, sha
import voice120 as voice


FIRST = 'trials/120-raw-listen-v1.json'
RECEIPT = 'trials/120-selected-listen-v1.json'
ORIGINAL, HOME = clock.BASE, binding.HOME
CUES, PICKS = clock.LINES, clock.PICKUPS
TOOLS = {
    **prior.TOOLS, **clock.SOURCES,
    'clock120.py':'402d33a2b691d020db6e5518e0abc87533799e901360f2a42463820a07fd2aa8',
    'sound119.py':'6ba8e9e7368d77101eb1de41eb0efb4c0f61592218fde678d482c22bcb7e8ccd',
    'revised_sound.py':'40b3e7a84bdcac18cc18c0b65284ab8ed466cd99fbb2ad9801fe624ba69204e9',
    'revised_voice.py':'e75cce4acd50e54a0412b4a0f80b85f2666b41f5e0a4b6bc2eccdb65bb2b3a21',
    'revised_readback.py':'459ca232a00545088671eb593c3bca93f2dba3ed83a51eb941794b628751fea0',
    'resume_voice120.py':'bf59f2a885be4f76b8fc581b2c564a870ae35f6b6d28d63b0e0f5b61625ecb6b',
}


def _policy():
    require(__debug__ and PLAN==clock.PLAN and all(sha(binding.local(P/name,P))==pin
            for name,pin in TOOLS.items()) and sha(voice.VOX/'voice.json')==voice.base.PROFILE
            and sha(voice.VOX/'channel_voice.py')==voice.base.DRIVER,
            'Changed Tetris Effect voice, timing or mix source')
    prior._policy()


def _proof(path,pin):
    return clock.game._read(binding.local(path,P if path.is_relative_to(P) else D),pin)


def _inventory(root,result,report_pin):
    """Check the blind input, transcript identity and ending flag for every recorded take."""
    rows = {item['id']:item for item in result['items']}
    blind = root/'asr'
    report = _proof(blind/'voice.asr-review.json',report_pin)
    require(report['complete'] is True and report['sceneCount']==len(rows)
            and all(result[k] is False for k in ('independentAsr','cueTimes','listened','approved'))
            and _proof(blind/'input.json',result['scriptSha'])==
            dict(scenes=[dict(id=k,lines=['']) for k in rows]),'Incomplete or prompted ASR')
    checks = {}
    for (k,item),scene in zip(rows.items(),report['scenes'],strict=True):
        data = binding.local(blind/'asr'/(k+'.json'),D).read_bytes()
        raw = json.loads(data)
        tail = scene['acousticChecks']['endingHeuristicPassed']
        require(item['file']==f'native/{k}.wav' and item['asrFile']==f'asr/chunks/{k}-scene.wav'
                and item['samples']==2*item['asrSamples']>0 and k==raw['scene']==scene['scene']
                and raw['audio_sha256']==scene['audio_sha256']==item['asrSha']
                and scene['expected']=='' and raw['words'] and raw['text']==scene['recognized']
                and type(tail) is bool,'Different blind recording '+k)
        checks[k] = digest(data),tail
    return rows,checks,result


def _manifest(root,mode,pin):
    path = P/'voice-settings'/f'120-{mode}-{pin[:20]}.json'
    signature = sha(binding.local(path,P))
    require(_proof(path,signature)==dict(slug=P.name,paths=dict(script=(root/'asr/input.json').as_posix()),
            tts=dict(outputDir=(root/'asr').as_posix(),filenameStem='voice',
                     tailRatioThreshold=.07,tailDecayMsThreshold=70)), 'Wrong ASR manifest')
    return signature


def _first(note):
    first = _proof(P/FIRST,TOOLS[FIRST])
    require(note['firstListen']==TOOLS[FIRST] and first['pickups']==PICKS and first['n']==120
            and first['voice']==clock.ORIGINAL and first['acceptedRaw'] is first['humanApproved'] is False
            and first['localReviewOnly'] is True and len(first['comments'])==19 and first['joins']==18
            and all(note[k]==first[k] for k in ('n','voice','audit','job'))
            and list(HOME.glob('vox-*'))==[ORIGINAL], 'Changed original listening study')
    source,request,_ = clock._record(ORIGINAL,first['voice'],clock.IDS)
    voice.validate(request,_proof(binding.PLAN,PLAN))
    channel = request['channel']
    audit = _proof(ORIGINAL/'asr/audit.json',first['audit'])
    job = _proof(ORIGINAL/'asr/job.json',first['job'])
    require(ORIGINAL.name=='vox-'+source['fingerprint'][:16]
            and [channel[k] for k in ('profile','driver','reference','referenceText')]==
                [voice.base.PROFILE,voice.base.DRIVER,voice.base.REF,voice.base.WORDS]
            and request['adapter']==TOOLS['voice120.py'] and audit['driver']==TOOLS['readback120.py']
            and audit['plan']==PLAN and audit['voice']==first['voice'] and audit['jobSha']==first['job']
            and all(job[k]==audit[k] for k in ('n','plan','voice','driver','runner','model','python'))
            and job['manifestSha']==_manifest(ORIGINAL,'vox',first['voice'])
            and first['channelReview']==source['needsReview'] and len(audit['joins'])==18,
            'Wrong original profile or ASR job')
    rows,checks,_ = _inventory(ORIGINAL,source,audit['reportSha'])
    require([r['id'] for r in audit['items']]==clock.IDS and
            all(r['clip']==0 and checks[r['id']]==(r['asrSha'],r['tailOk']) for r in audit['items'])
            and note['firstSourceSHA']=={k:value[0] for k,value in checks.items()},
            'Changed original blind evidence')
    return rows,checks,source


def _pickup(note,rows,source):
    doc = _proof(ORIGINAL/'request.json',source['inputSha'])
    book = _proof(ORIGINAL/'native/takes.json',source['takesSha'])
    request = dict(doc,scenes=[s for s in doc['scenes'] if s['id'] in PICKS],
                   predecessor=note['voice'],startAfter={k:book[k]['last'] for k in PICKS},
                   study=note['firstListen'],driver=TOOLS['pickup120.py'])
    key = voice.digest(request)
    root = HOME/('pickup-'+key[:16])
    require(list(HOME.glob('pickup-*'))==[root] and request['startAfter']==dict.fromkeys(PICKS,1),
            'Check the six Tetris Effect pickup candidates')
    result,actual,new = clock._record(root,note['pickup'],PICKS)
    require(actual==request,'Different pickup script')
    for item in result['items']:
        k = item['id']
        require(new[k]['voice']==book[k]['voice'] and new[k]['seed']>book[k]['last']
                and item['shot']==rows[k]['shot'] and all(item[p]!=rows[k][p] for p in ('sha256','asrSha')),
                'Repeated or changed pickup '+k)
    original = _proof(ORIGINAL/'asr/job.json',note['job'])
    require(_proof(root/'asr/job.json',note['pickupJob'])==dict(voice=note['pickup'],input=key,
            driver=TOOLS['pickup120.py'],script=_manifest(root,'pickup',note['pickup']),
            runner=original['runner'],model=original['model'],ids=PICKS),'Wrong pickup ASR job')
    return _inventory(root,result,note['pickupReport'])


def _combine(note,original,alternate):
    rows,checks,source = original
    alt,extra,pickup = alternate
    ids = note['selected']
    require(isinstance(ids,list) and ids and ids==[k for k in PICKS if k in ids],
            'Select ordered whole takes from the one pickup')
    kept = {k:alt[k] if k in ids else row for k,row in rows.items()}
    blind = {k:extra[k] if k in ids else checks[k] for k in rows}
    remains = [k for k in rows if k not in ids]
    require(note['selectedSourceSHA']=={k:value[0] for k,value in blind.items()}
            and note.get('untouched',remains) in (remains,len(remains))
            and sum(row['samples'] for row in kept.values())==note['samples48'],
            'Changed selected recording or transcript')
    flags = note['reviewedFlags']
    require(set(flags)<={'channelReadback','tail','longWordGap'} and
            all(keys==[k for k in rows if k in keys] for keys in flags.values())
            and flags.get('channelReadback',[])==[k for k in rows if k in
                (pickup if k in ids else source)['needsReview']]
            and flags.get('tail',[])==[k for k in rows if not blind[k][1]],'Check active listening flags')
    origins = {k:note['pickup'] if k in ids else note['voice'] for k in rows}
    return kept,dict(n=120,items=list(kept.values()),origins=origins)


def _takes(gate):
    path = binding.local(P/RECEIPT,P)
    selector = binding.local(P/'voice_cut120.py',P)
    require(path.is_file() and selector.is_file(),'Need the complete Tetris Effect listening record')
    import voice_cut120 as cut
    require(Path(cut.__file__).resolve()==selector and path==cut.LISTEN and cut.PIN==gate['listen'],
            'Different reviewed selection')
    note = _proof(path,cut.PIN)
    require(note['n']==120 and note['plan']==PLAN and note['allCueIds']==CUES
            and note['fullRawListening'] is note['acceptedRaw'] is note['localReviewOnly'] is True
            and note['humanApproved'] is False and len(note['comments'])==19
            and all(c.strip() for c in note['comments']) and len(note['joins'])==18
            and all(not j['holds'] and abs(j['deltaDb'])<3 and 0<=j['naturalGapMs']<=650
                    for j in note['joins']),'Expected listened, intact Tetris Effect shots and joins')
    end = 0
    for span in note['windows']:
        a,b = span['start'],span['end']
        require(0<=a<=end and a<b and 2*b<=note['samples48'] and
                re.fullmatch('[a-f0-9]{64}',span['sha256']),'Invalid listening window')
        end = max(end,b)
    require(2*end==note['samples48'],'Incomplete listening windows')
    first = _first(note)
    kept,selection = _combine(note,first,_pickup(note,first[0],first[2]))
    require(digest(encode(selection))==gate['voice'],'Changed Tetris Effect take selection')
    return kept,note


def check_voice(job,pcm):
    gate = job['gate']
    require(job['n']==gate['n']==120 and job['plan']==gate['plan']==PLAN
            and job['voice']==gate['voice'] and job['audit']==gate['audit']
            and all(re.fullmatch('[0-9a-f]{64}',gate[k]) for k in ('listen','voice','audit'))
            and gate['listened'] is gate['acceptedRaw'] is True and gate['holds']==[]
            and gate['reviewed']==CUES and gate['humanApproved'] is False
            and job['humanApproved'] is job['sourceAudio'] is False and job['localReviewOnly'] is True,
            'Expected listened, accepted local audio')
    kept,note = _takes(gate)
    expected = {(k,flag) for flag,ids in note['reviewedFlags'].items() for k in ids}
    require(len(gate['resolutions'])==len(expected) and
            {(r['shot'],r['flag']) for r in gate['resolutions']}==expected and
            all(r['verified'] is True and r['evidence'].strip() and
                r['evidence']==note['comments'][int(r['shot'][1:])-1] for r in gate['resolutions']),
            'Unresolved listening decision')
    samples = job['samples48']
    require(job['rate']==RATE and job['paddingSamples']==0 and job['fps']==60
            and type(samples) is int and samples==note['samples48']>0 and len(pcm)==samples*2
            and digest(pcm)==job['pcmSha']==note['pcmSha'] and job['frames']==frame(samples)
            and len(job['cues'])==68 and len(job['shots'])==19, 'Changed narration or clock')
    plan = clock.takes_plan()
    clock._coverage(job,plan)
    pos,items = 0,[]
    for scene,shot in zip(binding.paragraphs(plan),job['shots'],strict=True):
        key = scene['id']
        source = kept[key]
        end = pos+source['samples']
        require(shot['id']==key and shot['shot']==scene['shot']==source['shot']
                and shot['cues']==[c['id'] for c in scene['cues']]
                and shot['file']==source['file'] and shot['sha256']==source['sha256']
                and end%2==0 and pos==shot['start48']<end==shot['end48']<=samples
                and shot['start']==frame(pos) and shot['count']==frame(end)-frame(pos),
                'Moved or substituted native take '+key)
        for ident in shot['cues']:
            c = job['cues'][ident-1]
            require(c['take']==key and pos<=c['start48']<c['end48']<=end
                    and c.get('sourceAudio',False) is False,'Changed narration boundary')
        items.append(dict(id=key,source=shot['sha256'],start48=pos,end48=end,pcm=digest(pcm[2*pos:2*end])))
        pos = end
    require(pos==samples,'Trailing narration')
    return items


def check_selection(job,rows,pcm):
    chosen,report,edits = rows
    clock._checked(chosen,report,job['gate'])
    note = _proof(P/RECEIPT,job['gate']['listen'])
    require(report['joins']==note['joins'] and report['wordChanges']==note['heard']
            and list(edits)==clock.IDS and all(r['blindAsrSha']==note['selectedSourceSHA'][r['id']]
                and r['asrSha']==digest(edits[r['id']]) and r['samples48']==s['end48']-s['start48']
                for r,s in zip(report['items'],job['shots'],strict=True)),
            'Changed selected words or joins')
    # Compare with the actual edited word edges, not just a plausible cue grid.
    for item,audit,shot in zip(chosen['items'],report['items'],job['shots'],strict=True):
        lines = [clock.motion.LINES[i] for i in shot['cues']]
        cues,words = clock.boundaries(lines,item,audit,edits[item['id']],shot['start48'])
        for c in cues:
            clock.mark(c,words,shot['start48'])
            actual = job['cues'][c['id']-1]
            require(all(actual.get(k)==v for k,v in c.items()),'Changed heard word or event timing')
    return check_voice(job,pcm)


def _edition(folder,qa,job,pcm):
    pin = prior._edition(folder,qa,job)
    programs = read(qa/'inputs.json')['programs']
    require(all(programs.get(k)==sha(binding.local(P/k,P)) for k in
                (*TOOLS,'sound_pick120.py','voice_cut120.py',RECEIPT)),'Changed mix edition')
    def data(name):
        return binding.local(qa/name,qa).read_bytes()
    selected,audit = data('selected.json'),data('audit.json')
    require(digest(selected)==job['voice'] and digest(audit)==job['audit'],'Changed edition evidence')
    rows = json.loads(selected),json.loads(audit),{k:data(k+'-words.json') for k in clock.IDS}
    return pin,check_selection(job,rows,pcm)


def _owner():
    g = guard()
    lease = read(g.LEASE)
    def owned():
        require(lease['phase']=='mix-120' and read(g.LEASE)==lease and
                all(g.ours(r) and r['pid']==os.getpid() and g.alive(r)
                    for r in (lease,read(W/'worker.json')))
                and not any(p!=W/'worker.json' for p in W.glob('*worker.json'))
                and not any(W.glob('*-wait.json')) and not (W/'remaining98.stop').exists()
                and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                and not any((D.parents[1]/'shorts-dev-claude/v1/work').glob('*worker.json')),
                'Lost local mix-120 owner')
    return owned


def _private_engine():
    # Preserve the unchanged filter chain, repeated lease checks, true peak
    # measurement and verify-only behavior without changing any shared globals.
    src = binding.local(P/'sound119.py',P)
    require(__debug__ and sha(src)==TOOLS[src.name],'Changed catalog mix implementation')
    spec = spec_from_file_location('_token_mix120',src)
    engine = module_from_spec(spec)
    spec.loader.exec_module(engine)
    engine.PLAN,engine._policy,engine._owner,engine._edition = PLAN,_policy,_owner,_edition
    return engine


_engine = _private_engine()
mix,verify = _engine.mix,_engine.verify
