import unittest
from itertools import combinations
from crowd097 import *


class StoryTest(unittest.TestCase):
    def test_fire(self):
        for wall in (True,False):
            for i in range(31):
                people,slots=fire(6,i/30,wall=wall)
                self.assertEqual(len(people),4 if wall else 6)
                self.assertEqual([s['status'] for s in slots],
                  [CLOSED if wall and s['z']>1 else TAKEN if i==30 else HELD for s in slots])
                self.assertTrue(all(math.hypot(p['x'],p['y'])>=2.399 for p in people))
                self.assertTrue(all(p['blend']>0 for p in people) if 0<i<30 else all(p['blend']==0 for p in people))
    def test_queue(self):
        self.assertTrue(all(s['guest']<6 for s in fire(7,1)[1]))
        for i in range(101):
            people,slots=fire(7,1,depart=i/100)
            self.assertEqual(len(people),7)
            self.assertEqual((slots[0]['guest'],slots[0]['status']),
                             (-1,EMPTY) if i<46 else (6,HELD if i<100 else TAKEN))
            self.assertGreater(min(math.hypot(a['x']-b['x'],a['y']-b['y'])
                for a,b in combinations(people,2)),.72)
    def test_bench(self):
        for n in range(1,6):
            expected=[2,3,1,4,0][:n]
            for i in range(31):
                people,slots=table(n,i/30)
                self.assertEqual([next(j for j,s in enumerate(slots) if s['guest']==k)
                    for k in range(n)],expected)
        for gap in (1.20,2.15):
            people,_=formation(1,gap)
            self.assertAlmostEqual(people[4]['x']-people[0]['x'],4*gap)
    def test_routes(self):
        for m,q in COSTS.items():
            for count in range(4):
                visitors,places=routes(m,0,count)
                self.assertEqual(sum(s['status']==HELD for s in places),count)
            guests,places=routes(m,1)
            for i,g in enumerate(guests):
                x,z=FINISH[q['seats'][i]]
                self.assertAlmostEqual(g['x'],x)
                self.assertAlmostEqual(g['y'],z)
                self.assertAlmostEqual(g['phase']*1.38,q['legs'][i])
                self.assertEqual(g['blend'],0)

    def test_same_destination(self):
        a,_=same_mark(0)
        b,s=same_mark(1)
        self.assertEqual(len(s),1)
        self.assertEqual(len(a),3)
        self.assertGreater(b[2]['x'],.65)
        self.assertLess(b[2]['x'],a[2]['x']*.25)
        people,goals=table(2,0)
        x=people[1]['x']
        self.assertLess(abs(x-goals[2]['x']),abs(x-goals[3]['x']))
        self.assertEqual([g['guest'] for g in goals],[-1,-1,0,1,-1])
