"""Check the recorded wrist targets, original camera sheets, game timebase and eight retakes."""
import json
from pathlib import Path

import catalog_raw as raw
import narrate
import pickup111 as pickup
import score111 as score
import verify111 as vf
import film111 as film
from series import P,Q,R,W,read,sha

ROOT=Q/'111'
PLAN='28656d96eab9f2011787fb818ca836baa6b54f9c28104ce38145808b4fcb468d'
REPORT=ROOT/'silent-14239d295da5e381/frames.json'
REPORT_SHA='2436cb365b3e13ef4a1d4bd6d534bc9d69d223dd6bdc4253ce3ce3472cf51de5'
GAME='_DrEjvHZS7k'
SOURCE='996f42e7b1e2a2de5061ff7f04a99c2b8620c2b54ccb0d1c42c5d7e3b179dcc9'
FIRST='3bafc283bc54e575a055f973d46cee8240ce0d0946ca50d514b9625dc36a708a'
GATE=P/'trials/111-voice-gate.json'
STAGE=W/('concertina111-v2-'+vf.KEY)
CAMERA='dac31c86e69728148bb3645637f18dec2b3236c563aa3961d7ee82ec44d692a9'
ATTEMPT='c16eecdd13b120df20139f2f2e972214053870036b99a91305db11071ed93a00'
require,digest,checked=raw.require,raw.digest,raw.checked
GAMES={'G1':(1,),'G2':(33,),'G3':(42,)}
WINDOWS={'G1':('open',23,71),'G2':('open',77,134),'G3':('fold',46,103)}
VOICE='996dbf021151f768298d4717ffb7c671f42b986dedd5edd723460d0d2aa856eb'
AUDIT='b2062b5eed3d90bfe86e0b0085b00a89cea25da726bfbebfed1e6f666d823840'
COMPLETE='f8b139c0c78b25da6460ef54c1dd8c1be8d5cc85aaef2ede80c1310b7b18098f'


def game(plan):
    doc=checked(REPORT,REPORT_SHA)
    proof=checked(P/'trials/111-game-cues-v1.json','e75bcf8040a5da781d6b8ae571da097fe46c271fee2c6c268eed203b0837e145')
    require(doc['n']==111 and doc['clip']==plan['clip']==GAME and doc['source']==proof['source']==SOURCE
            and doc['decoded'] and doc['dimensions']==[1920,1080] and not doc['sourceAudio']
            and doc['clock']['timeBase']==[1,30000] and proof['frames']==REPORT_SHA,'Wrong footage')
    for shot,(name,a,b) in WINDOWS.items():
        s=plan['gameShots'][shot]
        part,=s['cuts']
        log=doc['shots'][name]
        pts=log['pts'][a:b]
        require(len(pts)==b-a and s['frames']==b-a and part['window']==name and part['pts']==pts
                and part['timeBase']==[1,30000] and part['first']==a and part['stop']==b and s['confirmed'] and not s['sourceAudio']
                and s['sha256']==SOURCE and part['viewport']==log['viewport']
                and all(u+1001==v for u,v in zip(pts,pts[1:])),'Changed source range '+name)
    return doc


