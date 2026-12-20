"""Offline checks for the harbour reading and the hash-bound pilot."""
import unittest
from unittest.mock import patch

import checks127 as checks
import depot127
import pilot127
import score127 as score


class Harbour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=depot127.report()

    def sample(self,id,tick):
        p=score.pose(id,tick)
        values=self.source
        clock,view=p['clock'],p['view']
        fleet=1 if view==16 else 1000
        lights=0
        if view in (1,18,22):
            lights=len(range(clock%6,1000,6))
        if view in (16,17) and clock==0:
            lights=fleet
        area=[0]*16
        area[2:7]=[800,50,10000,20000,lights*12]
        area[1]=1024*780-sum(area)
        pixels=area.copy()
        pixels[1]+=1080**2-sum(pixels)
        r=dict(pose=p,frame=0,orientation=-1,seconds=clock/60,cx=40,cz=25,span=90,
               elevation=90,pixels=pixels,safe=area,boats=fleet,ships=fleet,lit=lights,lights=lights,
               dock=True,candidates=35,hits=12,allTests=999000,localTests=31712,
               equalLists=1000,accepted=11354,packedTests=999000,
               bars=checks.bars(view,clock,values),
               yellowStop=int(clock>=6),tealStop=int(clock>=1))
        return p,r

    def test_masks_and_graphs(self):
        for p in score.poses():
            a,r=self.sample(p['id'],p['tick'])
            self.assertFalse(checks.assess(a,0,r,self.source)[1])
        self.assertEqual(self.sample(59,60)[1]['bars'],[1000,0,0,0,0,0,167,167,167,167,166,166])
        self.assertEqual(self.sample(54,0)[1]['bars'],[0]*6+[167]+[0]*5)

    def test_invisible_lamps_do_not_pass(self):
        p,r=self.sample(51,30)
        r['safe'][1]+=r['safe'][6]
        r['safe'][6]=0
        r['pixels'][1]+=r['pixels'][6]
        r['pixels'][6]=0
        self.assertIn('visible decision lamps',str(checks.assess(p,0,r,self.source)[1]))

    def test_mismatch(self):
        for i,k,x in [(5,'dock',False),(35,'hits',11),(36,'equalLists',999),
                      (38,'localTests',11354),(44,'packedTests',1000000),(51,'lit',0),
                      (55,'bars',[0]*12),(62,'tealStop',0),(62,'yellowStop',1),(65,'yellowStop',0)]:
            p,r=self.sample(i,60)
            r[k]=x
            self.assertTrue(checks.assess(p,0,r,self.source)[1],k)

    def test_corrupt_pose_and_mask(self):
        for key,val in [('orientation',0),('span',float('nan')),('frame',1),
                        ('pixels',[0]*16),('safe',[0]*16),('pose',score.pose(3,0))]:
            p,r=self.sample(4,60)
            r[key]=val
            with self.assertRaises(ValueError):
                checks.assess(p,0,r,self.source)

    def test_no_static_story(self):
        rows=score.poses()
        ids={(v['id'],v['tick']):i for i,v in enumerate(rows)}
        hashes={f'{i:05}.png':str(i) for i in range(len(rows))}
        trace=[dict(orientation=1)]*len(rows)
        flags=[]
        checks.comparisons(ids,trace,hashes,flags)
        self.assertFalse(flags)
        hashes[f'{ids[67,60]:05}.png']=hashes[f'{ids[66,0]:05}.png']
        checks.comparisons(ids,trace,hashes,flags)
        self.assertEqual(len(flags),1)
        self.assertIn('sailing away',str(flags))

    def test_changed_inputs(self):
        with patch.object(pilot127,'MODEL','bad'):
            with self.assertRaises(AssertionError):
                pilot127.prepare()
        with patch.object(pilot127,'excluded',return_value={127}):
            with self.assertRaises(AssertionError):
                pilot127.prepare()
