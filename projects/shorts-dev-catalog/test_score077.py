"""Critical counterexamples for the Unity mane lesson."""
import unittest
import numpy as np
import score077 as sc
import neck077 as neck
import mane077 as m
from series import read,P

def end(i):
    return sc.pose(i,sc.TICKS[i])

class ManeScenes(unittest.TestCase):
    def test_every_line(self):
        schedule=read(P/'drafts/077-pilot.json')
        units={row['id']:int(row['shot'][1:]) for row in schedule['lines'] if row['shot'].startswith('D')}
        self.assertEqual(units,sc.VIEWS)
        self.assertEqual(len(units),77)
        for i,t in ((2,0),(4,-1),(6,61),(90,0)):
            self.assertRaises(ValueError,sc.pose,i,t)

    def test_stopped_neck(self):
        self.assertEqual(end(4)['stats'][2],31)
        self.assertEqual(end(4)['stats'][3:6],end(5)['stats'][3:6])
        self.assertGreater(np.linalg.norm(np.subtract(end(4)['stats'][6:],sc.pose(5,17)['stats'][6:])),.038)
        self.assertEqual(end(54)['stats'][1:],end(55)['stats'][1:])
        self.assertEqual(end(89)['stats'],end(6)['stats'])

    def test_one_strand(self):
        self.assertEqual(end(11)['stats'][:2],[7,0])
        self.assertEqual(end(12)['stats'][:2],[7,6])
        a,b=[np.array(end(i)['marks']).reshape(-1,3)for i in (12,13)]
        self.assertEqual(np.flatnonzero(np.linalg.norm(a-b,axis=1)>0).tolist(),[3])
        self.assertEqual(end(13)['marks'],end(14)['marks'])

    def test_barycentric_binding(self):
        self.assertGreater(end(18)['stats'][0],.18)
        self.assertEqual(end(24)['stats'][1:4],end(26)['stats'][1:4])
        for t in range(0,76):
            row=sc.pose(25,t)
            angle,*rest=row['stats']
            np.testing.assert_allclose(rest[-3:],m.bound(angle)[40],atol=.000001)
        self.assertEqual(end(28)['stats'],[7,4])
        self.assertEqual(end(29)['stats'],[13,3])
        self.assertGreater(m.area(m.crest().faces)[7],m.area(m.crest().faces)[13])
        self.assertEqual(end(30)['stats'][1],100)

    def test_colours_and_clusters(self):
        self.assertEqual(end(48)['stats'],[53,47,0xffc060])
        self.assertEqual(end(50)['flags'],0)
        self.assertEqual(len(end(50)['lines'])//8,600)
        self.assertLess(end(44)['stats'][1],end(42)['stats'][1])
        self.assertEqual(len(neck.swatch_faces()),28*8**2)
        mesh=neck.body()
        self.assertEqual(len(mesh['indices']),3*len(mesh['slots']))

    def test_length_and_transport(self):
        self.assertGreater(end(58)['stats'][0],.002)
        self.assertAlmostEqual(end(58)['stats'][1],1.02869,places=5)
        self.assertEqual(end(59)['stats'][1],1.0)
        for t in range(sc.TICKS[59]):
            self.assertGreaterEqual(sc.pose(59,t)['stats'][1],sc.pose(59,t+1)['stats'][1])
        self.assertEqual(end(59)['stats'][0],0)
        self.assertEqual(end(61)['stats'],[100,600])
        self.assertEqual(end(68)['stats'],[10,60])
        for t in range(76):
            a=sc.pose(71,t)['stats']
            self.assertEqual(a[:2],[40,44])
            self.assertEqual(a[-2],a[-1])

    def test_external_measurement(self):
        self.assertEqual(end(82)['stats'],[56,560000])
        self.assertEqual(end(83)['stats'],[60])
        self.assertEqual(round(100*end(86)['stats'][-1]),23)

    def test_safe_crop(self):
        count=0
        for s in sc.testposes():
            tilt,yaw=np.deg2rad([s['pitch'],s['yaw']])
            pts=np.asarray(s['marks']).reshape(-1,3)
            x,y,z=pts.T
            u=540+s['scale']*(x*np.cos(yaw)-z*np.sin(yaw))
            v=462-s['scale']*((y-s['focus'])*np.cos(tilt)+(z*np.cos(yaw)+x*np.sin(yaw))*np.sin(tilt))
            self.assertTrue(np.all((u>15)&(u<1065)&(v>102)&(v<834)),(s['id'],s['tick']))
            count+=len(pts)
        self.assertEqual(count,2438)
