from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from series import D, O, read, sha, store
import run_remaining as run


class TestRemaining(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory(dir=D/'temp')
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        self.k='110'
        self.n=110
        self.p=root/'main'
        self.q=root/'review'
        self.a=root/'audio'
        self.o=root/'output'
        self.s=root/'sibling'
        self.plan=self.p/'plans/110.json'
        self.trial=self.p/'trials/110.json'
        self.pilot=self.q/'110/pilot.json'
        store(self.o/'status.json',dict(rows={'110':dict(planSha=None)}))
        p=patch.multiple(run,P=self.p,Q=self.q,A=self.a,O=self.o,sibling=self.s)
        p.start()
        self.addCleanup(p.stop)

    def stages(self):
        return [s for _,s,_,_ in run.candidates([self.n])]

    def locked(self):
        store(self.plan,dict(status='locked'))
        store(self.pilot,dict(planSha=sha(self.plan)))
        store(self.trial,dict(lockedPlan=sha(self.plan),pilotSha=sha(self.pilot)))
        store(self.o/'status.json',dict(rows={'110':dict(planSha=sha(self.plan))}))

    def test_incomplete_pilot_never_generates_audio(self):
        self.assertEqual(self.stages(),[])
        self.locked()
        self.assertEqual(self.stages(),['narrate.py'])
        store(self.pilot,dict(planSha='wrong'))
        self.assertEqual(self.stages(),[])

    def test_partial_must_be_inspected(self):
        self.locked()
        store(self.a/'110/profile.json',{})
        self.assertEqual(self.stages(),[])

    def test_verified_voice_requires_audit_and_listening(self):
        self.locked()
        voice=self.q/('110/voice-'+sha(self.plan)+'.json')
        store(voice,dict(n=110))
        self.assertEqual(self.stages(),['speech_review.py','catalog_monitor.py'])
        suffix=sha(voice)[:20]
        store(self.q/('110/blind-'+suffix+'/audit.json'),{})
        store(self.q/('110/monitor-'+suffix+'/inputs.json'),{})
        self.assertEqual(self.stages(),[])

    def test_draft_board_does_not_deliver(self):
        self.locked()
        store(self.o/'status.json',dict(rows={'110':dict(planSha=None)}))
        self.assertEqual(self.stages(),['narrate.py','board.py'])

    def test_sibling_skips_all_work(self):
        self.locked()
        (self.s/'110').mkdir(parents=True)
        self.assertEqual(self.stages(),[])

    def test_delivery_only_runs_board_checks(self):
        self.locked()
        store(self.p/'delivery/110.json',dict(n=110))
        self.assertEqual(self.stages(),['board.py'])


class TestScope(TestCase):
    def test_no_duplicates(self):
        status=read(O/'status.json')
        pending=run.scope_check(status)
        self.assertEqual(len(run.subjects),98)
        self.assertEqual(set(run.external)|set(run.subjects),set(range(100,205)))
        self.assertFalse(set(run.external).intersection(pending))
        with self.assertRaises(ValueError):
            run.scope_check(dict(status,remaining=pending+[101]))
        with self.assertRaises(ValueError):
            run.scope_check(dict(status,excludedClaude=[]))
