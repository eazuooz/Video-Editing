"""TABS #119 whole-take pickup selection. No media access in the source checks.

This variant uses the unmodified sound119 mix, meter, ownership and PCM checks
in a private module. Only the selection and the associated evidence differ.
"""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re

from clock130 import digest, require
from heard130 import encode
from series import A, D, P, read, sha
from sound119 import (CREDIT, CREDITS, LICENSE, M, MUSIC, PLAN, RECEIPT, CUES,
                      audio_hash, binding, check_credits, clock, pilot_ranges, voice)


FIRST = 'trials/119-raw-listen-v1.json'
HOME = A/'119'
ORIGINAL = HOME/'vox-2762bbc5e07582fa'
PICKS = ['s02','s04','s06','s11']
EXTRA = {
    'sound119.py':'6ba8e9e7368d77101eb1de41eb0efb4c0f61592218fde678d482c22bcb7e8ccd',
    'pickup119.py':'0cc6185de185b1613980e83f425f6447cf5e4eacefe85fedc2c99008c4495edc',
    'resume_pickup119.py':'33989939cf2b64c274af9b087669bdc949a7031273f9f749130bb6424ba0135a',
    FIRST:'695a8f5c7a4811d6f93717535da18ef246ff59e1d3386751266645ce1e23b995',
}


def _private_engine():
    src = binding.local(P/'sound119.py',P)
    require(__debug__ and sha(src)==EXTRA[src.name],'Recheck TABS audio engine')
    spec = spec_from_file_location('_tabs_pickup_audio',src)
    engine = module_from_spec(spec)
    spec.loader.exec_module(engine)
    engine.TOOLS = {**engine.TOOLS,**EXTRA}
    return engine


_engine = _private_engine()
TOOLS = _engine.TOOLS
_policy = _engine._policy
_base_edition = _engine._edition


def _proof(path,pin=None):
    data = binding.local(path,P if path.is_relative_to(P) else D).read_bytes()
    require(pin is None or digest(data)==pin,'Changed TABS '+path.name)
    return json.loads(data)


def _blind(root,rows,pin):
    report = _proof(root/'asr/voice.asr-review.json',pin)
    require(report['complete'] is True and report['sceneCount']==len(rows),'Incomplete blind review')
    result = {}
    for (k,item),check in zip(rows.items(),report['scenes'],strict=True):
        data = binding.local(root/'asr/asr'/(k+'.json'),D).read_bytes()
        raw = json.loads(data)
        require(k==check['scene']==raw['scene'] and check['expected']=='' and
                check['audio_sha256']==raw['audio_sha256']==item['asrSha'] and
                check['recognized']==raw['text'] and raw['words'],'Wrong blind take '+k)
        result[k] = digest(data),check['acousticChecks']['endingHeuristicPassed']
    return result


def _first(note):
    first = _proof(P/FIRST,EXTRA[FIRST])
    require(note['firstListen']==EXTRA[FIRST] and first['pickups']==PICKS
            and first['acceptedRaw'] is first['humanApproved'] is False
            and first['localReviewOnly'] is True and len(first['comments'])==18
            and all(note[k]==first[k] for k in ('n','plan','voice','audit','job','firstSourceSHA')),
            'Changed original listening study')
    require(list(HOME.glob('vox-*'))==[ORIGINAL],'Other TABS voice inventory')
    rows = _engine._book(ORIGINAL,first)
    source = _proof(ORIGINAL/'result.json',first['voice'])
    audit = _proof(ORIGINAL/'asr/audit.json',first['audit'])
    checks = _blind(ORIGINAL,rows,audit['reportSha'])
    require(first['firstSourceSHA']=={k:v[0] for k,v in checks.items()}
            and first['channelReview']==source['needsReview'] and first['joins']==audit['joins'],
            'Changed original readback')
    return rows,checks,source


def _pickup(note,rows,source):
    # Reconstruct the exact input of pickup119.inspect without invoking the recorder.
    doc = _proof(ORIGINAL/'request.json',source['inputSha'])
    old = _proof(ORIGINAL/'native/takes.json',source['takesSha'])
    driver = sha(binding.local(P/'pickup119.py',P))
    request = dict(doc,scenes=[s for s in doc['scenes'] if s['id'] in PICKS],
                   predecessor=note['voice'],startAfter={k:old[k]['last'] for k in PICKS},
                   study=note['firstListen'],driver=driver)
    key = voice.digest(request)
    root = HOME/('pickup-'+key[:16])
    require(driver==EXTRA['pickup119.py'] and list(HOME.glob('pickup-*'))==[root],
            'Unexpected TABS pickup or driver')
    result = _proof(root/'result.json',note['pickup'])
    book = _proof(root/'native/takes.json',result['takesSha'])
    blind = root/'asr'
    require(result['n']==119 and result['fingerprint']==key and result['nativeRate']==48000
            and result['asrRate']==24000 and all(result[name] is False for name in
            ('independentAsr','cueTimes','listened','approved'))
            and _proof(root/'request.json',result['inputSha'])==request
            and _proof(blind/'input.json',result['scriptSha'])==dict(scenes=[dict(id=k,lines=['']) for k in PICKS])
            and set(book)==set(PICKS) and [r['id'] for r in result['items']]==PICKS
            and result['needsReview']==[k for k in PICKS if book[k]['off']>1], 'Wrong TABS pickup input')
    alt = {r['id']:r for r in result['items']}
    for k,r in alt.items():
        require(book[k]['seed']>old[k]['last'] and book[k]['voice']==old[k]['voice']
                and book[k]['text']==old[k]['text'] and r['shot']==rows[k]['shot']
                and r['sha256']!=rows[k]['sha256'] and r['asrSha']!=rows[k]['asrSha']
                and r['file']==f'native/{k}.wav' and r['asrFile']==f'asr/chunks/{k}-scene.wav'
                and r['samples']==2*r['asrSamples']>0,'Wrong pickup recording '+k)
    manifest = P/'voice-settings'/('119-pickup-'+note['pickup'][:20]+'.json')
    original = _proof(ORIGINAL/'asr/job.json',note['job'])
    require(_proof(manifest)==dict(slug=P.name,paths=dict(script=(blind/'input.json').as_posix()),
            tts=dict(outputDir=blind.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70))
            and _proof(blind/'job.json',note.get('pickupJob'))==dict(voice=note['pickup'],input=key,
            driver=driver,script=sha(manifest),runner=original['runner'],model=original['model'],ids=PICKS),
            'Wrong pickup recognition job')
    return alt,_blind(root,alt,note.get('pickupReport')),result


