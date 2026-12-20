import json
import unittest

import snow198 as s


class Snow(unittest.TestCase):
    def test_denominator(self):
        self.assertEqual((s.size_bytes(400),s.size_bytes(100000)),(40000,2500000000))
        self.assertEqual(s.size_bytes(400,1),160000)
        for value in (0,-2,1,2.0,True):
            with self.assertRaises(ValueError):
                s.size_bytes(value)

    def test_landing(self):
        self.assertFalse(s.field('lift',30))
        self.assertFalse(s.field('press',29))
        self.assertEqual(s.field('press',30),s.field('press',270))
        a=s.frame('press',30)
        self.assertEqual([a[k] for k in ('depth','snowHeight','ground')],[80,40,0])
        self.assertEqual(s.sole(-10,0),80)
        self.assertEqual(s.sole(8,0),80)
        self.assertEqual(s.sole(17,0),0)

    def test_column(self):
        for t in (30,60,90,120,133):
            f=s.frame('walk',t)
            self.assertEqual(f['depth'],80)
            self.assertEqual(f['sampleColumn']*2+f['left'],6)
        self.assertEqual(s.frame('walk',133)['sampleColumn'],0)
        self.assertEqual(s.frame('walk',134)['sampleColumn'],-1)

    def test_backtrack(self):
        self.assertEqual(s.frame('return',270)['center'],0)
        self.assertFalse(s.frame('return',270)['first'])
        self.assertTrue(s.frame('return',270)['sampleInside'])
        self.assertEqual(s.frame('return',270)['marked'],3*s.frame('press',30)['marked'])

    def test_filling(self):
        for t,d in ((60,80),(61,79),(100,40),(139,1),(140,0),(270,0)):
            state=s.frame('fill',t)
            self.assertEqual(state['depth'],d)
            self.assertEqual(state['ground'],0)
            self.assertTrue(state['sampleInside'])

    def test_clear_new_texels(self):
        # Independently shift the atlas one column at a time. Never rehydrate clipped cells.
        for case in ('return','walk'):
            old=s.center_at(case,0)
            tex={}
            for t in range(271):
                center=s.center_at(case,t)
                diff=(old-center)//2
                tex={(u+diff,z):d for (u,z),d in tex.items() if 0<=u+diff<200}
                for when,x,z in s.STEPS:
                    if t==when:
                        for i in range(-10,11):
                            for j in range(-5,6):
                                d=s.sole(i*2,j*2)
                                if d:
                                    tex[(x-center)//2+100+i,z+2*j]=d
                self.assertEqual(s.field(case,t),{(center+(u-100)*2,z):d for (u,z),d in tex.items()})
                old=center

    def test_contract(self):
        for t in (True,1.4,-1,271):
            with self.assertRaises(ValueError):
                s.frame('walk',t)
        with self.assertRaises(ValueError):
            s.frame('unknown',30)
        self.assertEqual(json.loads(json.dumps(s.report())),s.report())
