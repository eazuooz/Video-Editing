"""CPU invariants for the 60 Hz tap-and-stamp experiment."""
import json
import unittest

import remote130 as m


class Playback(unittest.TestCase):
    def test_warm_up_and_full_timeline(self):
        for t in range(m.LAST+1):
            r = m.frame(t)
            self.assertAlmostEqual(r['serverX'],(t-25)/10)
            if t<3:
                self.assertIsNone(r['latestTick'])
                self.assertIsNone(r['latestX'])
            else:
                self.assertEqual(r['latestTick'],3*((t-3)//3))
            if t<6:
                self.assertIsNone(r['displayTick'])
                self.assertIsNone(r['displayX'])
                continue
            self.assertEqual(r['displayTick'],t-6)
            self.assertFalse(r['held'])
            self.assertAlmostEqual(r['displayX'],(t-31)/10)
            self.assertAlmostEqual(r['serverX']-r['displayX'],.6)
            self.assertLessEqual(r['fromTick'],t-6)
            self.assertGreaterEqual(r['toTick'],t-6)
            self.assertTrue(0<=r['mix']<=1)

    def test_received_samples_only(self):
        for late in (False,True):
            for turn in (False,True):
                for t in range(6,m.LAST+1):
                    frame = m.frame(t,turn=turn,late=late)
                    for name in ('latestTick','fromTick','toTick'):
                        stamp = frame[name]
                        if stamp is not None:
                            self.assertLessEqual(m.arrival(stamp,late=late),t)
                    a = m.position(frame['fromTick'],turn=turn)
                    b = m.position(frame['toTick'],turn=turn) if frame['toTick'] is not None else a
                    self.assertAlmostEqual(frame['displayX'],a+frame['mix']*(b-a))
                    self.assertLessEqual(frame['displayTick'],frame['latestTick'])

    def test_uniform_steps(self):
        r = m.movement()
        self.assertEqual((r['start'],r['end'],r['steps']),(30,42,12))
        self.assertEqual(r['latest']['increments'],[0,0,.3]*4)
        self.assertEqual(r['latest']['stationary'],8)
        self.assertEqual(r['buffered']['increments'],[.1]*12)
        self.assertEqual(r['buffered']['stationary'],0)
        self.assertEqual(r['latest']['distance'],1.2)
        self.assertEqual(r['buffered']['distance'],1.2)

    def test_late_and_reordered_sample(self):
        self.assertEqual(m.arrival(27,late=True),35)
        self.assertEqual(m.arrival(30,late=True),33)
        for t in (31,32):
            f = m.frame(t,late=True)
            self.assertTrue(f['held'])
            self.assertEqual((f['displayTick'],f['displayX'],f['toTick']),(24,-.1,None))
        self.assertEqual(m.frame(33,late=True)['displayX'],.2)
        self.assertEqual(m.frame(35,late=True)['latestTick'],30)
        self.assertEqual(m.movement(late=True)['buffered']['increments'][:3],[0,0,.3])
        result = m.trial(late=True)
        self.assertEqual((result['rewind']['tick'],result['rewind']['x']),(24,-.1))
        self.assertTrue(result['awarded'])


class Decision(unittest.TestCase):
    def test_three_times_and_authority(self):
        f = m.frame(31)
        self.assertEqual((f['fromTick'],f['toTick'],f['mix']),(24,27,1/3))
        self.assertEqual((f['displayX'],f['latestX'],f['serverX']),(0,.2,.6))
        d = m.trial()
        self.assertEqual((d['displayTick'],d['pressTick'],d['receiveTick']),(25,31,34))
        self.assertEqual((d['displayAge'],d['rewindAge']),(6,9))
        self.assertEqual([d[k]['hit'] for k in ('screen','atPress','atReceipt','rewind')],
                         [True,False,False,True])
        self.assertEqual(d['atReceipt']['x'],.9)
        self.assertEqual(d['liveBeforeX'],d['liveAfterX'])
        # A policy favouring the current pose can instead accept this point.
        d = m.trial(tap=.9)
        self.assertTrue(d['atReceipt']['hit'])
        self.assertFalse(d['screen']['hit'])
        self.assertFalse(d['awarded'])

    def test_no_cover_penetration(self):
        d = m.trial(cover=True)
        self.assertFalse(d['atPress']['fullyHidden'])
        self.assertTrue(d['atReceipt']['fullyHidden'])
        self.assertFalse(d['rewind']['fullyHidden'])
        self.assertTrue(d['awarded'])
        # A point on the curtain edge itself is blocked even in the history.
        q = m.trial(36,tap=.5,cover=True)
        self.assertTrue(q['rewind']['inside'])
        self.assertTrue(q['rewind']['maskAtTap'])
        self.assertFalse(q['awarded'])
        self.assertTrue(m.trial(36,tap=.499,cover=True)['awarded'])
        self.assertTrue(m.trial(36,tap=.5)['awarded'])

    def test_edge_inclusive_and_stale_input(self):
        for x in (-.3,.3):
            self.assertTrue(m.trial(tap=x)['awarded'])
        self.assertFalse(m.trial(tap=.3001)['awarded'])
        self.assertTrue(m.trial(up=6)['awarded'])   # 12 ticks old
        for d in (m.trial(up=7),m.trial(history=8),m.trial(history=0)):
            self.assertTrue(d['expired'])
            self.assertIsNone(d['rewind'])
            self.assertFalse(d['awarded'])
            self.assertEqual(d['liveBeforeX'],d['liveAfterX'])

    def test_abrupt_turn_breaks_reconstruction(self):
        self.assertEqual([m.position(t,turn=True) for t in (24,25,27)],[-.1,0,-.2])
        d = m.trial(turn=True,tap=-.4)
        self.assertEqual(d['screen']['x'],-2/15)
        self.assertAlmostEqual(d['screen']['offset'],4/15)
        self.assertTrue(d['screen']['hit'])
        self.assertEqual((d['rewind']['x'],d['rewind']['offset']),(0,.4))
        self.assertFalse(d['awarded'])
        self.assertTrue(m.trial(turn=True)['awarded'])

    def test_all_inputs_use_recorded_positions(self):
        for k in range(6,m.LAST-m.UP+1):
            d = m.trial(k)
            self.assertEqual(d['rewind']['x'],m.position(k-6))
            self.assertEqual(d['liveAfterX'],m.position(k+3))
            self.assertTrue(d['awarded'])

    def test_report_and_validation(self):
        d = m.report()
        self.assertEqual((d['samplesPerSecond'],d['firstFullyHidden'],d['centreShiftWidths']),
                         (20,33,1.5))
        self.assertEqual(d,json.loads(json.dumps(d,allow_nan=False)))
        self.assertEqual(d,m.report())
        for t in (True,-1,61,1.2):
            with self.assertRaises(ValueError):
                m.frame(t)
        for kwargs in (dict(press=5),dict(press=58),dict(up=-1),dict(history=True),
                       dict(tap=False),dict(tap=float('inf')),dict(tap=float('nan'))):
            with self.assertRaises(ValueError):
                m.trial(**kwargs)
        with self.assertRaises(ValueError):
            m.arrival(4)
        with self.assertRaises(ValueError):
            m.movement(5)
        with self.assertRaises(ValueError):
            m.movement(60,1)


if __name__=='__main__':
    unittest.main()
