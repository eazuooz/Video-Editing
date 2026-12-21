"""Amend the eight 113 readings after listening, preserving the pilot and the other takes."""
import copy
from pathlib import Path
import sys
import time

import catalog_raw as raw
import catalog_reuse
import catalog_revise
import catalog_voice
import narrate
import run_remaining as queue
import voice113
from catalog_voice import base, restore103
from series import A, O, P, Q, W, read, sha


ROOT=Q/'113'
LISTEN=P/'trials/113-original-listening.json'
EDIT=P/'trials/113-voice-edit-1.json'
OLD=P/'drafts/113-voice-1.json'
START=ROOT/'pickup-113-voice-1-start.json'
DONE=ROOT/'pickup-113-voice-1.json'
SOURCE='4b5b1161dafcfa072c3115ff804a7986f15748cc75315859275052ee531ff8b7'
PLAN='26a31dbd7730b5a842f1ce9bdba16f269580fa0d225bf8b1e63f767bba2d787f'
VOICE='cd5ec602e768ef4a673ed4380fff28978eb27771bd03972d16dac4ee835ce115'
AUDIT='42be5e22dac4186524f033ea8ff0e18d1d55691b7a854858a986abdfff77cb56'
IDS=[1,6,11,27,29,36,48,54]
INPUTS=['catalog_raw.py','catalog_revise.py','catalog_reuse.py','catalog_voice.py','voice113.py',
        'lock113.py','test_pickup113.py','pickup113.py']
CHANGES={
    "1": [
        "물을 보세요.",
        "Watch the water."
    ],
    "6": [
        "한 명부터 뛰어 볼까요?",
        "Let’s start with one jumper."
    ],
    "11": [
        "작은 네모로 나눌게요.",
        "Divide it into little squares."
    ],
    "27": [
        "배 옆을 보세요.",
        "Look beside the boat."
    ],
    "29": [
        "수영장 가운데를 보세요.",
        "Look at the centre of our pool."
    ],
    "36": [
        "약 사 밀리미터. 두 배가 됐죠.",
        "About 4 mm. Twice as high."
    ],
    "48": [
        "물방울을 꺼도 물 높이는 양쪽이 같죠.",
        "Spray off, same height both sides."
    ],
    "54": [
        "잠깐은 잔잔해 보이는 거예요.",
        "the surface can look calm briefly."
    ]
}


def proposal(plan,changes):
    if changes!=CHANGES or list(map(int,changes))!=IDS:
        raise ValueError('Use the eight reviewed changes, in order')
    candidate=copy.deepcopy(plan)
    for key,(ko,en) in changes.items():
        row=candidate['lines'][int(key)-1]
        if row['id']!=int(key) or ko==row['ko'] or en==row['en']:
            raise ValueError('Wrong line or unchanged text')
        if not ko.startswith(plan['breaks'].get(key,'')) or len(en)>35:
            raise ValueError('Recheck caption layout')
        row.update(ko=ko,en=en)
    return candidate


def original(spec,plan,voice):
    assert (spec['voice']==VOICE and spec['audit']==AUDIT and spec['reviewed']==list(range(1,55))
            and spec['priorPlan']==spec['plan']==PLAN and spec['n']==113
            and spec['samples']==voice['samples'] and spec['revision']==1 and spec['reason'].strip()
            and spec['acceptedRaw'] is spec['humanApproved'] is False and spec['listened'] is True)
    assert spec['inputs']=={name:sha(P/name) for name in INPUTS}
    assert spec['driver']==sha(P/'pickup113.py') and spec['test']==sha(P/'test_pickup113.py')
    assert sha(narrate.proofpath(113,spec['plan']))==VOICE and voice['profile']==base.profile()
    audit,_,parts,issues=raw.blind(113,spec,plan,voice)
    raw.verify_copy(113,spec,voice,parts)
    assert issues==spec['flags'] and set(IDS+list(map(int,issues)))<=set(spec['additionalChecks'])
    assert all(not a['overlapsOrInvalid'] and (a['id'] in IDS or not a['clip']) for a in audit['items'])
    new=proposal(plan,spec['lines'])
    narrate.check(113,new,narrate.inventory())
    assert base.digest(base.serialized(new))==spec['newPlan']
    return new


