from math import dist
import unittest
from score083 import VIEWS, SCENES, TICKS, FLIGHTS, levels, position, pose, project, START, END
from series import P, read


class ChestToPouch(unittest.TestCase):
    def test_script(self):
        draft = read(P/'drafts/083-pilot.json')
        for s in draft['lines']:
            i=s['id']
            if s['shot'][0]=='G':
                self.assertNotIn(i,VIEWS)
            else:
                self.assertEqual(s['shot'], 'D'+str(VIEWS[i]))
        self.assertEqual(len(SCENES),23)

    def test_every_pose(self):
        for i,ticks in TICKS.items():
            for t in range(ticks+1):
                s=pose(i,t)
                self.assertEqual(s['step'],t)
                self.assertEqual(s['view'],VIEWS[i])
                self.assertTrue(0<=s['ratio']<=1)
                for key in ['dots','gems']:
                    self.assertEqual(len(s[key])%5,0)
                for p in zip(*[iter(s['marks'])]*3,strict=True):
                    x,y=project(s,p)
                    self.assertTrue(65<x<1015 and 130<y<925,(i,t,x,y))
                pts=tuple(zip(*[iter(s['controls'])]*3,strict=True))
                self.assertEqual(pts[0],START)
                self.assertEqual(pts[-1],END)
                self.assertLess(dist(position(s['ratio'],pts),s['check']),.000004)

    def test_dot_colours(self):
        m=pose(38,TICKS[38])
        values=m['dots']
        self.assertEqual(values[3::5],[1]*4+[2]*3+[3]*2+[4])
        for j,p in enumerate(x for row in levels(.35) for x in row):
            self.assertLess(dist(p,values[j*5:j*5+3]),.000001)
        self.assertEqual(pose(44,TICKS[44])['check'],list(START))
        self.assertEqual(pose(46,TICKS[46])['check'],list(END))

    def test_overlap_and_separation(self):
        def centres(i,t):
            xyz=pose(i,t)['gems']
            return [tuple(xyz[j:j+3]) for j in range(0,len(xyz),5)]
        self.assertEqual(len(set(centres(5,26))),1)
        self.assertEqual(centres(68,0),[START]*3)
        self.assertEqual(centres(70,TICKS[70]),[END]*3)
        self.assertEqual(centres(67,0),[position(.5,p) for p in FLIGHTS])
        pts=[project(pose(67,0),p) for p in centres(67,0)]
        self.assertGreater(min(dist(p,q) for j,p in enumerate(pts) for q in pts[:j]),70)
        self.assertEqual(centres(71,TICKS[71]),[])

    def test_sample_and_hold(self):
        self.assertEqual(len({tuple(pose(i,t)['controls']) for i in (63,64) for t in range(TICKS[i]+1)}),1)
        self.assertGreater(len({tuple(pose(65,t)['controls']) for t in range(TICKS[65]+1)}),5)
        self.assertRaises(ValueError,pose,45,TICKS[45]+1)
