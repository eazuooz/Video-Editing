import json
from math import hypot
import unittest

from springs100 import RADIUS, assists, beam, corner, curb, spin, tire


class VanScenes(unittest.TestCase):
    def test_circle_touches_before_centre_ray(self):
        first = curb(.25)
        self.assertAlmostEqual(first['lead_m'], .2151507137)
        self.assertEqual(first['z_m'], -first['lead_m'])
        self.assertEqual(first['circle_rise_m'], 0)
        for u in (.25, .5, .74):
            s = curb(u)
            self.assertEqual(s['ray_rise_m'], 0)
            self.assertAlmostEqual(hypot(s['z_m'], RADIUS+s['circle_rise_m']-.08), RADIUS)
        self.assertEqual(curb(.75)['ray_rise_m'], .08)
        self.assertAlmostEqual(curb(.75)['circle_rise_m'], .08)
        self.assertAlmostEqual(curb(0, .20)['lead_m'], .16)
        with self.assertRaises(ValueError):
            curb(.5, .07)

    def test_rotation_excess_is_a_speed(self):
        s = spin(.5)
        self.assertEqual(s['turns']*s['circumference_m'], s['rolling_m'])
        self.assertEqual(s['rolling_m']-s['distance_m'], 1)
        self.assertEqual(s['excess_mps'], 2)
        self.assertEqual(spin(1)['distance_m'], 10)

    def test_lateral_force_peaks_then_drops(self):
        self.assertEqual(corner(0)['force_fraction'], 0)
        self.assertEqual(corner(.5)['force_fraction'], 1)
        self.assertEqual(corner(.5)['travel_deg'], corner(.5)['peak_deg'])
        self.assertAlmostEqual(corner(1)['force_fraction'], .6)
        for i in range(1, 101):
            s = corner(i/100)
            self.assertAlmostEqual(hypot(s['vx_mps'], s['vz_mps']), 10)
            self.assertLess(s['force_x']*s['vx_mps'], 0)
            delta = s['force_fraction'] - corner((i-1)/100)['force_fraction']
            self.assertGreater(delta if i <= 50 else -delta, 0)

    def test_aids_only_after_shared_loss(self):
        for u in (0, .25, .5):
            s = assists(u)
            self.assertEqual(s['bank_deg'], s['assisted_bank_deg'])
            self.assertEqual(s['speed_mps'], s['assisted_speed_mps'])
        end = assists(1)
        self.assertLess(end['assisted_bank_deg'], end['bank_deg'])
        self.assertEqual((end['speed_mps'], end['assisted_speed_mps']), (6, 8))
        self.assertLess(end['assisted_speed_mps'], assists(0)['speed_mps'])

    def test_tread_flattens_and_recovers(self):
        self.assertEqual(tire(0), tire(1))
        self.assertEqual(tire(0)['contacts'], 1)
        loaded = tire(.5)
        self.assertEqual(loaded['contacts'], 5)
        self.assertTrue(all(p['y'] >= 0 for p in loaded['points']))
        self.assertAlmostEqual(loaded['points'][12]['y']-loaded['hub_y_m'], RADIUS)

    def test_release_leaves_only_permanent_shortening(self):
        for hard, rest in ((False, 1.), (True, .9)):
            peak = beam(.5, hard)
            self.assertEqual(peak['free_accel_mps2']*peak['node_kg'], peak['force_n'])
            self.assertLess(peak['length_m'], rest)
            self.assertEqual(beam(.75, hard)['rest_m'], rest)
            self.assertEqual(beam(1, hard)['force_n'], 0)
            self.assertEqual(beam(1, hard)['length_m'], rest)
            self.assertEqual(beam(0, hard)['length_m'], 1)

    def test_json_samples_can_be_sought(self):
        for scene in (curb, spin, corner, assists, tire, beam):
            state = scene(.7)
            scene(.2)
            self.assertEqual(json.loads(json.dumps(state, allow_nan=False)), scene(.7))


if __name__ == '__main__':
    unittest.main()
