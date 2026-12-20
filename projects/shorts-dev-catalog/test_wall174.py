import unittest
import wall174 as m


class Course(unittest.TestCase):
    def test_height(self):
        self.assertEqual(m.frame('low',30)['y'],1.5)
        self.assertTrue(m.frame('low',47)['exit'])
        self.assertTrue(m.frame('high',30)['blocked'])
        self.assertFalse(m.frame('high',288)['exit'])
        self.assertTrue(m.frame('pulse',47)['exit'])
        self.assertFalse(m.frame('pulse',11)['pulse'])
        self.assertTrue(m.frame('pulse',12)['pulse'])

    def test_gate_clearance(self):
        for case in ('low','pulse','high'):
            for t in range(61):
                f=m.frame(case,t)
                if 1.7<f['x']<2.7:
                    self.assertGreaterEqual(f['y'],f['height'])

    def test_slide(self):
        results=m.report()['cases']
        self.assertEqual(results['drop']['land'],183)
        self.assertEqual(results['ground']['land'],60)
        self.assertEqual(results['slip']['land'],108)
        self.assertEqual(results['slip']['wallSlide'],36)
        self.assertEqual(m.frame('slip',46)['y'],1.24)
        self.assertTrue(m.frame('slip',46)['sliding'])

    def test_kicks(self):
        self.assertEqual(m.frame('once',46)['vx'],-4)
        self.assertEqual(m.frame('twice',92)['vx'],4)
        self.assertEqual(m.frame('once',76)['y'],2.74)
        self.assertEqual(m.frame('twice',122)['y'],3.98)
        self.assertFalse(m.frame('once',288)['exit'])
        self.assertFalse(m.frame('twice',134)['exit'])
        self.assertTrue(m.frame('twice',135)['exit'])

    def test_retry(self):
        for t in range(142):
            self.assertEqual(m.frame('retry',147+t),m.frame('twice',t))
        self.assertEqual(m.report()['cases']['retry']['exit'],282)

    def test_no_teleport_or_clipping(self):
        for name in m.CASES[3:]:
            last=m.frame(name,0)
            for t in range(1,289):
                f=m.frame(name,t)
                self.assertGreaterEqual(f['x'],.3)
                self.assertGreaterEqual(f['y'],0.)
                self.assertLessEqual(abs(f['x']-last['x']),4/60+1e-6)
                self.assertLessEqual(abs(f['y']-last['y']),.10001)
                if f['x']>2.7:
                    self.assertGreaterEqual(f['y'],3.7)
                if f['kick']:
                    self.assertTrue(last['sliding'])
                last=f

    def test_invalid(self):
        for mode,t in [('high',1.1),('other',0),('slip',289),('ground',-1)]:
            with self.assertRaises(ValueError):m.frame(mode,t)
