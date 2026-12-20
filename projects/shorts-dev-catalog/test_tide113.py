import unittest
import tide113 as t


class WaterTest(unittest.TestCase):
    def setUp(self):
        self.windows=t.read(t.REVIEW)['windows']

    def test_ranges(self):
        e,rows=t.inputs()
        self.assertEqual([round(60*(v['end']-v['start']))for v in rows.values()],[255,150,360,360])
        self.assertTrue(e['muted'] and not e['selected'])
        self.assertFalse(any(r['confirmed'] for r in rows.values()))

    def test_out_of_bounds(self):
        for row in [[0,5,540],[315,324,841],[315,324,531],[1062.5,1065,540],[315,1050,900]]:
            with self.assertRaises(ValueError):
                t.requests(dict(self.windows,dive=row),1872)

    def test_context(self):
        with self.assertRaisesRegex(ValueError,'Range'):
            t.requests(dict(self.windows,turn=[1076.35,1088,540]),1872)
        with self.assertRaisesRegex(ValueError,'survey'):
            t.requests(dict(self.windows,more=[1092,1096,400]),1872)
