import unittest
from math import dist
from orchard085 import Site, plant, experiment, scatter


class Orchard(unittest.TestCase):
    def test_all_neighbours_and_counts(self):
        forest, arena = experiment()
        for sample, expected in [(forest,(59,117,2257,0,56)),(arena,(100,178,3108,21,63))]:
            self.assertEqual(tuple(sample[k] for k in ('total','events','audited','remaining'))+
                             (sample['random']['conflicts'],),expected)
            self.assertEqual(sample['spaced']['conflicts'],0)
            self.assertGreaterEqual(sample['spaced']['closest'][0],1)
            self.assertLess(sample['random']['closest'][0],1)

    def test_bounds(self):
        ring=Site(24,9)
        self.assertTrue(ring.contains((12,3)))
        self.assertFalse(ring.contains((12,3.01)))
        self.assertFalse(ring.contains((0,12)))
        self.assertFalse(ring.contains((12,24)))
        self.assertFalse(Site(9).contains((9,0)))
        self.assertTrue(Site(9).contains((0,0)))
        self.assertTrue(all(ring.contains(p) for p in scatter(ring,100,85)))

    def test_stopping_does_not_delete(self):
        points, events=plant(Site(.1),1,3)
        self.assertEqual(len(points),1)
        self.assertEqual(len(events),1)
        self.assertEqual(len(events[0]['calls']),30)
        self.assertIsNone(events[0]['added'])
        self.assertEqual(events[0]['active'],0)
        self.assertTrue(all(result=='outside' for p,result,near in events[0]['calls']))

    def test_prefix_and_radius(self):
        site=Site(9)
        points, events=plant(site,1,85)
        short, head=plant(site,1,85,limit=10)
        self.assertEqual(short,points[:10])
        self.assertEqual(head,events[:len(head)])
        for e in events:
            for p,status,_ in e['calls']:
                self.assertTrue(1<=dist(points[e['parent']],p)<2)
            self.assertEqual(e['calls'][-1][1]=='accept',e['added'] is not None)

    def test_invalid_inputs(self):
        for size,inner in [(0,0),(24,12),(10,-1),(float('inf'),0)]:
            with self.assertRaises(ValueError):
                Site(size,inner)
        for k in ({'gap':0},{'gap':float('nan')},{'tries':0},{'limit':-1},{'limit':True}):
            with self.assertRaises(ValueError):
                plant(Site(9),seed=85,**dict({'gap':1},**k))