def _combine(note,original,alternate):
    rows,checks,source = original
    alt,new_checks,pickup = alternate
    ids = note['selected']
    require(isinstance(ids,list) and ids and ids==[k for k in PICKS if k in ids],
            'Select explicit whole takes from the one pickup')
    remains = [k for k in rows if k not in ids]
    chosen = {k:alt[k] if k in ids else r for k,r in rows.items()}
    blind = {k:new_checks[k] if k in ids else checks[k] for k in rows}
    require(note['selectedSourceSHA']=={k:v[0] for k,v in blind.items()}
            and note.get('untouched',remains) in (remains,len(remains))
            and sum(r['samples'] for r in chosen.values())==note['samples48'],'Changed selected source')
    flags = note['reviewedFlags']
    require(set(flags)<={'channelReadback','tail','longWordGap'} and
            all(keys==[k for k in rows if k in keys] for keys in flags.values())
            and flags.get('channelReadback',[])==[k for k in rows if k in
                (pickup if k in ids else source)['needsReview']]
            and flags.get('tail',[])==[k for k in rows if not blind[k][1]],'Check active listening flags')
    origins = {k:note['pickup'] if k in ids else note['voice'] for k in rows}
    return chosen,dict(n=119,items=list(chosen.values()),origins=origins)


def _takes(gate):
    path = binding.local(P/RECEIPT,P)
    require(path.is_file() and (P/'voice_cut119.py').is_file(),'Need full TABS listening receipt')
    import voice_cut119 as cut
    require(Path(cut.__file__).resolve()==P/'voice_cut119.py' and path==cut.LISTEN
            and cut.PIN==gate['listen'],'Different TABS listening selection')
    note = _proof(path,cut.PIN)
    require(note['n']==119 and note['plan']==PLAN and note['allCueIds']==CUES
            and note['fullRawListening'] is note['acceptedRaw'] is note['localReviewOnly'] is True
            and note['humanApproved'] is False and len(note['comments'])==18
            and all(c.strip() for c in note['comments']) and len(note['joins'])==17
            and all(not j['holds'] and abs(j['deltaDb'])<3 and 0<=j['naturalGapMs']<=650
                    for j in note['joins']),'Expected listened, intact TABS scenes and joins')
    end = 0
    for span in note['windows']:
        a,b = span['start'],span['end']
        require(0<=a<=end and a<b and 2*b<=note['samples48'] and
                re.fullmatch('[a-f0-9]{64}',span['sha256']),'Invalid listening window')
        end = max(end,b)
    require(2*end==note['samples48'],'Incomplete listening windows')
    first = _first(note)
    rows,selection = _combine(note,first,_pickup(note,first[0],first[2]))
    require(digest(encode(selection))==gate['voice'],'Changed TABS take selection')
    return rows,note


def check_selection(job,rows,pcm):
    """Bind selected takes, audited joins and corrected words without opening media."""
    chosen,report,edits = rows
    clock._checked(chosen,report,job['gate'])
    note = read(P/RECEIPT)
    require(sha(P/RECEIPT)==job['gate']['listen'] and report['joins']==note['joins']
            and list(edits)==clock.IDS and report['wordChanges']==note['heard']
            and all(digest(edits[r['id']])==r['asrSha']
                    and r['blindAsrSha']==note['selectedSourceSHA'][r['id']]
                    and r['samples48']==s['end48']-s['start48']
                    for r,s in zip(report['items'],job['shots'],strict=True)),
            'Changed TABS readback, words or joins')
    return check_voice(job,pcm)


def _edition(folder,qa,job,pcm):
    programs = read(qa/'inputs.json')['programs']
    require(all(sha(binding.local(P/name,P))==programs[name] for name in
                (*EXTRA,'sound_pick119.py')),'Changed pickup edition')
    return _base_edition(folder,qa,job,pcm)


# Keep the raw-only module unchanged. Both the initial mix and verify() recheck
# the same selected book, resolved flags, 17 joins and all 67 cues.
_engine._takes = _takes
_engine._edition = _edition
_engine.check_selection = check_selection
check_voice = _engine.check_voice
verify = _engine.verify
mix = _engine.mix
