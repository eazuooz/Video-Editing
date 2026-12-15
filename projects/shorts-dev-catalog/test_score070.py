"""Proofs for the visible counterexamples and their cue boundaries."""
from math import hypot, floor, isclose, radians, sin, cos
import unittest
import score070 as s
from balls070 import Disc, address, touch, lit, reference, nearby, candidates


def end(i):
    return s.pose(i,s.TICKS[i])


def ball(row,n):
    x,_,z,r,_,_=row['balls'][n*6:n*6+6]
    return Disc(x,z,r)


def projected(row):
    values=row['balls']
    pitch=radians(row['pitch'])
    for k in range(0,len(values),6):
        x,y,z,r,_,_=values[k:k+6]
        px=540+row['scale']*(x-row['targetX'])
        py=462-row['scale']*((z-row['targetZ'])*sin(pitch)+(y-row['targetY'])*cos(pitch))
        yield px,py,r*row['scale']


class Study(unittest.TestCase):
    def test_layout(self):
        self.assertEqual(len(s.VIEWS),68)
        self.assertEqual(set(s.VIEWS.values()),set(range(1,15)))
        self.assertEqual(len(end(7)['lines']),30)
        self.assertEqual(len(end(8)['balls']),256*6)
        self.assertEqual(end(8)['balls'],end(9)['balls'])

    def test_robot(self):
        for i in (13,14,15):
            q=end(i)
            d=Disc(*q['robot'][:3])
            self.assertEqual(sum(touch(d,ball(q,k)) for k in range(5)),1)
        self.assertAlmostEqual(end(14)['distance'],.13)
        self.assertAlmostEqual(end(15)['distance'],0)
        self.assertEqual(end(15)['balls'],end(16)['balls'])

    def test_corner(self):
        q=end(24)
        a,b=ball(q,0),ball(q,1)
        self.assertTrue(touch(a,b))
        self.assertEqual([address(d,s.W) for d in [a,b]],[(-1,-1),(0,0)])
        self.assertEqual(q['reach'],0)
        self.assertEqual(end(25)['reach'],1)

    def test_two_cells(self):
        for i in (30,31,32,33,34):
            a,b=ball(end(i),0),ball(end(i),1)
            self.assertEqual(address(b,.5)[0]-address(a,.5)[0],2)
            self.assertEqual(touch(a,b),i>=32)
        self.assertEqual(end(33)['reach'],1)
        self.assertEqual(end(34)['reach'],2)

    def test_list(self):
        self.assertEqual(address(ball(end(36),0),.5),(-2,0))
        self.assertEqual(address(ball(end(37),0),.5),address(ball(end(37),1),.5))
        self.assertEqual([end(i)['distance'] for i in range(43,46)],[.78,.5,.4])

    def test_area(self):
        for i in (49,50,52,55,56):
            r=end(i)
            x,z=r['robot'][:2]
            for k in range(len(r['balls'])//6):
                d=ball(r,k)
                self.assertEqual(r['balls'][6*k+4]==s.HIT,lit(d.x-x,d.z-z,r['ring'],r['shape']))
        self.assertEqual(end(49)['balls'][4],s.HIT)
        self.assertEqual(end(52)['balls'][4],s.MISS)
        self.assertEqual(end(55)['balls'][16],s.HIT)
        self.assertEqual(end(55)['balls'][22],s.BASE)
        self.assertEqual(s.pose(56,30)['balls'][22],s.MISS)

    def test_motion(self):
        for i,x in zip([60,61,62],[1.,1.5,1.75]):
            self.assertAlmostEqual(end(i)['distance'],x)
            self.assertAlmostEqual(end(i)['speed'],end(i-1)['speed']/2)
        self.assertAlmostEqual(ball(end(66),0).x-ball(end(65),0).x,-.05)
        self.assertAlmostEqual(ball(end(66),1).x-ball(end(65),1).x,.05)
        self.assertEqual(end(66)['distance'],0)

    def test_counterexample(self):
        for i,n,hits in [(69,676,242),(73,676,242),(74,32640,32640),(76,32640,32640)]:
            row=end(i)
            items=[ball(row,k)for k in range(256)]
            self.assertEqual(len(list(candidates(items,.5))),n)
            allhits=reference(items)
            self.assertEqual(len(allhits),hits)
            self.assertEqual(allhits,nearby(items,.5))

    def test_height(self):
        for i in (77,78,79,80):
            for tick in range(s.TICKS[i]+1):
                r=s.pose(i,tick)
                self.assertEqual(ball(r,1),ball(r,2))
                self.assertGreaterEqual(r['distance'],.5-1e-8)
        self.assertTrue(end(78)['distance']>end(79)['distance']>end(80)['distance'])

    def test_no_clipped_ball(self):
        for row in s.testposes():
            for x,y,r in projected(row):
                self.assertTrue(8+r<x<1072-r and 88+r<y<839-r,(row['id'],row['tick'],x,y,r))


if __name__=='__main__':unittest.main()
