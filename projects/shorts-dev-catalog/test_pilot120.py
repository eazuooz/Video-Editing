"""Pure CPU tests of the 120 storyboard and native trace reader. No rendering."""
import math
import unittest
from unittest.mock import patch

import checks120 as qa
import guide120
import pilot120
import score120 as s
import tokens120


def parts(i,t,k,j=0):
    return [p for p in s.scene(i,t,j)['items'] if p['kind']==k]


def xyz(x,y,z):
    return dict(x=x,y=y,z=z)


class TokenStudy(unittest.TestCase):
    def test_inputs_and_coverage(self):
        with patch.object(pilot120.subprocess,'Popen',side_effect=AssertionError('No engine')):
            key,cfg,settings,data = pilot120.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual(cfg['count'],232)
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(len(settings.splitlines()),1)
        rows = list(s.pilot())
        self.assertEqual(sorted(set(rows)),rows)
        self.assertEqual(set(i for i,t in rows),set(range(4,69))-{26,27})
        self.assertEqual(data.count(b'\n'),2*len(rows))
        self.assertEqual(len(set(guide120.KEYS)),24)
        spec = pilot120.read(pilot120.plan)
        for j,d in enumerate(spec['experiments'],1):
            self.assertEqual(d['cues'],[i for i,v in s.VIEWS.items() if v==j])
        for i,t in rows:
            if s.VIEWS[i] not in (5,6):
                self.assertEqual(s.scene(i,t,0)['items'],s.scene(i,t,1)['items'])
        with self.assertRaises(ValueError):
            s.scene(27,0,0)

    def test_single_inventory(self):
        for i in (4,5,6,7,8,9,10,11,12,28,29,30,31,32,33,34):
            for t in range(61):
                scene = s.scene(i,t,0)
                a = qa.describe(scene)
                pieces = [o for o in scene['items'] if o['kind']=='token']
                self.assertEqual(sorted(o['n'] for o in pieces),list(range(1,8)))
                self.assertLessEqual(sum(o['group']==2 for o in pieces),1)
                if i==34:
                    self.assertEqual(t==0,len(a['outside'])==7)
        self.assertNotEqual([o['n'] for o in parts(7,0,'token')],[o['n'] for o in parts(10,0,'token')])
        for i in (7,10):
            self.assertEqual(len(qa.describe(s.scene(i,0,1))['inside']),7)
            self.assertEqual(qa.describe(s.scene(i,60,1))['outside'],[3])
        self.assertEqual(qa.describe(s.scene(32,60,0))['inside'],[1])
        scene = s.scene(31,60,0)
        next(o for o in scene['items'] if o['kind']=='token')['n']=2
        with self.assertRaises(ValueError):
            qa.describe(scene)

    def test_conditional_misses(self):
        a = qa.describe(s.scene(15,60,0))
        self.assertEqual(a['misses'],[1,10])
        nums = parts(15,60,'token')
        self.assertEqual([p['n'] for p in nums],list(range(1,8))*2)
        self.assertEqual(sum(p['n']==1 for p in parts(15,60,'miss')),0)

    def test_drought_window(self):
        sample = s.example()
        self.assertEqual(len(sample),1000)
        self.assertTrue(all(k in s.ALL for k in sample))
        self.assertEqual(sample[458],sample[490])
        self.assertEqual(sample[458],1)
        self.assertNotIn(1,sample[459:490])
        self.assertEqual([p['n'] for p in parts(20,60,'bar')],[10,10,10,1])
        self.assertEqual(s.start(25,0),0)
        self.assertEqual(s.start(25,1),969)
        for t in range(61):
            a,b = (qa.describe(s.scene(25,t,j)) for j in (0,1))
            self.assertEqual((a['first'],a['last'],a['ones']),(b['first'],b['last'],b['ones']))
            self.assertEqual(a['last']-a['first'],30)
        scene = s.scene(25,30,1)
        last = scene['items'][-1]
        last['n'] += 1
        with self.assertRaises(ValueError):
            qa.describe(scene)
        self.assertEqual(round(float(tokens120.drought(1000,31))*100,2),70.43)

    def test_two_bags(self):
        adjacent = qa.describe(s.scene(40,60,0))
        self.assertEqual(adjacent['gap'],0)
        self.assertEqual(adjacent['order'][6:9],[1,1,7])
        self.assertEqual(adjacent['order'][4:11].count(1),2)
        for i in (43,44,45,46,47,66,67,68):
            for t in range(61):
                a = qa.describe(s.scene(i,t,0))
                self.assertEqual(a['gap'],12)
                if i in (46,47,68):
                    self.assertEqual(a['counted'],12)
        self.assertNotEqual(qa.describe(s.scene(47,0,0))['order'],qa.describe(s.scene(47,30,0))['order'])

    def test_reset_and_areas(self):
        for i,t,p in [(51,0,10),(52,60,19),(53,60,28),(54,23,28),(54,24,10),(56,60,10)]:
            self.assertEqual(len(parts(i,t,'cell')) if i<55 else
                             sum(o['group']==0 for o in parts(i,t,'cell')),p)
        self.assertEqual(len(parts(54,60,'success')),1)
        a = s.scene(65,60,0)
        self.assertEqual(len(parts(65,60,'query')),4)
        self.assertEqual(len(parts(65,60,'success')),2)
        left,right = qa.describe(a)['percent']
        self.assertAlmostEqual(left,6.9922357,places=6)
        self.assertEqual(right,1.)
        next(o for o in a['items'] if o['kind']=='area')['d']*=2
        with self.assertRaises(ValueError):
            qa.describe(a)

    def test_dual_camera_measurement(self):
        # A synthetic geometric trace exercises only the measurement contract.
        for panel,angle in enumerate((48,87)):
            scene = s.scene(65,60,panel)
            draws = []
            for p in scene['items']:
                x,y,z = qa.vec(p)
                px,py = qa.project(panel,(x,y,z))
                draws.append(dict(p,centre=xyz(x,y,z),triangles=4,px=px,py=py,
                                  low=xyz(x-p['w']/2,y,z-p['d']/2),high=xyz(x+p['w']/2,y,z+p['d']/2),
                                  area=p['w']*p['d']))
            theta = math.radians(angle)
            lens = dict(frame=12,id=65,panel=panel,tick=60,view=16,draws=draws,width=8.8,
                        centre=xyz(0,.217,0),right=xyz(1,0,0),up=xyz(0,math.cos(theta),math.sin(theta)))
            checked = qa.measure(12,scene,lens)
            self.assertAlmostEqual(checked['measuredPercent'][1],1,places=4)
            bad = next(d for d in draws if d['kind']=='area')
            for key in ('px','area','n'):
                bad[key]+=1
                with self.assertRaises(ValueError):
                    qa.measure(12,scene,lens)
                bad[key]-=1


if __name__=='__main__':
    unittest.main()
