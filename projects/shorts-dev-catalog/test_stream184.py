"""Traffic and loading are separate. All times are integer model ticks."""
from collections import Counter
import json
import unittest

import stream184 as m


class Stream(unittest.TestCase):
    def test_lane_counts_and_aperture(self):
        q=m.report()['opposite']
        self.assertEqual(q['slow'],{'passed':4,'inView':1})
        self.assertEqual(q['fast'],{'passed':6,'inView':1})
        self.assertEqual(q['far'],{'passed':6,'inView':2})
        for t in range(361):
            traffic=m.traffic(t)
            for c in ('slow','fast','far','whole','early','pause'):
                f=m.movement(c,t)
                self.assertEqual((f['oncoming'],f['cross']),traffic)
                self.assertEqual(len(f['visibleCars']),m.config(c).sight//10)
                self.assertEqual([p['id'] for p in f['oncoming']],list(range(26)))
        # At a tie the near centre has passed and the far one enters.
        self.assertEqual(m.movement('fast',9)['visibleCars'],[0])
        self.assertEqual(m.movement('fast',10)['visibleCars'],[1])
        self.assertEqual(m.movement('fast',10)['passed'],1)

    def test_fixed_crossing_and_no_impacts(self):
        self.assertEqual(m.traffic(150)[1],dict(id=26,x=3,z=60))
        reach=(m.LENGTH+m.WIDTH)/2
        self.assertGreater(2*m.LANE,m.WIDTH)
        self.assertGreater(10,m.LENGTH)
        # Check continuous crossing intervals, including between display ticks.
        # While |cross.x - lane.x| <= reach, both trajectories are affine.
        for lane_x,mid in ((m.LANE,150),(-m.LANE,120)):
            self.assertEqual(m.traffic(mid)[1]['x'],lane_x)
            half=reach*m.HZ/12
            if lane_x==m.LANE:
                self.assertLess((mid+half)*20/m.HZ,m.CROSS-reach)
            else:
                for car in m.traffic(mid)[0]:
                    self.assertGreater(abs(car['z']-m.CROSS),reach+half*10/m.HZ)
        for c in m.CASES:
            self.assertFalse(any(m.movement(c,t)['collision'] for t in range(m.duration(c)+1)))
        self.assertEqual([m.cart(c,150)['z'] for c in ('slow','fast')],[25,50])
        self.assertEqual([m.arrival(c,m.CROSS)-150 for c in ('slow','fast')],[210,30])

    def test_request_unpack_placement_visibility_and_retirement(self):
        cases={89:'idle',90:'read',149:'read',150:'unpack',179:'unpack',
               180:'place',209:'place',210:'ready',359:'ready',360:'released'}
        for tick,stage in cases.items():
            b=m.building('fast',tick,2)
            self.assertEqual(b['stage'],stage)
            self.assertEqual(b['visible'],150<=tick<270)
            self.assertEqual(b['missing'],150<=tick<210)
            self.assertEqual(b['slot'],90<=tick<360)
        self.assertEqual(m.building('fast',150,2)['progress'],.5)
        self.assertEqual(m.building('fast',180,2)['progress'],.75)
        self.assertEqual(m.building('fast',210,2)['progress'],1.)
        self.assertEqual(m.schedule('fast',6)['request'],None)
        self.assertEqual(m.building('fast',360,6)['stage'],'idle')
        self.assertTrue(m.building('early',0,1)['stage']=='ready')

    def test_distinct_deadlines_and_sight(self):
        self.assertEqual(m.window('fast'),dict(request=90,visible=150,ready=210,
                                                entry=180,budget=60,slack=-60,entrySlack=-30))
        self.assertEqual(m.window('slow')['budget'],120)
        self.assertEqual(m.window('far')['budget'],30)
        self.assertEqual(m.window('far')['entrySlack'],-30)
        self.assertEqual(m.window('exact')['slack'],0)
        self.assertEqual(m.window('early')['slack'],30)
        self.assertEqual(m.window('wide')['slack'],0)
        for c in ('slow','fast','far','exact','early','wide'):
            r=m.config(c)
            self.assertEqual(m.window(c)['budget'],(r.ahead-r.sight)*60/r.speed)
        for t in range(361):
            fixed=m.movement('fast',t)
            self.assertEqual(fixed,m.movement('early',t))
            self.assertEqual(fixed,m.movement('whole',t))
        self.assertFalse(m.building('exact',150,2)['missing'])

    def test_hold_changes_only_future_deadlines(self):
        self.assertEqual(m.window('half')['entrySlack'],0)
        self.assertEqual(m.window('half')['slack'],-30)
        self.assertEqual(m.window('before')['slack'],-60)
        self.assertEqual(m.window('after')['slack'],-60)
        self.assertEqual(m.window('after')['entrySlack'],30)
        self.assertEqual(m.window('pause')['slack'],0)
        self.assertEqual(m.arrival('pause',40),120)
        self.assertEqual(m.arrival('pause',41),183)
        for t in range(119,182):
            f=m.frame('pause',t)
            self.assertEqual(f['speed'],0 if 120<=t<180 else 20)
            self.assertEqual(f['cart']['holding'],120<=t<180)
            if 120<=t<=180:
                self.assertEqual(f['cart']['z'],40)
        self.assertEqual(m.building('pause',120,2)['progress'],.25)
        self.assertEqual(m.building('pause',180,2)['progress'],.75)
        # A pause saves this one deadline. It is not a general cure.
        self.assertTrue(m.building('pause',300,3)['missing'])
        self.assertTrue(m.building('after',150,2)['missing'])

    def test_bounded_slots_and_no_hidden_pipeline_queue(self):
        self.assertEqual(m.report()['peakSlots'],dict(whole=8,fast=3,early=4))
        for c in m.CASES:
            maximum=0
            missing=0
            for t in range(m.duration(c)+1):
                f=m.frame(c,t)
                maximum=max(maximum,f['slots'])
                jobs=Counter(b['stage'] for b in f['blocks'])
                self.assertTrue(all(jobs[stage]<=1 for stage,_ in m.STAGES))
                missing+=f['blocks'][2]['missing']
                for b in f['blocks']:
                    z=b['index']*30
                    self.assertEqual(b['visible'],z<=f['visibleTo'] and z+30>f['cart']['z'])
                    if b['missing']:
                        self.assertTrue(b['slot'])
            self.assertEqual(maximum,m.peak_slots(c))
            self.assertEqual(missing,max(0,-m.window(c)['slack']))
            self.assertEqual(m.cart(c,m.duration(c))['z'],m.END)

    def test_json_and_domain(self):
        for value in (m.report(),m.frame('fast',150),m.frame('pause',179)):
            self.assertEqual(value,json.loads(json.dumps(value,allow_nan=False)))
        self.assertFalse(m.report()['engineMeasured'])
        self.assertFalse(m.report()['trafficTriggeredHold'])
        for args in (('other',0),('fast',-1),('fast',1.5),('slow',721),('fast',True)):
            with self.assertRaises(ValueError):
                m.frame(*args)
        for index in (-1,8,False,2.5):
            with self.assertRaises(ValueError):
                m.schedule('slow',index)


if __name__=='__main__':
    unittest.main()
