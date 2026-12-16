from unittest import TestCase
import math
from festival079 import interpret

class TestFestival(TestCase):
    def batch(self):
        rows=['setup,2475,1024,64,31,10000000']
        bins=['error,0,0.0061,0.0015,4.8','error,1,0.00000003,0.00000001,4.7','error,2,0.055,0.023,5.0']
        rows.extend(bins*2)
        rows.extend(f'sample,{layout},{j},{k},{(j+1)*640},{k*.5}' for layout in range(2) for j in range(31) for k in range(3))
        return rows

    def test_timer_conversion(self):
        r=interpret(self.batch())
        self.assertEqual(len(r['durations']),6)
        for v in r['durations']:
            self.assertEqual(v['medianUs'],16)
            self.assertAlmostEqual(v['medianFrameSharePercent'],.096)
        self.assertEqual(r['layoutsBytes'],[4096,10137600])
        self.assertEqual(r['casesEach'],158400)

    def test_data_mismatch(self):
        for j in [4,-1]:
            lines=self.batch()
            lines[j]=lines[j].rsplit(',',1)[0]+',0.111'
            with self.assertRaises(AssertionError):interpret(lines)

    def test_incomplete_and_duplicate(self):
        for missing in (True,False):
            lines=self.batch()
            if missing:lines.pop()
            else:lines[-1]=lines[-2]
            with self.assertRaises(AssertionError):interpret(lines)

    def test_clock(self):
        for ticks in (-30,0):
            lines=self.batch()
            lines[0]=lines[0].rsplit(',',1)[0]+','+str(ticks)
            with self.assertRaises(AssertionError):interpret(lines)

    def test_paper_motion(self):
        def fast(u):
            x=2.0*u-1.0
            return -4.0*x*(1-abs(x))
        err=max(abs(fast(j/8192)-math.sin(j*math.tau/8192))for j in range(8192))
        self.assertTrue(.05<err<.06)
        for j in range(5):self.assertAlmostEqual(fast(j/4),math.sin(j*math.tau/4))
        # Different table addresses should still return identical values.
        memory=[math.sin(math.tau*j/1024) for j in range(1024)]*3
        self.assertEqual([memory[k] for k in (0,256,512)],[memory[k] for k in (2048,1280,512)])
