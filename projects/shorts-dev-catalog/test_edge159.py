import json
import math
import unittest

import edge159 as e


class ForestTest(unittest.TestCase):
    def test_depth_step_and_equal_depth_fold(self):
        samples=e.frame('both',0)['probes']
        outer=samples['left']
        self.assertEqual(outer['objects'],['fog','coat'])
        self.assertEqual(outer['z'],[8,4])
        self.assertEqual(outer['normals'],[[0,0,-1]]*2)
        self.assertTrue(outer['depth'])
        self.assertFalse(outer['normal'])
        fold=samples['fold']
        self.assertEqual(fold['objects'],['coat']*2)
        self.assertEqual(fold['z'],[3.205]*2)
        self.assertAlmostEqual(fold['dot'],0)
        self.assertFalse(fold['depth'])
        self.assertTrue(fold['normal'])
        shoulder=samples['shoulder']
        self.assertAlmostEqual(shoulder['dot'],math.cos(math.pi/4))
        self.assertEqual(shoulder['delta'],.005)
        self.assertFalse(shoulder['depth'] or shoulder['normal'])

    def test_strict_thresholds_and_no_id_edges(self):
        a=e.Hit('a',1,(0,0,-1))
        b=e.Hit('b',1.5,(math.sqrt(.75),0,-.5))
        self.assertEqual(e.compare(a,b),dict(depth=False,normal=False,delta=.5,dot=.5))
        self.assertFalse(e.compare(a,a._replace(name='b'))['depth'])
        self.assertTrue(e.compare(a,b._replace(z=1.501))['depth'])
        self.assertTrue(e.compare(a,b._replace(n=(1,0,0)))['normal'])

    def test_raw_edge_union_and_extraneous_tree(self):
        expected={'plain':[],'depth':[150,230,380,700],'normal':[540],
                  'both':[150,230,380,540,700]}
        for name,hits in expected.items():
            frame=e.frame(name,120)
            self.assertEqual(frame['screen'],hits)
            self.assertEqual(frame['rimPixels'],0)
        a=e.frame('both',120)
        self.assertEqual(a['probes']['tree']['objects'],['fog','trunk'])
        self.assertEqual(set(a['screen']),set(a['edges']['depth'])|set(a['edges']['normal']))

    def test_closed_faces_displace_by_normal_offset(self):
        for solid in e.scene(16):
            if not solid['selected']:
                continue
            hull=e.expand(solid,12)
            self.assertEqual(e.expand(solid,0),solid)
            before,after=solid['xz'],hull['xz']
            verts=e.vertices(hull)
            for i,p in enumerate(before):
                j=(i+1)%len(before)
                n=e.normal(p,before[j])
                self.assertAlmostEqual(math.hypot(*n),1)
                for idx in (i,j):
                    dx=(after[idx][0]-before[idx][0])/e.SCALE
                    dz=after[idx][1]-before[idx][1]
                    self.assertAlmostEqual(dx*n[0]+dz*n[2],.12)
                self.assertAlmostEqual(verts[i][1]-verts[i+len(before)][1],
                                       (solid['bottom']-solid['top']+24)/100)

    def test_culling_prevents_fill_and_internal_crease(self):
        scene=e.scene(0)
        hull=[e.expand(obj,12) for obj in scene if obj['selected']]
        z=e.scan(scene)
        front,back=e.scan(hull),e.scan(hull,back=True)
        self.assertLess(front[540].z,z[540].z)
        self.assertGreater(back[540].z,z[540].z)
        self.assertLess(back[368].z,z[368].z)
        self.assertIsNone(back[367])
        self.assertIsNone(back[712])
        self.assertEqual(back[711].n,(0,0,1))
        f=e.frame('hull',0)
        self.assertEqual(f['rim'],[[368,380],[700,712]])
        self.assertEqual(f['rimPixels'],24)
        self.assertEqual(f['screen'],[])
        self.assertFalse(any(a<=540<b or a<=150<b for a,b in f['rim']))

    def test_occlusion_is_a_depth_test(self):
        a=e.frame('hull',120)
        b=e.frame('blocked',120)
        self.assertEqual(a['outerSample'],dict(x=700,front=8,back=4.92,visible=True))
        self.assertEqual(b['outerSample'],dict(x=700,front=2,back=4.92,visible=False))
        self.assertEqual(b['rim'],[[368,380]])
        self.assertEqual(b['edges']['depth'],[150,230,380,650,780])
        self.assertEqual(e.scan(e.scene(120,True))[700].name,'post')
        self.assertEqual(e.scan(list(reversed(e.scene(120,True))))[700].name,'post')

    def test_follow_the_surveyor_over_every_tick(self):
        self.assertEqual(e.scene(0),e.scene(120))
        self.assertNotEqual(e.scene(0),e.scene(60))
        for t in range(121):
            f=e.frame('hull',t)
            x=f['centre']
            self.assertEqual(f['edges']['both'],[150,230,x-160,x,x+160])
            self.assertEqual(f['rim'],[[x-172,x-160],[x+160,x+172]])
            self.assertEqual(e.frame('blocked',t)['rim'],[[x-172,x-160]])
            for obj in e.scene(t):
                if obj['selected']:
                    h=e.expand(obj,12)
                    self.assertTrue(150<=h['top']<h['bottom']<=930)
                    self.assertTrue(all(12<px<1068 for px,_ in h['xz']))

    def test_growth_and_json_contract(self):
        r=e.report()
        self.assertEqual(r['centres'],[540,580,540,500,540])
        self.assertEqual(r['growth'],[0,12,24])
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
        for case in e.CASES:
            a=e.frame(case,60)
            self.assertEqual(json.loads(json.dumps(a,allow_nan=False)),a)
        for args in [('unknown',0),('hull',True),('grow',0.),('depth',121),('both',-1)]:
            self.assertRaises(ValueError,e.frame,*args)
        for w in (-1,13):
            self.assertRaises(ValueError,e.expand,e.scene(0)[0],w)


if __name__=='__main__':
    unittest.main()
