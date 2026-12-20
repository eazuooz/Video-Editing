import unittest
import rain182 as m


class Rain(unittest.TestCase):
    def test_split(self):
        self.assertEqual(m.report()['first'],[40,30])
        for tick,mm in ((0,5000),(1,4875),(39,125),(40,5000)):
            self.assertEqual(m.frame('drop',tick)['drops'][0]['y'],mm)

    def test_count(self):
        self.assertEqual(m.frame('same',40)['hits'],162)
        self.assertLess(m.frame('scatter',40)['hits'],20)
        self.assertEqual(m.report()['periodCounts'][0],1)
        self.assertGreater(m.report()['periodCounts'][1],28)

    def test_shelter(self):
        self.assertTrue(m.covered(-650,1290))
        self.assertFalse(m.covered(-649,1290))
        self.assertGreater(m.frame('leak',40)['below'],0)
        for t in range(121):
            self.assertEqual(m.frame('storm',t)['below'],0)
            for r in m.frame('storm',t)['drops']:
                self.assertTrue(r['y']>r['base'])
                self.assertEqual(r['base']>0,m.covered(r['x'],r['z']))

    def test_puddle(self):
        self.assertTrue(m.water(2620,-850))
        self.assertFalse(m.water(2621,-850))
        self.assertEqual([m.frame('ripple',i)['drops'][0]['radius']for i in (39,40,41,63,64)],[0,25,40,370,0])
        for d in m.frame('storm',50)['drops']:
            if d['radius']:self.assertTrue(m.water(d['x'],d['z']) and d['base']==0)

    def test_spray(self):
        self.assertEqual([m.frame('splash',t)['drops'][0]['spray']for t in (40,46,52)],[0,49,0])
        self.assertEqual(m.frame('ripple',46)['drops'][0]['spray'],0)

    def test_move_eye(self):
        self.assertEqual(m.reflected_spot(),(840,-2414))
        self.assertEqual(m.reflected_spot(eye=(1100,4200,-9000)),(1240,-2414))
        with self.assertRaises(ValueError):m.reflected_spot(eye=(0,0,0))

    def test_deltas(self):
        self.assertEqual(m.frame('dark',37)['drops'],m.frame('dry',37)['drops'])
        self.assertEqual(m.frame('dark',41)['drops'],m.frame('reflect',41)['drops'])
        self.assertTrue(m.frame('reflect',37)['mirror'])
        self.assertFalse(m.frame('dry',60)['wet'])
        with self.assertRaises(ValueError):m.frame('rain',0)
        with self.assertRaises(ValueError):m.frame('drop',-1)
