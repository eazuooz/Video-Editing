"""CPU checks for the train window optics. No images or video required."""
import json
import math
import unittest

import window188 as w


class Cabin(unittest.TestCase):
    def test_trajectory(self):
        self.assertEqual(w.FPS,60)
        expected=[w.CENTER,(180,0,-240),(-180,0,-240),w.CENTER,(0,120,-240),(0,-120,-240)]
        self.assertEqual([tuple(w.eye(t)) for t in (0,90,270,360,420,540)],expected)
        for t in range(w.END):
            self.assertEqual(math.dist(w.eye(t),w.eye(t+1)),2)

    def test_shell_first_hit(self):
        expect={0:('back',[0,0,240]),45:('back',[-90,0,240]),
                60:('back',[-120,0,240]),90:('left',[-120,0,160]),
                270:('right',[120,0,160]),420:('floor',[0,-90,180]),
                540:('ceiling',[0,90,180])}
        for t,(face,point) in expect.items():
            s=w.frame('walls',t)['center']
            self.assertEqual((s['face'],s['xyzCm']),(face,point))
        self.assertEqual(w.frame('walls',61)['center']['face'],'left')
        self.assertEqual(w.sample('walls',[180,180,-240])['face'],'floor')

    def test_parallel_and_border(self):
        self.assertIsNone(w.sample('solid',w.CENTER,(100.01,60)))
        self.assertIsNone(w.sample('walls',w.CENTER,(0,-60.01)))
        self.assertEqual(w.sample('walls',w.CENTER,(100,60))['face'],'right')
        self.assertEqual(w.sample('solid',[24,0,-240],(24,0))['surface'],'backrest')
        self.assertEqual(w.sample('solid',[25,0,-240],(25,0))['surface'],'back')
        self.assertEqual(w.sample('solid',[0,-45,-240],(0,-45))['surface'],'seat')
        self.assertEqual(w.sample('solid',[0,-60,-240],(0,-60))['surface'],'base')

    def test_round_trip_and_bounds(self):
        for t in range(0,w.END+1,15):
            c=w.eye(t)
            for pane in ((0,0),(-95,50),(82,-53),(50,0),(0,-45)):
                s=w.sample('solid',c,pane,(t//15)%3)
                x,y,z=s['xyzCm']
                self.assertLessEqual(abs(x),120.000001)
                self.assertLessEqual(abs(y),90.000001)
                self.assertTrue(0<z<=s['wallZCm']<=240)
                self.assertLess(math.dist(pane,w.project(c,(x,y,z))),1e-8)

    def test_same_frontal_shapes(self):
        for template in range(3):
            for x in range(-98,99,7):
                for y in range(-58,59,7):
                    surfaces=[w.sample(m,w.CENTER,(x,y),template)['surface']
                              for m in ('flat','paint','solid')]
                    self.assertEqual(len({s.removeprefix('painted-') for s in surfaces}),1)

    def test_static_print_and_parallax(self):
        for t in range(0,w.END+1,15):
            self.assertEqual(w.sample('flat',w.eye(t),(18,10)),w.sample('flat',w.CENTER,(18,10)))
        for case,chair,lamp,clear in (('flat',0,0,False),('paint',60,60,False),
                                      ('solid',30,60,True)):
            s=w.frame(case,60)
            self.assertEqual((s['chairCm'],s['lampCm'],s['lampCenterVisible']),
                             ([chair,0],[lamp,0],clear))
        self.assertEqual(w.sample('solid',w.eye(60),(30,0))['xyzCm'],[0,0,80])
        self.assertEqual(w.sample('paint',w.eye(60),(60,0))['xyzCm'],[0,0,240])

    def test_tangent_and_reveal(self):
        self.assertEqual(w.frame('solid',40)['lampRay']['xyzCm'],[24,0,96])
        self.assertFalse(any(w.frame('solid',t)['lampCenterVisible'] for t in range(41)))
        self.assertTrue(all(w.frame('solid',t)['lampCenterVisible'] for t in range(41,91)))
        self.assertFalse(w.frame('paint',90)['lampCenterVisible'])
        self.assertEqual(w.frame('solid',41)['lampRay']['surface'],'lamp')
        # A lit edge is already exposed before the center comes into view.
        ray=w.project(w.eye(39),(19,0,240))
        self.assertEqual(w.sample('solid',w.eye(39),ray)['surface'],'lamp')

    def test_chair_edge_and_symmetry(self):
        for sign,side in ((1,'right'),(-1,'left')):
            c=(sign*120,0,-240)
            s=w.sample('solid',c,(sign*49,0))
            self.assertEqual((s['surface'],s['face']),('backrest',side))
            self.assertAlmostEqual(s['xyzCm'][0],sign*24)
            self.assertAlmostEqual(s['xyzCm'][2],25*240/71)
            self.assertEqual(w.sample('solid',c,(sign*52,0))['surface'],'lamp')

    def test_template_translation(self):
        self.assertEqual(len(w.LAYOUT),6)
        self.assertEqual(len(set(w.LAYOUT)),3)
        for i in range(3):
            c=[i*w.PITCH,0,-240]
            self.assertEqual(w.window(c,i),w.window([c[0]+3*w.PITCH,0,-240],i+3))
            self.assertEqual(w.window(c,i)['surface'],'lamp' if i else 'backrest')
            self.assertEqual(w.window(c,i,(.75*w.SHIFT[i],0))['surface'],'backrest')
        self.assertNotEqual(w.window(w.CENTER,0),w.window(w.CENTER,3))

    def test_invalid(self):
        for t in (-1,541,False,1.5):
            self.assertRaises(ValueError,w.eye,t)
        self.assertRaises(ValueError,w.frame,'other',0)
        self.assertRaises(ValueError,w.frame,'flat',0,3)
        self.assertRaises(ValueError,w.window,w.CENTER,-1)
        self.assertRaises(ValueError,w.sample,'flat',(0,0,0))
        self.assertRaises(ValueError,w.sample,'solid',w.CENTER,(float('nan'),0))
        self.assertRaises(ValueError,w.project,w.CENTER,(1,2,-30))

    def test_report_and_independence(self):
        r=w.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertEqual(r['firstLampCenterTick'],41)
        r['layout'][0]=7
        self.assertEqual(w.report()['layout'][0],0)
        f=w.frame('solid',0)
        f['center']['xyzCm'][0]=7
        self.assertEqual(w.frame('solid',0)['center']['xyzCm'],[0,0,80])


if __name__=='__main__':
    unittest.main()
