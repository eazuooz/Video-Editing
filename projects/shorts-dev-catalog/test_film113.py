import unittest
from copy import deepcopy
import film113 as film


class Capture113(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot=list(film.pilot.ref.pilot())
        cls.all=list(film.clock.poses().values())

    def test_only_missing(self):
        new,layout=film.separate(self.all,self.pilot)
        self.assertEqual((len(self.pilot),len(new)),(179,462))
        self.assertEqual(sum(len(r['panels'])for r in new),646)
        self.assertEqual([dict(pilot=self.pilot,film=new)[a][i]for a,i in layout],self.all)

    def test_duplicate_or_missing(self):
        for rows in (self.all+self.all[:1],self.all[1:]):
            with self.assertRaises(ValueError):
                film.separate(rows,self.pilot)
        with self.assertRaises(ValueError):
            film.separate(self.all,self.pilot+self.pilot[-1:])

    def test_changed_reuse(self):
        altered=deepcopy(self.pilot)
        altered[0]['frame']+=1
        with self.assertRaises(ValueError):
            film.separate(self.all,altered)

    def test_wrong_gate(self):
        with self.assertRaises(ValueError):
            film.checked('incorrect') if film.INPUT.exists() else film.separate([dict(self.all[0],view=11)],[])
