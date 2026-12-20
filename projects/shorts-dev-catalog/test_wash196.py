"""Check surface ownership, repeated stamps, contour topology and wash timing."""
import json
from random import getstate
import unittest

import wash196 as w


class Yard(unittest.TestCase):
    def test_axes_and_seam(self):
        self.assertEqual(w.world('floor',60,50),[60,0,50])
        self.assertEqual(w.world('wall',60,50),[60,50,100])
        self.assertEqual(w.world('wall',60,0),w.world('floor',60,100))
        self.assertEqual(w.address('floor',60,100),186)
        self.assertEqual(w.address('wall',60,0),6)
        self.assertEqual(w.address('wall',200,100),199)
        self.assertEqual(w.address('floor',200,100,5),799)
        self.assertEqual(w.address('wall',9.99,9.99),0)
        self.assertEqual(w.address('wall',10,10),21)

    def test_circle_and_repeated_coverage(self):
        a,b,c=w.COUNT[:3]
        A,B,C=map(lambda p:set(w.indices(p)),(a,b,c))
        self.assertEqual(A,B)
        self.assertEqual([len(A),len(C),len(A&C),len(A|C)],[32,32,8,56])
        for t,n,add,over in [(29,0,0,0),(30,32,32,0),(31,32,0,0),(59,32,0,0),
                              (60,32,0,32),(61,32,0,0),(89,32,0,0),(90,56,24,8)]:
            f=w.frame('count',t)
            self.assertEqual((f['marked'],f['added'],f['overlap']),(n,add,over))
            self.assertEqual(f['percent'],n/4)
            self.assertFalse(any(f['wall']))

    def test_overwrite_without_double_count(self):
        before=w.frame('count',119)
        f=w.frame('count',120)
        self.assertEqual([f['blue'],f['orange'],f['recolored'],f['added']],[24,32,32,0])
        self.assertEqual(f['marked'],before['marked'])
        self.assertEqual(f['percent'],14)
        self.assertEqual(f['floor'][w.address('floor',55,55)],1)
        self.assertEqual(f['floor'][w.address('floor',85,55)],2)
        g=w.frame('count',150)
        self.assertEqual([g['wallCount'],g['floorCount'],g['marked'],g['percent']],[32,56,88,22])
        self.assertEqual(g['wall'],w.frame('count',30)['floor'])

    def test_hose_is_local(self):
        for cell in (10,5):
            for start in (0,20):
                seen=set()
                for tap in w.RINSE[start:start+20]:
                    current=set(w.indices(tap,cell))
                    self.assertFalse(current&seen)
                    seen|=current
                self.assertEqual(len(seen),20000//cell**2)
        self.assertEqual(w.frame('count',195)['erased'],6)
        self.assertEqual(w.frame('count',150)['floor'],w.frame('count',269)['floor'])
        self.assertEqual([w.frame('count',t)['percent'] for t in (150,195,237,291,327)],
                         [22,18,14,7,0])

    def test_all_physical_ticks(self):
        for cell in (10,5):
            for case in w.STAMPS:
                prev=0
                for t in range(w.END+1):
                    f=w.frame(case,t,cell)
                    self.assertEqual(f['marked'],prev+f['added']-f['erased'])
                    self.assertEqual(f['marked'],f['blue']+f['orange'])
                    self.assertEqual(f['marked'],f['floorCount']+f['wallCount'])
                    self.assertEqual(f['areaCm2']/400,f['percent'])
                    self.assertLessEqual(f['marked'],f['cells'])
                    prev=f['marked']
                self.assertEqual(prev,0)

    def test_seed_and_rotated_splash(self):
        before=getstate()
        self.assertEqual(tuple(w._splash()),w.SPLASH)
        self.assertEqual(getstate(),before)
        self.assertEqual(len(w.SPLASH),25)
        self.assertEqual(w.frame('round',30)['wall'],w.frame('splash',30)['wall'])
        self.assertEqual(w.frame('round',78)['marked'],32)
        self.assertEqual(w.frame('splash',78)['marked'],75)
        self.assertEqual(w.frame('splash',78)['percent'],18.75)
        self.assertTrue(all(w.indices(d) and w.world(d.surface,d.x,d.v) for d in w.SPLASH))
        self.assertTrue(any(w.indices(d)!=w.indices(d._replace(degrees=0)) for d in w.SPLASH))
        edge=w.Stamp(0,w.WALL,1,0,0,15,15)
        self.assertEqual(w.indices(edge),(0,))

    def test_shape_is_not_coverage(self):
        hard=w.frame('hard',60)
        soft=w.frame('blend',60)
        self.assertEqual(hard['each'],soft['each'])
        self.assertEqual((hard['value'],soft['value']),(4,8))
        self.assertEqual((hard['axisRuns'],soft['axisRuns']),(2,1))
        self.assertFalse(hard['bridge'])
        self.assertTrue(soft['bridge'])
        self.assertNotIn('percent',soft)
        self.assertNotIn('wall',soft)
        self.assertEqual(w.field(70,50,60),[10,0])
        self.assertEqual(w.field(100,50,80),[2,2])
        for t in range(151):
            f=w.frame('blend',t)
            self.assertEqual(f['axis'],f['axis'][::-1])
            self.assertEqual(f['bridge'],30<=t<=120)
            self.assertEqual(f['axisRuns'],1 if f['bridge'] else 2)
            self.assertEqual(w.frame('hard',t)['axisRuns'],2)
        self.assertEqual(w.frame('blend',30)['value'],w.LIMIT)
        self.assertEqual(w.frame('blend',120)['value'],w.LIMIT)

    def test_resolution_and_area_weights(self):
        r=w.report()['resolution']
        self.assertEqual(r['mixed'],[56,112])
        self.assertEqual((r['tenCm'],r['fiveCm']),(22,19.5))
        self.assertEqual(r['raw'],16.8)
        self.assertEqual(r['weighted'],(56*100+112*25)/400)
        self.assertEqual(r['weighted'],21)

    def test_report_and_copies(self):
        f=w.frame('count',30)
        f['floor'][0]=2
        f['operation']['tick']=90
        self.assertEqual(w.frame('count',30)['floor'][0],0)
        self.assertEqual(w.frame('count',30)['operation']['tick'],30)
        r=w.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))

    def test_invalid(self):
        for args in [('other',10),('round',-1),('round',331),('splash',True),('count',30,7)]:
            self.assertRaises(ValueError,w.frame,*args)
        self.assertRaises(ValueError,w.address,'wall',201,50)
        self.assertRaises(ValueError,w.world,'roof',1,1)


if __name__=='__main__':
    unittest.main()
