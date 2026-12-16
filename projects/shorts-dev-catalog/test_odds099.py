import unittest
from odds099 import *

class Booth(unittest.TestCase):
    def test_shots(self):
        self.assertEqual(len(PAGES),71)
        self.assertEqual(list(dict.fromkeys(PAGES.values())),list(range(1,42)))
        for i in [1,6,22,44,59]:
            with self.assertRaises(ValueError):visible(i)

    def test_all_cells(self):
        for i in PAGES:
            table=ticket_table(i)
            self.assertEqual(labels(table),tuple(draw(table,n+1) for n in range(sum(table))))
        self.assertEqual([visible(i)['pick']for i in [19,21,34,35]],['fish','junk','junk','treasure'])
        self.assertEqual(visible(34)['ticket'],visible(35)['ticket'])

    def test_real_and_test(self):
        self.assertEqual(ticket_table(26),(84,8,7))
        self.assertEqual(ticket_table(28),(82,4,11))
        self.assertAlmostEqual(visible(33)['rare'],11.340206185567)
        self.assertTrue(5<visible(39)['rare']<5.6)
        for i in PAGES:
            if visible(i)['phase']=='game':
                self.assertIn(ticket_table(i),THEORY['weights'])
        self.assertEqual([visible(i)['phase'] for i in (24,25,37,41,43)],['work','work','test','game','test'])

    def test_payout(self):
        self.assertEqual(GEMS,(1,1,2,3,4))
        self.assertEqual(proof()['payout'],11)
        self.assertEqual(draw_pair(94,62),'fish')

    def test_grid_areas(self):
        def points(rect):
            x,y,w,h=rect
            return {(a+1,b+1) for b in range(y,y+h) for a in range(x,x+w)}
        for i,kind in [(69,'junk'),(74,'treasure')]:
            marks=set.union(*(points(r)for r in region(i)))
            self.assertEqual(len(marks),sum(r[2]*r[3]for r in region(i)))
            expected={(b,a) for a in range(1,101)for b in range(1,101)if draw_pair(a,b)==kind}
            self.assertEqual(expected,marks)
        a,b=map(points,region(72))
        self.assertEqual((len(a),len(b),len(a&b),len(a|b)),(500,500,25,975))
        self.assertEqual(proof()['pairs'],{'fish':8925,'junk':100,'treasure':975})
