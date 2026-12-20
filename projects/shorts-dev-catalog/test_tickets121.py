import unittest
from tickets121 import arrangement, report


class TicketTests(unittest.TestCase):
    def test_miniature(self):
        r=report()
        self.assertEqual([m['cell'] for m in r['sample']], [0,1,2,0,1,2,0,1])
        self.assertEqual(r['small']['grouped'], [3,3,2])
        self.assertEqual(r['smallCorrected']['grouped'],[2,2,2])

    def test_middle_group_straddles_seam(self):
        r=report()['table']
        self.assertEqual(r['grouped'],[8000,6768,6000,6000,6000])
        self.assertEqual(r['offsets'][0],22.0703125)
        self.assertEqual(r['offsets'][-1],-8.447265625)
        self.assertEqual(r['percentages'][0],24.4140625)

    def test_endpoint_zero_based(self):
        r=report()
        self.assertEqual([m['keep'] for m in r['boundary']],[True,False,False])
        self.assertEqual(r['fixed']['percentages'],[20.]*5)
        self.assertEqual(r['fixed']['redraw'],2768)

    def test_divisible_unchanged(self):
        self.assertEqual(arrangement(12,6,2), arrangement(12,6,2,True))

    def test_invalid(self):
        for args in [(3,4,3),(3,0,0),(5,5,2)]:
            with self.assertRaises(ValueError): arrangement(*args)
