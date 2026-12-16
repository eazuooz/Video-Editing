import unittest
from itertools import combinations
from math import hypot
import score097 as m


class Stage(unittest.TestCase):
    def test_every_tick(self):
        self.assertEqual(set(range(1,82))-set(m.TICKS),{1,12,28,40,49,77})
        for i,last in m.TICKS.items():
            for t in range(last+1):
                s=m.pose(i,t)
                guests={p['id'] for p in s['people']}
                booked=[z['guest'] for z in s['slots'] if z['guest']>=0]
                self.assertEqual(len(guests),len(s['people']))
                self.assertTrue(guests.issuperset(booked))
                self.assertEqual(len(booked),len(set(booked)))
                for k,cam in enumerate([s['above'],s['below']]):
                    def margin(p):
                        x,y=m.project(cam,p,k)
                        return min(x,1080-x,y-540*k,540+540*k-y)
                    self.assertEqual(len(s['marks']),9)
                    self.assertGreater(min(map(margin,m.markers(s,k))),52)
                    for person in s['people']:
                        for h in (0,.05 if k else 1.96):
                            self.assertGreater(margin((person['x'],h,person['y'])),37)
                    for z in s['slots']:
                        self.assertGreater(margin((z['x'],1.423 if z['status']==3 else 0,z['z'])),26)

    def test_story(self):
        def end(i):
            return m.pose(i,m.TICKS[i])
        self.assertEqual(end(16)['slots'][0]['status'],0)
        self.assertEqual(end(17)['slots'][0]['status'],1)
        self.assertEqual(end(19)['slots'][0]['status'],2)
        self.assertEqual(end(26)['slots'][0]['guest'],-1)
        self.assertEqual(end(27)['slots'][0]['guest'],6)
        self.assertEqual(sum(z['status']==3 for z in end(32)['slots']),2)
        self.assertEqual([z['guest'] for z in end(39)['slots']],[4,2,0,1,3])
        for i,order in [(57,[0,2,1]),(61,[0,1,2]),(76,[1,0,2])]:
            self.assertEqual([z['guest']for z in end(i)['slots']],order)
        for s in (m.pose(55,0),m.pose(57,0)):
            self.assertEqual(s['people'][1]['x'],3)
            self.assertEqual(s['slots'][2]['x'],3)
            self.assertEqual(s['slots'][1]['guest'],2)
        self.assertEqual([z['guest'] for z in end(81)['slots']],list(range(6)))
