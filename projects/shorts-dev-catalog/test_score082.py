from unittest import TestCase
from score082 import *
from pathlib import Path
import json


class TestHerdScore(TestCase):
    def test_plan(self):
        x=json.loads((Path(__file__).parent/'drafts/082-pilot.json').read_text('utf8'))
        self.assertEqual(VIEWS,{c['id']:int(c['shot'][1:]) for c in x['lines'] if c['shot'].startswith('D')})
        self.assertEqual(len(SCENES),len(x['experiments']))
        self.assertEqual(len(list(testposes())),330)

    def test_reveal(self):
        def end(i):
            return pose(i,TICKS[i])
        for i,w,d in [(34,0,0),(38,8,12),(52,12,12),(57,6,6),(60,0,0),(62,0,8),(65,0,4),(66,0,0)]:
            m=end(i)
            self.assertEqual((m['wet'],m['detour']),(w,d))
        for i in (52,57,60):
            self.assertEqual(end(i)['step'],5600 if i!=60 else 5824)

    def test_cameras_and_geometry(self):
        total=0
        for i,last in TICKS.items():
            for t in range(last+1):
                s=pose(i,t)
                pts=s['marks']
                self.assertEqual(len(s['floor']),84)
                self.assertEqual(len(s['flock']),105)
                self.assertEqual(len(s['bend']),194 if s['view'] in (15,23) else 0)
                for j in range(0,len(pts),3):
                    x,y=project(s,pts[j:j+3])
                    self.assertTrue(12<x<1068 and 106<y<950,(s['id'],t,x,y))
                    total+=1
        self.assertEqual(total,23449)

    def test_continuous_legs(self):
        for a,b in SCENES:
            for i in range(a,b):
                u,v=pose(i,TICKS[i]),pose(i+1,0)
                for k in ('cx','cz','scale','pitch','yaw','flock','step','wet','detour'):
                    self.assertEqual(u[k],v[k])
        self.assertRaises(ValueError,pose,3,-1)
        self.assertRaises(ValueError,pose,23,TICKS[23]+1)
