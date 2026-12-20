import unittest
from guide100 import labels, font, pose
from score100 import VIEWS


class Reading(unittest.TestCase):
    def test_full_sequence_fits(self):
        pairs = [labels(pose(i,t)) for i in VIEWS for t in range(61)]
        self.assertEqual(len(pairs),3782)
        for k,size,limit in [(0,35,676),(1,35,864)]:
            for s in {p[k] for p in pairs}:
                l,t,r,b=font(size).getbbox(s)
                self.assertLessEqual(r-l,limit,s)
                self.assertLessEqual(b-t,51,s)
                self.assertNotIn('-0°',s)

    def test_road_and_suspension(self):
        self.assertIn('8 cm',labels(pose(12,60))[1])
        self.assertIn('0°',labels(pose(17,60))[1])
        self.assertIn('0 cm',labels(pose(25,60))[1])
        self.assertIn('8 cm',labels(pose(27,60))[1])

    def test_slip_is_not_added_to_vehicle_motion(self):
        a,b=labels(pose(34,60))
        for s in ('예상 12 m','실제 10 m','차이 2 m'):
            self.assertIn(s,b)
        self.assertIn('6바퀴',a)
        self.assertIn('100%',labels(pose(41,60))[1])
        self.assertIn('60%',labels(pose(43,60))[1])

    def test_comparisons_and_release(self):
        for i,expected in [(48,['15°','5°']),(50,['6 m/s','8 m/s'])]:
            for s,value in zip(labels(pose(i,60)),expected,strict=True):
                self.assertIn(value,s)
        self.assertIn('1개',labels(pose(57,60))[1])
        self.assertIn('5개',labels(pose(59,60))[1])
        self.assertIn('100 cm',labels(pose(62,60))[1])
        self.assertIn('90 cm',labels(pose(65,60))[1])
        self.assertIn('10 cm',labels(pose(70,60))[1])


if __name__=='__main__':
    unittest.main()
