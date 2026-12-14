import unittest
from route047 import COURT, DETOUR, search, shared_arrows, pin, neighbours


class RouteTests(unittest.TestCase):
    def test_expansions_and_steps(self):
        for board, expected in [(COURT,(68,31,13)), (DETOUR,(76,60,15))]:
            expanded, baseline = search(board, False)
            guided, path = search(board, True)
            self.assertEqual(baseline, path)
            self.assertEqual((len(expanded), len(guided), len(path)-1), expected)
            self.assertTrue(all(v in set(neighbours(board, u)) for u, v in zip(path, path[1:])))
            self.assertEqual(guided[-1], (pin(board, "G"), expected[-1], 0))
            self.assertEqual(guided[0], ((1,3), 0, 9))

    def test_no_opening(self):
        for estimate in (False, True):
            self.assertEqual(search(("S#G",), estimate), ([((0,0),0,2 if estimate else 0)], []))
        self.assertEqual(shared_arrows(("S#G",)), ({(2,0):0}, {}))

    def test_same_answers_on_every_small_map(self):
        # 2**7 possible wall arrangements between opposite corners.
        for mask in range(128):
            tiles = "S" + "".join("#" if mask & (1<<i) else "." for i in range(7)) + "G"
            board = [tiles[i:i+3] for i in (0,3,6)]
            distance, arrows = shared_arrows(board)
            for use_goal in (True, False):
                visited, path = search(board, use_goal)
                self.assertEqual(len(visited), len({p for p,g,h in visited}))
                self.assertEqual(len(path)-1, distance.get((0,0), -1))
                for p,g,h in visited:
                    if p in distance:
                        self.assertLessEqual(h, distance[p])

    def test_shared_field(self):
        for board in (COURT, DETOUR):
            distance, arrows = shared_arrows(board)
            self.assertEqual(set(arrows),set(distance)-{pin(board,"G")})
            for u, v in arrows.items():
                self.assertIn(v, set(neighbours(board, u)))
                self.assertEqual(distance[v], distance[u]-1)

    def test_no_guaranteed_saving(self):
        for room in (("S...G",), ("S..", "...", "..G")):
            self.assertEqual(len(search(room, True)[0]), len(search(room, False)[0]))
