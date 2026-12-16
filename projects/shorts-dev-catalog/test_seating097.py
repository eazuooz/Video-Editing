import itertools
import math
import random
import unittest
import seating097 as m


class BookingTest(unittest.TestCase):
    def test_one_guest_one_claim(self):
        seats=m.Seats(m.ring())
        self.assertEqual(seats.claim('A',(3,0)),0)
        self.assertEqual(seats.claim('A',(-3,0)),0)
        self.assertNotEqual(seats.claim('B',(3,0)),0)
        self.assertFalse(seats.occupied)
        seats.arrive('B')
        self.assertEqual(seats.occupied,{'B'})
        self.assertIsNone(seats.release('C'))
        self.assertEqual(seats.close(0),'A')
        with self.assertRaises(ValueError):
            seats.arrive('A')
        self.assertNotEqual(seats.claim('A',(3,0)),0)

    def test_full_then_reassign(self):
        seats=m.Seats(m.bench(5))
        for i in range(5):
            seats.claim(i,(0,0))
            seats.arrive(i)
        self.assertIsNone(seats.claim(5,(0,0)))
        seats.release(0)
        self.assertEqual(seats.claim(5,(0,0)),2)
        self.assertNotIn(0,seats.occupied)
        self.assertEqual(len(set(seats.holders.values())),5)

    def test_wall_and_spacing(self):
        points=m.ring()
        seats=m.Seats(points)
        for i,p in enumerate(points):
            self.assertAlmostEqual(math.dist(points[i-1],p),2.4)
            if p[1]>1:
                seats.close(i)
        self.assertEqual(seats.blocked,{1,2})
        for k in range(6):
            seats.claim(k,(3,3))
        self.assertEqual(len(seats.holders),4)
        self.assertEqual(m.bench(3,2),[(-2,1),(0,1),(2,1)])


class AssignmentTest(unittest.TestCase):
    def test_example(self):
        data=m.compare(m.STARTS,m.FINISH,[1,2,0])
        self.assertEqual([d['seats'] for d in data.values()],[[0,2,1],[0,1,2],[1,0,2]])
        self.assertEqual([round(d['total'],2) for d in data.values()],[16.86,15.24,14.28])

    def test_cost_matches_enumeration(self):
        rnd=random.Random(97)
        for n in range(1,7):
            for k in (n,n+1):
                for _ in range(6):
                    weights=[[rnd.randrange(10) for _ in range(k)]for _ in range(n)]
                    got=m.assign(weights)
                    self.assertEqual(len(set(got)),n)
                    def score(order):
                        return sum(weights[i][j]for i,j in enumerate(order))
                    self.assertEqual(score(got),min(map(score,itertools.permutations(range(k),n))))

    def test_errors(self):
        self.assertEqual(m.assign([]),[])
        for matrix in ([[1],[2]],[[1,2],[1]],[[float('nan')]]):
            with self.assertRaises(ValueError):
                m.assign(matrix)
        with self.assertRaises(ValueError):
            m.compare(m.STARTS,m.FINISH,[1,1,2])
