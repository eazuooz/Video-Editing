"""Amend the eight 114 readings after listening, preserving the pilot and the other takes."""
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
import voice114
from catalog_voice import base, restore103
from series import A, O, P, Q, W, read, sha


ROOT=Q/'114'
LISTEN=P/'trials/114-original-listening.json'
EDIT=P/'trials/114-voice-edit-1.json'
OLD=P/'drafts/114-voice-1.json'
START=ROOT/'pickup-114-voice-1-start.json'
DONE=ROOT/'pickup-114-voice-1.json'
SOURCE='2e1882c972527474384e4dd61c440119d90a5b5b3d4ea919a096a957687f7458'
VOICE='05035dd3262565e7db06435578248d416400fa6f693e2d78416cd4d347ac6e9e'
AUDIT='4cfbdacb8bb6a66b053ea15aef3a35a0e9d38c22eac6e832320c3bbaa1babc00'
IDS=[3,5,14,25,26,34,37,43]
INPUTS=['catalog_raw.py','catalog_revise.py','catalog_reuse.py','catalog_voice.py','voice114.py',
        'score114.py','test_pickup114.py','pickup114.py']
CHANGES={
    "3": [
        "조개를 켜는 게임을 만들었어요.",
        "Let’s light up a shell."
    ],
    "5": [
        "벌써 조개에 불이 들어왔어요.",
        "The shell’s already lit!"
    ],
    "14": [
        "느려져도 방향은 아래죠.",
        "Slower, but still moving down."
    ],
    "25": [
        "물속에서 보낼 시간은 사분의 삼.",
        "0.75 of the step is underwater."
    ],
    "26": [
        "그래서 물속에선 한 칸의 사분의 삼만 가요.",
        "So it moves 0.75 of a cell."
    ],
    "34": [
        "이번엔 딱 한 칸만 검사해요.",
        "This time, check just one cell."
    ],
    "37": [
        "물은 셋 다 튀지만 왼쪽만 빛나요.",
        "All splash. Only the left glows."
    ],
    "43": [
        "흰 점이 판에 닿아서 켜진 거예요.",
        "The white dot hit the plate."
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
    assert (spec['voice']==VOICE and spec['audit']==AUDIT and spec['reviewed']==list(range(1,48))
            and spec['priorPlan']==spec['plan']==voice114.PLAN and spec['n']==114
            and spec['samples']==voice['samples'] and spec['revision']==1 and spec['reason'].strip()
            and spec['acceptedRaw'] is spec['humanApproved'] is False and spec['listened'] is True)
    assert spec['inputs']=={name:sha(P/name) for name in INPUTS}
    assert spec['driver']==sha(P/'pickup114.py') and spec['test']==sha(P/'test_pickup114.py')
    assert sha(narrate.proofpath(114,spec['plan']))==VOICE and voice['profile']==base.profile()
    audit,_,parts,issues=raw.blind(114,spec,plan,voice)
    raw.verify_copy(114,spec,voice,parts)
    assert issues==spec['flags'] and set(IDS+list(map(int,issues)))<=set(spec['additionalChecks'])
    assert all(not a['overlapsOrInvalid'] and (a['id'] in IDS or not a['clip']) for a in audit['items'])
    new=proposal(plan,spec['lines'])
    narrate.check(114,new,narrate.inventory())
    assert base.digest(base.serialized(new))==spec['newPlan']
    return new


class Pickup(catalog_voice.Recording):
    def __init__(self):
        super().__init__(114,voice114.lesson,Path(__file__),set(),priority=('tide113','voice113'))
        self.wait=W/'pickup114-wait.json'
        self.active=W/'pickup114-worker.json'

    def check(self,key):
        if not __debug__ or sha(LISTEN)!=key:
            raise ValueError('Expected the listening report SHA')
        status=read(O/'status.json')
        if (114 not in queue.scope_check(status) or queue.sibling_exists(114) or (O/'114').exists()
                or (P/'delivery/114.json').exists() or status['rows']['114']['planSha']!=voice114.PLAN):
            raise ValueError('Check scope')
        cfg=voice114.recording.sources(SOURCE)
        assert voice114.prior(read(queue.state)['attempts'])==cfg['prior']
        assert not list(queue.ready(114))
        assert sha(voice114.START)=='8680dea37a8209e8558f07b7ac7f500826d129f8ec168c08ede8300dcfe1a2e6'
        assert sha(self.lock.BRIDGE)==cfg['bridge'] and sha(self.lock.TRIAL)==cfg['trial']
        assert not any(p.exists() for p in (OLD,EDIT,START,DONE,ROOT/'bridge-voice-1.json',
                    ROOT/'trial-voice-1.json',ROOT/'pickup-voice-1.json',P/'trials/114-voice-gate.json'))
        plan,h=narrate.locked(114)
        assert h==voice114.PLAN==cfg['plan'] and sha(self.lock.REVIEW)==cfg['observation']
        report=read(LISTEN)
        assert report['holds']==report['retakes']==IDS and report['nativeStudy']==cfg['observation']
        new=original(report,plan,narrate.verify(114,h))
        assert not narrate.proofpath(114,report['newPlan']).exists()
        for i in IDS:
            text=new['lines'][i-1]['ko']
            assert not (A/'114'/f'114-{i:03}-{base.digest(text.encode())[:18]}.wav').exists()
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
        catalog_revise.revise(114,spec)
        assert sha(self.lock.PLAN)==spec['newPlan'] and sha(OLD)==voice114.PLAN
        if not self.clear(g,identity) or g.busy_reason():
            raise RuntimeError('Check current occupancy before picking up the revision')
        narrate.run(114)
        catalog_reuse.carry(114)
        new=spec['newPlan']
        h=sha(narrate.proofpath(114,new))
        reuse=ROOT/('blind-'+h[:20])/'reuse.json'
        assert read(reuse)['newIds']==IDS and len(read(reuse)['unchanged'])==39
        assert narrate.verify(114,new)['profile']==cfg
        base.create(DONE,dict(plan=new,voice=h,retakes=IDS,reused=39,original=VOICE,
                              reuse=sha(reuse),edit=sha(EDIT),acceptedRaw=False,humanApproved=False))
        print('Recorded',114,IDS,h,flush=True)


if __name__=='__main__':
    if len(sys.argv)==2:
        print('Checked',Pickup().check(sys.argv[1])[0]['newPlan'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        Pickup().once(sys.argv[2])
    else:
        raise SystemExit('Use listening report SHA, optionally preceded by --once')
