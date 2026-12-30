"""Text + synthetic telemetry only. No native media, jobs, worker or lease."""
from pathlib import Path
from unittest.mock import Mock, patch
import unittest

import inspect_walker125 as check
from test_pilot125 import sample


class WalkerAudit(unittest.TestCase):
    def test_proposal_does_not_read_capture_or_attempt_execution(self):
        with patch.object(check,'scope',side_effect=AssertionError), \
             patch.object(check,'guard',side_effect=AssertionError), \
             patch.object(check,'reserve',side_effect=AssertionError), \
             patch.object(check,'_frame',side_effect=AssertionError):
            key,spec = check.proposal()
            self.assertRegex(key,r'^[0-9a-f]{16}$')
            self.assertEqual(spec['pilot']['attempt'],check.ATTEMPT)
            self.assertEqual(spec['pilot']['count'],168)
            with self.assertRaisesRegex(ValueError,'proposed key'):
                check.verify('wrong')

    def test_scope_keeps_sibling_and_prior_report_separate(self):
        # Do not query current registration, stop files or audit directory.
        status = dict(remaining=[125],newReady=[])
        with patch.object(check,'read',return_value=status), \
             patch.object(check,'excluded',return_value={}) as skip, \
             patch.object(check,'production_order',return_value=[125]), \
             patch.object(check,'sha',return_value=check.SIBLING) as digest, \
             patch.object(Path,'exists',return_value=False) as exists, \
             patch.object(Path,'glob',return_value=[]) as glob, \
             patch.object(Path,'resolve',lambda p:p):
            check.scope()
            glob.return_value = [Path('existing-audit')]
            with self.assertRaisesRegex(ValueError,'prior check'):
                check.scope()
            glob.return_value = []
            exists.side_effect = lambda: True
            with self.assertRaisesRegex(ValueError,'registered'):
                check.scope()
            exists.side_effect = None
            digest.return_value = 'changed'
            with self.assertRaisesRegex(ValueError,'sibling'):
                check.scope()
            digest.return_value = check.SIBLING
            skip.return_value = {125:True}
            with self.assertRaisesRegex(ValueError,'excluded'):
                check.scope()

    def test_resource_failures(self):
        g = Mock()
        g.LEASE.exists.return_value = False
        g.busy_reason.return_value = None
        with patch.object(check,'foreign',return_value=False) as other, \
             patch.object(Path,'glob',return_value=[]) as paths:
            check.available(g)
            g.busy_reason.return_value = 'busy'
            with self.assertRaisesRegex(ValueError,'resource'):
                check.available(g)
            g.busy_reason.return_value = None
            g.LEASE.exists.return_value = True
            with self.assertRaisesRegex(ValueError,'resource'):
                check.available(g)
            g.LEASE.exists.return_value = False
            paths.return_value = [Path('other-worker.json')]
            with self.assertRaisesRegex(ValueError,'resource'):
                check.available(g)
            paths.return_value = []
            other.return_value = True
            with self.assertRaisesRegex(ValueError,'resource'):
                check.available(g)

    def test_lease_loss_or_active_editor(self):
        g = Mock()
        g.psutil.process_iter.return_value = []
        w = dict(pid=41,child=None)
        lease = dict(phase=check.PHASE,output=str(check.D),token='synthetic')
        with patch.object(check.revision_windows,'active') as prior, \
             patch.object(check,'foreign',return_value=False), \
             patch.object(check,'read',side_effect=[w,lease,w,dict(lease,token='changed')]):
            check.active(g,w,lease)
            prior.assert_called_once_with(g)
            with self.assertRaisesRegex(ValueError,'Ownership'):
                check.active(g,w,lease)
            g.psutil.process_iter.return_value = [Mock(info=dict(name='UnrealEditor-Cmd.exe'))]
            with self.assertRaisesRegex(ValueError,'editor'):
                check.active(g,w,lease)

    def test_all_168_synthetic_pairs_and_58_repeats(self):
        first,flags,all_checks = {},[],[]
        ids = {}
        for i,row in enumerate(check.score.pilot()):
            ids[row['id'],row['tick']] = i
            pin = check.sha256(check.packed(check.prep.key(row))).hexdigest()
            info = check.record(row,i,sample(row,i),[12.,16.],pin,first,flags)
            all_checks.append(info)
        self.assertEqual((len(all_checks),len(first)),(168,110))
        self.assertEqual(sum(s['reuseSerial']!=s['frame'] for s in all_checks),58)
        self.assertEqual(flags,[])
        self.assertEqual(check.checks125.comparisons(ids,all_checks)['contactCounts'],[3,6,3])

    def test_distinguish_pose_changes_and_hold_mismatched_repeat(self):
        first,flags = {},[]
        for i,cue in enumerate((10,13,14)):
            r = check.score.pose(cue,30)
            check.record(r,i,sample(r,i),[6,6 if i<2 else 5.99],str(i),first,flags)
        self.assertEqual(len(first),2)
        self.assertEqual([x[:3] for x in flags],[[2,1,'Low contrast'],
                                                [2,1,'Unequal PNGs for the same camera state']])
        bad = sample(r,2)
        bad[1]['clock'] += 1
        with self.assertRaisesRegex(ValueError,'clock'):
            check.record(r,2,bad,[12,12],'2',first,[])

    def test_cap_color_logic(self):
        # Numeric examples from the original Workshop125.Leg palette.
        counts = [(8,(229,243,247)),(13,(255,121,83)),(17,(255,182,58)),(50,(21,35,56))]
        self.assertEqual(check.toe_color(counts,True),8)
        self.assertEqual(check.toe_color(counts,False),13)
        self.assertEqual(check.toe_color(counts[2:],False),0)


if __name__=='__main__':
    unittest.main()
