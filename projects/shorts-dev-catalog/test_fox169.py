from collections import Counter
import json
import math
import unittest

import fox169 as m


class Turntable(unittest.TestCase):
    def test_same_indices_new_table(self):
        gray,paint=[m.frame(case,0) for case in ('gray','palette')]
        self.assertEqual(gray['indices'],paint['indices'])
        self.assertEqual(gray['counts'],[32,51,105,51])
        self.assertEqual(sum(gray['counts']),gray['covered'])
        self.assertEqual(gray['covered'],239)
        self.assertEqual(len(set(m.GRAY)),4)
        self.assertTrue(all((c>>16)==((c>>8)&255)==(c&255) for c in m.GRAY))
        self.assertTrue(all(a!=b for a,b in zip(m.GRAY,m.COLOURS)))
        self.assertEqual(set(gray['indices']),{m.CLEAR,0,1,2,3})
        self.assertLess(m.CLEAR,0)

    def test_more_shades_same_outline_and_features(self):
        p=m.frame('palette',0)
        s=m.frame('shade',0)
        self.assertEqual(s['counts'],[32,6,15,30,48,42,15,51])
        self.assertEqual(len(set(s['palette'])),8)
        self.assertEqual(s['covered'],p['covered'])
        self.assertEqual([m.COARSE[i] if i!=m.CLEAR else i for i in s['indices']],p['indices'])
        for k in (0,7):
            self.assertEqual([i for i,a in enumerate(s['indices']) if a==k],
                             [i for i,a in enumerate(p['indices']) if a==m.COARSE[k]])
        self.assertEqual(len(set(m.FUR)),6)
        self.assertEqual({m.COARSE[n] for n in m.FUR},{1,2})

    def test_finer_grid_is_not_nearest_neighbour_zoom(self):
        a,b=[m.frame(case,0) for case in ('shade','fine')]
        self.assertEqual((a['width'],a['height']),(32,24))
        self.assertEqual((b['width'],b['height']),(64,48))
        self.assertEqual(a['palette'],b['palette'])
        enlarged=[a['indices'][y//2*32+x//2] for y in range(48) for x in range(64)]
        self.assertEqual((4*a['covered'],b['covered']),(956,969))
        self.assertEqual(sum(i!=j for i,j in zip(enlarged,b['indices'])),256)
        self.assertTrue(any((i==m.CLEAR)!=(j==m.CLEAR) for i,j in zip(enlarged,b['indices'])))

    def test_control_image_and_shared_rotating_platform(self):
        initial=m.frame('fine',0)['indices']
        for case in ('card','solid'):
            self.assertEqual(m.frame(case,0)['indices'],initial)
        for t in (0,40,60,80,120):
            a,b=[m.frame(case,t) for case in ('card','solid')]
            self.assertEqual(a['yaw'],t*.75)
            self.assertEqual(a['palette'],b['palette'])
            self.assertEqual(a['deck'],b['deck'])
            for start,turned in zip(m.DECK,a['deck']):
                self.assertAlmostEqual(turned[1]+turned[2]/5,start[1])
                self.assertAlmostEqual(math.hypot(start[0],start[2]),math.hypot(turned[0],turned[2]))
        self.assertEqual(m.frame('card',120)['deck'][-1],[-5.,1.,10.])
        self.assertEqual(m.frame('card',80)['covered'],480)
        self.assertEqual(m.frame('solid',80)['covered'],788)
        self.assertEqual(m.frame('solid',120)['covered'],477)

    def test_sampling_vs_zero_width(self):
        # Edge-on geometry has width zero. A finite grid can miss a narrow card earlier.
        for t in (119,120):
            self.assertEqual(m.frame('card',t)['covered'],0)
        self.assertGreater(m.project((16,12,0),119)[0],0)
        self.assertLess(m.project((16,12,0),119)[0],.25)
        self.assertEqual(m.project((16,12,0),120)[0],0)
        self.assertGreater(m.frame('card',118)['covered'],0)
        self.assertGreater(m.frame('solid',119)['covered'],0)

    def test_closed_parts_and_no_viewport_loss(self):
        self.assertEqual((len(m.POINTS),len(m.FACES)),(602,1152))
        edges=Counter()
        for a,b,c,k,part in m.FACES:
            self.assertIn(k,range(8))
            self.assertTrue(part)
            self.assertEqual(len({a,b,c}),3)
            edges.update(((a,b),(b,c),(c,a)))
        self.assertTrue(all(count==edges[q,p]==1 for (p,q),count in edges.items()))
        for t in range(121):
            for point in m.POINTS+m.DECK:
                x,y,_=m.project(point,t)
                self.assertTrue(-16<x<16 and 0<y<24)

    def test_inputs_and_stability(self):
        for case,t in [('other',60),('shade',True),('solid',-1),('card',60.),('palette',121)]:
            with self.assertRaises(ValueError):
                m.frame(case,t)
        for name in m.CASES:
            sample=m.frame(name,40)
            self.assertEqual(sample,json.loads(json.dumps(sample,allow_nan=False)))
        for name in m.CASES[:4]:
            before=m.frame(name,0)
            before['indices'][0]=123
            self.assertNotEqual(m.frame(name,0)['indices'][0],123)
            self.assertEqual(m.frame(name,0)['indices'],m.frame(name,120)['indices'])
        report=m.report()
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        self.assertTrue(report['sameIndices'] and report['sameMask'])
        self.assertEqual(report['changedFromZoom'],256)
        self.assertEqual(report['orbit'][-1],dict(tick=120,yaw=90.,card=0,solid=477))


if __name__=='__main__':
    unittest.main()
