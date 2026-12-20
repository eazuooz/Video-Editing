"""CPU-only regressions for the basin orientation and unchanged controls."""
import json
import unittest
from unittest.mock import patch

from PIL import Image

import pilot113 as base
import pilot113_v2 as v2


class OldRows:
    """Address existing image rows. Crops are only used for order-free statistics."""

    def __init__(self, pic, tile=None):
        self.pic = pic
        self.height = 1080 if tile is None else 375
        self.x = 0 if tile is None else tile % 3 * 375
        self.y = 0 if tile is None else tile // 3 % 3 * 375

    def getpixel(self, xy):
        x, y = xy
        return self.pic.getpixel((self.x+x, self.y+self.height-1-y))

    def crop(self, box):
        x, y, right, bottom = box
        return self.pic.crop((self.x+x, self.y+self.height-bottom,
                              self.x+right, self.y+self.height-y))


class BasinV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(v2.ref.pilot())
        cls.name = 'basin113-'+v2.PREVIOUS
        cls.folder = v2.W/cls.name
        cls.report = v2.read(v2.root/(cls.name+'-check.json'))
        cls.trace = [json.loads(r) for r in (cls.folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]

    def test_check_is_read_only_and_preserves_all_shots(self):
        with patch.object(v2, 'write_once', side_effect=AssertionError), \
             patch.object(v2, 'once', side_effect=AssertionError), \
             patch.object(v2, 'reserve', side_effect=AssertionError), \
             patch.object(v2.subprocess, 'Popen', side_effect=AssertionError):
            key, cfg, settings, score = v2.prepare()
            prior, old, original_settings, original_score = base.prepare()
        self.assertNotEqual(key, prior)
        self.assertEqual((prior, old), (v2.PREVIOUS, self.report['inputs']))
        self.assertEqual(cfg['previousCheck'], v2.PREVIOUS_CHECK)
        self.assertEqual(cfg['baseDriver'], old['driver'])
        self.assertEqual((settings, score), (original_settings, original_score))
        self.assertEqual(cfg['count'], 179)
        self.assertFalse(cfg['gameFootageReviewed'])
        self.assertEqual(set(cfg['unity']) - set(old['unity']), set(v2.staged))
        for k, v in old['unity'].items():
            self.assertEqual(cfg['unity'][k], v)
        for fn in ('match', 'calibration', 'compare_controls', 'pixels375'):
            self.assertIs(getattr(v2, fn), getattr(base, fn))

    def test_shader_changes_only_output_y_and_name(self):
        old = (v2.P/'Basin113.shader.txt').read_text('utf8')
        new = (v2.P/'Basin113_v2.shader.txt').read_text('utf8')
        a, b = new.index('    // Deck,'), new.index('    o.tint=')
        self.assertIn('float clipY=1-p.y/540;', new[a:b])
        self.assertIn('#if UNITY_UV_STARTS_AT_TOP\n      clipY=-clipY;\n    #endif', new[a:b])
        self.assertIn('o.pos=float4(p.x/540-1,clipY,depth,1);', new[a:b])
        restored = new[:a]+'    o.pos=float4(p.x/540-1,1-p.y/540,depth,1);\n'+new[b:]
        self.assertEqual(restored.replace('Basin113_v2"', 'Basin113"').strip(), old.strip())
        cs = (v2.P/'Basin113_v2.cs.txt').read_text('utf8')
        self.assertIn('Root+"v2-"+key', cs)
        self.assertIn('Assets/Editor/Basin113_v2.shader', cs)
        self.assertLess(cs.index('CheckAxesV2(mat,raw)'), cs.index('Frame(s,serial++'))
        self.assertIn('data[(1079-rows[i])*1080+x]', cs)

    def test_all_original_panels_fail_on_actor_half(self):
        self.assertEqual(v2.sha(self.folder/'trace.jsonl'), self.report['trace'])
        self.assertEqual(len(self.trace), 252)
        geometry = base.calibration((self.folder/'geometry.csv').read_text('utf-8-sig'))
        errors = []
        for row in self.trace:
            i, j = row['serial'], row['column']
            a = row['visible']
            self.assertEqual(a[2]+a[3], 0)
            self.assertGreaterEqual(a[7], 1000)
            if len(row['actors']) == 2:
                self.assertGreaterEqual(a[8], 1000)
            with self.assertRaisesRegex(ValueError, 'Occluded water or performer') as err:
                v2.match(self.rows[i], i, j, row, geometry)
            errors.append([i, j, str(err.exception)])
        self.assertEqual(errors, self.report['flags'])

    def test_actual_marker_centres_are_at_1079_minus_y(self):
        for i in (0, 13, 33, 54, 75, 123, 141, 172):
            path = self.folder/f'{i:05}.png'
            self.assertEqual(v2.sha(path), self.report['frames'][path.name])
            with Image.open(path) as image:
                for r in (row for row in self.trace if row['serial'] == i):
                    actors = [dict(slot=a['slot'], support=a['foot'], xy=a['screen']) for a in r['actors']]
                    args = self.rows[i], r['column'], dict(actors=actors)
                    self.assertRaisesRegex(ValueError, 'Shoe marker', v2.shoes, *args, image)
                    self.assertEqual(len(v2.shoes(*args, OldRows(image))), len(actors))

    def test_original_phone_checks_on_correct_side_of_divider(self):
        panels = 0
        for start in range(0, len(self.rows), 9):
            name = self.name+f'-sheet-{start//9:02}.png'
            path = v2.root/name
            self.assertEqual(v2.sha(path), self.report['sheets'][name])
            with Image.open(path) as sheet:
                for i, shot in enumerate(self.rows[start:start+9]):
                    for j in range(len(shot['panels'])):
                        base.pixels375(shot, j, OldRows(sheet, i))
                        panels += 1
        self.assertEqual(panels, 252)

    def test_boundary_requires_both_passes(self):
        good = [255, 240, 251, 255] * 2
        encode = lambda values: ','.join(map(str, values))
        measured = v2.orientation(encode(good))
        self.assertEqual(measured['rows'], [32, 479, 480, 1047])
        self.assertEqual(measured['scene'], measured['guide'])
        for invalid in [good[:-1], good+[255], [-255]*8, [256]*8]:
            self.assertRaises(ValueError, v2.orientation, encode(invalid))
        for i in range(8):
            bad = good.copy()
            bad[i] = 239
            self.assertRaises(ValueError, v2.orientation, encode(bad))

    def test_closing_frame_clears_only_markers(self):
        end = self.rows[-1]
        self.assertEqual((end['id'], end['frame']), (54, 64))
        self.assertEqual(v2.shoes(end, 1, {}, None), [])
        actor = dict(slot=0, support=0, xy=[200, 480])
        self.assertRaisesRegex(ValueError, 'outside front', v2.shoes, self.rows[0], 0,
                               dict(actors=[actor]), None)


if __name__ == '__main__':
    unittest.main()
