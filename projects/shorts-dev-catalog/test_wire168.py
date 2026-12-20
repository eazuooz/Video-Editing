"""CPU-only regression checks for the little wire sampling display."""
import json
import unittest

import wire168 as m


class Wire(unittest.TestCase):
    def test_half_open_edges_and_one_wire_two_rows(self):
        self.assertEqual(m.probe('wire',4,0,2)['one'],1)  # upper edge at 2.5
        self.assertEqual(m.probe('wire',5,0,2)['one'],0)
        self.assertEqual(m.probe('wire',12,0,3)['one'],0)  # lower edge at 3.5
        self.assertEqual(m.probe('wire',13,0,3)['one'],1)
        for y in (2,3):
            cell=m.probe('wire',8,5,y)
            self.assertEqual((cell['one'],cell['four'],cell['exact']),(0,.25,.25))
            self.assertEqual(sum(cell['hits']),1)
        # Four taps still quantise the distribution over adjacent pixels.
        self.assertEqual(m.probe('wire',6,5,2)['four'],.5)
        self.assertEqual(m.probe('wire',6,5,2)['exact'],.375)

    def test_analytic_area_and_samples_over_whole_sweep(self):
        # For this geometry every change of slope of the clipped height is
        # at a quarter-column boundary. Each quarter is affine, so midpoint
        # quadrature on those four subintervals is exact.
        for name in m.SCENES:
            for t in range(m.END+1):
                r=m.frame(name,t)
                z,s,w=m.strip(name,t)
                for x in range(m.W):
                    self.assertEqual(sum(row[x] for row in r['exact']),w)
                    for y in range(m.H):
                        def span(dx):
                            middle=z+(x+dx)*s
                            return max(0.,min(middle+w/2,y+1)-max(middle-w/2,y))
                        area=sum(span(dx) for dx in (.125,.375,.625,.875))/4
                        self.assertEqual(r['exact'][y][x],area)
                        hit=sum(-w/2<=y+v-z-s*(x+u)<w/2 for u,v in m.FOUR)
                        self.assertEqual(r['four'][y][x],hit/4)
                        self.assertEqual(r['one'][y][x],int(-w/2<=y+.5-z-s*(x+.5)<w/2))
                for key in ('one','four','exact','post','history','reset'):
                    self.assertTrue(all(0<=v<=1 for row in r[key] for v in row))

    def test_edge_filter_only_works_on_available_information(self):
        r=m.frame('wire',0)
        self.assertEqual([r['post'][y][5] for y in (1,2,3)],[.125,.75,.125])
        self.assertTrue(all(v==0 for row in m.frame('wire',8)['post'] for v in row))
        r=m.frame('bar',0)
        self.assertEqual(r['one'][1],[1,1,1]+[0]*9)
        self.assertEqual(r['post'][1][2],.75)
        self.assertEqual(r['post'][1][3],.25)
        self.assertNotEqual(r['post'],r['exact'])
        self.assertEqual(sum(map(sum,r['post'])),sum(map(sum,r['one'])))

    def test_flicker_measures_this_finite_pan(self):
        v=m.report()['moving']
        self.assertEqual(v['one'],dict(minimum=0,maximum=1,blank=16,variation=4))
        self.assertEqual(v['post'],v['one'])
        self.assertEqual(v['four'],v['exact'])
        self.assertEqual(v['four']['minimum'],.5)
        self.assertEqual(v['history']['blank'],0)
        self.assertLess(v['history']['variation'],4)
        self.assertGreater(v['history']['variation'],0)
        self.assertNotEqual(m.frame('slant',4)['exact'],m.frame('slant',4)['four'])

    def test_cut_reset_is_not_a_new_geometric_sample(self):
        old=m.frame('wire',m.CUT-1)
        now=m.frame('wire',m.CUT)
        self.assertEqual(old['origin']+2,now['origin'])
        self.assertEqual(old['history'],old['reset'])
        self.assertEqual(now['reset'],now['one'])
        self.assertNotEqual(now['reset'],now['exact'])
        self.assertEqual(now['one'][4][0],0)
        self.assertEqual(now['history'][4][0],old['history'][4][0]*.75)
        self.assertAlmostEqual(now['history'][4][0],.72624274)
        for t in range(m.CUT,m.END+1):
            r=m.frame('wire',t)
            self.assertEqual(r['reset'][4][0],0.)
            self.assertAlmostEqual(r['history'][4][0],now['history'][4][0]*.75**(t-m.CUT))

    def test_half_width_reconstruction_needs_matching_columns(self):
        for t in (m.CUT-2,m.CUT-1):
            a=m.interleave('bar',t)
            self.assertEqual(a['joined'],m.frame('bar',t)['one'])
            self.assertNotEqual(a['joined'],m.frame('bar',t)['exact'])
            self.assertEqual([len(a['half']),len(a['half'][0])],[m.H,m.W//2])
            self.assertEqual(a['joinedMisses'],0)
            self.assertGreater(a['repeatMisses'],0)
        a=m.interleave('bar',m.CUT)
        self.assertEqual((a['repeatMisses'],a['joinedMisses']),(6,18))
        old=m.frame('bar',m.CUT-1)
        now=m.frame('bar',m.CUT)
        for x in range(m.W):
            src=now if x%2==a['parity'] else old
            self.assertEqual([r[x] for r in a['joined']],[r[x] for r in src['one']])

    def test_independent_seeks_and_validation(self):
        x=m.frame('wire',8)
        x['one'][2][0]=5
        self.assertEqual(m.frame('wire',8)['one'][2][0],0)
        for args in (('missing',0),('bar',True),('slant',-1),('wire',49),('bar',.5)):
            with self.assertRaises(ValueError):
                m.frame(*args)
        for x,y in ((-1,0),(m.W,1),(1,m.H),(False,1)):
            with self.assertRaises(ValueError):
                m.probe('bar',0,x,y)
        with self.assertRaises(ValueError):
            m.interleave('wire',0)
        r=m.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertEqual(r,m.report())


if __name__=='__main__':
    unittest.main()
