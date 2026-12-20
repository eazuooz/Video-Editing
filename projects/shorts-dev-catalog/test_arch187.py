"""Toy arch geometry and event timeline, entirely on the CPU."""
import json
import math
import unittest
import arch187 as a


class ToyArch(unittest.TestCase):
    def test_nearest_partition_covers_the_same_front(self):
        self.assertEqual(len(a.CELLS),11)
        for i,cell in enumerate(a.CELLS):
            self.assertEqual(len(cell),4)
            self.assertGreater(a.area(cell),0)
            for p in cell:
                for q in a.SITES:
                    self.assertLessEqual(math.dist(p,a.SITES[i]),math.dist(p,q)+1e-8)
        self.assertAlmostEqual(a.area(a.OUTLINE),sum(map(a.area,a.CELLS)))
        self.assertAlmostEqual(a.area(a.OUTLINE),3.2+5*.5*(1.8**2-1)*math.sin(math.pi/5))
        self.assertEqual([(i,j) for i,j,edge in a.LINKS],[(i,i+1) for i in range(10)])
        for i,j,edge in a.LINKS:
            for point in edge:
                self.assertAlmostEqual(math.dist(point,a.SITES[i]),math.dist(point,a.SITES[j]))

    def test_moving_stencil(self):
        left,right=a.detail(1),a.detail(9)
        for item in (left,right):
            self.assertEqual(item['bisectors'],20)
            self.assertEqual(len(item['pieces']),5)
            self.assertAlmostEqual(sum(map(a.area,item['pieces'])),a.area(a.CELLS[item['host']]))
            for i,poly in enumerate(item['pieces']):
                self.assertGreater(a.area(poly),0)
                for p in poly:
                    self.assertAlmostEqual(math.dist(p,item['sites'][i]),min(math.dist(p,q) for q in item['sites']))
        for p,q in zip(left['pieces'],right['pieces'],strict=True):
            self.assertEqual(len(p),len(q))
            for x,y in p:
                self.assertLess(min(math.dist([x+2.8,y],v) for v in q),1e-8)
        with self.assertRaises(ValueError):
            a.nearest(a.HULL,[(0,0),(0,0)],0)

    def test_decal_and_exact_swap_tick(self):
        self.assertFalse(a.frame('crown',17)['decals'])
        self.assertEqual(a.frame('crown',18)['decals'][0]['radius'],.06)
        self.assertEqual(a.frame('crown',29)['skin'],'whole')
        s=a.frame('crown',30)
        self.assertEqual(s['skin'],'pieces')
        self.assertEqual(s['dust'],[5])
        self.assertAlmostEqual(s['decals'][0]['radius'],.18)
        self.assertEqual(s['groups'][0]['shift'],[0,0,0])
        self.assertLess(a.frame('crown',31)['groups'][0]['shift'][2],0)
        self.assertEqual(a.frame('crown',41)['dust'],[5])
        self.assertFalse(a.frame('crown',42)['dust'])
        self.assertEqual(a.frame('mark',150)['skin'],'whole')
        self.assertFalse(a.frame('mark',150)['cut'])

    def test_replay_and_local_release(self):
        for t in range(a.END+1):
            x,y=[a.frame('preset_'+k,t) for k in ('left','right')]
            self.assertEqual(x['groups'],y['groups'])
            self.assertEqual(x['dust'],y['dust'])
        self.assertEqual(a.frame('left',30)['groups'][0]['ids'],[1])
        self.assertEqual(a.frame('right',30)['groups'][0]['ids'],[9])
        x,y=[a.frame(k,30) for k in ('weak','strong')]
        self.assertEqual(x['events'][0]['near'],y['events'][0]['near'])
        self.assertEqual(x['cut'],[])
        self.assertEqual(y['cut'],[2,3])
        self.assertEqual(y['groups'][0]['ids'],[3])

    def test_reachability_not_just_number_of_cuts(self):
        self.assertEqual(a.components([0]),(list(range(11)),[]))
        self.assertEqual(a.components([0,9]),([0,10],[list(range(1,10))]))
        self.assertEqual(a.components([0,1])[1],[[1]])
        before=a.frame('support',89)
        after=a.frame('support',90)
        self.assertEqual(len(before['fixed']),10)
        self.assertEqual(after['fixed'],[0,10])
        self.assertEqual([g['ids'] for g in after['groups']],[[1],list(range(2,9)),[9]])
        self.assertEqual([g['since'] for g in after['groups']],[30,90,90])
        self.assertEqual(after['groups'][0],before['groups'][0])
        self.assertEqual(after['groups'][1]['shift'],[0,0,0])

    def test_scripted_clearance_and_floor_stop(self):
        for case in a.CASES:
            for t in range(a.END+1):
                s=a.frame(case,t)
                ids=s['fixed']+sum((g['ids'] for g in s['groups']),[])
                self.assertEqual(sorted(ids),list(range(11)))
                for g in s['groups']:
                    y=min(v for i in g['ids'] for u,v in a.CELLS[i])+g['shift'][1]
                    self.assertGreaterEqual(y,-1e-8)
                    if g['shift'][1]<0:
                        self.assertLess(g['shift'][2],-a.DEPTH)
                    if t==a.END:
                        self.assertAlmostEqual(y,0)

    def test_json_and_input_bounds(self):
        for data in [a.geometry(),a.detail(1),a.report()]+[a.frame(case,110) for case in a.CASES]:
            self.assertEqual(data,json.loads(json.dumps(data,allow_nan=False)))
        for case,t in [('unknown',0),('mark',-1),('mark',True),('mark',3.5),('mark',151)]:
            with self.assertRaises(ValueError):
                a.frame(case,t)
        with self.assertRaises(ValueError):
            a.components([10])
        with self.assertRaises(ValueError):
            a.detail(5)


if __name__=='__main__':
    unittest.main()
