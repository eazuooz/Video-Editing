import json
import unittest
import focus155 as f


class TestHarbour(unittest.TestCase):
    def test_card_is_a_plane(self):
        self.assertEqual(len(f.KEEPER),20)
        self.assertEqual({len(row) for row in f.KEEPER},{16})
        self.assertEqual(set(''.join(f.KEEPER)),set(f.PAINT)|{'.'})
        for u in (-1.5,0,1.5):
            for v in (0,1.875,3.75):
                self.assertEqual(f.project(*f.keeper(u,v)),[540+64*u,636-64*v,12])
        self.assertEqual([f.PAINT[c]>>16 for c in f.KEEPER[10][7:9]],[32,224])

    def test_shadows_switch_sides_without_covering_keeper(self):
        a=f.frame('sun',0)['shadows']
        b=f.frame('sun',120)['shadows']
        self.assertEqual(a,f.frame('day',120)['shadows'])
        for name,shift in [('warehouse',3),('crown',5)]:
            self.assertEqual(a[name]['sides'],[180,72])
            self.assertEqual(b[name]['sides'],[72,180])
            self.assertEqual(a[name]['topOnGround'][0]-b[name]['topOnGround'][0],shift)
            for x,z in a[name]['probes']:
                u,v,_=f.project(x,0,z)
                self.assertTrue(28<u<1052 and 150<v<930)
                self.assertGreater(abs(u-540),96)
        self.assertFalse(f.shadow(0,0,0))
        self.assertTrue(f.shadow(-3.25,4.5,0))

    def test_night_lamp(self):
        off=f.frame('night',120)
        on=f.frame('lamp',120)
        self.assertEqual(off['road'],[24]*3)
        self.assertEqual(on['road'],[150.562,105,24])
        self.assertFalse(on['day'])
        self.assertIsNone(on['sun'])
        self.assertEqual(on['added'],[0,0])
        self.assertEqual(f.road(2.5,0,True),168)
        self.assertEqual(f.road(10,0,True),24)

    def test_depth_filter(self):
        a=f.frame('lamp',0)['stripes']
        b=f.frame('focus',120)['stripes']
        self.assertEqual([q['screen'][2] for q in b.values()],[9.6,12,14.4])
        self.assertEqual([q['radius'] for q in b.values()],[12,0,12])
        self.assertEqual(a['middle'],b['middle'])
        for k in ('near','far'):
            self.assertEqual(a[k]['red'],[32,224,192])
            self.assertEqual(b[k]['red'],[101.12,162.56,61.44])
            self.assertAlmostEqual(b[k]['red'][-1]/a[k]['red'][-1],8/25)
        for t in range(121):
            strips=f.frame('focus',t)['stripes']
            self.assertEqual(strips['near']['radius'],strips['far']['radius'])
            self.assertEqual(strips['middle'],b['middle'])

    def test_bloom_support_and_vignette(self):
        self.assertEqual(f.project(*f.LAMP)[:2],[700,540])
        self.assertGreater(f.halo(30,0,1),0)
        self.assertEqual(f.halo(31,0,1),0)
        self.assertEqual(f.halo(18,0,1),f.halo(0,-18,1))
        self.assertEqual(f.shade(60,540,1),f.shade(1020,540,1))
        self.assertEqual(f.shade(540,540,1),1)
        self.assertEqual(f.shade(300,540,1),.925)

    def test_effects_are_independent(self):
        plain=f.frame('lamp',120)
        final=f.frame('final',120)
        keys=('stripes','added','gain')
        for mode,k in zip(('focus','bloom','vignette'),keys):
            for j in keys:
                self.assertEqual(f.frame(mode,0)[j],plain[j])
                self.assertEqual(f.frame(mode,120)[j],final[j] if j==k else plain[j])
            self.assertNotEqual(final[k],plain[k])
        self.assertEqual(final['added'],[31.181,0])
        self.assertEqual(final['gain'],[1,.925,.7])

    def test_json_and_invalid_timing(self):
        r=f.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
        for mode,tick in [('none',0),('sun',-1),('final',121),('focus',True),('lamp',1.0)]:
            with self.assertRaises(ValueError):
                f.frame(mode,tick)


if __name__=='__main__':
    unittest.main()
