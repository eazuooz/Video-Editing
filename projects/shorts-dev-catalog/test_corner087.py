import unittest
from corner087 import Photo, WATCHER, opening, runner, experiment


class CornerClock(unittest.TestCase):
    def test_same_eyes(self):
        for t in range(-20,40):
            self.assertEqual(opening(runner(t),WATCHER), opening(WATCHER,runner(t)))
            self.assertEqual(opening(WATCHER,runner(t))>0, 0<=t<12)
        self.assertEqual(opening((0.,3.), WATCHER),0.)

    def test_zero_latency(self):
        p=Photo(0,0,0,0)
        for t in range(-5,25):
            self.assertEqual(len(set(p.at(t).values())),1)
            photo=p.photo(t,0)
            self.assertEqual(photo['accepted'],photo['shown'])

    def test_same_ping_different_legs(self):
        p,q=Photo(incoming=1,back=5),Photo(incoming=5,back=1)
        self.assertEqual(p.photo(16,8)['age'],q.photo(16,8)['age'])
        self.assertNotEqual(p.bounds()['b'],q.bounds()['b'])

    def test_both_edges(self):
        for d in range(8):
            p=Photo(incoming=d, back=d)
            self.assertEqual(p.bounds()['b'],[3+d,15+d])
            for t in range(32):
                self.assertEqual(p.photo(t,1+2*d)['accepted'],p.at(t)['b'])

    def test_limit(self):
        p=Photo()
        self.assertTrue(p.photo(16,6)['accepted'])
        self.assertFalse(p.photo(16,5)['accepted'])
        self.assertEqual(experiment()['capped']['read'],14)
        self.assertEqual(experiment()['full']['image'],10)
        self.assertEqual(experiment()['full']['record'],12)

    def test_invalid(self):
        for bad in [-1,1.5,True]:
            with self.assertRaises(ValueError):
                Photo(display=bad)
            with self.assertRaises(ValueError):
                Photo().photo(16,bad)
