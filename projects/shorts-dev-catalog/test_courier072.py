import unittest
import courier072 as m
from fractions import Fraction
from itertools import product

class MountainCourierTests(unittest.TestCase):
    def test_reset_replays_the_same_route(self):
        for separate in (True,False):
            first=m.journey(7,[1,0,1,0],separate)
            m.journey(47,[1]*4,separate)
            self.assertEqual(first,m.journey(7,[1,0,1,0],separate))

    def test_one_shared_draw_shifts_first_turn(self):
        self.assertEqual(m.journey(7,[0]*4,False)[0],[1,1,0,0,1])
        self.assertEqual(m.journey(7,[1,0,0,0],False)[0],[1,0,0,1,0])

    def test_card_draws_leave_separate_map_alone(self):
        for seed in range(32):
            normal=m.journey(seed,[0]*4,True)[0]
            self.assertEqual(normal,m.journey(seed,[1,3,8,2],True)[0])
        self.assertEqual(m.journey(7,[1,0,0,0],True)[1][0],[9])
        self.assertEqual(m.journey(7,[1,0,0,0],True,trace=True)[0],([54],20))
        self.assertEqual(m.journey(7,[1,0,0,0],False,trace=True)[0],([20],9))

    def test_distant_dead_end_is_caught(self):
        bad,good=m.choose_map(664)
        self.assertEqual(bad[1],good[1])
        self.assertEqual(bad[1],(0,2))
        self.assertNotIn((1,0),m.reachable(bad))
        self.assertIn((1,2),m.reachable(bad))
        self.assertFalse(m.map_ok(bad))
        self.assertTrue(m.map_ok(good))

    def test_complete_search_matches_backward_check(self):
        for seed in range(200):
            levels=next(m.crossings(seed))
            routes=[p for p in product(*levels) if all(abs(a-b)<=1 for a,b in zip(p,p[1:]))]
            self.assertEqual(m.map_ok(levels),len(levels[1])==2 and {p[1] for p in routes}==set(levels[1]))

    def test_no_silent_acceptance_on_exhaustion(self):
        with self.assertRaises(ValueError):m.choose_map(664,1)
        with self.assertRaises(ValueError):m.reachable(((1,),))
        with self.assertRaises(ValueError):m.trace(1,limit=2)

    def test_count_hands_and_slots_separately(self):
        self.assertEqual(m.trial_counts(7,10000),(2995,2719))
        self.assertEqual(m.trial_counts(7,0),(0,0))
        slots=list(product(range(10),repeat=3))
        self.assertEqual(sum(0 in h for h in slots),271)
        self.assertEqual(m.chance(),Fraction(271,1000))

    def test_two_bonuses_interact(self):
        a,b,c,d=(m.load(cart,stamp)[2] for cart,stamp in product([0,1],repeat=2))
        self.assertEqual([a,b,c,d],[4,6,8,12])
        self.assertEqual((d-a)-((b-a)+(c-a)),2)

    def test_productive_cycle_and_correction(self):
        moves,start,gain=m.trace(1)
        self.assertEqual(([s.fuel for s in moves],start,gain),([1,0,1],0,1))
        self.assertEqual((moves[0].card,moves[2].card),('ride','ride'))
        fixed,start,gain=m.trace(0)
        self.assertEqual(([s.fuel for s in fixed],start,gain),([1,0,0],None,0))
        self.assertIsNone(m.play(fixed[-1],0))

    def test_synthetic_skill_mixture(self):
        for wins,n,other,matches in m.rates():
            self.assertEqual(Fraction(wins,n),Fraction(other,matches))
        self.assertEqual(tuple(map(sum,zip(*m.rates()))),(74,100,26,100))

    def test_new_trip_only_keeps_unlock(self):
        new=m.next_run(True)
        self.assertIn('stamp',new['available'])
        self.assertNotIn('stamp',m.next_run(False)['available'])
        self.assertEqual((new['position'],new['hand']),(0,()))
