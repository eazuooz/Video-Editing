import json
import unittest
import paw202 as p


class Stamp(unittest.TestCase):
    def test_toes(self):
        self.assertTrue(all(p.mask(x,y) for x,y,_,_ in p.PADS))
        self.assertFalse(p.mask(0,190))
        self.assertTrue(p.mask(165,-80))
        self.assertFalse(p.mask(166,-80))

    def test_reach_and_border(self):
        self.assertEqual(p.frame('light',39)['marked'],0)
        self.assertGreater(p.frame('light',40)['marked'],0)
        self.assertEqual([p.frame('clip',t)['section'] for t in (0,30,60,120)],[13,25,33,33])
        for t in range(121):
            c=p.config('clip',t)
            self.assertTrue(all(abs(x)<=c['width'] for x,z in p.cells(c['width'],0,20,'paw')))

    def test_motion(self):
        rows=[p.frame('move',t) for t in (0,60,120)]
        self.assertEqual([r['hit']for r in rows],[False,True,False])
        self.assertEqual(len({r['marked']for r in rows}),1)
        self.assertFalse(any(r['through'] for r in rows))
        for tick in (27,41,59,61,93):
            c=p.frame('move',tick)
            self.assertTrue(c['hit'])
            for x,z in p.cells(300,c['offset'],20,'paw'):
                self.assertEqual(x%10,0)
                self.assertEqual(z%10,0)

    def test_shape(self):
        self.assertEqual(len({p.frame('draw',t)['marked']for t in (0,60,120)}),3)
        self.assertEqual(p.frame('draw',59)['kind'],'dot')
        self.assertEqual(p.frame('draw',119)['kind'],'stripe')

    def test_through(self):
        for case,at,right in [('stamp',0,200),('cut',60,170),('cut',120,140),('open',139,1),('open',140,0)]:
            a=p.frame(case,at)
            self.assertEqual(a['solidLeft'],200)
            self.assertEqual(a['solidRight'],right)
            self.assertEqual(a['through'],not right)

    def test_angle(self):
        for t in range(181):
            r=p.frame('turn',t)
            self.assertTrue(15<=r['angle']<=90)
            self.assertEqual(r['solidRight'],140)
        self.assertEqual(p.frame('turn',150)['angle'],15)

    def test_bounds(self):
        self.assertEqual(json.loads(json.dumps(p.report())),p.report())
        for case,t in [('missing',0),('cut',True),('open',-1),('turn',181)]:
            with self.assertRaises(ValueError):p.frame(case,t)
