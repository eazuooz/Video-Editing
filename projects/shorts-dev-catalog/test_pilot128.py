import unittest
from copy import deepcopy
from unittest.mock import patch

import aisle128 as m
import checks128 as c
import pilot128 as pilot
import score128 as s


class PilotCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model=m.report()
        cls.rows=s.poses()
        cls.ids={(p['id'],p['tick']):i for i,p in enumerate(cls.rows)}

    def test_capture_contract(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['count'],217)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(len(data.splitlines()),217)
        self.assertEqual(len(cfg['assets']),2)
        self.assertEqual(len(settings.splitlines()),1)

    def test_wrong_episode_or_modified_survey(self):
        with patch.object(pilot,'excluded',return_value={128:True}):
            with self.assertRaises(AssertionError):
                pilot.prepare()
        real=pilot.sha
        for name in ('reference-survey.json','evidence.json','queue.json'):
            with patch.object(pilot,'sha',lambda p:'bad' if p.name==name else real(p)):
                with self.assertRaises(AssertionError):
                    pilot.prepare()

    def test_invalid_inputs(self):
        for change in [dict(view=19),dict(id=1),dict(tick=-1),dict(clock=.5),
                       dict(zs=[0.]),dict(dx=[1,0]),dict(vz=[0,float('nan')]),dict(travel=[-1,0])]:
            with self.assertRaises(ValueError):
                c.validate_pose(dict(self.rows[0],**change))

    def setUp(self):
        self.row=s.pose(36,30)
        def mask(n):
            return [n-2000,1000,0,0,1000]+[0]*11
        self.r=dict(pose=deepcopy(self.row),frame=0,orientation=1,cx=0,cz=0,
                    span=3,elevation=90,seconds=.5,robots=2,benches=0,marks=2,
                    highlight=0,projected=dict(x=720,y=540),focus=dict(x=.5,y=0,z=0),
                    pixels=mask(1080**2),safe=mask(1024*780))

    def test_round_trip(self):
        self.r['pose']['xs'][0]+=.0000001
        self.assertFalse(c.assess(self.row,0,self.r,self.model)[1])
        self.r['pose']['xs'][0]+=.01
        with self.assertRaises(ValueError):
            c.assess(self.row,0,self.r,self.model)

    def test_corrupt_masks_and_clock(self):
        for change in [dict(safe=[0]*16),dict(frame=1),dict(orientation=0),dict(span=0)]:
            with self.assertRaises(ValueError):
                c.assess(self.row,0,dict(self.r,**change),self.model)
        for change in [dict(seconds=1),dict(robots=1),dict(projected=dict(x=720,y=140)),
                       dict(projected=dict(x=360,y=540)),dict(highlight=-1)]:
            self.assertTrue(c.assess(self.row,0,dict(self.r,**change),self.model)[1])

    def test_counterfactuals_and_duplicated_frame(self):
        trace=[dict(pose=deepcopy(p),orientation=-1) for p in self.rows]
        hashes={f'{i:05}.png':str(i) for i in range(len(trace))}
        issues=[]
        summary=c.comparisons(self.ids,trace,hashes,issues)
        self.assertFalse(issues)
        self.assertLess(summary['delayed'],.6)
        self.assertGreater(summary['onTime'],.6)
        self.assertEqual(summary['contacts'],46)
        trace[self.ids[56,60]]['pose']['zs'][2]=-1
        hashes[f'{self.ids[61,60]:05}.png']=hashes[f'{self.ids[60,60]:05}.png']
        c.comparisons(self.ids,trace,hashes,issues)
        self.assertEqual(len(issues),2)
