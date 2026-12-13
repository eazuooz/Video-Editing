import unittest
from rollback042 import simulate,advance,State

class DelayedInput(unittest.TestCase):
    def test_miss_becomes_hit(self):
        r=simulate()
        self.assertEqual((r['restored'],r['simulated'],r['recomputed']),(2,5,3))
        self.assertEqual([p.ball for p in r['previous']],[0,1,2,3,4,5])
        self.assertEqual([p.ball for p in r['correct'][:6]],[0,1,2,3,4,3])
        self.assertFalse(r['previous'][-1].hit)
        self.assertTrue(r['correct'][5].hit)
    def test_matching_input(self):
        r=simulate(changed=False)
        self.assertFalse(r['wrong'])
        self.assertEqual(0,r['recomputed'])
        self.assertIsNone(r['restored'])
        self.assertEqual(r['correct'][:6],r['previous'])
    def test_boundary(self):
        for late in range(5):
            for delay in range(5):
                r=simulate(True,late,delay)
                self.assertEqual(r['wrong'],late>delay)
                self.assertEqual(r['recomputed'],max(0,late-delay))
                self.assertEqual(r['correct'],simulate()['correct'])
    def test_invalid(self):
        with self.assertRaises(ValueError):advance(State(),-1)
        with self.assertRaises(ValueError):simulate(delay=-1)
