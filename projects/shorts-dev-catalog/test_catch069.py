import unittest
from catch069 import *

class Catch(unittest.TestCase):
    def test_edges(self):
        self.assertEqual([i for i in range(33) if allowed(i)],list(range(10,18)))
        self.assertEqual([i for i in range(33) if allowed(i,20)],list(range(20,28)))
        with self.assertRaises(TypeError):allowed(10.5)

    def test_identical_arrival_different_rule(self):
        for t in range(17):
            x,y=(sample(t,mode=m)for m in ('panel','wait'))
            for k in ['ball','wrist','weight','gap']:self.assertEqual(x[k],y[k])
        self.assertEqual((x['status'],y['status']),('got','early'))
        self.assertGreater(x['gap'],.12)

    def test_predict_from_flight(self):
        for lane in range(3):
            for t in range(12,25):
                for d in (0,.037,-.078):
                    b=Flight(t,lane,d)
                    for now in (0,PRESS,t):
                        f,y=b.predict(now)
                        self.assertAlmostEqual(f,t)
                        self.assertEqual(candidate(y),lane)
                        self.assertAlmostEqual(y,Y[lane]+d)
                    with self.assertRaises(ValueError):b.predict(t+1)

    def test_holding_is_not_early(self):
        for k,y in enumerate(Y):
            b=Flight(16,k)
            for t in range(16):
                row=sample(t,b)
                self.assertFalse(row['linked'])
                self.assertLess(row['weight'],1)
                self.assertEqual(row['status'],'waiting')
            for t in range(16,32):
                v=sample(t,b)
                self.assertTrue(v['linked'])
                self.assertAlmostEqual(v['gap'],0)
            self.assertAlmostEqual(sample(16,b)['ball'][1],y)

    def test_one_tick_late(self):
        self.assertTrue(sample(17,Flight(17))['linked'])
        self.assertFalse(sample(18,Flight(18))['linked'])
        self.assertEqual(sample(22,Flight(18))['status'],'late')

    def test_contact_and_snap(self):
        def step(m):
            a=sample(9,mode=m)['wrist']
            b=sample(10,mode=m)['wrist']
            return hypot(a[0]-b[0],a[1]-b[1])
        self.assertGreater(step('snap'),.4)
        self.assertEqual(step('blend'),0)
        self.assertAlmostEqual(sample(16,mode='mid')['gap'],.19)
        for lane in range(3):
            for tick in range(33):
                for mode in ('snap','panel','wait','mid','blend'):
                    u,v=sample(tick,Flight(16,lane),mode)['wrist']
                    for dz in (.069,.092):
                        r=hypot(u+.053729,v-1.321732,dz)
                        self.assertTrue(.024<r<.444)

    def test_bad_inputs(self):
        for args in [(10,), (17,3), (15,0,float('nan'))]:
            with self.assertRaises(ValueError):Flight(*args)
        with self.assertRaises(ValueError):sample(36)
        with self.assertRaises(ValueError):sample(12,mode='default')
