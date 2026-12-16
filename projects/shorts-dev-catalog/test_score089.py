import unittest
import score089 as sc
from series import P, read
from farm089 import plants


class GreenhouseFilm(unittest.TestCase):
    def test_script_and_angles(self):
        lines=read(P/'drafts/089-pilot.json')['lines']
        self.assertEqual(sc.VIEWS,{c['id']:int(c['shot'][1:]) for c in lines if c['shot'][0]=='D'})
        self.assertEqual(len(set(sc.VIEWS.values())),50)
        for s in sc.testposes():
            for j,cam in enumerate((s['above'],s['below'])):
                for p in sc.markers(s,j):
                    x,y=sc.project(cam,p,j)
                    self.assertTrue(12<x<1068 and 8<y-j*540<532,(s['id'],j,p,x,y))

    def test_farm_sources(self):
        data=plants()
        self.assertEqual([(len(d['vertices'])//3,len(d['colors']))for d in data],[(1035,1865),(1212,1864),(218,410)])
        for d in data:
            self.assertGreater(len(set(d['colors'])),25)
            self.assertLess(max(d['indices']),len(d['vertices'])//3)

    def test_density_packing(self):
        codes=[sc.encode((x,y,z),90)for x in range(-12,13) for y in range(5) for z in range(-6,7)]
        self.assertEqual({c>>8 for c in codes},set(range(1625)))
        self.assertTrue(all(sc.encode(*sc.decode(c))==c for c in codes))
        for s in sc.testposes():
            for f in ('field','other'):
                self.assertEqual(len({c>>8 for c in s[f]}),len(s[f]))

    def end(self,i):
        return sc.pose(i,sc.TICKS[i])

    def test_door_and_costs(self):
        def contains(i,p):
            return sc.encode(p) in self.end(i)['field']
        for i in [10,11,59]:
            self.assertFalse(contains(i,sc.GOLD))
        self.assertTrue(contains(12,sc.GOLD))
        self.assertEqual(sc.PATH[7],sc.GOLD)
        self.assertEqual(sc.PATH[11],sc.BLUE)
        self.assertTrue(contains(61,sc.GOLD))
        self.assertFalse(contains(62,sc.BLUE))
        self.assertTrue(contains(63,sc.BLUE))
        self.assertFalse(contains(64,sc.BLUE))
        self.assertEqual([self.end(i)['cost'] for i in [61,63]],[14,22])

    def test_transmission(self):
        self.assertEqual([round(self.end(i)['light']) for i in (27,29,31,32)],[100,61,37,37])
        self.assertEqual([len(self.end(i)['field']) for i in (27,29,31)],[0,20,40])
        self.assertGreater(self.end(17)['light'],0)
        self.assertFalse(self.end(35)['smooth'])
        self.assertTrue(self.end(39)['smooth'])
        self.assertGreater(self.end(43)['phase'],self.end(41)['phase'])

    def test_capacity_and_vents(self):
        for i in [67,69,72]:
            s=self.end(i)
            self.assertEqual([len(s['field']),len(s['other']),s['hall'],s['aisle']],[240,240,6,10])
        full,slot,ball,back=[set(self.end(i)['field'])for i in (74,76,78,79)]
        self.assertIn(sc.encode((4,2,-1)),ball-slot)
        self.assertNotIn(sc.encode((0,2,-1)),slot|ball)
        self.assertEqual(full,back)
