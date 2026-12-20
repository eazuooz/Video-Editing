import json
import unittest
import bread194 as b


class Bakery(unittest.TestCase):
    def test_full_reconstruction(self):
        for case in b.CASES:
            a=b.start(case)
            pos=a.positions()
            for _ in range(120):
                pos=b.direct(pos,a.length)
                self.assertIn(a.advance(),(0,2))
                self.assertEqual(pos,a.positions())
                self.assertEqual(sum(a.gaps)+len(pos)*20+a.tail+a.lead,a.length)
                self.assertTrue(min(a.gaps,default=0)>=0)

    def test_edges(self):
        self.assertEqual(b.frame('open',60)['lead'],90)
        self.assertEqual(b.frame('open',60)['tail'],90)
        self.assertEqual(b.frame('open',60)['totalWrites'],120)
        self.assertFalse(b.frame('closed',14)['blocked'])
        self.assertTrue(b.frame('closed',15)['blocked'])
        self.assertEqual(b.frame('closed',16)['gaps'],[8,18,6,12,15])
        self.assertEqual(b.frame('closed',24)['movingSlot'],1)
        self.assertEqual(b.frame('closed',75)['writes'],2)
        self.assertEqual(b.frame('closed',76)['writes'],0)
        self.assertTrue(b.frame('tight',15)['stopped'])

    def test_counts(self):
        row=b.frame('crowd',60)
        self.assertEqual((row['count'],row['individualVisits'],row['totalWrites']),(20000,1200000,120))
        self.assertEqual(b.report(),json.loads(json.dumps(b.report())))

    def test_input(self):
        for t in (True,-1,120.5,121):
            with self.assertRaises(ValueError):b.frame('open',t)
        with self.assertRaises(ValueError):b.frame('split',12)
