import unittest
from blend054 import combine,triplet,experiment,encode

class LightTest(unittest.TestCase):
    def test_contrast_inverts(self):
        e=experiment()
        self.assertEqual(encode(e['lights']),(255,255,255))
        self.assertEqual(encode(e['inks']),(0,0,0))
        self.assertGreater(e['onDark']-.2,e['onBright']-.9)
        self.assertLess(.2-e['darkShade'],.9-e['brightShade'])

    def test_saturation_and_screen(self):
        e=experiment()
        self.assertEqual(e['onBright'],1.)
        self.assertAlmostEqual(e['dim'],.65)
        self.assertAlmostEqual(e['screen'],.94)
        self.assertAlmostEqual(e['onDark'],.6)
        self.assertEqual(triplet('add',(.8,.5,.1),(.9,.25,0)),(1,.75,.1))

    def test_neutral_and_opaque(self):
        for x in (0,.2,.81,1):
            self.assertEqual(combine('alpha',x,.33,0.),x)
            self.assertEqual(combine('alpha',x,.33,1.),.33)
            self.assertEqual(combine('multiply',x,1),x)
            self.assertEqual(combine('add',x,0),x)
            self.assertAlmostEqual(combine('screen',x,0),x)

    def test_outside_lesson(self):
        for x in (-.01, 1.01, float('nan')):
            with self.assertRaises(ValueError):combine('alpha',0,1,x)
            with self.assertRaises(ValueError):combine('multiply',x,1)
        with self.assertRaises(ValueError):combine('unknown',.2,.3)
        with self.assertRaises(ValueError):combine('add',.2,.3,.5)
        with self.assertRaises(ValueError):triplet('alpha',(1,0),(0,1))
