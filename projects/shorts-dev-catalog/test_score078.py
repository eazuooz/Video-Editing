from unittest import TestCase
import score078 as score
from sight078 import observe,LOW,HIGH,LAMP,FLOOR

class Scenes(TestCase):
    def end(self,i):return score.pose(i,score.TICKS[i])
    def test_visibility(self):
        self.assertEqual(self.end(55)['stats'][:4],[1.6,576,3.,0])
        top=self.end(60)['stats']
        self.assertTrue(3<top[-1]<3.25)
        self.assertTrue(3<top[2]<3.25)
        self.assertEqual(top[3],0)
        self.assertEqual(self.end(63)['stats'][2:4],[6.,1])
    def test_lamp(self):
        self.assertEqual(self.end(68)['stats'],self.end(70)['stats'])
        self.assertEqual(self.end(72)['stats'][6],0)
        self.assertEqual(self.end(74)['stats'][6],1)
        self.assertEqual(self.end(82)['stats'],self.end(83)['stats'])
        self.assertEqual(self.end(74)['stats'],self.end(84)['stats'])
    def test_height_sweep(self):
        steps=[score.pose(i,t)['stats']for i in (59,63,73)for t in range(1,score.TICKS[i]+1)]
        self.assertEqual([r[0]for r in steps],[r/100 for r in range(161,311)])
        self.assertEqual([x[3]for x in steps],sorted(x[3]for x in steps))
        self.assertEqual(next(x[0]for x in steps if x[3]),2.15)
    def test_all_projection_bounds(self):
        for i,last in score.TICKS.items():
            for t in range(last+1):
                m=score.pose(i,t)
                for k in range(0,len(m['marks']),3):
                    x,y=score.project(m,m['marks'][k:k+3])
                    self.assertTrue(50<x<1040 and 112<y<(520 if m['split']else 945),(i,t,k,x,y))
    def test_no_cheese_in_overhead_fan(self):
        self.assertEqual(self.end(18)['fan'][26],4.)
        self.assertEqual(self.end(21)['fan'][26],7.)
        self.assertEqual(self.end(26)['stats'][3],0)
    def test_complete(self):
        ids=[p['id'] for p in score.testposes()]
        self.assertEqual(set(ids),set(score.VIEWS))
        self.assertEqual(len(set(ids)),72)
        for i in (2,9,44,77,85):
            with self.assertRaises(ValueError):score.pose(i,0)
        with self.assertRaises(ValueError):score.pose(3,45)
