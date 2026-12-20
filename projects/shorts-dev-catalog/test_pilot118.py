"""CPU-only contract tests for the two desks. The synthetic readings are not pilot evidence."""
from copy import deepcopy
import json
import math
import unittest
from unittest.mock import patch

from PIL import Image

import ink118 as ink
import pilot118 as p
import table118 as t


def fake(s, serial):
    boards,diff=t.result(s)
    pins=[]
    detail=[]
    for j in range(2):
        for point in ((0,0),(64,12),(127,127)):
            pins.extend(t.project(s,j,*point))
        if s['lens']>=0:
            x,y,_,_=t.LENS[s['lens']]
            detail.extend(t.detail(s,j,x,y))
            detail.extend(t.detail(s,j,x+1,y+1))
    areas=[0,30000,30000,136000,136000,0,0]
    areas[0]=1080**2-sum(areas)
    front=areas.copy()
    if s['view']==5 or boards[0]['cursor']!=[-1,-1]:
        front[5]=2400
    if 0<=s['flight']<1:
        front[6]=25000
    front[0]-=sum(front[5:])
    return dict(serial=serial,**{k:s[k] for k in p.IDENTITY},boards=deepcopy(boards),diff=diff,
                classes=areas,foreground=front,readback=[b['image'] for b in boards],pins=pins,detail=detail)


