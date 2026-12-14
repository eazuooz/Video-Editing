import unittest
import score051 as s
from bakery051 import LOCK, SIDE_KEY, FINISH, room_tiles
from rooms051 import reachable, WEST, SOUTH


class ScoreTests(unittest.TestCase):
    def last(self, i):
        return s.pose(i,s.TICKS[i])

    def test_order(self):
        self.assertEqual(set(s.TICKS),set(range(1,52))-s.GAME)
        self.assertEqual([s.view(i) for i in s.ENDS],list(range(1,10)))
        with self.assertRaises(ValueError):
            s.pose(7, 0)
        with self.assertRaises(ValueError):
            s.pose(14, 43)

    def test_doors_and_path_are_separate(self):
        self.assertLess(self.last(11)['px'],4.5)
        self.assertEqual(self.last(12)['px'],7)
        self.assertFalse(reachable(self.last(15)['masks'])[1])
        self.assertEqual(len(self.last(15)['trail']),16)
        self.assertEqual(self.last(15)['px'],12)
        self.assertEqual(self.last(15)['py'],7)
        self.assertEqual([self.last(i)['progress'] for i in range(21,25)],[3,4,7,10])
        self.assertEqual(reachable(self.last(24)['masks'])[1],s.MAIN)

    def test_room_swap(self):
        self.assertFalse(self.last(27)['masks'][2]&SOUTH)
        self.assertEqual(self.last(28)['masks'][2],WEST|SOUTH)
        self.assertEqual(self.last(29)['crateX'],13.)
        self.assertTrue(all(s.pose(29,t)['crateY']==1 for t in range(61)))
        self.assertEqual(self.last(30)['py'],6)

    def test_branches_and_local_filter(self):
        self.assertEqual(self.last(32)['masks'],s.HOUSE['masks'])
        self.assertEqual(self.last(35)['socket'],5)
        self.assertEqual([self.last(i)['attempt'] for i in (37,38)], [0,1])
        self.assertEqual([self.last(i)['candidates'] for i in (38,39)], [7,3])
        self.assertTrue(self.last(40)['masks'][2]&WEST)

    def test_flood_and_delivery(self):
        self.assertEqual([len(self.last(i)['flood']) for i in (43,44,45)], [28,28,137])
        self.assertEqual(set(self.last(45)['flood']),{20*y+x for x,y in room_tiles(False)})
        self.assertFalse(self.last(47)['hasKey'])
        self.assertFalse(self.last(47)['gateOpen'])
        self.assertEqual([self.last(48)[v] for v in ('keyX','keyY')],list(SIDE_KEY))
        visited=set()
        valid=room_tiles(False)
        for i in (49,50):
            for t in range(s.span(i)[1]+1):
                a=s.pose(i,t)
                tile=(round(a['px']),round(a['py']))
                self.assertIn(tile,valid)
                visited.add(tile)
                if a['gateOpen'] or tile==LOCK:
                    self.assertTrue(a['hasKey'])
                    self.assertIn(SIDE_KEY,visited)
        self.assertIn(LOCK,visited)
        self.assertIn(FINISH,visited)
