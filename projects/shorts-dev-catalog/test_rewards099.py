import unittest
from rewards099 import *
from collections import Counter

class Rewards(unittest.TestCase):
    def test_all_bins(self):
        for i in range(4):
            for water in (False,True):
                w=fish_weights(i,open_water=water)
                counts=Counter(draw(w,x) for x in range(1,sum(w)+1))
                self.assertEqual(tuple(counts[k] for k in KINDS),w)
                self.assertEqual(sum(rates(w).values()),1)
                if not water:self.assertEqual(counts['treasure'],0)

    def test_boundaries(self):
        self.assertEqual([draw(BASE,t) for t in (1,62,85,86,95,96,100)],
                         ['fish','fish','fish','junk','junk','treasure','treasure'])
        self.assertEqual(draw((0,0,3),1),'treasure')
        self.assertEqual(draw((85,0,5),86),'treasure')
        for invalid in (0,-2,101,True,.4):
            with self.assertRaises(ValueError):draw(BASE,invalid)
        for invalid in ((1,0,-1),(0,0,0),(0,4,1.1),(1,1)):
            with self.assertRaises(ValueError):rates(invalid)

    def test_changing_denominator(self):
        e=examples()
        self.assertEqual(e['totals'],[100,99,98,97])
        self.assertEqual(e['weights'],[(85,10,5),(84,8,7),(83,6,9),(82,4,11)])
        self.assertEqual(rates(e['weights'][3])['treasure'],Fraction(11,97))
        self.assertEqual(rates(e['minusJunk'])['treasure'],Fraction(1,18))
        self.assertEqual(tuple(w+q*5 for w,q in zip(BASE,QUALITY)),e['extrapolated'])
        self.assertEqual(rates(e['extrapolated'])['treasure'],Fraction(3,19))

    def test_no_normal_level_five(self):
        for bad in (-1,4,5,3.,True):
            for fn in (diamond_count,fish_weights):
                with self.assertRaises(ValueError):fn(bad)

    def test_quantity(self):
        self.assertEqual(diamond_count(0),(1,1))
        self.assertEqual(diamond_count(3),(1,1,2,3,4))
        self.assertEqual(examples()['average'],Fraction(11,5))

    def test_two_independent_draws_keep_one(self):
        tickets=[draw(BASE,x) for x in range(1,101)]
        counts=Counter(choose_better(a,b) for a,b in product(tickets,repeat=2))
        self.assertEqual(counts,{'treasure':975,'fish':8925,'junk':100})
        self.assertEqual({k:Fraction(n,10000)for k,n in counts.items()},retry_table(BASE))
        self.assertEqual(retry_table(BASE)['treasure'],1-Fraction(95,100)**2)
