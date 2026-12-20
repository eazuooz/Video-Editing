"""Tie the full restored mine camera to the original pilot, six pickups and muted game intervals."""
import json
from pathlib import Path

import catalog_raw as raw
import close112 as close
import narrate
import pickup112 as pickup
from series import D,P,Q,W,read,sha

ROOT=Q/'112'
PLAN='89271a5a482445620a14eaa85b43bed940c1adc08a631549d46cb110ab6775d7'
VOICE='92749ebef9f5acd4dc56438a8bfcb20525560eb243187003d73c4af0be6e267f'
AUDIT='44f8716d52533f52f52a24d147d0bab2fa7f88f6d0c9dcae6c3eb02fcc82009a'
REPORT=ROOT/'inspect112-660966358c03be50/frames.json'
REPORT_SHA='55a2e7b6a474387b8750e494f6a82a3d9b876a6a07a7bce4504156f44517360f'
GAME='ytCulODDO9Q'
SOURCE='ecd361481f2f19474a58fa2ea776ca04742fbc67bc013d756bbd02b5719d86ed'
FIRST='bfd6b3d884d8a8d21a53d2053ffe1a648caf5a7c1099c315311f19e7983ec99d'
GATE=P/'trials/112-voice-gate.json'
require=raw.require
digest=raw.digest
checked=raw.checked
GAMES={'G1':(1,2,3),'G2':(28,29,30),'G3':(53,54)}
WINDOWS={'G1':('G1',55,178),'G2':('G2a',25,199),'G3':('G3',0,91)}


def game(plan):
    doc=checked(REPORT,REPORT_SHA)
    proof=checked(P/'trials/112-game-cues-v1.json','9946f174ed5b5e628764bb35c13b27fc5676f7c4773c7f45cc62df05248f8c3a')
    require(doc['n']==112 and doc['clip']==plan['clip']==GAME and doc['source']==proof['source']==SOURCE
            and doc['decoded'] and doc['dimensions']==[1920,1080] and not doc['sourceAudio']
            and doc['clock']['timeBase']==[1,30000] and proof['frames']==REPORT_SHA,'Wrong footage')
    for shot,(name,a,b) in WINDOWS.items():
        s=plan['gameShots'][shot]
        part,=s['cuts']
        log=doc['shots'][name]
        pts=log['pts'][a:b]
        require(len(pts)==b-a and s['frames']==b-a and part['window']==name and part['pts']==pts
                and part['timeBase']==[1,30000] and s['confirmed'] and not s['sourceAudio']
                and s['sha256']==SOURCE and part['viewport']==log['viewport']
                and all(u+1001==v for u,v in zip(pts,pts[1:])),'Changed source range '+name)
    return doc


def recording():
    plan,h=narrate.locked(112)
    spec=checked(pickup.LISTEN,FIRST)
    src=pickup.voice112.recording.sources(pickup.SOURCE)
    before=checked(pickup.OLD,close.PLAN)
    old=checked(narrate.proofpath(112,close.PLAN),pickup.VOICE)
    prior=checked(ROOT/'trial-voice-1.json',src['trial'])
    require(prior['pilotSha']==sha(ROOT/'bridge-voice-1.json')==src['bridge']
            and h==PLAN==spec['newPlan'] and prior['lockedPlan']==close.PLAN
            and plan==pickup.original(spec,before,old)
            and read(pickup.EDIT)==dict(spec,firstListening=FIRST),'Unverified changes')
    complete=checked(pickup.DONE,'c5453343a9d0bad90ab357fed262ef6db75912f88fad6ba8bbaa1dd7caa9711f')
    require(sha(pickup.EDIT)==complete['edit'] and complete['voice']==VOICE and complete['plan']==PLAN
            and complete['retakes']==pickup.IDS and complete['reused']==49
            and complete['original']==pickup.VOICE and sha(narrate.proofpath(112,h))==VOICE,'Wrong revision')
    voice=narrate.verify(112,PLAN)
    base=ROOT/('blind-'+VOICE[:20])
    reuse=checked(base/'reuse.json',complete['reuse'])
    audit,words,parts,issues=raw.blind(112,dict(voice=VOICE,audit=AUDIT,plan=PLAN),plan,voice)
    require(reuse['newIds']==pickup.IDS and reuse['firstBlind']==pickup.AUDIT
            and reuse['plan']==PLAN and reuse['voice']==VOICE and voice['profile']==old['profile']
            and len(reuse['unchanged'])==49,'Wrong voice or reuse')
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


def capture_inputs():
    # The tested story now lives in the unmodified archive of the pre-pickup plan.
    before=checked(pickup.OLD,close.PLAN)
    require(before['lines']==checked(P/'trials/112-observation-v2.json',close.NOTES)['lines']
            and before['visualStudy']==close.NOTES and sha(P/'take112.py')==close.SHA
            and sha(P/'close112.py')=='a6f737c012a1856fb172fe41d650fc92f185f87702f5f467882d70b9c0fc905a',
            'Changed mine guide')
    origin,source,frames=close.take.prepare()
    code=close.camera(source)
    rows=list(close.rows())
    data=''.join(json.dumps(s,separators=(',',':'),allow_nan=False)+'\n' for s in rows).encode()
    keys=[close.key(s) for s in rows]
    for text in close.FINAL.values():
        for s in text: close.guide.validate(s)
    require(data.startswith(frames) and len(rows)==len(set(keys))==1547==origin['count']+61
            and keys[-61:]==[(55,t) for t in range(61)],'Incomplete native mine views')
    return origin,code,data,rows