class Pickup(catalog_voice.Recording):
    def __init__(self):
        super().__init__(113,voice113.lock113,Path(__file__),set(),priority=('tide113','voice113','film114'))
        self.wait=W/'pickup113-wait.json'
        self.active=W/'pickup113-worker.json'

    def check(self,key):
        if not __debug__ or sha(LISTEN)!=key:
            raise ValueError('Expected the listening report SHA')
        status=read(O/'status.json')
        if (113 not in queue.scope_check(status) or queue.sibling_exists(113) or (O/'113').exists()
                or (P/'delivery/113.json').exists() or status['rows']['113']['planSha']!=PLAN):
            raise ValueError('Check scope')
        cfg=voice113.recording.sources(SOURCE)
        voice113.recording.scope()
        assert not list(queue.ready(113))
        assert sha(voice113.lock113.START)=='bcac0cb497375541d96f8fafcadb6240a771ae37c4b24063edddf10395ec9460'
        assert sha(self.lock.BRIDGE)==cfg['bridge'] and sha(self.lock.TRIAL)==cfg['trial']
        assert not any(p.exists() for p in (OLD,EDIT,START,DONE,ROOT/'bridge-voice-1.json',
                    ROOT/'trial-voice-1.json',ROOT/'pickup-voice-1.json',P/'trials/113-voice-gate.json'))
        plan,h=narrate.locked(113)
        assert h==PLAN==cfg['plan'] and sha(self.lock.REVIEW)==cfg['observation']
        report=read(LISTEN)
        assert report['holds']==report['retakes']==IDS and report['nativeStudy']==cfg['observation']
        new=original(report,plan,narrate.verify(113,h))
        assert not narrate.proofpath(113,report['newPlan']).exists()
        for i in IDS:
            text=new['lines'][i-1]['ko']
            assert not (A/'113'/f'113-{i:03}-{base.digest(text.encode())[:18]}.wav').exists()
        return dict(report,firstListening=key),base.profile()

    def start(self,key,spec,cfg,g,identity):
        archive=base.ARCHIVE.read_bytes()
        assert base.digest(archive)==base.ENGINE and 'render_narration' not in sys.modules
        assert self.check(key)==(spec,cfg)
        assert read(queue.state)['mode']=='waiting-for-current-worker'
        restore103.bind(archive)
        if not self.clear(g,identity) or g.busy_reason() or sha(LISTEN)!=key:
            raise RuntimeError('Changed before the pickup window')
        base.create(START,dict(source=spec['driver'],input=key,ids=IDS,at=time.time()))
        base.create(EDIT,spec)
        catalog_revise.revise(113,spec)
        assert sha(self.lock.PLAN)==spec['newPlan'] and sha(OLD)==PLAN
        if not self.clear(g,identity) or g.busy_reason():
            raise RuntimeError('Check current occupancy before picking up the revision')
        narrate.run(113)
        catalog_reuse.carry(113)
        new=spec['newPlan']
        h=sha(narrate.proofpath(113,new))
        reuse=ROOT/('blind-'+h[:20])/'reuse.json'
        assert read(reuse)['newIds']==IDS and len(read(reuse)['unchanged'])==46
        assert narrate.verify(113,new)['profile']==cfg
        base.create(DONE,dict(plan=new,voice=h,retakes=IDS,reused=46,original=VOICE,
                              reuse=sha(reuse),edit=sha(EDIT),acceptedRaw=False,humanApproved=False))
        print('Recorded',113,IDS,h,flush=True)


if __name__=='__main__':
    if len(sys.argv)==2:
        print('Checked',Pickup().check(sys.argv[1])[0]['newPlan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        Pickup().once(sys.argv[2])
    else:
        raise SystemExit('Use listening report SHA, optionally preceded by --once')
