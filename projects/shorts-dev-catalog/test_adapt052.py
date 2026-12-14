import unittest
from adapt052 import RATE, FIRST, AIR, COOLDOWN, LEAD, remaining, runners, race


class Assistance(unittest.TestCase):
    def test_same_losses(self):
        self.assertEqual([remaining(v) for v in (0,20,22)],[0,20,22])
        self.assertEqual(remaining(20,1),60)
        self.assertEqual(remaining(22,1),61)
        self.assertEqual(remaining(22,3),0)

    def test_error_cases(self):
        with self.assertRaises(ValueError):remaining(-2)
        with self.assertRaises(ValueError):runners(1,'wrong')
        with self.assertRaises(ValueError):race(-1)

    def test_distance(self):
        for frame in range(181):
            fixed,mild,extra=[runners(frame,k) for k in ('fixed','catch','excess')]
            self.assertEqual(fixed[0],mild[0])
            self.assertEqual(mild[0],extra[0])
            self.assertAlmostEqual(fixed[0]-fixed[1],6)
            self.assertGreaterEqual(mild[0]-mild[1],2-1.e-10)
        self.assertEqual(mild,(18,16))
        self.assertEqual(extra,(18,21))
        self.assertEqual(runners(120,'excess'),(14,14))

    def test_only_after_second_failure(self):
        original=race(0)
        self.assertEqual(original,race(1))
        self.assertEqual(original,race(2,False))
        self.assertEqual(original,race(8,False))
        self.assertEqual(race(2),race(10))
        self.assertEqual(original[:90],race(2)[:90])
        self.assertEqual(AIR+COOLDOWN,RATE)
        self.assertEqual(original[60].cleared,1)
        self.assertEqual((original[-1].x,original[-1].blocked),(7,2))
        self.assertEqual(original[105-LEAD].commands,2)
        self.assertEqual(original[105-LEAD].jumped,1)
        self.assertEqual(race(2)[135].cleared,2)
        self.assertEqual(race(2)[135-LEAD].jumped,2)

    def test_checkpoint_shortens_return_only(self):
        for failures in (0,2):
            original=race(failures)
            short=race(failures,checkpoint=True)
            self.assertEqual(len(original)-len(short),30)
            for a,b in zip(original[30:],short,strict=True):
                self.assertAlmostEqual(a.x,b.x)
                self.assertEqual(a.y,b.y)
                self.assertEqual(a.cleared,b.cleared)
                self.assertEqual(a.blocked,b.blocked)
