"""Small synthetic readbacks. No launch, shader staging, rendering or capture."""
from functools import lru_cache
import math
import unittest
from unittest.mock import patch

import pilot110 as p
import shaft110 as ref


@lru_cache(3)
def grid(rows, plank):
    return ref.Grid(rows, plank=plank)


def synthetic(shot, frame=0, pan_occlusion=False):
    angle = shot['yaw']
    track = ref.project(ref.TRACK, angle)
    barrel = ref.project(p.BARREL_RAY, angle)
    edge = ref.project((-.6, 0, 6), angle)[0]
    plank = bool(shot['board'])
    assert shot['board'] in (0, 1)
    compare = shot['view'] in (7, 8)
    main = ref.march(ref.view_ray(ref.pixel_uv(539, 539)), dust=shot['dust'], plank=plank)
    coords = [(539, 539), (539, 647), (539, 431),
              tuple(int(u*1080) for u in track), tuple(int(u*1080) for u in barrel)]
    probes = []
    for name, (x, y) in zip(p.PROBES, coords, strict=True):
        depth = 2.93 if name == 'barrel' or (pan_occlusion and name == 'center') else 6.
        uv = ref.pixel_uv(x, y)
        if shot['rows']:
            sample = grid(shot['rows'], plank).read(uv, depth)
        else:
            sample = ref.march(ref.view_ray(uv, angle), dust=shot['dust'], depth=depth, plank=plank).result
        probes.append(dict(frame=frame, id=shot['id'], view=shot['view'], tick=shot['tick'],
                           probe=name, x=x, y=y, scatter=sample.scattered,
                           through=sample.transmission, depth=depth, trackU=track[0], trackV=track[1],
                           edgeU=edge, barrelU=barrel[0], barrelV=barrel[1],
                           bits=sum(2**i for i,s in enumerate(main.samples) if s.lit),
                           total=main.result.scattered,
                           screen=ref.screen_filter(uv, angle) if compare else 0.,
                           screenPeak=float(compare and ref.mask_pixels(angle) > 0)))
    return probes


class AtticPilot(unittest.TestCase):
    def test_cue_coverage(self):
        doc = p.read(p.plan)
        self.assertEqual(p.sha(p.plan), p.PLAN)
        self.assertEqual(p.sha(p.P/'shaft110.py'), p.MODEL)
        rows = list(p.pilot())
        self.assertEqual(len(rows), len({(r['id'], r['tick']) for r in rows}))
        self.assertEqual(len(rows), 108)
        self.assertEqual({(r['id'], r['view']) for r in rows},
                         {(l['id'], int(l['shot'][1:])) for l in doc['lines'] if l['shot'].startswith('D')})
        self.assertTrue(all(not r['rows'] or r['yaw'] == 0 for r in rows))
        self.assertEqual([p.pose(i, 30)['rows'] for i in (45, 46, 49, 54, 57)], [0, 64, 8, 64, 64])
        self.assertEqual([p.pose(6, t)['dust'] for t in (0, 30, 60)], [0, .5, 1])
        for args in ((30, 0), (3, 61), (3, .5)):
            with self.assertRaises(ValueError):
                p.pose(*args)

    def test_sliding_plank_closes_then_reopens_only_central_samples(self):
        uv = ref.pixel_uv(539, 539)
        ray = ref.view_ray(uv)
        counts = []
        for t in range(61):
            fraction = p.pose(25, t)['board']
            self.assertAlmostEqual(p.pose(56, 60-t)['board'], fraction)
            bits, sample = p.along(ray, 1, fraction, 6)
            self.assertEqual(bool(bits), sample.scattered > 0)
            counts.append(bits.bit_count())
            self.assertEqual(p.along(ref.TRACK, 1, fraction, 6)[0].bit_count(), 6)
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertEqual(set(counts), set(range(7)))

    def test_partial_grid_and_shortened_step(self):
        uv = ref.pixel_uv(539, 539)
        for z in (0, 1.8, 3.2, 6):
            before, half, after = [p.volume(uv, z, 64, x) for x in (0, .5, 1)]
            self.assertLessEqual(after.scattered, half.scattered)
            self.assertLessEqual(half.scattered, before.scattered)
            self.assertAlmostEqual(half.transmission, before.transmission)
            _, measured = p.along(ref.TRACK, .4, .5, z)
            expected = ref.march(ref.TRACK, dust=.4, depth=z).result
            self.assertAlmostEqual(expected.scattered, measured.scattered)
            self.assertAlmostEqual(expected.transmission, measured.transmission)

    def test_readback_grid_shadow_and_removal(self):
        data = []
        for i in (3, 7, 28, 51, 54, 57):
            s = p.pose(i, 30)
            trace = p.match_trace(s, i, synthetic(s, i))
            self.assertLess(trace['error'], 1e-10)
            data.append(trace)
        clear, dusty, blocked, coarse, fine, opened = data
        self.assertEqual(clear['scatter'], [0]*5)
        self.assertGreater(dusty['scatter'][0], 0)
        self.assertEqual(blocked['bits'], 0)
        self.assertGreater(coarse['scatter'][0], 0)
        self.assertEqual(fine['scatter'][0], 0)
        self.assertGreater(min(fine['scatter'][1:3]), 0)
        self.assertGreater(opened['scatter'][0], 0)

    def test_world_track_and_mask_during_pan(self):
        for t in (0, 15, 30, 55, 56, 57, 58, 59, 60):
            s = p.pose(37, t)
            row = p.match_trace(s, 0, synthetic(s, pan_occlusion=t == 30))
            self.assertGreater(row['scatter'][3], 0.)
            self.assertEqual(row['visibleMask'], ref.mask_pixels(s['yaw']))
            if t == 60:
                self.assertEqual(row['screenPeak'], 0)
                self.assertLess(p.projections(s)[2], 0)
        self.assertTrue(p.pose(34, 30)['mask'])
        self.assertFalse(p.pose(35, 30)['mask'])

    def test_stale_trace_bad_depth_and_orientation_fail_closed(self):
        s = p.pose(40, 30)
        for index, key, value in ((0, 'x', 540), (1, 'y', 431), (4, 'depth', 6),
                                  (0, 'scatter', math.nan), (3, 'depth', 2.9),
                                  (3, 'trackU', .5), (3, 'screenPeak', .001),
                                  (0, 'id', 1), (2, 'bits', 63), (1, 'through', .99)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                data = synthetic(s)
                data[index][key] = value
                p.match_trace(s, 0, data)

    def test_capture_never_stages_when_inputs_fail(self):
        with (patch.object(p, 'prepare', side_effect=ValueError('stale source')),
              patch.object(p, 'write_once') as write, patch.object(p, 'guard') as guard,
              patch.object(p.subprocess, 'Popen') as launch):
            with self.assertRaises(ValueError):
                p.capture()
            write.assert_not_called()
            guard.assert_not_called()
            launch.assert_not_called()


if __name__ == '__main__':
    unittest.main()
