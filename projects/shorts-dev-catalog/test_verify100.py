"""Numerical and metadata-only checks. No captures, media decoding or file writes."""
from fractions import Fraction
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np

import verify100 as v


class Masters(unittest.TestCase):
    def test_exact_clock(self):
        f = SimpleNamespace(pts=13000, time_base=Fraction(1, 60000),
                            format=SimpleNamespace(name='yuv420p'), height=1920, width=1080)
        v.check_clock(f, 13)
        for k, value in (('pts', 12999), ('pts', None), ('height', 1080), ('width', 1920),
                         ('format', SimpleNamespace(name='yuv444p'))):
            bad = SimpleNamespace(**{**vars(f), k: value})
            self.assertRaises(ValueError, v.check_clock, bad, 13)
        self.assertRaises(ValueError, v.check_clock, f, 12)

    def test_two_language_boundaries(self):
        subs = [dict(id=1, start=0, end=1, ko='왼쪽', en='Left'),
                dict(id=2, start=1, end=60, ko='오른쪽', en='Right')]
        for lang in ('ko', 'en'):
            a, b = [row[lang] for row in subs]
            text = (f'1\n00:00:00,000 --> 00:00:00,017\n{a}\n\n'
                    f'2\n00:00:00,017 --> 00:00:01,000\n{b}\n')
            self.assertEqual(v.check_srt(text, subs, lang), 60)
            for bad in (text.replace('017', '016'), text.replace(a, b), text.split('\n\n')[0]):
                self.assertRaises(ValueError, v.check_srt, bad, subs, lang)

    def test_title_and_credits_without_media(self):
        plan = v.read(v.P/'plans/100.json')
        game = v.read(v.P/'trials/100-game-study.json')['source']
        ref = v.source('B45')
        for lang in ('ko', 'en'):
            name = f'description.{lang}.txt'
            path = v.v3/'output/01'/name
            self.assertEqual(v.sha(path), v.read(v.prev/'delivery.json')['01']['files'][name])
            template = path.read_text('utf-8-sig')
            title, desc = v.metadata_text(lang, template, plan, ref, game)
            self.assertTrue(len(title) <= 100 and title.count('#') == 5)
            self.assertIn('BeamNG · Vehicle Handling in BeamNG.drive\n'+game['url'], desc)
            self.assertIn(ref['url'], desc)
            self.assertTrue(desc.endswith(v.MUSIC_URL))
            self.assertNotIn('Dan Allen Gaming', desc)
            self.assertNotIn('Creative Commons', desc)
            for url in plan['docs']:
                self.assertEqual(desc.count(url), 1)
            self.assertRaises(ValueError, v.metadata_text, lang, template+'extra', plan, ref, game)
            self.assertRaises(ValueError, v.metadata_text, lang, template, plan, ref,
                              dict(game, author='Different'))

    def test_both_cameras_and_projection_scale(self):
        state = v.score100.pose(2, 10)
        parts = [dict(frame='15', id='2', tick='10', panel=str(j), view='1', pX='540',
                      pY=str(270+540*j), qX='12', qY=str(12+540*j), rX='1068', rY=str(528+540*j))
                 for j in (0, 1)]
        centres = v.centres_of(parts, state, 15)
        self.assertEqual(centres.tolist(), [[492, 276], [70, 70], [914, 482],
                                            [492, 768], [70, 562], [914, 974]])
        self.assertRaises(ValueError, v.centres_of, parts[::-1], state, 15)
        self.assertRaises(ValueError, v.centres_of, parts, state, 16)
        for key, bad in (('pX', 'nan'), ('pY', '270'), ('view', '2'), ('tick', '11')):
            changed = [parts[0], {**parts[1], key: bad}]
            self.assertRaises(ValueError, v.centres_of, changed, state, 15)

    def test_every_game_pair_and_crop(self):
        plan = v.read(v.P/'plans/100.json')
        source = set()
        for i, name in zip(v.GAME_IDS, v.cue.GAMES, strict=True):
            self.assertEqual(plan['lines'][i-1]['shot'], name)
            points = plan['gameShots'][name]['cuts'][0]['pts']
            c = dict(id=i, shot=name, start=100, sourcePts=[t for t in points for _ in range(2)])
            for local, point in enumerate(c['sourcePts']):
                source.add(point)
                box = list(v.vanfocus100.box_for(100, name, local//2))
                row = dict(frame=100+local, shot=name, id=i, sourcePts=point,
                           sourceIndex=local//2, detailBox=box)
                markers = v.game_match(row, c, local)
                self.assertEqual(len(markers), 7)
                self.assertTrue(all(12 < x < 972 and 12 < y < 972 for x, y in markers))
            for key, bad in [('sourcePts', -1), ('frame', 100), ('detailBox', [420, 0, 1080, 1080])]:
                self.assertRaises(ValueError, v.game_match, {**row, key: bad}, c, local)
        self.assertEqual(len(source), 816)

    def test_held_ticks_and_physical_events(self):
        samples = {i: v.report_state(v.score100.pose(i, t)) for i, t in v.TICKS.items()}
        self.assertEqual(len(samples), 62)
        self.assertEqual({i for i, t in v.TICKS.items() if t == 30}, set(v.cue.HOLDS))
        v.check_passages(samples.__getitem__)
        samples[34]['travel'] = 12
        self.assertRaises(ValueError, v.check_passages, samples.__getitem__)
        for i, pair in [(21, (5, 15)), (27, (19, 20)), (63, (36, 37))]:
            a, b = [v.score100.pose(i, t) for t in pair]
            v.check_event(i, a)
            v.check_event(i, b)
            self.assertRaises(ValueError, v.check_event, i, dict(a, tick=b['tick']))

    def test_colour_and_pane_comparisons(self):
        # Tiny integer arrays exercise the same luma, RGB and correlation arithmetic.
        ref = np.arange(64*64*3, dtype=np.int16).reshape(64, 64, 3) % 256
        image = ref.astype(np.uint8)
        patches = v.patch_errors(image, ref, ref, [(32, 32), (9, 9)])
        self.assertEqual(patches, [(0., 0., 0.)]*2)
        self.assertRaises(ValueError, v.patch_errors, image, ref, ref, [(8, 9)])
        raw, luma, native = v.patch_errors(image, ref-5, ref-2, [(32, 32)])[0]
        self.assertEqual((raw, native), (5., 2.))
        self.assertAlmostEqual(luma, 5.)
        box = 0, 0, 64, 64
        err, corr = v.compare_view(image, ref, box)
        self.assertEqual(err, 0.)
        self.assertAlmostEqual(corr, 1.)
        self.assertLess(v.compare_view(255-image, ref, box)[1], 0)
        self.assertRaises(ValueError, v.compare_view, np.zeros_like(image), ref, box)
        self.assertRaises(ValueError, v.compare_view, image, ref, (20, 20, 64, 64))

    def test_missing_caption_wrong_text_or_clean_residue(self):
        blank = np.zeros((80, 160, 3), np.uint8)
        card = blank.copy()
        card[15:65, 35:125] = 250
        changed = card.copy()
        changed[26:55, 65:95] = 5
        stroke = card.copy()
        stroke[26:36, 66:72] = 5
        self.assertEqual(v.check_tile(blank, blank, False), 0)
        self.assertEqual(v.check_tile(card, card, True), 0)
        for actual, expected, shown in ((card, blank, False), (blank, card, True),
                                        (changed, card, True), (stroke, card, True)):
            self.assertRaises(ValueError, v.check_tile, actual, expected, shown)

    def test_audio_guard_synthetic_metadata(self):
        p = SimpleNamespace(pts=0, time_base=Fraction(1, 48000), samples=1024,
                            to_ndarray=lambda: np.zeros((2, 10), dtype=np.float32))
        q = SimpleNamespace(**{**vars(p), 'pts': 1024})
        stream = SimpleNamespace(codec_context=SimpleNamespace(name='aac', sample_rate=48000),
                                 layout=SimpleNamespace(channels=[1, 2]), duration=1600,
                                 time_base=Fraction(1, 48000))
        with patch.object(v.av, 'open') as opened:
            media = opened.return_value.__enter__.return_value
            media.streams.audio = [stream]
            media.decode.return_value = [p, q]
            self.assertEqual(v.compare_audio('synthetic', 2)['decodedSamples'], 2048)
            self.assertRaises(ValueError, v.compare_audio, 'synthetic', 3)
            q.pts += 1
            self.assertRaises(ValueError, v.compare_audio, 'synthetic', 2)


if __name__ == '__main__':
    unittest.main()
