"""A single revision of the listening-checked concertina lesson, in its existing voice slot."""
import copy
from pathlib import Path
import sys
import time

import catalog_raw as raw
import catalog_reuse
import catalog_revise
import catalog_voice
import verify111 as vf
import score111 as score
import narrate
import voice111
from catalog_voice import base, restore103
from series import A, P, Q, read, sha

ROOT=Q/'111'
LISTEN=P/'trials/111-original-listening.json'
EDIT=P/'trials/111-voice-edit-1.json'
OLD=P/'drafts/111-voice-1.json'
START=ROOT/'pickup-111-voice-1-start.json'
DONE=ROOT/'pickup-111-voice-1.json'
SOURCE='5dd8273893f6c7035d10253c808275e9dc688747cb46a0b96592a1d1916026d5'
VOICE='eb522a37ea3134ff276d014639bfb53ddb2e24c36ec8414600a56a7d87b8709d'
AUDIT='d368c3f55b4577d16051510fdb63ff8d95360b36758a0b01043d4f1420a61674'
IDS=[5,10,15,21,29,31,41,43]
INPUTS=['catalog_raw.py','catalog_revise.py','catalog_reuse.py','score111.py','film111.py',
        'verify111.py','test_film111.py','test_pickup111.py','pickup111.py']
CHANGES={
    "5": [
        "두 손이 손잡이에 딱 맞아요.",
        "Both hands fit the grips."
    ],
    "10": [
        "이 손잡이에 손 모양을 겹쳐 보면,",
        "Put the hand outline over the grip."
    ],
    "15": [
        "손목이 더 멀리 가야 하죠.",
        "The wrist has to reach farther."
    ],
    "21": [
        "주름을 접으면 그 각도도 작아져요.",
        "Close the bellows and that angle shrinks."
    ],
    "29": [
        "아까처럼 작은 악기로 바꿔 볼게요.",
        "Let’s switch to the smaller instrument again."
    ],
    "31": [
        "손은 계속 손잡이에 붙어 있죠.",
        "The hand stays on the grip."
    ],
    "41": [
        "주름을 접고 펴도 흰 점이 원 안에 있어요.",
        "Even as we play, the dot stays in the ring."
    ],
    "43": [
        "모형의 손이 손잡이를 따라갈 수 있었던 건,",
        "The hand in our demo could follow the grip"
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
        row.update(ko=ko,en=en)
    return candidate


def original(spec,plan,voice):
    assert (spec['voice']==VOICE and spec['audit']==AUDIT and spec['reviewed']==list(range(1,45))
            and spec['priorPlan']==spec['plan']==score.PLAN and spec['n']==111
            and spec['samples']==voice['samples'] and spec['revision']==1 and spec['reason'].strip()
            and spec['acceptedRaw'] is spec['humanApproved'] is False and spec['listened'] is True)
    assert spec['inputs']=={name:sha(P/name) for name in INPUTS}
    assert spec['driver']==sha(P/'pickup111.py') and spec['test']==sha(P/'test_pickup111.py')
    assert sha(narrate.proofpath(111,spec['plan']))==VOICE and voice['profile']==base.profile()
    audit,_,parts,issues=raw.blind(111,spec,plan,voice)
    raw.verify_copy(111,spec,voice,parts)
    assert issues==spec['flags'] and set(IDS+list(map(int,issues)))<=set(spec['additionalChecks'])
    assert all(not a['overlapsOrInvalid'] and (a['id'] in IDS or not a['clip']) for a in audit['items'])
    new=proposal(plan,spec['lines'])
    narrate.check(111,new,narrate.inventory())
    assert base.digest(base.serialized(new))==spec['newPlan']
    return new


class Pickup(catalog_voice.Recording):
    def __init__(self):
        super().__init__(111,voice111.lock111,Path(__file__),set(),
                         priority=('paired103','assembly106','paired106','finish110','finish112','film111','verify111'))

    def check(self,key):
        if not __debug__ or sha(LISTEN)!=key:
            raise ValueError('Expected the listening report SHA')
        first=voice111.recording
        first.scope()
        cfg=first.sources(SOURCE)
        assert sha(first.lock.START)=='8b50621263bc04597416e35b6dd01c5d37cdfa910722c995df43adc152bffef3'
        assert sha(first.lock.BRIDGE)==cfg['bridge'] and sha(first.lock.TRIAL)==cfg['trial']
        assert not any(p.exists() for p in (OLD,EDIT,START,DONE,ROOT/'bridge-voice-1.json',
                    ROOT/'trial-voice-1.json',ROOT/'pickup-voice-1.json',P/'trials/111-voice-gate.json'))
        plan,h=narrate.locked(111)
        assert h==score.PLAN==cfg['plan']
        report=read(LISTEN)
        assert not vf.WAIT.exists() and not vf.film.WAIT.exists() and not vf.film.ACTIVE.exists()
        assert sha(vf.REPORT)==report['nativeCheck']
        cam=read(vf.REPORT)
        assert cam['plan']==h and cam['key']==vf.KEY and len(cam['native'])==944 and cam['newCount']==877
        assert cam['flags']==report['nativeFlags'] and report['holds']==IDS
        new=original(report,plan,narrate.verify(111,h))
        assert not narrate.proofpath(111,report['newPlan']).exists()
        for i in IDS:
            text=new['lines'][i-1]['ko']
            assert not (A/'111'/f'111-{i:03}-{base.digest(text.encode())[:18]}.wav').exists()
        return dict(report,firstListening=key),base.profile()

    def start(self,key,spec,cfg,g,identity):
        archive=base.ARCHIVE.read_bytes()
        assert base.digest(archive)==base.ENGINE and 'render_narration' not in sys.modules
        restore103.bind(archive)
        if not self.clear(g,identity) or g.busy_reason() or sha(LISTEN)!=key:
            raise RuntimeError('Changed before the pickup window')
        base.create(START,dict(source=spec['driver'],input=key,ids=IDS,at=time.time()))
        base.create(EDIT,spec)
        catalog_revise.revise(111,spec)
        assert sha(self.lock.PLAN)==spec['newPlan'] and sha(OLD)==score.PLAN
        if not self.clear(g,identity) or g.busy_reason():
            raise RuntimeError('Check current occupancy before picking up the revision')
        narrate.run(111)
        catalog_reuse.carry(111)
        new=spec['newPlan']
        h=sha(narrate.proofpath(111,new))
        reuse=ROOT/('blind-'+h[:20])/'reuse.json'
        assert read(reuse)['newIds']==IDS and len(read(reuse)['unchanged'])==36
        assert narrate.verify(111,new)['profile']==cfg
        base.create(DONE,dict(plan=new,voice=h,retakes=IDS,reused=36,original=VOICE,
                              reuse=sha(reuse),edit=sha(EDIT),acceptedRaw=False,humanApproved=False))
        print('Recorded',111,IDS,h,flush=True)


if __name__=='__main__':
    if len(sys.argv)==2:
        print('Checked',Pickup().check(sys.argv[1])[0]['newPlan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        Pickup().once(sys.argv[2])
    else:
        raise SystemExit('Use listening report SHA, optionally preceded by --once')
