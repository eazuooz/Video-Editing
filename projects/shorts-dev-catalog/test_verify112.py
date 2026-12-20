import unittest
import verify112 as v


class NativeMine(unittest.TestCase):
    def setUp(self):
        self.pairs={(4,30):('wall','all'),(7,30):('wall','abc'),(52,60):('last','abc')}
        self.pairs.update({(55,i):(i,'abc')for i in range(61)})

    def test_camera_moves_but_map_stays_loaded(self):
        v.continuity(self.pairs)
        for p in [('zoom','other'),(13,'abc')]:
            with self.subTest(p=p), self.assertRaises((AssertionError,ValueError,RuntimeError)):
                v.continuity(self.pairs|{(55,15):p})

    def test_map_change_requires_fixed_work_camera(self):
        for wrong in [('wall','all'),('shifted','abc')]:
            with self.assertRaises((AssertionError,ValueError,RuntimeError)):
                v.continuity(self.pairs|{(7,30):wrong})

    def test_logical_progress_survives_pilot_insertions(self):
        rows=list(v.close.rows())
        origins,fresh=v.film.partition(rows,list(v.close.score.pilot()))
        checks=v.read(v.close.guide.CHECK)['checks']
        for i,(tag,j)in enumerate(origins):
            actual=v.close.checks.events(fresh[j-1] if j else None,rows[i]) if tag=='new' else checks[j]['events']
            self.assertEqual(actual,v.close.checks.events(rows[i-1] if i else None,rows[i]))
        self.assertEqual(len(v.POINTS),31)
        self.assertTrue(set(v.POINTS)<={v.close.key(row)for row in rows})
