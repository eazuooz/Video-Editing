"""Geometry and timing controls for a synthetic paper courier."""
import json
import math
import unittest
from itertools import product

import turn181 as m


class Village(unittest.TestCase):
    def test_camera_and_perspective(self):
        for angle in (0,23,90,180,270,-45):
            cam=m.camera(angle)
            axes=[cam[k] for k in ('forward','right','up')]
            for a,b in product(range(3),repeat=2):
                self.assertAlmostEqual(sum(x*y for x,y in zip(axes[a],axes[b])),int(a==b))
            x,y,d=m.project(cam,[0,m.AIM,0])
            self.assertAlmostEqual(x,540)
            self.assertAlmostEqual(y,540)
            self.assertGreater(d,5)
        far,near=[m.frame('dolly',t) for t in (0,m.END)]
        self.assertEqual(far['corners'],near['corners'])
        self.assertEqual(far['rows'],near['rows'])
        self.assertEqual([round(f['height']) for f in (far,near)],[202,472])
        for f in (far,near):
            self.assertAlmostEqual(f['width'],m.FOCAL*m.COLS*m.DOT/f['base'][2])
            for x,y,d in f['screen']:
                self.assertTrue(28<x<1052 and 150<y<930 and d>0)

    def test_single_sided_and_yaw_only(self):
        w=m.frame('fixed',0)['width']
        self.assertAlmostEqual(w,197.283261,places=5)
        for t in range(241):
            a,b=m.frame('fixed',t),m.frame('billboard',t)
            self.assertEqual(a['rows'],b['rows'])
            self.assertTrue(b['front'] and b['visible']==147)
            self.assertAlmostEqual(b['width'],w)
            self.assertEqual(a['front'],t<60 or t>180)
            self.assertEqual(a['edge'],t in (60,180))
            self.assertEqual(a['visible'],147 if a['front'] else 0)
            self.assertEqual(a['width']==0,a['edge'])
            self.assertEqual(b['normal'][1],0)
            self.assertEqual(b['right'],b['camera']['right'])
            self.assertEqual([p[1] for p in b['corners']],[0,0,1.6,1.6])
            self.assertAlmostEqual(a['base'][0],b['base'][0])
            self.assertAlmostEqual(a['base'][1],b['base'][1])
        self.assertAlmostEqual(m.frame('fixed',120)['width'],w)

    def test_relative_direction_half_open_sectors(self):
        labels={0:'front',29:'front',30:'left',89:'left',90:'back',149:'back',
                150:'right',209:'right',210:'front',240:'front'}
        for t,label in labels.items():
            self.assertEqual(m.frame('turn',t)['face'],label)
            for angle in (-120,0,45,600):
                self.assertEqual(m.picture(angle+1.5*t,angle),label)
        self.assertEqual(m.picture(-45,0),'front')
        self.assertEqual(m.picture(-45.01,0),'right')
        self.assertEqual(m.picture(0,90),'right')
        self.assertNotEqual(m.frame('turn',0)['rows'],m.frame('turn',120)['rows'])
        self.assertEqual(m.frame('turn',0)['rows'],m.frame('turn',240)['rows'])

    def test_planted_boot_and_art(self):
        for t in range(241):
            f=m.frame('ahead',t)
            self.assertEqual(f['face'],'right')
            self.assertEqual(len(f['rows']),m.ROWS)
            self.assertTrue(all(len(row)==m.COLS and set(row)<=set('.01234567') for row in f['rows']))
            self.assertEqual(f['opaque'],sum(c!='.' for row in f['rows'] for c in row))
            self.assertEqual(f['support'][1:], [0.,0.])
            col=round((f['support'][0]-f['anchor'][0])/m.DOT+m.COLS/2-.5)
            self.assertEqual(f['rows'][-1][col],'6')
            self.assertAlmostEqual(f['support'][0],-1.72+.32*(t//20))
            for x,y,d in f['screen']:
                self.assertTrue(28<x<1052 and 150<y<930 and d>0)
        self.assertEqual(m.frame('ahead',0)['anchor'][0],-1.92)
        self.assertEqual(m.frame('ahead',240)['anchor'][0],1.92)

    def test_pillar_order_and_overlay(self):
        for t in range(0,241,5):
            blocked,front,wrong=[m.frame(k,t) for k in ('behind','ahead','overlay')]
            for k in ('camera','anchor','corners','rows','opaque','face'):
                self.assertEqual(blocked[k],front[k])
                self.assertEqual(blocked[k],wrong[k])
            self.assertEqual(front['blocked'],[])
            self.assertEqual(front['opaque'],front['visible'])
            self.assertEqual(blocked['blocked'],wrong['blocked'])
            self.assertEqual(wrong['visible'],wrong['opaque'])
            self.assertEqual(blocked['visible']==0,100<=t<140)
            self.assertEqual(blocked['visible']==blocked['opaque'],t<50 or t>=190)
            for index in blocked['blocked']:
                self.assertNotEqual(blocked['rows'][index//14][index%14],'.')
        f=m.frame('behind',75)
        self.assertEqual((f['opaque'],len(f['blocked']),f['visible']),(135,68,67))
        self.assertEqual([m.frame('orbit',t)['visible'] for t in (0,15,120)],[0,75,147])

    def test_segment_not_infinite_ray(self):
        b=dict(lo=[-1,0,-1],hi=[1,2,1])
        for x,hit in ((0,True),(1,True),(1.01,False)):
            self.assertEqual(m.blocked([x,1,-2],[x,1,2],b),hit)
        self.assertFalse(m.blocked([0,1,-2],[0,1,-1],b))
        self.assertFalse(m.blocked([0,1,-2],[0,1,-1.5],b))
        self.assertTrue(m.blocked([0,1,-2],[0,1,0],b))

    def test_serialization_and_guards(self):
        for value in [m.report()]+[m.frame(k,75) for k in m.CASES]:
            self.assertEqual(value,json.loads(json.dumps(value,allow_nan=False)))
        for k,t in (('unknown',0),('turn',-1),('turn',241),('fixed',True),('fixed',1.5)):
            with self.assertRaises(ValueError):
                m.frame(k,t)
        for a,r in ((math.inf,1),(False,1),(0,0),(0,math.nan)):
            with self.assertRaises(ValueError):
                m.camera(a,r)
        cam=m.camera(0)
        with self.assertRaises(ValueError):
            m.project(cam,cam['eye'])


if __name__=='__main__':
    unittest.main()
