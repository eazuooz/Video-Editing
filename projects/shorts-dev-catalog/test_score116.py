"""116 geometry, caption and timing checks. CPU only. No rendered media."""
import json
import math
from pathlib import Path
import unittest

from PIL import ImageFont
import reeds116 as model
import score116 as s


def doc(path):
    return json.loads((Path(__file__).parent/path).read_bytes())


class ReedScore(unittest.TestCase):
    def test_script_and_pilot(self):
        draft = doc('drafts/116-pilot.json')
        self.assertEqual({r['id']: int(r['shot'][1:]) for r in draft['lines'] if r['shot'][0] == 'D'},
                         s.VIEWS)
        self.assertEqual(len(s.VIEWS), 60)
        self.assertEqual(set(range(1, 65))-set(s.VIEWS), set(s.GAME))
        for (a, b), item in zip(s.CUES, draft['experiments'], strict=True):
            self.assertEqual(item['cues'], list(range(a, b+1)))
        rows = s.pilot_rows()
        keys = [(p['id'], p['tick']) for p in rows]
        self.assertEqual(keys, sorted(set(keys)))
        for i in s.VIEWS:
            self.assertTrue(all((i, t) in keys for t in (0, 30, 60)))
        font = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 35)
        for p in rows:
            packet = s.scene(p)
            self.assertEqual(json.loads(json.dumps(packet, allow_nan=False)), packet)
            a, b = s.labels(p)
            self.assertTrue(a and b)
            self.assertLess(font.getlength(a), 648.)
            self.assertLess(font.getlength(b), 860.)
            if p['field']:
                self.assertEqual(len(packet['roots']), 4*64*3)
                self.assertEqual(packet['referenceXYZ'], [])
            else:
                self.assertEqual(len(packet['probeXYZ']), 2*len(p['probeX'])*5*3)
                self.assertEqual(len(packet['referenceXYZ']), 3)
        self.assertRaises(ValueError, s.scene, dict(rows[0], tick=9))
        for args in ((1, 0), (27, 0), (65, 0), (3, 61), (5, -1), (16, .5), (25, 0, 0),
                     (35, 0, 59), (37, 0, 29), (64, 0, 45)):
            self.assertRaises(ValueError, s.pose, *args)

    def test_opening_and_lamp(self):
        frames = [s.pose(3, 60), s.pose(4, 60), s.pose(5, 60)]
        expected = doc('trials/116-lead.json')['testDesign']['crest']
        self.assertEqual([p['probeOffsets'][4::5] for p in frames], expected)
        self.assertEqual([p['rings'] for p in frames], [[0.]]*3)
        self.assertEqual([s.pose(i, t)['probeOffsets'][4::5] for i, t in
                          ((16, 0), (17, 30), (18, 60))], expected)
        self.assertEqual(s.pose(6, 0)['probeBrightness'], [0., 0., 0.])
        self.assertEqual(s.pose(7, 60)['probeBrightness'], [1., 0., 0.])
        self.assertEqual(s.pose(9, 60)['probeBrightness'], [0., 1., 0.])
        in_between = s.pose(8, 60)
        self.assertAlmostEqual(*in_between['probeBrightness'][:2])
        self.assertEqual(s.strength(in_between, 1, s.LAMP_RADIUS+.01), 0.)
        self.assertTrue(s.pose(11, 30)['showTexture'])
        self.assertFalse(s.pose(11, 30)['grid'])
        self.assertTrue(s.pose(12, 30)['grid'])

    def test_height_and_sliding_counterexample(self):
        self.assertEqual(s.pose(20, 60)['probeOffsets'], [0.]*5)
        self.assertEqual(s.pose(21, 60)['probeOffsets'], [.4]*5)
        self.assertEqual(s.pose(22, 60)['rings'], [0.])
        self.assertEqual(s.pose(23, 0)['probeOffsets'], [.4]*5)
        row = s.pose(25, 60)
        self.assertEqual(row['probeOffsets'], [0., .025, .1, .225, .4])
        strip = s.stem(row)
        self.assertEqual([strip[0][0], strip[2][0], strip[4][0]], [0., .1, .4])
        mesh = s.ribbon(strip)
        self.assertEqual((len(mesh['vertices']), len(mesh['indices'])//3), (10, 8))
        self.assertEqual(set(mesh['indices']), set(range(10)))
        for k, (x, y, z) in enumerate(strip):
            l, r = mesh['vertices'][2*k:2*k+2]
            self.assertAlmostEqual((l[0]+r[0])/2, x)
            self.assertEqual(l[1:], [y, z])
            self.assertAlmostEqual(r[0]-l[0], 2*s.HALF)
        self.assertRaises(ValueError, s.stem, row, segments=3)

    def test_no_phase_or_timing_change_during_comparison(self):
        for t in range(61):
            a, b = s.pose(29, t), s.pose(31, t)
            self.assertEqual(a['top'], a['bottom'])
            self.assertEqual(a['top'], b['top'])
            self.assertEqual(a['modelFrame'], b['modelFrame'])
            for panel, mode in enumerate(('uniform', 'independent')):
                dx = []
                for x in range(5):
                    points = s.stem(a, x, 3., 3, panel=panel)
                    dx.append(points[-1][0]-x)
                    self.assertEqual(points, [list(p) for p in model.stem(x, 3, a['modelSeconds'], mode=mode)])
                if not panel:
                    self.assertAlmostEqual(max(dx), min(dx))
                else:
                    self.assertGreater(max(dx)-min(dx), .01)
            self.assertEqual(s.pose(41, t)['probeOffsets'], s.pose(44, t)['probeOffsets'])
        self.assertEqual(s.pose(43, 60)['modeStage'], 'individual')
        self.assertEqual(s.pose(46, 60)['modeStage'], 'shared')

    def test_arrival_times_and_reverse(self):
        self.assertEqual(s.pose(35, 0)['top'], s.pose(37, 0)['top'])
        for i, first, second, lag in ((35, 0, 1, 60), (37, 0, 1, 30),
                                      (62, 0, 1, 60), (64, 1, 0, 60)):
            frames = [s.pose(i, j, 117) for j in range(118)]
            events = [next(p['tick'] for p in frames if p['probeBrightness'][k] == 1)
                      for k in (0, 1)]
            self.assertEqual(events, frames[0]['arrivalTicks'])
            self.assertEqual(events[second]-events[first], lag)
            self.assertEqual(frames[lag]['seconds'], lag/60)
            self.assertEqual(frames[-1]['modelSeconds'], lag/60)
            self.assertEqual(frames[-1]['lagTicks'], lag)
            self.assertTrue(all(p['rings'] == [0., 2.] for p in frames))
            self.assertTrue(all(p['probeOffsets'][::5] == [0., 0.] for p in frames))
        forward = s.pose(62, 60)
        self.assertEqual(forward['probeOffsets'], s.pose(63, 0)['probeOffsets'])
        self.assertEqual(forward['probeOffsets'], s.pose(64, 0)['probeOffsets'])
        self.assertEqual(s.pose(64, 60)['probeOffsets'], s.pose(62, 0)['probeOffsets'])
        self.assertIn('0.5초', s.labels(s.pose(37, 30))[1])

    def test_shader_inputs_match_individual_geometry(self):
        before, after = [s.scene(s.pose(i, 25)) for i in (42, 45)]
        self.assertEqual(before['roots'], after['roots'])
        self.assertEqual(after['updatedXYZ'], [])
        self.assertEqual(len(after['indices']), 24)
        self.assertEqual(len(after['templateXYZ']), 30)
        self.assertEqual(len(before['updatedXYZ']), 72*30)
        for j in range(72):
            x, z, index = after['roots'][3*j:3*j+3]
            strength = s.strength(after, x, z, index)
            for k in range(10):
                a, y, _ = after['templateXYZ'][3*k:3*k+3]
                offset = j*30+3*k
                expected = [x+a+.40*strength*y*y, y, z]
                actual = before['updatedXYZ'][offset:offset+3]
                self.assertLess(math.dist(actual, expected), 1e-12)

    def test_texture_address_and_roots_at_seam(self):
        for i in (16, 35, 37, 40, 45, 64):
            for t in (0, 1, 11, 33, 59, 60):
                row = s.pose(i, t)
                for index in (0, 1, 7):
                    for x in (-8., -.002, 0., 2., 7.999, 8.):
                        u, v = s.uv(row, x, index)
                        self.assertTrue(0 <= u < 1)
                        self.assertEqual(v*8-.5, index)
                        pos = u*256-.5
                        col = math.floor(pos)
                        self.assertAlmostEqual(s.strength(row, x, index=index),
                            (col+1-pos)*model.texel(col, index)+(pos-col)*model.texel(col+1, index))
                        pts = s.stem(row, x, index, index)
                        self.assertEqual(pts[0], [x, 0., index])
                        self.assertAlmostEqual(pts[2][0]-x, (pts[4][0]-x)/4)

    def test_groups_not_vertices_or_actual_draw_calls(self):
        single = s.pose(49, 60)
        self.assertEqual((single['requests'], single['blades'], single['triangles']), (1, 64, 512))
        counts = doc('trials/116-lead.json')['testDesign']['geometry']
        for (i, t), budget in zip(((52, 60), (56, 60), (58, 0)), counts):
            row = s.pose(i, t)
            self.assertEqual({k: row[k] for k in budget}, budget)
            self.assertEqual(row['requests'], budget['groups'])
            self.assertEqual(sum(row['perGroup']), budget['triangles'])
            self.assertEqual(len(set(tuple(p) for j in range(4) for p in s.roots(j))), 256)
            for j in range(4):
                stems = list(s.plot_stems(row, j))
                self.assertEqual(len(stems), 64)
                tris = sum(len(s.ribbon(pts)['indices'])//3 for pts in stems)
                self.assertEqual(tris*row['submit'][j], row['perGroup'][j])
                x0, y0, z0, x1, y1, z1 = s.bounds(j)
                for pts in stems:
                    for x, y, z in s.ribbon(pts)['vertices']:
                        self.assertTrue(x0-1e-9 <= x <= x1+1e-9 and y0 <= y <= y1 and z0 <= z <= z1)
        self.assertEqual(s.pose(55, 29)['perGroup'], [512]*4)
        self.assertEqual(s.pose(55, 30)['perGroup'], [512, 512, 128, 128])
        self.assertEqual(s.pose(58, 0)['perGroup'], [512, 512, 128, 0])

    def test_lod_keeps_ribbon_endpoints_and_partly_hidden_group(self):
        a, b = s.pose(55, 29), s.pose(55, 30)
        self.assertEqual(a['top'], b['top'])
        for j in range(4):
            for upper, lower in zip(s.plot_stems(a, j), s.plot_stems(b, j), strict=True):
                self.assertEqual(upper if j < 2 else [upper[0], upper[-1]], lower)
        self.assertEqual(a['blocked'], [1, 0])
        self.assertEqual(b['blocked'], [1, 0])
        self.assertEqual(b['submit'], [1, 1, 1, 1])
        target = next(s.plot_stems(b, 2))
        # Front plot B, first row, third blade. Intersect the strip itself.
        near = list(s.plot_stems(b, 1))[2]
        self.assertTrue(s.blocked(s.EYE, target[0], near))
        self.assertFalse(s.blocked(s.EYE, target[-1], near))

    def test_full_area_and_later_behind_eye_transition(self):
        self.assertEqual(s.crossing_ticks(), (13, 14, 24, 25, 51, 52))
        self.assertTrue(set(s.crossing_ticks()).issubset({p['tick'] for p in s.pilot() if p['id'] == 57}))
        for t in range(61):
            p = s.pose(57, t)
            self.assertEqual(p['submit'], [1, 1, 1, int(t < 25)])
            self.assertEqual(p['behind'], [0, 0, 0, int(t >= 52)])
            self.assertEqual(p['partial'][3], int(14 <= t < 25))
            if t >= 25:
                for blade in s.plot_stems(p, 3):
                    for vertex in s.ribbon(blade)['vertices']:
                        xy = s.project(p['top'], vertex)
                        self.assertTrue(xy is None or xy[0] < 0)
            if t == 24:
                box = s.bounds(3)
                box[3] -= .4
                self.assertFalse(s.visibility(p['top'], box)['visible'])
            for height in (0., 1.):
                polygon = s.field_of_view(p['top'], p['bottom'], height)
                self.assertGreaterEqual(len(polygon), 3)
                for vertex in polygon:
                    self.assertEqual(vertex[1], height)
                    for k, cam in enumerate([p['top'], p['bottom']]):
                        x, y = s.project(cam, vertex, k)
                        self.assertTrue(-1e-5 <= x <= 1080+1e-5 and -1e-5 <= y-k*540 <= 540+1e-5)
        self.assertEqual(s.pose(58, 60)['top'], s.pose(57, 60)['top'])


if __name__ == '__main__':
    unittest.main()