def recording():
    plan,h=narrate.locked(111)
    spec=checked(pickup.LISTEN,FIRST)
    src=pickup.voice111.recording.sources(pickup.SOURCE)
    before=checked(pickup.OLD,score.PLAN)
    old=checked(narrate.proofpath(111,score.PLAN),pickup.VOICE)
    prior=checked(ROOT/'trial-voice-1.json',src['trial'])
    require(prior['pilotSha']==sha(ROOT/'bridge-voice-1.json')==src['bridge']
            and h==PLAN==spec['newPlan'] and prior['lockedPlan']==score.PLAN
            and plan==pickup.original(spec,before,old)
            and read(pickup.EDIT)==dict(spec,firstListening=FIRST),'Unverified changes')
    complete=checked(pickup.DONE,COMPLETE)
    require(sha(pickup.EDIT)==complete['edit'] and complete['voice']==VOICE and complete['plan']==PLAN
            and complete['retakes']==pickup.IDS and complete['reused']==36
            and complete['original']==pickup.VOICE and sha(narrate.proofpath(111,h))==VOICE,'Wrong revision')
    voice=narrate.verify(111,PLAN)
    base=ROOT/('blind-'+VOICE[:20])
    reuse=checked(base/'reuse.json',complete['reuse'])
    audit,words,parts,issues=raw.blind(111,dict(voice=VOICE,audit=AUDIT,plan=PLAN),plan,voice)
    require(reuse['newIds']==pickup.IDS and reuse['firstBlind']==pickup.AUDIT
            and reuse['plan']==PLAN and reuse['voice']==VOICE and voice['profile']==old['profile']
            and len(reuse['unchanged'])==36,'Wrong voice or reuse')
    old_files=read(ROOT/('blind-'+pickup.VOICE[:20])/'audit.json')['files']
    for i,(a,b,r) in enumerate(zip(old['items'],voice['items'],audit['items'],strict=True),1):
        tag=f'c{i:03}'
        require(not r['clip'] and not r['overlapsOrInvalid'],'Recheck peak or word timing')
        if i in pickup.IDS:
            require(tag not in reuse['unchanged'] and a['sha256']!=b['sha256'],'Expected a new reading')
        else:
            path='asr/'+tag+'.json'
            require(a==b and old_files[path]==reuse['unchanged'][tag]==audit['files'][path],
                    'Unexpected change in recorded voice')
    return plan,voice,audit,words,parts,issues



def capture_inputs(plan):
    spec=checked(pickup.LISTEN,FIRST)
    before=checked(pickup.OLD,score.PLAN)
    require(plan==pickup.proposal(before,spec['lines']) and plan['visualStudy']==film.lock111.PIN
            and sha(film.lock111.REVIEW)==film.lock111.PIN and spec['nativeCheck']==CAMERA,
            'The revised script must preserve our exact experiment and its mounted camera')
    proof=checked(vf.REPORT,CAMERA)
    take=checked(ROOT/(STAGE.name+'-attempt.json'),ATTEMPT)
    test=checked(film.lock111.PROOF,take['pilot'])
    require(take['plan']==proof['plan']==score.PLAN and take['combined']==len(proof['native'])==944
            and proof['newCount']==take['count']==877 and proof['panels']==1888
            and not proof['flags'] and proof['trace']==sha(STAGE/'trace.jsonl')
            and proof['indices']==spec['seenSamples'] and proof['sheets']==spec['sheets']
            and all(sha(ROOT/k)==v for k,v in proof['sheets'].items()),'Incomplete camera checks')
    require(sha(P/'score111.py')==take['timeline'] and sha(P/'film111.py')==take['driver']
            and sha(P/'verify111.py')==proof['method'] and proof['attempts']==ATTEMPT
            and digest(json.dumps(take,sort_keys=True).encode())[:16]==vf.KEY,'Unreviewed driver')
    rows=list(score.poses())
    pilot={score.signature(row):i for i,row in enumerate(score.pilot.pilot())}
    fresh=[]
    sources=[]
    schedule=score.schedule()
    for j,(row,link,actual) in enumerate(zip(rows,take['links'],proof['native'],strict=True)):
        k=score.signature(row)
        if k in pilot:
            expected=['pilot',pilot[k]]
        else:
            expected=['take',len(fresh)]
            fresh.append(row)
        i=row['id']
        require(link==expected==[actual['origin'],actual['indexInOrigin']] and actual['frame']==j
                and all(row[key]==actual[key] for key in film.pilot.IDENTITY)
                and plan['lines'][i-1]['shot']==f"D{row['view']}"
                and (row['view'],row['group'])==schedule[i][:2],'Wrong camera pose')
        sources.append([link[0],link[1],actual['sha256']])
    def serialized(items):
        return ''.join(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n' for row in items).encode()
    require(len(fresh)==877 and digest(serialized(fresh))==take['score']==sha(STAGE.with_suffix('.jsonl'))
            and sha(STAGE.with_suffix('.txt'))==take['settings']
            and sha(Path(test['capture'])/'trace.jsonl')==test['trace']
            and all(sha(R/k)==v for k,v in take['assets'].items()),'Capture sources changed')
    return rows,serialized(rows),sources


def origin(kind):
    if kind=='take':
        return STAGE
    require(kind=='pilot','Invalid camera source')
    return Path(read(film.lock111.PROOF)['capture'])
