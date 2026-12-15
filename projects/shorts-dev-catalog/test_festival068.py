import unittest
from festival068 import Roster, independent_coins, shuffled_slots
from festival068 import route, original, rank_of, lit


class FestivalTests(unittest.TestCase):
    def test_roster(self):
        roster = Roster(range(1,17))
        first = roster.snapshot()
        self.assertEqual(roster.remove(6),16)
        self.assertEqual(roster.slots[16],5)
        self.assertEqual(first,tuple(range(1,17)))
        roster.add(17)
        self.assertEqual(roster.slots[17],15)
        self.assertIsNone(roster.remove(17))
        for tag in tuple(roster.labels):
            roster.remove(tag)
            self.assertEqual(roster.slots,{n:i for i,n in enumerate(roster.labels)})
        self.assertEqual(roster.snapshot(),())

    def test_bad_roster(self):
        with self.assertRaises(ValueError):
            Roster(['A','A'])
        r=Roster([1])
        with self.assertRaises(ValueError):
            r.add(1)
        with self.assertRaises(KeyError):
            r.remove(2)
        self.assertEqual(r.snapshot(),(1,))

    def test_coins(self):
        self.assertEqual(sum(independent_coins(16,0)),9)
        self.assertEqual(sum(independent_coins(4096,0)),2037)

    def test_shuffle(self):
        for n in (16,4096):
            result, changes=shuffled_slots(n,0)
            v=list(range(n))
            for i,j in changes:
                self.assertTrue(0<=j<i<n)
                v[i],v[j]=v[j],v[i]
            self.assertEqual(v,result)
            self.assertEqual(len(set(v[:n//2])),n//2)

    def test_all_boards(self):
        for n in (16,4096):
            for stage in range(5):
                self.assertEqual(len({route(i,n)[stage] for i in range(n)}),n)
            for i in range(n):
                self.assertEqual(original(rank_of(i,n),n),i)
                self.assertNotEqual(lit(i,n),lit(i,n,True))
            for flip in (False,True):
                self.assertEqual(sum(lit(i,n,flip)for i in range(n)),n//2)

    def test_manual_example(self):
        self.assertEqual(route(4,16),[(1,0),(0,2),(2,0),(0,1),(1,3)])
        self.assertEqual(rank_of(4,16),7)
        self.assertTrue(lit(4,16))
        self.assertFalse(lit(3,16))

    def test_domain(self):
        for n in (15,18,4095):
            with self.assertRaises(ValueError):
                route(0,n)
        for f in (route,original):
            for k in (-1,16):
                with self.assertRaises(IndexError):
                    f(k,16)
        self.assertLess(len({rank_of(i,16)%14 for i in range(14)}),14)
