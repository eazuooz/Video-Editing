"""CPU-only contracts for the 124 pilot. No Unity process, pictures or capture artifacts."""
import json
import math
import unittest
from unittest.mock import patch

import guide124 as guide
import pilot124 as driver
import score124 as score


def synthetic(serial,s):
    """Construct ideal analytic telemetry to test the reader, never a visual approval."""
    want=score.expected(s)
    x,_,tx,_,d,_=want['metrics']
    areas=[0]*48
    areas[1:5]=[6200,2400,900,450]
    areas[0]=1080**2-sum(areas)
    row=dict(serial=serial,id=s['id'],tick=s['tick'],view=s['view'],trial=s['trial'],
             result=want,angles=want.pop('angles'),area=areas,
             oblique=[*score.oblique(x,0,0),*score.oblique(tx,3,-.06)],
             lamps=[10+2*k+int(on) for k,on in enumerate(want['lamps'])],
             columns=driver.columns(s),meters=[])
    pair=s['view']==16
    for j in range(1+int(pair)):
        k=score.lens(s,j)[2]
        pred=[*score.project(s,j,x,0),3*k,*score.project(s,j,tx,3),2*k]
        tr=driver.expected_track(s,j)
        counts=[round(math.pi*9*k*k),round(math.pi*4*k*k),round(driver.intersection(d)*k*k),
                *map(round,driver.swept_areas(tr,tx,k))]
        span=want['visible'] if pair and not j else want['contact']
        meter=dict(predicted=pred,observed=pred.copy(),trace=tr,counts=counts)
        meter['pass']=0<=span[0]<=s['timeMilli']/1000
        row['meters'].append(meter)
    return row


class Pilot124(unittest.TestCase):
    def test_guarded_check_is_read_only(self):
        with patch.object(driver.subprocess,'Popen',side_effect=AssertionError), \
             patch.object(driver,'write_once',side_effect=AssertionError), \
             patch.object(driver,'reserve',side_effect=AssertionError):
            key,cfg,settings,data=driver.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],263)
        self.assertEqual(cfg['score'],driver.digest(data))
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),set(driver.staged))
        self.assertEqual([json.loads(line) for line in data.splitlines()],list(score.pilot()))
        prop,palette=settings.decode().splitlines()
        self.assertTrue(prop.endswith('EA03_Prop_Blacksmith_Anvil_01a.fbx'))
        self.assertTrue(palette.endswith('EA02_LPNP-Slavika_Colorsheet_v1.png'))

    def test_selected_clocks(self):
        rows=list(score.pilot())
        ids=[(s['id'],s['tick']) for s in rows]
        self.assertEqual(ids,sorted(set(ids)))
        self.assertEqual(set(i for i,_ in ids),set(range(4,28))|set(range(30,61)))
        self.assertEqual(set(q['view'] for q in rows),set(range(1,18)))
        self.assertEqual(len(set(score.KEYS)),30)
        self.assertLessEqual(set(score.KEYS),set(ids))
        samples={s['timeMilli']//1000 for s in rows if s['view'] in (3,4)}
        self.assertLessEqual(set(range(19)),samples)
        for params in [(28,0),(30,61),(True,1),(60,0,0)]:
            with self.assertRaises(ValueError):
                score.pose(*params)

    def test_lamps_and_time_switch(self):
        for i,t,states in ((16,30,[True,False,True]),(19,60,[True,False,False]),
                           (18,60,[True,True,True]),(37,30,[True,True,False]),
                           (44,60,[False,True,False]),(48,60,[False,True,True]),
                           (56,60,[True,False,False])):
            self.assertEqual(score.expected(score.pose(i,t))['lamps'],states,(i,t))
        slow=score.expected(score.pose(24,60))
        self.assertEqual(slow['masks'][:2],[255<<11,63<<12])
        self.assertEqual(slow['contact'],[12,18,0])
        self.assertEqual(slow['passCount'],1)
        self.assertEqual(score.pose(30,60)['speed'],1)
        self.assertEqual(score.pose(31,0)['speed'],16)

    def test_in_between_and_late(self):
        fast=score.expected(score.pose(39,60))
        self.assertEqual(fast['contact'],[14.25,14.75,1])
        self.assertEqual(fast['masks'],[0,0,1<<14])
        self.assertEqual(fast['thin'],[-1,-1,0])
        self.assertEqual(fast['metrics'],[0,0,0,3,3,-2])
        for tick,valid in [(30,False),(45,True),(60,True)]:
            shot=score.pose(55,tick)
            row=synthetic(0,shot)
            left,right=row['meters']
            self.assertEqual(left['pass'],valid)
            self.assertFalse(right['pass'])
            self.assertEqual(right['trace'],[-2.5,3.5,3,1])
            self.assertEqual(right['counts'][4],0)
            self.assertEqual(row['result']['visible'][0],18.5)

    def test_controlled_trials(self):
        passes=[q for q in score.pilot() if q['id']==50]
        for j in range(10):
            trial=[q for q in passes if q['trial']==j]
            self.assertEqual({q['xMilli'] for q in trial},{-8000+1600*j})
            self.assertEqual({q['speed'] for q in trial},{16})
            times=[q['timeMilli'] for q in trial]
            self.assertEqual(times,sorted(set(times)))
            self.assertEqual((times[0],times[-1]),(14000,15000))
        self.assertEqual(driver.columns(passes[-1]),[1,1,1,0,0,0,0,0,1,1]+[0]*10+[1]*10)

    def test_phone_geometry_and_labels(self):
        for n,q in enumerate(score.pilot()):
            row=synthetic(n,q)
            driver.check_trace(n,q,row)
            for phrase in guide.explanation(q,row):
                self.assertLessEqual(guide.font(35).getlength(phrase),1028,phrase)
            for j,m in enumerate(row['meters']):
                edge=540 if q['view']==16 else 1080
                for x,y,r in (m['predicted'][:3],m['predicted'][3:]):
                    self.assertGreaterEqual(min(x-j*edge,(j+1)*edge-x,y-403,730-y),r)
                    self.assertGreater(2*r*375/1080,18)
                if q['view']==13:
                    _,hy,_,_,ty,tr=m['predicted']
                    self.assertGreater((hy-ty-tr)*375/1080,11)
        a,b=driver.swept_areas([-8,8,3,1],0,1)
        self.assertAlmostEqual(a,math.pi*9+96)
        self.assertAlmostEqual(b,math.pi*2,places=3)

    def test_rejects_bad_measurements(self):
        for i,path,wrong in ((48,('serial',),1),(48,('area',1),0),(48,('angles',1),29),
                             (48,('lamps',0),11),(48,('result','contact',0),14),
                             (48,('meters',0,'observed',2),99),(48,('oblique',0),math.nan),
                             (48,('meters',0,'counts',4),0),(52,('columns',9),0),
                             (56,('meters',1,'trace',1),4),(56,('meters',1,'pass'),True)):
            s=score.pose(i,60)
            row=synthetic(0,s)
            node=row
            for k in path[:-1]:
                node=node[k]
            node[path[-1]]=wrong
            with self.assertRaises(ValueError,msg=str(path)):
                driver.check_trace(0,s,row)

    def test_anvil_import(self):
        text=('mesh,lods,vertices,triangles,width,depth\n'
              'EA03_Prop_Blacksmith_Anvil_01a_LOD0,3,326,425,.785,1.307')
        self.assertEqual(driver.geometry(text)['lods'],'3')
        for wrong in (text.replace('LOD0','LOD2'),text.replace('.785','1.307')):
            with self.assertRaises(ValueError):
                driver.geometry(wrong)


if __name__=='__main__':
    unittest.main()
