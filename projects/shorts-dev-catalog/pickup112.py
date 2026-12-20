"""A single revision of the listening-checked mine lesson, in its existing voice slot."""
import copy
from pathlib import Path
import sys
import time

import catalog_raw as raw
import catalog_reuse
import catalog_revise
import catalog_voice
import close112
import narrate
import voice112
from catalog_voice import base, restore103
from series import A, P, Q, read, sha

ROOT=Q/'112'
LISTEN=P/'trials/112-original-listening.json'
EDIT=P/'trials/112-voice-edit-1.json'
OLD=P/'drafts/112-voice-1.json'
START=ROOT/'pickup-112-voice-1-start.json'
DONE=ROOT/'pickup-112-voice-1.json'
SOURCE='c505220d3b5803e15afeca8faa4f85296499e6ca140b5b9071b4305c0541cc55'
VOICE='134e34407b9ed08abbbbd6fb670c7e52ef1df96b098e4f0489ac7b300a6db66f'
AUDIT='4e9de66f951967fcce29893085233ad2586edf38e7fc588cfcbbfce4dfe8cb24'
IDS=[8,30,33,48,50,55]
INPUTS=['catalog_raw.py','catalog_revise.py','catalog_reuse.py','close112.py','test_close112.py',
        'test_pickup112.py','pickup112.py']
CHANGES={
    "8": [
        "광부가 선 구역과 왼쪽, 오른쪽만 읽을게요.",
        "load our chunk and one on each side."
    ],
    "30": [
        "그릴 면은 줄어들까요?",
        "Will there be fewer faces to draw?"
    ],
    "33": [
        "붙이면 맞닿은 두 면은 안 보여요.",
        "Touching faces disappear from view."
    ],
    "48": [
        "먼 곳을 빼면 다시 세 구역이 남아요.",
        "Drop the far one and three chunks remain."
    ],
    "50": [
        "아래 원본에는 광석이 보여요.",
        "The original below still shows the ore."
    ],
    "55": [
        "우린 다섯 구역 중 셋만 읽고 캤어요.",
        "Our mine needed just three of the five chunks."
    ]
}


def proposal(plan,changes):
    if changes!=CHANGES or list(map(int,changes))!=IDS:
        raise ValueError('Use the six reviewed changes, in order')
    candidate=copy.deepcopy(plan)
    for key,(ko,en) in changes.items():
        row=candidate['lines'][int(key)-1]
        if row['id']!=int(key) or ko==row['ko'] or en==row['en']:
            raise ValueError('Wrong line or unchanged text')
        row.update(ko=ko,en=en)
    return candidate


def original(spec,plan,voice):
    assert (spec['voice']==VOICE and spec['audit']==AUDIT and spec['reviewed']==list(range(1,56))
            and spec['priorPlan']==spec['plan']==close112.PLAN and spec['n']==112
            and spec['samples']==voice['samples'] and spec['revision']==1 and spec['reason'].strip()
            and spec['acceptedRaw'] is spec['humanApproved'] is False and spec['listened'] is True)
    assert spec['inputs']=={name:sha(P/name) for name in INPUTS}
    assert spec['driver']==sha(P/'pickup112.py') and spec['test']==sha(P/'test_pickup112.py')
    assert sha(narrate.proofpath(112,spec['plan']))==VOICE and voice['profile']==base.profile()
    audit,_,parts,issues=raw.blind(112,spec,plan,voice)
    raw.verify_copy(112,spec,voice,parts)
    assert issues==spec['flags'] and set(IDS+list(map(int,issues)))<=set(spec['additionalChecks'])
    assert all(not a['overlapsOrInvalid'] and (a['id'] in IDS or not a['clip']) for a in audit['items'])
    new=proposal(plan,spec['lines'])
    narrate.check(112,new,narrate.inventory())
    assert base.digest(base.serialized(new))==spec['newPlan']
    return new


class Pickup(catalog_voice.Recording):
    def __init__(self):
        super().__init__(112,voice112.select112,Path(__file__),set(),
                         priority=('paired103','assembly106','paired106','finish110'))

    def check(self,key):
        if not __debug__ or sha(LISTEN)!=key:
            raise ValueError('Expected the listening report SHA')
        first=voice112.recording
        first.scope()
        cfg=first.sources(SOURCE)
        assert sha(first.lock.START)=='43421ab004cc78001ac0dafcc0a9f034d5cb733ec1fccdc1541f823725e93b11'
        assert sha(first.lock.BRIDGE)==cfg['bridge'] and sha(first.lock.TRIAL)==cfg['trial']
        assert not any(p.exists() for p in (OLD,EDIT,START,DONE,ROOT/'bridge-voice-1.json',
                    ROOT/'trial-voice-1.json',ROOT/'pickup-voice-1.json',P/'trials/112-voice-gate.json'))
        plan,h=narrate.locked(112)
        assert h==close112.PLAN==cfg['plan']
        report=read(LISTEN)
        new=original(report,plan,narrate.verify(112,h))
        assert not narrate.proofpath(112,report['newPlan']).exists()
        for i in IDS:
            text=new['lines'][i-1]['ko']
            assert not (A/'112'/f'112-{i:03}-{base.digest(text.encode())[:18]}.wav').exists()
        return dict(report,firstListening=key),base.profile()

    def start(self,key,spec,cfg,g,identity):
        archive=base.ARCHIVE.read_bytes()
        assert base.digest(archive)==base.ENGINE and 'render_narration' not in sys.modules
        restore103.bind(archive)
        if not self.clear(g,identity) or g.busy_reason() or sha(LISTEN)!=key:
            raise RuntimeError('Changed before the pickup window')
        base.create(START,dict(source=spec['driver'],input=key,ids=IDS,at=time.time()))
        base.create(EDIT,spec)
        catalog_revise.revise(112,spec)
        assert sha(self.lock.PLAN)==spec['newPlan'] and sha(OLD)==close112.PLAN
        if not self.clear(g,identity) or g.busy_reason():
            raise RuntimeError('Check current occupancy before picking up the revision')
        narrate.run(112)
        catalog_reuse.carry(112)
        new=spec['newPlan']
        h=sha(narrate.proofpath(112,new))
        reuse=ROOT/('blind-'+h[:20])/'reuse.json'
        assert read(reuse)['newIds']==IDS and len(read(reuse)['unchanged'])==49
        assert narrate.verify(112,new)['profile']==cfg
        base.create(DONE,dict(plan=new,voice=h,retakes=IDS,reused=49,original=VOICE,
                              reuse=sha(reuse),edit=sha(EDIT),acceptedRaw=False,humanApproved=False))
        print('Recorded',112,IDS,h,flush=True)


if __name__=='__main__':
    if len(sys.argv)==2:
        print('Checked',Pickup().check(sys.argv[1])[0]['newPlan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        Pickup().once(sys.argv[2])
    else:
        raise SystemExit('Use listening report SHA, optionally preceded by --once')
