import unittest
from lobby044 import Entry,eligible,first_start,report,cars,expected,change

class Lobby(unittest.TestCase):
    def test_keep_arrivals_and_ping_fixed(self):
        r=report()
        self.assertEqual(r['strict'],dict(second=25,width=50,cars=list('ABCE')))
        self.assertEqual(r['widened'],dict(second=10,width=100,cars=list('ABCD')))
        self.assertEqual(eligible(cars,5,500),[])
    def test_limit_inclusive(self):
        self.assertFalse(eligible(cars,10,99))
        self.assertEqual(len(eligible(cars,10,100)),1)
        self.assertFalse(eligible(cars,25,49))
        self.assertEqual(len(eligible(cars,25,50)),1)
    def test_wider_is_not_a_guarantee(self):
        self.assertIsNone(first_start(cars[:4],True))
        with self.assertRaises(ValueError):first_start(cars+[cars[0]],True)
    def test_expectation_not_win_rate(self):
        self.assertEqual(report()['scorePct'],[50,35.99,9.09])
        self.assertAlmostEqual(expected(-100)+expected(100),1)
        self.assertEqual(report()['change'],[5,-5,-15])
        self.assertAlmostEqual(change(.5,.5,20),0)
        with self.assertRaises(ValueError):change(2,1,20)
if __name__=='__main__':unittest.main()
