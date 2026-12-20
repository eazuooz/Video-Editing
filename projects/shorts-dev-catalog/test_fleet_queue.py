import unittest
from unittest.mock import patch
import fleet_queue as q
from fractions import Fraction
import inspect_depot as depot


class FleetRun(unittest.TestCase):
    def test_intervals(self):
        identity,candidates=depot.prepare(127)
        self.assertEqual(set(candidates),{'G1','G2'})
        self.assertFalse(identity['sourceAudio'] or identity['humanApproved'])
        log=depot.read(depot.LOG)
        timing=depot.clock(log['original'],Fraction(1,log['scale']),0)
        self.assertEqual([len(depot.window(row,timing,[])['pts']) for row in candidates.values()],[243,405])

    def test_separate_stages(self):
        pilot,frames=q.jobs()
        self.assertEqual((pilot['n'],frames['n']),(126,127))
        self.assertEqual(q.prepare(pilot)[-1],'pilot')
        self.assertEqual(q.prepare(frames)[1:],['127','--extract'])
        for i in (101,102,104,105,107,108,109):
            with self.assertRaises(AssertionError):q.prepare(dict(pilot,n=i))

    def test_break_on_reuse(self):
        job=q.jobs()[0]
        with patch.object(q.earlier,'launch_file') as marker:
            marker.return_value.exists.return_value=True
            self.assertTrue(q.earlier.started(job))
        with patch.object(q,'PIN',''):
            with self.assertRaises(ValueError):q.jobs()
