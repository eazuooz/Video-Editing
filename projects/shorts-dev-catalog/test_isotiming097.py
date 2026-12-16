import unittest
import isotiming097 as c


class IsometricTime(unittest.TestCase):
    def test_decoded_timeline(self):
        self.assertEqual(c.stamp(59192),986533)
        self.assertEqual(c.PTS[:5], (0,17,33,50,67))
        self.assertEqual(c.PTS[-5:], (986466,986483,986500,986516,986533))
        for size in (1,2,60,180,59193):
            v=c.PTS[-size:]
            self.assertEqual(tuple(c.expand(v)),v)
            self.assertEqual(c.ticks(len(v)),len(v))
            c.validate(v,v)

    def test_reject_false_times_and_boundaries(self):
        for pts in ([],[0.,17],[0,17,17],[0,33],[986533,986549],[17,0],[0,16]):
            with self.assertRaises(ValueError):
                c.expand(pts)
        for bad in (-1,True,c.TOTAL):
            with self.assertRaises(ValueError):
                c.stamp(bad)
        with self.assertRaises(ValueError):
            c.validate([0,17],[0,0,17])

    def test_each_insert_gets_three_seconds(self):
        for start in range(0,c.TOTAL-180,1):
            self.assertLessEqual(abs(c.stamp(start+180)-c.stamp(start)-3000),2)
