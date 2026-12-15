"""Visible path lengths, steering counterexamples and identity at both boundaries."""
import unittest
from flock076 import *

class DuckTests(unittest.TestCase):
    def test_all_cells_independent_costs(self):
        steps=field()
        self.assertEqual(set(steps),POND)
        for start in POND:
            best,_=astar(start,GOAL)
            shared=follow(start,steps)
            self.assertEqual(len(shared),len(best))
            self.assertEqual(steps[start],len(shared)-1)
            self.assertEqual(shared[-1],GOAL)
            self.assertTrue(all(dist(p,q)==1 for p,q in zip(shared,shared[1:])))
        self.assertEqual(steps[START],12)
        self.assertEqual(heuristic(START,GOAL),8)
        self.assertIn((2,4),follow(START,steps))

    def test_sealed_and_reopened_gate(self):
        closed=POND-{(2,4)}
        self.assertEqual(follow(START,field(GOAL,closed),closed),[])
        self.assertEqual(astar(START,GOAL,closed)[0],[])
        open_centre=closed|{(4,4)}
        self.assertEqual(field(GOAL,open_centre)[START],8)
        with self.assertRaises(ValueError):
            field((3,4))

    def test_only_nearby(self):
        points=[(j%6-3.3,j//6-1.4)for j in range(18)]
        seen=list(nearby(points,1.1))
        for k,(selected,cost) in enumerate(seen):
            self.assertEqual(selected,[i for i,q in enumerate(points) if i!=k and dist(points[k],q)<1.1])
            self.assertLessEqual(len(selected),cost)
        self.assertLess(sum(c for _,c in seen),18*17)
        self.assertEqual(list(nearby([(0,0),(2,0)],2))[0][0],[])
        with self.assertRaises(ValueError):
            list(nearby(points,0))

    def test_steering(self):
        self.assertEqual(list(nearby(FOCUS,2))[0][0],[1,2,3])
        outward,match,centre=steer(0,FOCUS,HEADINGS)
        self.assertAlmostEqual(outward[0],-.5)
        self.assertAlmostEqual(match[0],.6)
        self.assertAlmostEqual(match[1],-.2)
        self.assertAlmostEqual(centre[0],2.8/3)
        v=drift(0,FOCUS,HEADINGS)
        self.assertTrue(v[0]<0<v[1])
        self.assertGreater(dist(total([FOCUS[0],scaled(v,.25)]),FOCUS[1]),dist(FOCUS[0],FOCUS[1]))

    def test_alone_and_coincident(self):
        self.assertEqual(drift(0,[(0.,2.)],[(0.,1.)]),(0.,1.))
        neighbours_=[(1.,1.)]*2
        vel=[(0.,1.)]*2
        self.assertAlmostEqual(sum(steer(k,neighbours_,vel)[0][0] for k in range(2)),0.)
        self.assertGreater(steer(0,neighbours_,vel)[0][0],0.)

    def test_no_snap(self):
        run=handoff()
        self.assertEqual(run['approach'][-1],run['group'][0])
        self.assertEqual(run['station'],(4,6))
        self.assertEqual(run['group'][-1],run['move'][1][0])
        self.assertEqual(run['wait'],('flock',[],0))
        self.assertEqual(run['move'][1][-1],BERTHS[0])
        self.assertNotIn(BERTHS[1],run['move'][1])
        self.assertEqual(len(run['move'][1])-1,3)

    def test_not_eligible(self):
        self.assertEqual(assign(3,(4,5),{}),('flock',[],0))
        self.assertEqual(assign(3,(4,6),{1:BERTHS[0]},POND-{BERTHS[1]})[0],'flock')
        with self.assertRaises(ValueError):
            assign(3,(4,6),{3:BERTHS[1]})
        with self.assertRaises(ValueError):
            assign(3,(4,6),{1:BERTHS[1],2:BERTHS[1]})

    def test_curves(self):
        for lane in (-1,0,1):
            samples=[curve(lane,i/60)for i in range(61)]
            self.assertEqual(samples[-1],(4+3*lane,0))
            self.assertTrue(all(0<=p[0]<=8 for p in samples))
            self.assertTrue(all(b[1]>a[1]for a,b in zip(samples,samples[1:])))
        with self.assertRaises(ValueError):
            curve(1,1.1)
if __name__=='__main__':unittest.main()
