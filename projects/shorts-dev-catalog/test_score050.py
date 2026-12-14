import unittest
from score050 import GAME, REACH, pose, span, testposes as pilot_poses


class PaintRoomTests(unittest.TestCase):
    def test_all_poses_and_reach(self):
        pilot = list(pilot_poses())
        self.assertEqual({s['view'] for s in pilot}, set(range(1, 9)))
        for i in set(range(1, 45)) - GAME:
            for n in range(span(i)[1] + 1):
                s = pose(i, n)
                self.assertLessEqual(s['fraction'] * s['travel'], REACH + 1e-6)
                if s['blocked'] and not s['unsafe']:
                    self.assertEqual(s['stain'], 0)
                    self.assertLessEqual(s['fraction'], .45)
                if s['stain']:
                    self.assertEqual(s['fraction'], 1.)

    def test_projection_only_changes_with_depth(self):
        frames = [pose(20, n) for n in range(97)]
        self.assertEqual((frames[0]['shift'], frames[-1]['shift']), (54., 108.))
        self.assertEqual(sorted(s['shift'] for s in frames), [s['shift'] for s in frames])
        self.assertTrue(all(s['pov'] and s['eye'] == 0 for s in frames))

    def test_wrong_and_correct_contact_same_camera(self):
        wrong, right = [pose(i, 60) for i in (42, 43)]
        self.assertEqual([wrong['stain'], right['stain']], [2, 1])
        for key in ('pov', 'wall', 'hand', 'eye', 'shift'):
            self.assertEqual(wrong[key], right[key])
        self.assertTrue(wrong['pov'])

    def test_shelf_and_reach(self):
        self.assertTrue(pose(31, 60)['unsafe'])
        self.assertEqual([pose(i, span(i)[1])['stain'] for i in (31, 36, 37, 40, 41)], [1, 0, 1, 0, 1])
        self.assertAlmostEqual(pose(37, 96)['hand'] - pose(36, 0)['hand'], .30)
        self.assertEqual([pose(41, n)['wall'] for n in (0, 96)], [1., 1.])
        self.assertEqual([pose(41, n)['eye'] for n in (0, 96)], [-1., 0.])
