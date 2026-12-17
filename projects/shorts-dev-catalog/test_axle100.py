import unittest
from axle100 import Van, Motion, loads, advance, sample


class FourProbes(unittest.TestCase):
    def test_flat_bears_weight(self):
        v = Van()
        self.assertEqual([f for _,f in loads(v,Motion(),[0]*4)], [2943]*4)
        self.assertEqual(advance(v,Motion(),[0]*4), Motion())

    def test_one_sided_step(self):
        v = Van()
        for x,sign in ((0,-1),(1,1)):
            road = [0.]*4
            road[x] = .08
            self.assertAlmostEqual(loads(v,Motion(),road)[x][1]-2943,1920)
            s = advance(v,Motion(),road)
            self.assertGreater(s.pitch,0)
            self.assertGreater(sign*s.bank,0)
            self.assertGreater(s.up,0)

    def test_full_width_step(self):
        self.assertTrue(all(s.bank == 0 for _,_,s,_ in sample(right=False)))

    def test_two_axles(self):
        data=list(sample())
        self.assertEqual(len(data),181)
        self.assertEqual([i for i,(_,r,s,w)in enumerate(data)if r[1]],list(range(15,27)))
        self.assertEqual([i for i,(_,r,s,w)in enumerate(data)if r[3]],list(range(93,105)))
        self.assertFalse(any(r[0] or r[2] for _,r,_,_ in data))

    def test_damping_reduces_rocking(self):
        def peak(d):
            return max(abs(s.bank) for t,_,s,_ in sample(damped=d) if .65<t<1.45)
        self.assertLess(peak(True),peak(False)/3)

    def test_no_tension_at_air_gap(self):
        self.assertEqual(loads(Van(),Motion(up=-1),[0.,-.2,0.,0.])[1],(0.,0.))
        with self.assertRaises(ValueError):
            loads(Van(),Motion(),[0.,1.,0.,0.])
        with self.assertRaises(ValueError):
            advance(Van(),Motion(),[0.]*4,1/10)


if __name__=='__main__':
    unittest.main()
