import unittest
from tickets053 import *


class Comparison(unittest.TestCase):
    def test_replacement(self):
        bag=('star','leaf','wave','moon')
        self.assertEqual(draw(bag,1,True),('leaf',bag))
        ticket,rest=draw(bag,1)
        self.assertEqual(ticket,'leaf')
        self.assertEqual(rest,('star','wave','moon'))
        self.assertEqual(draw(('star',),0),('star',()))
        with self.assertRaises(IndexError):draw((),0)

    def test_boundary(self):
        gaps=dict(droughts())
        self.assertEqual(len(gaps),16)
        self.assertEqual(gaps[0,3],6)
        self.assertEqual(gaps[3,0],0)
        self.assertEqual(sum(gaps.values())/16,3)

    def test_cap_changes_average(self):
        x=cap_at_four()
        self.assertAlmostEqual(sum(x),1)
        self.assertEqual(x[-1],27/64)
        self.assertAlmostEqual(mean(x),2.734375)
        self.assertNotEqual(1/mean(x),TARGET)

    def test_equal_long_run_rate(self):
        data=experiment()
        fixed,inc=data['constant'],data['increasing']
        self.assertAlmostEqual(inc['start'],.084744091852317,places=13)
        self.assertAlmostEqual(inc['mean'],fixed['mean'],places=12)
        self.assertEqual(len(inc['first']),12)
        for x in fixed,inc:
            self.assertAlmostEqual(fsum(x['first'])+x['tail'],1)
            self.assertAlmostEqual(x['afterEight'],1-fsum(x['first'][:8]))
        self.assertLess(inc['variance'],fixed['variance'])
        self.assertLess(inc['afterEight'],fixed['afterEight'])
        self.assertLess(sum(inc['first'][:2]),sum(fixed['first'][:2]))
        self.assertAlmostEqual(1/inc['mean'],.25)

    def test_reset(self):
        first,second=law(.1)[:2]
        self.assertAlmostEqual(first,.1)
        self.assertAlmostEqual(second,.9*.2)
        self.assertEqual(law(1),[1])
        with self.assertRaises(ValueError):law(0)
        with self.assertRaises(ValueError):fail_after(-1)


if __name__=='__main__':
    unittest.main()
