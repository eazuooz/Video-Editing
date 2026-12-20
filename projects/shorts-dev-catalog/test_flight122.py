from copy import deepcopy
from fractions import Fraction
import unittest
import flight122 as f


class TrackClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log,cls.shots = f.inventory()

    def test_counts_and_boundaries(self):
        frames = list(f.panels())
        self.assertEqual(len(frames),470)
        self.assertEqual(len(set(row['pts'] for row in frames)),235)
        self.assertEqual([(frames[j]['key'],frames[j]['local'],frames[j]['pts'])
                          for j in (0,309,310,-1)],
                         [('G1b',0,3252249),('G1b',154,3406403),
                          ('G2a',18,4446442),('G2a',97,4525521)])
        for a,b in zip(frames[::2],frames[1::2],strict=True):
            self.assertEqual(b,dict(a,output=a['output']+1))

    def test_disjoint(self):
        bad = deepcopy(self.log)
        bad['excluded'].append(dict(n=96,start=108.25,end=108.30))
        with self.assertRaises(ValueError):
            f.mapping(bad,self.shots[0])
        bad = deepcopy(self.log)
        bad['shots']['G1b']['pts'][45]+=1
        with self.assertRaises(ValueError):
            f.mapping(bad,self.shots[0])
        with self.assertRaises(ValueError):
            f.mapping(self.log,dict(self.shots[1],local=[17,97]))

    def test_clock_uses_real_times(self):
        self.assertEqual(f.exposures([0,33,67],100,Fraction(1,1000)),[0,0,1,1,2,2])
        pts = [i*1001 for i in range(300)]
        self.assertEqual(len(f.exposures(pts,300300,Fraction(1,30000))),601)
        for values in ([0,33,33],[100,110,90],[0,1,2],[0,1.0,2]):
            with self.assertRaises(ValueError):
                f.exposures(values,133,Fraction(1,1000))

    def test_bridge_does_not_black_out_the_horizon(self):
        samples = f.shade()
        dark = min(samples,key=lambda v:v['track'])
        self.assertEqual((dark['local'],dark['output'],dark['pts']),(65,94,4493489))
        self.assertGreater(dark['upper'],120)
        self.assertLess(dark['track'],10)
        self.assertGreater(samples[0]['track'],45)
        self.assertGreater(samples[-1]['track'],20)


if __name__=='__main__':
    unittest.main()
