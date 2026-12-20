"""Visibility proofs and boundary conditions for the original village only."""
import json
import math
import unittest

import sight154 as s


class Sight(unittest.TestCase):
    def test_map_keeps_whole_village_while_camera_turns(self):
        east = s.frame('turn', 0)
        north = s.frame('turn', 120)
        self.assertEqual(east['top']['boundsXZ'], north['top']['boundsXZ'])
        self.assertNotEqual(east['top']['wedgeXZ'], north['top']['wedgeXZ'])
        self.assertEqual(north['top']['wedgeXZ'], [[-1,1],[-30,30],[30,30],[1,1]])
        self.assertEqual(east['camera']['eye'], north['camera']['eye'])
        self.assertEqual(east['triangles']['afterFrustum'], 0)
        self.assertEqual(north['objects']['west']['frustum'], 'outside')
        self.assertEqual(north['objects']['middle']['frustum'], 'inside')
        # Both the wall and middle house cross the same side plane.
        mid = s.frame('turn', 60)
        for k in ('wall','middle'):
            self.assertEqual(mid['objects'][k]['frustum'], 'boundary')
        self.assertEqual(north['objects'], s.frame('lower',0)['objects'])

    def test_planes_and_perspective(self):
        cam = s.camera(0)
        self.assertEqual(s.project(cam,[1,2,10]), [528,270])
        self.assertEqual(s.project(cam,[1,2,20]), [504,270])
        self.assertIsNone(s.project(cam,[1,2,0]))
        self.assertIsNone(s.project(s.camera(90),[0,2,10]))
        for x,y,z in ((16,2,16), (-16,2,16), (0,11,16), (0,-7,16), (0,2,1), (0,2,30)):
            self.assertEqual(s.frustum(cam, [[x,y,z]]), 'inside')
        for p in ([16.1,2,16], [-16.1,2,16], [0,11.1,16], [0,-7.1,16], [0,2,.99], [0,2,30.01]):
            self.assertEqual(s.frustum(cam,[p]), 'outside')

    def test_opaque_wall_requires_complete_coverage(self):
        cam = s.camera(0)
        mesh = s.scene(4)['middle']
        points = mesh['vertices']
        self.assertTrue(s.covered(cam,points,3.5))
        self.assertFalse(s.covered(cam,points,3.499))
        self.assertFalse(s.covered(cam,points+[[3.01,2,10]],4))
        self.assertTrue(s.covered(cam,[[3,2,10]],4))
        for z in (4,5):
            self.assertFalse(s.covered(cam,[[0,2,z]],4))
        # Every corner of the front and back walls below the gable is hidden.
        self.assertTrue(s.covered(cam,[p for p in points if p[1]<=3],3))
        self.assertEqual(s.at_wall(cam,points[3]),[0,3.5])
        self.assertFalse(s.covered(cam,[points[3]],3))
        self.assertEqual(s.frame('lower',60)['objects']['middle']['kept'],[])
        self.assertEqual(s.frame('lower',61)['objects']['middle']['kept'],[0,1,2])

    def test_front_is_independent_of_frustum(self):
        cam = s.camera(0)
        mesh = s.scene(4)['middle']
        v = mesh['vertices']
        a,b,c = [v[j] for j in mesh['triangles'][2]]
        self.assertTrue(s.front(cam,a,b,c))
        self.assertFalse(s.front(cam,a,c,b))
        self.assertFalse(s.front(cam,a,b,b))
        self.assertTrue(s.front(s.camera(90),a,b,c))
        self.assertEqual(s.frustum(s.camera(90),[a,b,c]),'outside')
        # Each edge of the closed house occurs once in each direction.
        edges = [(f[j],f[(j+1)%3]) for f in mesh['triangles'] for j in range(3)]
        self.assertEqual(len(edges),len(set(edges)))
        self.assertEqual(set(edges),{(j,i) for i,j in edges})
        self.assertFalse(any(s.front(dict(cam,eye=[0,2,12]),*(v[j] for j in f))
                             for f in mesh['triangles']))

    def test_consistent_view_ray_and_monotone_counts(self):
        for case in s.CASES:
            for t in range(s.END+1):
                f = s.frame(case,t)
                cam = f['camera']
                n = list(f['triangles'].values())
                self.assertEqual(n,sorted(n,reverse=True))
                self.assertEqual(n[-1],sum(len(o['kept']) for o in f['objects'].values()))
                if case=='lower':
                    self.assertEqual(cam,s.camera(0))
                    self.assertEqual(f['objects']['middle']['hiddenByWall'],t<=60)
                if f['objects']['middle']['hiddenByWall']:
                    for p in s.scene(f['wallHeight'])['middle']['vertices']:
                        q = s.at_wall(cam,p)+[s.WALL_Z]
                        for a,b in zip(s.project(cam,p),s.project(cam,q)):
                            self.assertAlmostEqual(a,b)

    def test_endpoints_and_json(self):
        r = s.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),s.report())
        self.assertEqual([list(row.values()) for row in r['snapshots'].values()],
                         [[66,0,0,0],[66,50,34,16],[66,50,34,16],[66,50,50,19]])
        self.assertEqual(r['wallTopXY'],[[480,78],[480,126],[480,174]])
        self.assertEqual(r['exposedGable']['outlineXY'],[[432,174],[480,126],[528,174]])
        self.assertFalse(r['engineMeasured'] or r['gameImplementation'])
        for case in s.CASES:
            f = s.frame(case,65)
            self.assertEqual(json.loads(json.dumps(f,allow_nan=False)),f)

    def test_bad_inputs(self):
        for case,t in (('other',0),('turn',True),('turn',1.),('lower',-1),('lower',121)):
            with self.assertRaises(ValueError):
                s.frame(case,t)
        for bad in (None,True,math.nan,math.inf,181):
            with self.assertRaises(ValueError):
                s.camera(bad)
            with self.assertRaises(ValueError):
                s.scene(bad)


if __name__=='__main__':
    unittest.main()
