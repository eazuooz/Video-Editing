import unittest
import film112 as m


class TestFilm(unittest.TestCase):
    def test_partition(self):
        rows=list(m.close.rows())
        old=list(m.close.score.pilot())
        choices,fresh=m.partition(rows,old)
        self.assertEqual([j for source,j in choices if source=='pilot'],list(range(49,58)))
        rebuilt=[(old if source=='pilot' else fresh)[j] for source,j in choices]
        self.assertEqual(rows,rebuilt)
        self.assertEqual([m.close.key(r) for r in fresh[-61:]],[(55,t)for t in range(61)])
        self.assertEqual(len(fresh),1538)

    def test_old_pose(self):
        old=list(m.close.score.pilot())
        old[55]['gap']=0.
        with self.assertRaises(ValueError):
            m.partition(m.close.rows(),old)

    def test_review(self):
        job=m.review()
        self.assertEqual(job['nativeImages'],1547)
        self.assertEqual(job['frames'],6340)
        self.assertEqual(job['gameJoin']['holeFrame'],3077)
        self.assertEqual(job['scoreSha'],'f378808e929e266b4b7c2e516d226f0fdb423652d4e740305cc514058961be87')
