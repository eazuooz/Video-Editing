import json
import math
import unittest
import dodge171 as d


class TestLightGate(unittest.TestCase):
    def test_ring_has_a_hole_and_height(self):
        origin=(0,0,0)
        self.assertEqual(d.gaps(origin,origin),(40,20))
        self.assertEqual(d.gaps((40,0,0),origin),(0,-20))
        self.assertEqual(d.gaps((160,0,0),origin),(0,-20))
        self.assertEqual(d.gaps((180,0,0),origin),(20,0))
        self.assertEqual(d.gaps((100,61,0),origin),(1,-19))
        self.assertEqual(d.gaps((60,0,80),origin),(-60,-80))

    def test_unchanged_light_sweep(self):
        for t in range(121):
            ref=d.frame('idle',t)
            p=ref['ringCm']
            self.assertEqual(p is not None,30<=t<100)
            for case in d.CASES:
                f=d.frame(case,t)
                if case=='empty':
                    self.assertIsNone(f['ringCm'])
                    continue
                self.assertEqual(f['ringCm'],p)
                if p:
                    self.assertAlmostEqual(math.hypot(p[0],p[2]),300,places=5)
                    # These passes all contact the ring from outside.
                    a=math.dist(f['beaconCm'],p)
                    self.assertAlmostEqual(f['haloGapCm'],a-180,delta=.00006)
                    self.assertAlmostEqual(f['bodyGapCm'],a-160,delta=.00006)
                    self.assertEqual(f['halo'],a<=180)
                    self.assertEqual(f['body'],a<=160)
        self.assertEqual(d.frame('idle',64)['ringCm'],[0,40,300])

    def test_protection_is_longer_than_the_bonus(self):
        for t in range(121):
            f=d.frame('counter',t)
            self.assertEqual(f['dodgePress'],t==56)
            self.assertEqual(f['protect'],56<=t<74)
            self.assertEqual(f['bonusWindow'],56<=t<61)
            self.assertEqual(f['beaconCm'][2],435+2*min(18,max(0,t-56)))
        self.assertIsNone(d.frame('idle',60)['damageAt'])
        self.assertEqual(d.frame('idle',61)['damageAt'],61)
        self.assertEqual(d.frame('idle',120)['damageAt'],61)

    def test_one_tick_difference(self):
        r=d.report()['trials']
        a,b=r['counter'],r['early']
        self.assertEqual((a['dodge'],b['dodge']),(56,55))
        self.assertEqual((a['dodgeAge'],b['dodgeAge']),(4,5))
        for row in (a,b):
            self.assertEqual(row['firstHalo'],60)
            self.assertEqual(row['bodyTicks'],[62,63,64,65])
            self.assertEqual(row['blockedTicks'],4)
            self.assertIsNone(row['damage'])
            self.assertEqual(row['tap'],72)
        self.assertEqual((a['award'],a['fired']),(60,72))
        self.assertEqual((b['award'],b['fired']),(None,None))

    def test_near_miss_and_no_light(self):
        a=d.report()['trials']['near']
        self.assertEqual(a['minBodyGapCm'],4)
        self.assertEqual(a['bodyTicks'],[])
        self.assertEqual(a['firstHalo'],61)
        self.assertEqual(a['award'],61)
        self.assertIsNone(a['fired'])
        for t in range(121):
            f=d.frame('empty',t)
            self.assertFalse(f['body'] or f['halo'] or f['canPress'])
            self.assertIsNone(f['firedAt'])
            self.assertIsNone(f['bodyGapCm'])
        self.assertTrue(d.frame('empty',60)['bonusWindow'])
        self.assertTrue(d.frame('empty',72)['attackPress'])

    def test_no_retrigger_or_buffer(self):
        f=d.frame('late',61)
        self.assertTrue(f['bonusWindow'] and f['halo'] and f['blocked'])
        self.assertEqual(f['firstHalo'],60)
        self.assertIsNone(d.frame('late',120)['awardedAt'])
        self.assertFalse(d.frame('before',59)['canPress'])
        self.assertTrue(d.frame('before',60)['canPress'])
        self.assertIsNone(d.frame('before',120)['firedAt'])
        for t in range(121):
            r=d.frame('ready',t)
            self.assertEqual(r['canPress'],60<=t<84)
            self.assertEqual(r['replyLeft'],84-t if 60<=t<84 else 0)
            self.assertIsNone(r['firedAt'])
        self.assertEqual(d.frame('last',83)['firedAt'],83)
        self.assertIsNone(d.frame('expired',84)['firedAt'])

    def test_counter_consumes_the_chance(self):
        a=d.frame('counter',72)
        self.assertTrue(a['canPress'] and a['attackPress'])
        self.assertEqual(a['replyLeft'],0)
        self.assertEqual(a['pulseCm'],a['beaconCm'])
        self.assertFalse(d.frame('counter',73)['canPress'])
        self.assertEqual(d.frame('counter',81)['pulseCm'][1],120)
        self.assertEqual(d.frame('counter',90)['pulseCm'],[0,40,0])
        self.assertIsNone(d.frame('counter',91)['pulseCm'])
        self.assertEqual(d.frame('counter',120)['firedAt'],72)

    def test_report_and_isolation(self):
        r=d.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
        a=d.frame('counter',72)
        self.assertEqual(json.loads(json.dumps(a,allow_nan=False)),a)
        for k in ('beaconCm','ringCm','pulseCm'):
            a[k][0]=1234
            self.assertNotEqual(d.frame('counter',72)[k][0],1234)
        for args in (('other',0),('counter',True),('near',-1),('ready',121),('idle',60.0)):
            self.assertRaises(ValueError,d.frame,*args)


if __name__=='__main__':
    unittest.main()
