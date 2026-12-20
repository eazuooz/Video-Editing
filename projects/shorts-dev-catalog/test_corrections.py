import unittest
from unittest.mock import Mock, patch
import corrections as batch


class RevisionTests(unittest.TestCase):
    def test_identities(self):
        jobs=batch.jobs()
        self.assertEqual(len({batch.evidence(j) for j in jobs}),8)
        self.assertEqual(len({batch.launch_file(j) for j in jobs}),8)
        self.assertEqual([j['n'] for j in jobs],[106,112,110,111,125,124,125,126])
        self.assertEqual([j['count'] for j in jobs],[288,129,108,140,168,4,4,4])
        for j in jobs:
            if j['kind']=='pilot' and j['n'] in [110,111]:
                self.assertIn('-v2-',j['key'])

    def test_reject_mutation(self):
        with patch.object(batch,'PIN','altered'), self.assertRaises(ValueError):
            batch.jobs()

    def test_stop_or_existing_attempt(self):
        with patch.object(batch,'guard'), patch.object(batch,'allowed',return_value=False), \
             patch.object(batch,'once') as run:
            batch.follow()
            run.assert_not_called()
        with patch.object(batch,'launch_file') as p:
            p.return_value.exists.return_value=True
            self.assertTrue(all(batch.started(j) for j in batch.jobs()))

    def test_order_after_hold(self):
        worker=Mock()
        jobs=batch.jobs()
        with patch.object(batch,'guard',return_value=worker),patch.object(batch,'allowed',return_value=True), \
             patch.object(batch,'idle',return_value=True), patch.object(batch,'started',side_effect=lambda j:j==jobs[1]), \
             patch.object(batch.time,'sleep') as nap,patch.object(batch,'once',side_effect=[False]+[True]*7) as run:
            batch.follow()
        self.assertEqual([x.args[1] for x in run.call_args_list],jobs[:1]*2+jobs[2:])
        nap.assert_called_once()
        worker.SingleWorker.return_value.close.assert_called_once()

    def test_exclusion(self):
        with patch.object(batch.labs,'WAIT') as active:
            active.exists.return_value=True
            self.assertFalse(batch.idle(Mock()))
