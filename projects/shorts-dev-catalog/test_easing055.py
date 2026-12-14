import unittest
import easing055 as e

class TestEasing055(unittest.TestCase):
    def test_range_and_ends(self):
        for curve in (e.steady,e.smooth,e.smoother,e.cubic,e.bounce,e.bezier):
            self.assertAlmostEqual(curve(0),0)
            self.assertAlmostEqual(curve(1),1)
            v=[curve(i/660) for i in range(661)]
            self.assertGreaterEqual(min(v),-1e-12)
            self.assertLessEqual(max(v),1+1e-12)
            if curve is not e.bounce:
                self.assertTrue(all(a<b for a,b in zip(v,v[1:])))
            for x in (-.01,1.001,float("nan")):
                with self.assertRaises(ValueError):
                    curve(x)

    def test_zero_velocity_and_acceleration(self):
        dt=1e-5
        for curve in (e.smooth,e.smoother,e.cubic):
            for x,s in ((0,dt),(1,-dt)):
                self.assertAlmostEqual((curve(x+s)-curve(x))/s,0,delta=4e-5)
                a=(curve(x+2*s)-2*curve(x+s)+curve(x))/(dt*dt)
                expected=0 if curve is not e.smooth else 6 if x==0 else -6
                self.assertAlmostEqual(a,expected,delta=.001)

    def test_first_and_last_step(self):
        for fn,expected in [(e.steady,.25),(e.smooth,5/32),(e.smoother,53/512),(e.cubic,1/16)]:
            self.assertAlmostEqual(fn(.25),expected)
            self.assertAlmostEqual(1-fn(.75),expected)

    def test_floor_and_peaks(self):
        for i in (48,96,120,132):
            x=i/132
            self.assertAlmostEqual(e.bounce(x),1)
            self.assertLess(e.bounce(x-.0001),1)
            if i!=132:
                self.assertLess(e.bounce(x+.0001),1)
        for x,h in [(72,1/4),(108,1/16),(126,1/64)]:
            self.assertAlmostEqual(1-e.bounce(x/132),h)
            self.assertLess(e.bounce(x/132),e.bounce((x+1)/132))
            self.assertLess(e.bounce(x/132),e.bounce((x-1)/132))

    def test_bezier_uses_time(self):
        for t in (.1,.25,.4,.67,.98):
            self.assertAlmostEqual(e.bezier(t,1/3),e.smooth(t))
            self.assertAlmostEqual(e.bezier(t,0),t)
            self.assertAlmostEqual(e.bezier(t),1-e.bezier(1-t))
        self.assertGreater(abs(e.bezier(.25)-e.cubic(.25)),.002)
        self.assertEqual(e.bezier(.5),e.cubic(.5))

    def test_middle_slope(self):
        dt=1e-6
        for fn,expected in [(e.steady,1),(e.smooth,1.5),(e.smoother,1.875),(e.cubic,3),(e.bezier,1/.34)]:
            self.assertAlmostEqual((fn(.5+dt)-fn(.5-dt))/(2*dt),expected,delta=1e-5)