class DrawingDesk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=list(t.pilot())

    def test_no_launch_in_preparation(self):
        with patch.object(p.subprocess,'Popen',side_effect=AssertionError), \
             patch.object(p,'store',side_effect=AssertionError), \
             patch.object(p,'write_once',side_effect=AssertionError):
            key,cfg,paths,scores=p.prepare()
        self.assertRegex(key,r'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],208)
        self.assertEqual(len(cfg['assets']),4)
        self.assertEqual(len(cfg['unity']),5)
        self.assertFalse(cfg['gameFootageReviewed'])
        self.assertEqual(len(paths.splitlines()),2)
        self.assertTrue(paths.splitlines()[0].endswith(b'/Clipboard.fbx'))
        self.assertEqual([json.loads(line) for line in scores.splitlines()],self.rows)

    def test_all_cues_and_sample_boundaries(self):
        tags=[(s['id'],s['tick']) for s in self.rows]
        self.assertEqual(tags,sorted(set(tags)))
        self.assertTrue(set(p.DETAILS)<=set(tags))
        self.assertEqual({i for i,_ in tags},set(range(3,29))|set(range(31,66)))
        self.assertEqual({s['stack'] for s in self.rows if s['view']==1},set(range(7)))
        for view,lo,hi in ((7,1,20),(13,12,20),(15,12,20)):
            seen={s['boards'][1]['count'] for s in self.rows if s['view']==view}
            self.assertTrue(set(range(lo,hi+1))<=seen)
        for params in ((1,0),(29,0),(30,0),(19,-1),(27,61),(12,True),(20,0,0)):
            self.assertRaises(ValueError,t.pose,*params)
        for desc in ((10,0,'line'),(5,6,'dots'),(20,11,'lost'),(2,2,'warm'),(20,12,'unknown')):
            self.assertRaises(ValueError,t.raster,*desc)

    def test_projection_and_actual_paper_size(self):
        for s in self.rows:
            for j in range(2):
                a,b=t.project(s,j,0,0),t.project(s,j,127,127)
                self.assertTrue(45<a[0]<b[0]<1035 and 125<a[1]<b[1]<535)
                self.assertAlmostEqual((b[0]-a[0])/127,3)
                self.assertAlmostEqual((b[1]-a[1])/127,3*math.cos(t.BETA))
        s=t.pose(47,60)
        self.assertGreater(math.dist(t.detail(s,0,11,10),t.detail(s,0,11,11))*375/1080,22)
        s=t.pose(55,60)
        self.assertGreater(math.dist(t.detail(s,0,64,18),t.detail(s,0,64,39))*375/1080,48)
        with self.assertRaises(ValueError):
            t.detail(t.pose(65,0),0,64,28)

    def test_byte_counts_and_direction(self):
        self.assertEqual((t.pose(17,60)['x'],t.pose(17,60)['y']),(64.,0.))
        self.assertEqual((t.pose(18,60)['x'],t.pose(18,60)['y']),(64.,12.))
        for i in (20,21,22,23,24):
            rows,diff=t.result(t.pose(i,60))
            self.assertEqual(rows[0]['last'],[64,12,17,82,164,3])
            self.assertEqual(rows[0]['ink'],9)
            self.assertEqual(diff,0)
        for i,count in ((31,5),(34,20),(38,60)):
            row=t.result(t.pose(i,60))[0][1]
            self.assertEqual(row['bytes'],6*count)
            self.assertEqual(row['cursor'],[74,116])
        self.assertEqual(t.result(t.pose(28,60))[0][1]['image'],ink.report()['imageDigest'])

    def test_rounding_rejoin_and_cache(self):
        self.assertEqual(t.result(t.pose(47,60))[1],2)
        self.assertEqual(t.result(t.pose(51,60))[1],0)
        for step in range(61):
            self.assertEqual(t.result(t.pose(49,step))[1],0)
            self.assertEqual(t.result(t.pose(56,step))[1],64)
            self.assertEqual(t.result(t.pose(65,step))[1],0)
        initial,diff=t.result(t.pose(54,60))
        self.assertEqual(diff,0)
        self.assertEqual(initial[0]['cursor'],[-1,-1])
        self.assertEqual(initial[1]['cursor'],[64,16])
        pair,diff=t.result(t.pose(61,60))
        self.assertEqual(diff,0)
        self.assertEqual([b['imageBytes'] for b in pair],[65536,0])
        self.assertEqual([b['laterBytes'] for b in pair],[48,48])
        self.assertEqual([b['hit'] for b in pair],[False,True])
        for row in pair:
            self.assertEqual(row['content'],ink.report()['initialJoin']['content'])
            self.assertEqual(row['image'],ink.report()['imageDigest'])

    def test_offline_csharp_digest(self):
        # Captured from standalone Stroke118, spanning all partial prefixes.
        states=[]
        for rate in (2,5,20,60):
            for count in range(rate+1):
                for mode in ('line','dots','down','lost','resume','cold','warm'):
                    if mode in ('lost','resume','cold','warm') and (rate!=20 or count<12):
                        continue
                    _,r=t.raster(rate,count,mode)
                    record=[rate,count,mode,r['stream'],r['image'],r['content'],r['imageBytes'],
                            r['laterBytes'],r['ink'],*r['cursor']]
                    states.append(','.join(map(str,record)))
        self.assertEqual(len(states),309)
        self.assertEqual(p.digest('|'.join(states).encode()),
                         'eab3ac45685dc2cd37dd96d6d6d1e392b6a3b022d052f8ecf3da52e387cf3090')

    def test_trace_contract(self):
        for i,s in enumerate(self.rows):
            report=p.match(s,i,fake(s,i))
            self.assertEqual(report['projectionErrorPx'],0.)
        s=t.pose(61,60)
        for name in ('boards','classes','readback','pins','foreground'):
            row=fake(s,2)
            if name=='boards':
                row['boards'][1]['imageBytes']=65536
            elif name=='classes':
                row[name][0]+=row[name][3]
                row[name][3]=0
            elif name=='foreground':
                row[name][0]+=row[name][5]
                row[name][5]=0
            elif name=='pins':
                row[name][0]=float('nan')
            else:
                row[name][1]='0'*64
            self.assertRaises(ValueError,p.match,s,2,row)
        self.assertRaises(ValueError,p.pixels375,s,Image.new('RGB',(375,375)))

    def test_mesh_guard(self):
        report='vertices,triangles,parts,aspect,depth,x,y,z,front,top\n88,72,2,1.378,.123,2,1,0,1,-1'
        self.assertEqual(p.geometry(report)['x'],'2')
        self.assertRaises(ValueError,p.geometry,report.replace('.123','nan'))
        self.assertRaises(ValueError,p.geometry,report.replace('2,1,0','1,1,0'))


if __name__=='__main__':
    unittest.main()
