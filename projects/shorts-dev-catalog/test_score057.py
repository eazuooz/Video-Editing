import unittest
import json
import math
import score057 as scene
import slope057 as lab


class Coast(unittest.TestCase):
    def test_ranges(self):
        self.assertEqual(scene.GAME,{1,2,3,9,10,17,18,47,48,53,54,61,62})
        self.assertEqual(len(scene.VIEWS),49)
        for i in scene.VIEWS:
            self.assertEqual(scene.pose(i,0)['u'],0)
            self.assertEqual(scene.pose(i,scene.TICKS[i])['u'],1)
        for args in ((9,1),(12,-1),(4,49)):
            with self.assertRaises(ValueError):scene.pose(*args)

    def test_payload(self):
        geo=scene.geometry()
        self.assertEqual(json.loads(json.dumps(geo)),geo)
        self.assertEqual(len(geo['rough']),73*73)
        self.assertEqual(len(geo['hills']),73*73)
        self.assertEqual(len(geo['angles']),49)
        for (i,j),(x,y) in lab.DEMO.items():
            angle=geo['angles'][j*7+i]
            self.assertAlmostEqual(math.sin(angle),y)
            self.assertAlmostEqual(math.cos(angle),x)

    def test_corners(self):
        center=scene.pose(31,12)['left']
        self.assertEqual(center['dots'],[.5,.5,.5,-.5])
        self.assertEqual(center['rows'],[.5,0])
        self.assertEqual(center['value'],.25)
        self.assertEqual(scene.pose(37,72)['left'],scene.pose(38,0)['left'])
        self.assertEqual(scene.pose(38,48)['left']['weights'][0],.103515625)
        self.assertEqual(scene.pose(39,72)['left']['weights'][0],0)

    def test_shared(self):
        a=scene.pose(41,72)
        b=scene.pose(43,0)
        self.assertEqual(a['left'],b['left'])
        self.assertEqual([b[k]['plain'] for k in ('left','right')],[2,-1])
        self.assertEqual([b[k]['value'] for k in ('left','right')],[.25,.25])

    def test_section(self):
        geo=scene.geometry()
        self.assertEqual(geo['row'],17)
        for name,i,count,key in [('rough',58,37,'countA'),('hills',59,5,'countB')]:
            crossings=lab.shore(geo[name][17*73:18*73])
            self.assertEqual(crossings,geo[name+'Cuts'])
            for k in range(73):
                self.assertEqual(scene.pose(i,k)[key],sum(x<=k for x in crossings))
            self.assertEqual(scene.pose(60,0)[key],count)

    def test_pilot(self):
        poses=list(scene.testposes())
        self.assertEqual(poses,json.loads(json.dumps(poses,allow_nan=False)))
        for i in scene.VIEWS:
            ticks=[p['tick'] for p in poses if p['id']==i]
            self.assertEqual(ticks,sorted(set(ticks)))
            self.assertEqual((ticks[0],ticks[-1]),scene.span(i))
