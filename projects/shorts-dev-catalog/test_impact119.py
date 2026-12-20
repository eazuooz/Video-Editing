import unittest
from impact119 import contact, impulse, report, shin


class TestBench(unittest.TestCase):
    def test_stop(self):
        self.assertGreater(shin(-30, False)['ankle'][0], 0)
        self.assertEqual(shin(-30)['ankle'][0], 0)
        self.assertEqual(shin(140)['angle'], 110)
        self.assertFalse(shin(75)['blocked'])
        self.assertLess(shin(75)['ankle'][0], 0)

    def test_hinge_length(self):
        for x in range(-90, 180, 5):
            a, b = shin(x)['ankle']
            self.assertAlmostEqual(a*a+b*b, .16)

    def test_treads(self):
        trials = report()['contacts']
        self.assertEqual(trials['flat'][0], trials['flat'][1])
        self.assertEqual(trials['flat'][0], trials['stairs'][0])
        self.assertGreater(trials['stairs'][1]['seconds'], trials['stairs'][0]['seconds'])
        self.assertEqual(contact(.3, .36, 'stairs')['tread'], 1)
        with self.assertRaises(ValueError):
            contact(-.1,.36,'stairs')

    def test_free_body(self):
        a,b,c = report()['impulse']
        self.assertEqual([r['deltaV'] for r in (a,b,c)], [.5]*3)
        self.assertEqual([r['deltaL'] for r in (a,b,c)], [0,-.5,.5])
        with self.assertRaises(ValueError):
            impulse(.4)
