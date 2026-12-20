import math
import unittest
from fractions import Fraction

from shutter117 import exposure, pan, rotor


class ExposureTests(unittest.TestCase):
    def test_shutter(self):
        self.assertEqual(exposure(24, 180), Fraction(1, 48))
        self.assertEqual(exposure(60, 180), exposure(30, 90))
        self.assertEqual(exposure(30, 360), Fraction(1, 30))

    def test_motion_and_closure(self):
        for fps, step in [(24, 15), (30, 12), (60, 6)]:
            a = rotor(fps, fps, 180)
            b = rotor(0, fps, 180)
            self.assertAlmostEqual(a['center'], 360)
            self.assertEqual(a['step'], step)
            self.assertEqual(a['sweep'], step / 2)
            for p, q in zip(a['edgePoints'], b['edgePoints']):
                self.assertLess(math.dist(p, q), 1e-8)

    def test_midpoints_and_symmetry(self):
        a = rotor(1, 30, 180)
        self.assertEqual(a['samples'][16], 12)
        self.assertAlmostEqual(a['weight'] * len(a['samples']), 1)
        self.assertLess(a['openDeg'], min(a['samples']))
        self.assertGreater(a['closeDeg'], max(a['samples']))
        self.assertAlmostEqual(a['tipArc'], 160 * math.pi / 30)
        self.assertEqual(rotor(2, 30, 0)['samples'], [24])
        self.assertEqual(rotor(0, 60, 180, 2)['samples'], rotor(0, 30, 180)['samples'])
        self.assertEqual(rotor(0, 30, 180, -1)['samples'], rotor(0, 30, 180)['samples'][::-1])

    def test_background_only_when_tracking(self):
        self.assertEqual(pan(30, 180, camera=0), dict(car=16, post=0, uniformCar=0))
        self.assertEqual(pan(30, 180), dict(car=0, post=-16, uniformCar=-16))
        self.assertEqual(pan(30, 90)['post'], -8)
        self.assertEqual(pan(30, 180, subject=15)['car'], 4)

    def test_invalid(self):
        for rate, angle in [(0, 90), (60, -1), (30, 361), (True, 0)]:
            with self.assertRaises(ValueError):
                exposure(rate, angle)
        with self.assertRaises(ValueError):
            rotor(0, 30, 90, count=0)
        with self.assertRaises(ValueError):
            pan(30, 90, pixels_per_metre=-80)
