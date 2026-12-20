"""CPU checks for the V2 projection, evidence diagnosis and visibility gates."""
import json
import math
import unittest
from unittest.mock import patch

from PIL import Image

import concertina111 as ref
import pilot111 as original
import pilot111_v2 as v2
from test_pilot111 import synthetic


class ReadOnlyTile:
    """Address original sheet pixels directly without creating a revised image."""

    def __init__(self, sheet, i, reverse):
        self.sheet = sheet
        self.x = i % 3 * 375
        self.y = i // 3 % 3 * 375
        self.reverse = reverse

    def getpixel(self, xy):
        x, y = xy
        if self.reverse:
            # Each render target was inverted independently, not the 1080 square.
            y = 224-y if y < 225 else 599-y
        return self.sheet.getpixel((self.x+x, self.y+y))


class Retake111(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(v2.pilot())
        cls.sequence = [v2.camera(s) for s in ref.sequence()]

    def test_prepare_is_read_only_and_preserves_original(self):
        with patch.object(v2, 'write_once', side_effect=AssertionError), \
             patch.object(v2, 'reserve', side_effect=AssertionError), \
             patch.object(v2.subprocess, 'Popen', side_effect=AssertionError), \
             patch.object(v2, 'once', side_effect=AssertionError):
            key, cfg, settings, score = v2.prepare()
            prior, before, assets, poses = original.prepare()
        self.assertNotEqual(key, prior)
        self.assertEqual(cfg['previous'], prior)
        self.assertEqual(cfg['previousCheck'], v2.PREVIOUS_CHECK)
        self.assertEqual(settings, assets)
        self.assertNotEqual(score, poses)
        self.assertEqual(cfg['count'], 140)
        self.assertNotEqual(cfg['driver'], before['driver'])
        self.assertEqual(cfg['entry'], 'Yamyam111.Concertina111.RunV2')
        self.assertTrue(set(v2.staged).isdisjoint(original.staged))
        self.assertEqual(set(v2.SHARED), set(original.staged)-{'Concertina111.shader'})
        for name in v2.SHARED:
            self.assertEqual(cfg['unity'][name], before['unity'][name])
        self.assertEqual(json.loads(json.dumps(self.rows)), [json.loads(x) for x in score.splitlines()])
        for s, r in zip(self.sequence, ref.sequence(), strict=True):
            self.assertEqual(dict(s, detail=r['detail']), r)
            self.assertEqual(s['detail'] != r['detail'], r['view'] in (4, 5))

    def test_original_inversion_is_independent_of_occlusion(self):
        base = 'concertina111-'+v2.PREVIOUS
        path = v2.root/(base+'-check.json')
        self.assertEqual(v2.sha(path), v2.PREVIOUS_CHECK)
        report = v2.read(path)
        frames = list(ref.pilot())
        failures = []
        for n in range(16):
            path = v2.root/(base+f'-sheet-{n:02}.png')
            self.assertEqual(v2.sha(path), report['sheets'][path.name])
            with Image.open(path) as sheet:
                self.assertEqual(sheet.size, (1125, 1125))
                for i in range(9*n, min(9*n+9, len(frames))):
                    try:
                        original.marks(frames[i], ReadOnlyTile(sheet, i, False))
                    except ValueError as exc:
                        failures.append([i, str(exc)])
                    original.marks(frames[i], ReadOnlyTile(sheet, i, True))
        self.assertEqual(len(failures), 123)
        self.assertEqual(failures, [e for e in report['flags'] if len(e) == 2])
        path = v2.W/base/'trace.jsonl'
        self.assertEqual(v2.sha(path), report['trace'])
        occluded = []
        rows = path.read_text('utf-8-sig').splitlines()
        self.assertEqual(len(rows), 280)
        for j, line in enumerate(rows):
            i, panel = divmod(j, 2)
            try:
                original.match_trace(frames[i], i, panel, json.loads(line))
            except ValueError as exc:
                self.assertEqual(panel, 1)
                self.assertIn('performer' if frames[i]['view'] == 4 else 'leftGlove', str(exc))
                occluded.append([i, 'detail', str(exc)])
        self.assertEqual([e[0] for e in occluded], [*range(30, 42), *range(44, 63)])
        self.assertEqual(occluded, [e for e in report['flags'] if len(e) == 3])

    def test_d4_normal_projection_without_the_wall(self):
        for s in self.sequence:
            if s['view'] != 4:
                continue
            pts = ref.geometry(s, 1)
            self.assertGreater(min(ref.margin(pts[k], 1) for k in ref.required(s, 1))*375/1080, 26)
            u = ref.rig.sub(pts['leftShoulder'], pts['leftElbow'])
            v = ref.rig.sub(pts['leftWrist'], pts['leftElbow'])
            self.assertAlmostEqual(math.hypot(*u)*114/1080, 30)
            self.assertAlmostEqual(math.hypot(*v)*114/1080, 27)
            cosine = ref.rig.dot(u, v)/(math.hypot(*u)*math.hypot(*v))
            self.assertAlmostEqual(math.degrees(math.acos(cosine)), s['angle'])
            self.assertLess(math.cos(math.radians(s['detail'][3])), 0)

    def test_d5_fixed_wrist_visible_swivel_and_arrow(self):
        path = []
        root = None
        for s in self.sequence:
            if s['view'] != 5:
                continue
            p = ref.geometry(s, 1)
            shoulder, wrist, elbow = (p[k] for k in ('leftShoulder', 'leftWrist', 'leftElbow'))
            root = root or (shoulder, wrist)
            self.assertEqual(root, (shoulder, wrist))
            self.assertGreater(math.dist(elbow, wrist)*375/1080, 64)
            self.assertGreater((wrist[0]-p['leftPlate'][0])*375/1080, 41)
            self.assertLess(shoulder[0]+30, 679)  # left of the TWO BONE IK legend
            tip = [x+6*d for x, d in zip(s['leftElbow'], s['bend'])]
            self.assertGreater(ref.margin(ref.project(tip, s['detail'], 1), 1)*375/1080, 18)
            path.append(elbow)
        self.assertEqual(len(path), 121)
        self.assertEqual(path[0], path[-1])
        self.assertGreater(math.dist(path[0], path[60])*375/1080, 47)

    def test_all_280_panels_and_strict_local_surface_checks(self):
        for i, s in enumerate(self.rows):
            for panel in (0, 1):
                detail = panel == 1 and s['view'] in (4, 5)
                row = dict(synthetic(s, i, panel), axis=[255]*4, spots=[1500, 900] if detail else [])
                out = v2.match_trace(s, i, panel, row)
                self.assertEqual(out['panelY'], [255]*4)
                for offset in range(4):
                    axis = row['axis'].copy()
                    axis[offset] = -255
                    with self.assertRaises(ValueError):
                        v2.match_trace(s, i, panel, dict(row, axis=axis))
                if detail:
                    for pair in ([0, 900], [250, 0], [300, 2500], [20000, 400], []):
                        with self.assertRaises(ValueError):
                            v2.match_trace(s, i, panel, dict(row, spots=pair))
                    row['visible'][0] += row['visible'][2]
                    row['visible'][2] = 0
                    with self.assertRaisesRegex(ValueError, 'Occlusion'):
                        v2.match_trace(s, i, panel, row)

    def test_correction_is_native_to_both_passes(self):
        shader, script = [(v2.P/(name+'.txt')).read_text('utf8') for name in v2.staged]
        self.assertEqual(shader.count('#pragma vertex Project111'), 2)
        self.assertIn('#if UNITY_UV_STARTS_AT_TOP', shader)
        self.assertIn('y=-y;', shader)
        self.assertIn('o.pos=float4(p.x/540-1,y,depth,1)', shader)
        self.assertIn('Assets/Editor/Concertina111V2.shader', script)
        self.assertIn('public static void RunV2()', script)
        self.assertIn('string path=Root+"v2-"+key;', script)
        self.assertIn('if(panel!=1 || q.s.view!=4)Backdrop(barrel);', script)
        self.assertIn('png.ReadPixels(crop,0,panel==0?432:0,false)', script)
        self.assertLess(script.index('NearbyV2(raw,Screen(q.le),1)'), script.index('Mark(q,panel)'))
        self.assertIn('ProbeV2(material,targets[1],raw[1])', script)
        self.assertIn('ProbeV2(material,targets[0],raw[0])', script)


if __name__ == '__main__':
    unittest.main()
