"""Guard one visual change at a time and the points where a comparison can mislead."""
import unittest
import score052 as s


class Motion(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(set(s.TICKS),set(range(1,48))-s.GAME)
        pilot={(a['id'],a['tick'])for a in s.testposes()}
        for i,d in s.TICKS.items():
            for k in (0,d):
                self.assertIn((i,k),pilot)
            for k in range(d+1):
                a=s.pose(i,k)
                self.assertTrue(0<=a['left']<=a['right']<=100)
                self.assertTrue(0<a['phase']<1 if a['py']>0 else a['phase']==-1)
        with self.assertRaises(ValueError):s.pose(3,0)
        with self.assertRaises(ValueError):s.pose(39,46)

    def test_gauge(self):
        for i,amount in [(5,(100,100)),(6,(0,0)),(11,(50,60)),(12,(0,20)),
                         (15,(60,61)),(16,(20,22))]:
            a=s.pose(i,s.TICKS[i])
            self.assertEqual((a['left'],a['right']),amount)

    def test_gap(self):
        for i,first,last in [(26,6,6),(29,6,4),(30,4,2),(31,2,2),(32,6,1.5),(33,1.5,-3)]:
            self.assertEqual((s.pose(i,0)['progress'],s.pose(i,s.TICKS[i])['progress']),(first,last))
        self.assertTrue(s.pose(30,59)['boost'])
        self.assertFalse(s.pose(30,60)['boost'])
        self.assertEqual(s.pose(33,30)['progress'],0)
        for left,right in [(29,30),(30,31),(32,33),(38,39)]:
            for key in ['px','py','clock','other','phase']:
                self.assertEqual(s.pose(left,s.TICKS[left])[key],s.pose(right,0)[key])

    def test_three_attempts(self):
        for i,k in [(21,105),(39,45),(40,105),(44,75)]:
            end=s.pose(i,k)
            self.assertEqual((end['px'],end['py'],end['blocked']),(7,0,2))
            self.assertEqual((end['commands'],end['jumped'],end['cleared']),(2,1,1))
            self.assertFalse(s.pose(i,k-12)['ready'])
        self.assertEqual(s.pose(41,60)['second'],9)
        self.assertEqual(s.pose(42,171)['cleared'],2)
        self.assertEqual(s.pose(42,171)['py'],0)
        self.assertEqual((s.pose(43,66)['start'],s.pose(43,66)['second']),(2,7))
        self.assertEqual(s.pose(40,105)['clock']-s.pose(44,75)['clock'],30)

    def test_track_motion(self):
        for i in s.CLOCK-{26,29,30,31,32,33}:
            for k in range(s.TICKS[i]+1):
                a=s.pose(i,k)
                self.assertAlmostEqual(a['px'],a['start']+4*a['clock']/60,places=5)
                if a['blocked']:
                    self.assertEqual(a['px'],a['second'])


if __name__=='__main__':
    unittest.main()
