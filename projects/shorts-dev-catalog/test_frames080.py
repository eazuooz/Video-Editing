import unittest
from frames080 import boundary,expand,validate


class TestSlideClock(unittest.TestCase):
    def test_real_pts(self):
        for t in [[15015,15031,15048,15065,15081,15098,15115],
                  [54688,54704,54721,54738,54754,54771,54788],
                  [110644,110660,110677,110694,110710,110727]]:
            self.assertEqual(expand(t),t)
            validate(t,t)

    def test_drift(self):
        self.assertRaises(ValueError,expand,list(range(0,200,17)))

    def test_dropped(self):
        for stamps in [[],[0,33],[0,0],[17,0],[-1,16],[110727,110744]]:
            self.assertRaises(ValueError,expand,stamps)

    def test_cadence(self):
        t=[round(j*1001/60) for j in range(505)]
        out=expand(t)
        self.assertEqual(len(out),506)
        self.assertEqual(out[500:502],[t[500]]*2)
        self.assertRaises(ValueError,validate,t,t)
        out[500]=t[499]
        self.assertRaises(ValueError,validate,t,out)

    def test_waterfall(self):
        for j in range(6639):
            self.assertLessEqual(2*abs(boundary(j)*1000-j*1001),1000)
