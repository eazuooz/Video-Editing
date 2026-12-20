import unittest
import pilot134_v2 as fix


class CenteredLayout(unittest.TestCase):
    def test_original_workload_and_shader(self):
        before,old,settings,data=fix.first.prepare()
        after,new,props,poses=fix.prepare()
        self.assertNotEqual(before,after)
        self.assertEqual((settings,data),(props,poses))
        self.assertEqual(new['count'],223)
        self.assertEqual(new['unity']['Press134.shader'],old['unity']['Press134.shader'])
        self.assertEqual(set(new['unity'])&set(old['unity']),{'Press134.shader'})
        for label in ['plan','model','support','settings','assets','score','engine','study']:
            self.assertEqual(new[label],old[label])

    def test_all_points_and_ledger_cells(self):
        trace=fix.lines(fix.W/fix.OLD/'trace.jsonl')
        for row in trace:
            for name,(x,y) in fix.checks.projections(row['pose']).items():
                self.assertAlmostEqual(row[name]['x']-540,x,delta=.001)
                self.assertAlmostEqual(row[name]['y'],y,delta=.001)
                self.assertTrue(0<=x<1080 and 0<=y<1080)
        # The cells are sampled by the original camera at their unshifted pixel positions.
        cells=[(680+35*(i%10),548+35*(i//10)+5*(i//20))for i in range(100)]
        self.assertEqual(len(set(cells)),100)
        self.assertTrue(all(x+540>=1080 and 645<x<1033 and 518<y<912 for x,y in cells))
