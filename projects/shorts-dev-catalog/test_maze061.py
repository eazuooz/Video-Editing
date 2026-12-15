import unittest
from maze061 import dig, adjacent, hallway, pixel, STORY, OTHER


class MazeTest(unittest.TestCase):
    def test_no_jump_to_next_row(self):
        self.assertEqual(set(adjacent(2,3,3)), {1,5})
        self.assertEqual(set(adjacent(4,3,3)), {1,3,5,7})
        self.assertEqual(pixel(0),(1,1))
        self.assertEqual(hallway(1,4),(3,2))
        with self.assertRaises(ValueError):
            hallway(2,3)

    def test_backtracking_keeps_the_passages(self):
        stop, prev, branch, next_cell = STORY[5:9]
        self.assertEqual(stop.visited, (0,1,4,7,6,3))
        self.assertEqual([m.action for m in (stop,prev,branch,next_cell)], ['dig','back','back','dig'])
        self.assertEqual([m.trail[-1] for m in (prev,branch)], [6,7])
        self.assertFalse(stop.options or prev.options)
        self.assertEqual(branch.options, (8,))
        self.assertEqual(next_cell.passages[-1], (7,8))
        self.assertEqual(stop.passages, branch.passages)
        self.assertEqual(stop.visited, branch.visited)
        self.assertEqual(STORY[10].visited,(0,1,4,7,6,3,8,5,2))

    def test_no_cycles_and_connected(self):
        for w,h in ((1,1),(1,8),(8,1),(3,3),(7,4)):
            for seed in range(48):
                moves = list(dig(w,h,seed%(w*h),seed=seed))
                last = moves[-1]
                self.assertFalse(last.trail)
                self.assertEqual(last.action, 'done')
                self.assertEqual(len(moves),2*w*h)
                seen = {last.visited[0]}
                for a,b in last.passages:
                    self.assertIn(a,seen)
                    self.assertNotIn(b,seen)
                    self.assertIn(b,adjacent(a,w,h))
                    seen.add(b)
                self.assertEqual(len(last.passages),w*h-1)
                self.assertEqual(seen,set(range(w*h)))

    def test_different_choice_different_shape(self):
        self.assertEqual(STORY[1],OTHER[1])
        self.assertEqual(STORY[2].trail[-1],4)
        self.assertEqual(OTHER[2].trail[-1],2)
        self.assertNotEqual({hallway(*edge) for edge in STORY[-1].passages},
                            {hallway(*edge) for edge in OTHER[-1].passages})
        self.assertEqual(set(STORY[-1].visited),set(OTHER[-1].visited))

    def test_bad_replay(self):
        for params in [(0,4,0),(5,1,5),(2,2,-1)]:
            with self.assertRaises(ValueError):
                list(dig(*params))
        for moves in [(3,), (1,0), (1,3,2,0)]:
            with self.assertRaises(ValueError):
                list(dig(2,2,picks=moves))
