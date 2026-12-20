"""Exercise admission and failure handling without an engine, lease or audio."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

import voice106 as voice
from series import D, read, sha, store


class Archive(unittest.TestCase):
    def test_existing_pins_and_approved_profile(self):
        self.assertEqual(voice.profile()['engine'], voice.ENGINE)
        for pins in (voice.PINS, read(voice.P/'trials/remaining98-programs.json')):
            for name, value in pins.items():
                self.assertEqual(sha(voice.P/name), value, name)


class Ticket:
    """Fake the two local records under the test's D temp folder."""
    def __init__(self, path):
        self.path = path
        self.record = dict(test=path.name)

    def acquire(self):
        voice.create(self.path, self.record)

    def close(self):
        self.path.unlink()


class Admission(unittest.TestCase):
    def patched(self, p):
        self.addCleanup(p.stop)
        return p.start()

    def setUp(self):
        tmp = TemporaryDirectory(dir=D/'temp')
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        p, q, a, o, w = (base/k for k in ('catalog', 'review', 'audio', 'output', 'work'))
        root = q/'106'
        root.mkdir(parents=True)
        a.mkdir()
        self.wait = w/'voice106-wait.json'
        self.worker = w/'voice106-worker.json'
        self.session, self.state = w/'remaining98-session.json', w/'remaining98-progress.json'
        self.plan, self.trial = p/'plans/106.json', p/'trials/106.json'
        self.launch = root/'voice-start-1.json'
        self.profile = a/'106/profile.json'
        self.source = p/'trials/106-voice-source-v1.json'
        self.proposal = dict(n=106, status='locked', text='한글')
        self.h = voice.digest(voice.serialized(self.proposal))
        self.proof = root/('voice-'+self.h+'.json')
        self.cfg = dict(engine='fake')
        self.events = []
        self.now = 0
        self.g = SimpleNamespace(SingleWorker=Ticket, LEASE=base/'lease',
                                 busy_reason=lambda: None, ours=lambda r: True, alive=lambda r: True)
        self.lock = SimpleNamespace(proposal=lambda: self.proposal, lock=self.publish)
        self.patched(patch.dict(sys.modules, lock106=self.lock))
        sys.modules.pop('render_narration', None)
        self.patched(patch.object(voice, 'print', create=True))
        archive = w/'fake.py'
        store(archive, self.cfg)
        self.patched(patch.multiple(voice, P=p, R=base, O=o, W=w, ROOT=root, DEST=a/'106',
            TRIAL=self.trial, PLAN=self.plan, START=self.launch, WAIT=self.wait, ACTIVE=self.worker,
            PINS={}, SOURCE=self.source, ENGINE=sha(archive), ARCHIVE=archive, disk=Mock(),
            profile=lambda: self.cfg, guard=lambda: self.g,
            time=SimpleNamespace(monotonic=lambda: self.now, time=lambda: self.now, sleep=self.advance)))
        self.patched(patch.multiple(voice.queue, P=p, Q=q, A=a, O=o, state=self.state,
            session=self.session, scope_check=lambda status: [106], sibling_exists=lambda n: False))
        self.patched(patch.object(voice.assembly100, 'permitted', lambda g: True))
        self.patched(patch.object(voice.assembly100.studies, 'idle', self.idle))
        self.patched(patch.object(voice.restore103, 'bind', lambda raw: self.events.append('bind')))
        self.patched(patch.multiple(voice.narrate, run=self.generate, verify=lambda n, h: read(self.proof),
                                   proofpath=lambda n, h: self.proof))
        store(o/'status.json', {})
        store(self.session, dict(token='s', pid=1, createTime=2, child=None))
        self.progress('waiting-for-verified-inputs')
        store(p/'trials/remaining98-programs.json', {})
        pins = {}
        for name in ('voice106.py', 'lock106.py'):
            store(p/name, dict(name=name))
            pins[name] = sha(p/name)
        store(self.source, dict(n=106, plan=self.h, programs=pins))
        self.key = sha(self.source)

    def progress(self, mode, attempts=None):
        store(self.state, dict(mode=mode, attempts=attempts or []))

    def idle(self, g):
        self.assertFalse(self.worker.exists(), 'would deadlock on own worker')
        return read(self.state)['mode'] == 'waiting-for-verified-inputs'

    def advance(self, seconds):
        self.now += seconds
        if self.worker.exists():
            self.progress('waiting-for-current-worker')

    def publish(self):
        self.events.append('lock')
        self.assertEqual(read(self.state)['mode'], 'waiting-for-current-worker')
        self.assertTrue(self.worker.exists() and self.wait.exists())
        self.assertEqual(read(self.profile), self.cfg)
        self.assertEqual(read(self.launch)['plan'], self.h)
        store(self.plan, self.proposal)
        pilot = voice.ROOT/'pilot.json'
        store(pilot, dict(planSha=self.h))
        store(self.trial, dict(lockedPlan=self.h, pilotSha=sha(pilot)))
        self.assertEqual(list(voice.queue.ready(106)), [])

    def generate(self, n):
        self.events.append('run')
        self.assertEqual(n, 106)
        self.assertTrue(self.worker.exists())
        store(self.proof, dict(profile=self.cfg, samples=20, items=[dict(samples=20)],
                               approved=False, asrChecked=False, listened=False))

    def released(self):
        self.assertFalse(self.worker.exists() or self.wait.exists())

    def test_default_is_read_only_and_both_hashes_are_required(self):
        self.assertEqual(voice.check(self.key), (self.h, self.cfg))
        self.assertFalse(self.events or self.launch.exists() or self.profile.exists())
        self.released()
        with self.assertRaises(ValueError):
            voice.check('0'*64)
        self.proposal.update(text='변경')
        with self.assertRaises(ValueError):
            voice.check(self.key)
        store(voice.P/'lock106.py', {})
        with self.assertRaises(ValueError):
            voice.sources(self.key)

    def test_prior_artifacts_or_attempts_are_holds(self):
        for path in (self.plan, self.trial, self.launch, self.proof, self.profile,
                     voice.ROOT/'pilot.json', voice.DEST/'other.wav'):
            store(path, {})
            with self.assertRaises(FileExistsError, msg=str(path)):
                voice.clean_start()
            path.unlink()
        for status in ('started', 'inspect', 'ended'):
            self.progress('waiting-for-verified-inputs', [dict(job=[106,'narrate.py','106','other'],status=status)])
            with self.assertRaises(FileExistsError):
                voice.clean_start()
        self.progress('waiting-for-verified-inputs', [dict(job=[106,'survey106.py','--survey','key'])])
        voice.clean_start()

    def test_order_single_use_and_handoff(self):
        voice.once(self.key)
        self.assertEqual(self.events, ['bind', 'lock', 'run'])
        self.released()
        self.assertEqual([stage for _,stage,_,_ in voice.queue.ready(106)],
                         ['speech_review.py', 'catalog_monitor.py'])
        with self.assertRaises(FileExistsError):
            voice.once(self.key)

    def test_stale_import_or_guard_stops_before_lock(self):
        sys.modules['render_narration'] = object()
        with self.assertRaisesRegex(RuntimeError, 'fresh Python'):
            voice.once(self.key)
        self.released()
        self.assertFalse(self.events or self.profile.exists() or self.launch.exists())
        with patch.object(voice.assembly100, 'permitted', lambda g: False):
            with self.assertRaisesRegex(RuntimeError, 'No permitted'):
                voice.once(self.key)
        self.released()

    def test_failed_lock_is_not_retried_by_either_driver(self):
        def interrupted():
            self.publish()
            raise RuntimeError('interrupted')
        self.lock.lock = interrupted
        with self.assertRaisesRegex(RuntimeError, 'interrupted'):
            voice.once(self.key)
        self.released()
        self.assertEqual(self.events, ['bind', 'lock'])
        self.assertEqual(list(voice.queue.ready(106)), [])
        with self.assertRaises(FileExistsError):
            voice.once(self.key)

    def test_priority_and_foreign_workers_block_entry(self):
        identity = voice.session(self.g)
        for name in ('recut100-load-wait.json','paired100-wait.json','assembly103-wait.json',
                     'other-worker.json','worker.json','other-session.json'):
            path = voice.W/name
            store(path, {})
            self.assertFalse(voice.clear(self.g, identity))
            path.unlink()
        self.assertTrue(voice.clear(self.g, identity))
        store(self.session, dict(read(self.session), child=dict(pid=2)))
        self.assertFalse(voice.clear(self.g, identity))
        store(self.session, dict(read(self.session), token='another'))
        with self.assertRaises(RuntimeError):
            voice.clear(self.g, identity)

    def test_acknowledgement_timeout_is_bounded(self):
        self.patched(patch.object(voice, 'MAX_WAIT', 90))
        self.patched(patch.object(voice.time, 'sleep', lambda dt: setattr(self, 'now', self.now+dt)))
        with self.assertRaises(TimeoutError):
            voice.once(self.key)
        self.assertLessEqual(self.now, 101)
        self.assertFalse(self.events or self.profile.exists() or self.launch.exists())
        self.released()

    def test_priority_arrives_during_ack(self):
        path = voice.W/'assembly103-wait.json'
        def priority_first(dt):
            self.now += dt
            if self.worker.exists() and self.now == 2:
                store(path, {})
            elif path.exists():
                self.assertFalse(self.worker.exists())
                path.unlink()
            else:
                self.advance(0)
        self.patched(patch.object(voice.time, 'sleep', priority_first))
        voice.once(self.key)
        self.assertGreaterEqual(self.now, 14)
        self.assertEqual(self.events, ['bind', 'lock', 'run'])
        self.released()


if __name__ == '__main__':
    unittest.main()
