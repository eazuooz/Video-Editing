"""Single protected narration window for a reviewed, unstarted catalog lesson."""
import sys
import time

import assembly100
import narrate
import restore103
import run_remaining as queue
import voice106 as base
from series import A, O, P, Q, R, W, disk, guard, read, sha


class Recording:
    def __init__(self,n,lock,driver,programs,priority=()):
        self.n=n
        self.lock=lock
        self.driver=driver
        self.programs=set(programs)|{driver.name,'catalog_voice.py','voice106.py',f'lock{n}.py'}
        self.priority=base.PRIORITY+tuple(priority)
        self.source=P/f'trials/{n}-voice-source-v1.json'
        self.wait=W/f'voice{n}-wait.json'
        self.active=W/f'voice{n}-worker.json'

    def sources(self,key):
        if not __debug__ or sha(self.source)!=key:
            raise ValueError('Use the reviewed voice source')
        spec=read(self.source)
        if (spec['n']!=self.n or spec['localReviewOnly'] is not True or spec['humanApproved'] is not False
                or spec['observation']!=sha(self.lock.REVIEW) or set(spec['programs'])!=self.programs):
            raise ValueError('Review, program set or scope changed')
        for pins in (base.PINS,read(P/'trials/remaining98-programs.json'),spec['programs']):
            for name,expected in pins.items():
                path=P/name
                if not path.resolve().is_relative_to(P.resolve()) or sha(path)!=expected:
                    raise ValueError('Changed input '+name)
        return spec

    def scope(self):
        n=self.n
        if (n not in queue.scope_check(read(O/'status.json')) or queue.sibling_exists(n)
                or (P/f'delivery/{n}.json').exists() or (O/str(n)).exists()):
            raise ValueError('Episode already claimed or out of scope')
        if any(row['job'][:2]==[n,'narrate.py'] for row in read(queue.state)['attempts']):
            raise FileExistsError('Previous voice attempt')

    def clean(self):
        self.scope()
        m=self.lock
        if (m.ROOT!=Q/str(self.n) or m.DEST!=A/str(self.n) or m.PLAN!=P/f'plans/{self.n}.json'
                or m.TRIAL!=P/f'trials/{self.n}.json' or m.BRIDGE!=m.ROOT/'pilot.json'
                or m.START!=m.ROOT/'voice-start-1.json'):
            raise ValueError('Wrong recording paths')
        if (any(p.exists() for p in (m.PLAN,m.TRIAL,m.START,m.BRIDGE))
                or any(next(m.ROOT.glob(pattern),None) for pattern in ('voice*','blind-*','monitor-*'))
                or (m.DEST.exists() and any(m.DEST.iterdir()))):
            raise FileExistsError('Inspect existing plan, narration or review')

    def check(self,key):
        spec=self.sources(key)
        self.clean()
        docs=self.lock.documents(spec['observation'])
        plan=docs[self.lock.PLAN]
        if (plan['n']!=self.n or plan['status']!='locked' or plan['visualStudy']!=spec['observation']
                or len(plan['lines'])!=spec['count'] or spec['count']<1
                or self.lock.digest(plan)!=spec['plan']
                or self.lock.digest(docs[self.lock.TRIAL])!=spec['trial']
                or self.lock.digest(docs[self.lock.BRIDGE])!=spec['bridge']):
            raise ValueError('Plan or pilot evidence changed')
        return spec,base.profile()

    def queued_first(self):
        return any((W/(name+'-wait.json')).exists() for name in self.priority)

    def clear(self,g,identity):
        if base.session(g)!=identity:
            raise RuntimeError('Catalog session changed')
        return (not self.queued_first() and read(queue.session)['child'] is None
                and not any(p!=self.active for p in W.glob('*worker.json'))
                and not any(p!=queue.session for p in W.glob('*-session.json'))
                and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                and not g.LEASE.exists())

    def acknowledged(self,g,identity,deadline):
        until=min(deadline,time.monotonic()+base.ACK_WAIT)
        while time.monotonic()<until and self.clear(g,identity):
            mode=read(queue.state)['mode']
            if mode=='waiting-for-current-worker':
                return True
            if mode!='waiting-for-verified-inputs':
                return False
            time.sleep(2)
        return False

    def start(self,key,spec,cfg,g,identity):
        m=self.lock
        raw=base.ARCHIVE.read_bytes()
        if 'render_narration' in sys.modules or base.digest(raw)!=base.ENGINE:
            raise RuntimeError('Use fresh interpreter and approved engine')
        restore103.bind(raw)
        self.clean()
        assert self.sources(key)==spec and read(queue.state)['mode']=='waiting-for-current-worker'
        if not self.clear(g,identity) or g.busy_reason():
            raise RuntimeError('Resource status changed')
        plan=spec['plan']
        base.create(m.START,dict(n=self.n,source=key,plan=plan,engine=base.ENGINE,
                    driver=sha(self.driver),recording=sha(P/'catalog_voice.py'),at=time.time()))
        # Publish the plan last, after reserving the profile so the queue cannot take it.
        m.DEST.mkdir(exist_ok=True)
        base.create(m.DEST/'profile.json',cfg)
        m.lock(spec['observation'],plan)
        self.scope()
        assert self.sources(key)==spec and sha(m.PLAN)==plan==read(m.TRIAL)['lockedPlan']
        assert sha(m.TRIAL)==spec['trial'] and sha(m.BRIDGE)==spec['bridge']==read(m.TRIAL)['pilotSha']
        assert read(m.BRIDGE)['planSha']==plan and set(m.DEST.iterdir())=={m.DEST/'profile.json'}
        assert read(m.DEST/'profile.json')==cfg==base.profile() and not narrate.proofpath(self.n,plan).exists()
        if (not self.clear(g,identity) or read(queue.state)['mode']!='waiting-for-current-worker'
                or g.busy_reason()):
            raise RuntimeError('Inspect reserved narration before proceeding')
        narrate.run(self.n)
        proof=narrate.verify(self.n,plan)
        assert proof['profile']==cfg and proof['approved'] is False and not proof['asrChecked'] and not proof['listened']
        assert len(proof['items'])==spec['count'] and proof['samples']==sum(i['samples'] for i in proof['items'])>0
        print('Recorded',self.n,spec['count'],sha(narrate.proofpath(self.n,plan)),flush=True)

    def once(self,key):
        spec,cfg=self.check(key)
        disk()
        g=guard()
        identity=base.session(g)
        if self.wait.exists() or self.active.exists():
            raise FileExistsError('Inspect current narration worker')
        ticket=g.SingleWorker(path=self.wait)
        ticket.acquire()
        try:
            deadline=time.monotonic()+base.MAX_WAIT
            while time.monotonic()<deadline:
                if base.session(g)!=identity:
                    raise RuntimeError('Catalog restarted')
                if not self.queued_first() and assembly100.studies.idle(g):
                    worker=g.SingleWorker(path=self.active)
                    worker.acquire()
                    try:
                        if self.acknowledged(g,identity,deadline):
                            if self.check(key)!=(spec,cfg):
                                raise ValueError('Reviewed inputs changed')
                            disk()
                            if (time.monotonic()<deadline and self.clear(g,identity)
                                    and not g.busy_reason() and read(self.wait)==ticket.record
                                    and read(self.active)==worker.record):
                                return self.start(key,spec,cfg,g,identity)
                    finally:
                        worker.close()
                time.sleep(10)
            raise TimeoutError('Check resource occupancy and existing attempts')
        finally:
            ticket.close()
