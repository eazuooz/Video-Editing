from unittest import TestCase
import score055 as s

class ChestClock(TestCase):
    def test_scope(self):
        self.assertEqual(s.GAME,{1,2,9,10,21,22,30,31,40,41,51,52})
        self.assertEqual(set(s.VIEWS.values()),set(range(1,10)))
        with self.assertRaises(ValueError):
            s.pose(1,0)
        with self.assertRaises(ValueError):
            s.pose(3,97)
        for i,d in s.TICKS.items():
            for tick in range(d+1):
                p=s.pose(i,tick)
                self.assertEqual(len(p['open']),len(p['modes']))
                self.assertTrue(all(0<=v<=1 for v in p['open']))

    def test_first_pair(self):
        self.assertEqual(s.pose(3,0)['open'],[0,0])
        self.assertEqual(s.pose(3,24)['open'],[.25,.15625])
        self.assertEqual(s.pose(3,72)['open'],[.75,.84375])
        self.assertEqual(s.pose(3,96)['open'],[1,1])
        self.assertEqual(s.pose(4,0)['open'],s.pose(3,72)['open'])
        self.assertEqual(s.pose(28,0)['open'],[.15625,.1035156])

    def test_contacts_and_turns(self):
        for i in (7,8,36,37,39):
            j=s.models(i).index(s.BOUNCE)
            for k,v in [(24,1),(36,.75),(48,1),(54,.9375),(60,1),(63,.984375),(66,1)]:
                p=s.pose(i,k)
                self.assertEqual(p['open'][j],v)
                self.assertIn(p,list(s.testposes()))
        for i in (33,34):
            self.assertEqual(s.pose(i,s.TICKS[i])['open'],s.pose(i+1,0)['open'])

    def test_comparison(self):
        self.assertEqual(s.pose(45,0)['open'],[.5,.5])
        self.assertEqual(s.pose(49,0)['handle'],.3333333)
        self.assertEqual(s.pose(49,72)['handle'],.66)
        a,b=s.pose(50,0)['open']
        self.assertAlmostEqual(a,.0625)
        self.assertGreater(b-a,.006)
        self.assertLess(b-a,.007)
