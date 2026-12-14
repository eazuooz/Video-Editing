import unittest
from cliff045 import route, expected_gems, timed_return

class Cliff(unittest.TestCase):
    def test_touch_does_not_bank(self):
        complete,failed=route('leap'),route('fall')
        self.assertEqual(complete[1],failed[1])
        self.assertEqual(complete[1].secured,0)
        self.assertEqual(complete[-1].secured,3)
        self.assertEqual(failed[-1].secured,0)
        self.assertEqual(failed[-1].pending,0)
    def test_reward_change_only(self):
        safe=route('bridge')[-1].secured
        self.assertLess(expected_gems(.5,1),safe)
        self.assertEqual(expected_gems(.5,2),safe)
        self.assertGreater(expected_gems(.5,3),safe)
        self.assertEqual(route('bridge',1),route('bridge',3))
    def test_timer_edge(self):
        self.assertTrue(timed_return(2,1.9))
        self.assertFalse(timed_return(2,2))
        self.assertFalse(timed_return(2,2.1))
    def test_invalid(self):
        for rate in (-1,1.1,float('nan')):
            with self.assertRaises(ValueError):expected_gems(rate,3)
        with self.assertRaises(ValueError):route('fall',0)
        with self.assertRaises(ValueError):timed_return(-1,1)
if __name__=='__main__':unittest.main()
