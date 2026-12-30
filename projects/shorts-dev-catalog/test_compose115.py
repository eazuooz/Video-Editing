"""Noita v3. Exercise the route, typography and clock without decoding images."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import compose115 as c


def fixture(plan):
    cues = []
    games = {k: iter(v['cuts'][0]['pts']) for k, v in plan['gameShots'].items()}
    start = 0
    for line in plan['lines']:
        i, shot = line['id'], line['shot']
        first, last = start+2, start+63
        cue = dict(line, start=start, count=65, captionStart=first, captionEnd=last,
                   start48=800*first-3, end48=800*last-1)
        if shot in games:
            cue['sourcePts'] = [next(games[shot]) for _ in range(65)]
        else:
            cue.update(clockFrames=[0, 0, *range(61), 60, 60],
                       anchorFrame=first+c.labels.ANCHORS[i][1])
            if i in (39, 40):
                cue['valueFrame'] = first+15
        cues.append(cue)
        start += 65
    return dict(n=115, plan=c.PLAN, fps=60, samples48=start*800-2, frames=start,
                gate=dict(acceptedRaw=True, listened=True, holds=[]),
                localReviewOnly=True, sourceAudio=False, cues=cues)


class Compose115(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = c.document(c.P/'plans/115.json')[0]
        cls.job = fixture(cls.plan)
        with patch.object(c.Image, 'open', side_effect=AssertionError('No media')):
            cls.native = c.resolve()

    def editor(self, game):
        with patch.object(c, 'resolve', return_value=self.native):
            return c.Composer(self.job, game=game)

    def test_type_and_captions(self):
        title, prompts, lines = c.layout(self.plan)
        self.assertLessEqual(max(*title, prompts), 884)
        self.assertEqual(len(lines), 47)
        self.assertEqual({i for i, words in lines.items() if len(words) == 2}, set(c.BREAKS))
        self.assertLessEqual(max(c.cut.font(49, False).getlength(part)
                                 for words in lines.values() for part in words), 790)

    def test_routing_keeps_camera_trace_and_clock(self):
        self.assertEqual(len(self.native), 41)
        self.assertEqual((self.native[14][48].frame, self.native[15][36].frame), (46, 51))
        for cue, samples in self.native.items():
            self.assertEqual(len(samples), 61)
            for tick, f in enumerate(samples):
                row = c.labels.requested(f.pose, cue, tick)
                self.assertEqual(row['tick'], tick)
                traces = [f.trace] if row['view'] == 12 else f.trace
                self.assertEqual([t['frame'] for t in traces], [f.frame] * (1 if 12 <= cue <= 15 else 2))
        self.assertEqual(self.native[12][0].pose['id'], self.native[16][0].pose['id'])
        self.assertNotEqual(self.native[12][0].path, self.native[16][0].path)

    def test_reject_changed_input_before_decode(self):
        sample = self.native[14][48]
        with patch.object(Path, 'read_bytes', return_value=b'wrong'), patch.object(c.Image, 'open') as decode:
            with self.assertRaisesRegex(ValueError, 'Changed native frame'):
                sample.read()
            decode.assert_not_called()

    def test_bad_clocks_and_text_fail_before_media(self):
        c._validate(self.job)
        for i, change in [
            (3, dict(ko='changed')), (4, dict(en='wrong')), (1, dict(start=1)),
            (14, dict(anchorFrame=1)), (15, dict(valueFrame=12)), (39, dict(valueFrame=1)),
            (43, dict(captionEnd=43)), (46, dict(count=66))
        ]:
            with self.subTest(cue=i), self.assertRaises(ValueError):
                job = deepcopy(self.job)
                job['cues'][i-1].update(change)
                c._validate(job)
        with self.assertRaisesRegex(ValueError, 'Premature'):
            job = deepcopy(self.job)
            job['cues'][13]['clockFrames'][49] = 48
            c._validate(job)
        with self.assertRaisesRegex(ValueError, 'source clock'):
            job = deepcopy(self.job)
            pts = job['cues'][1]['sourcePts']
            pts[:] = [v+256 for v in pts]
            c._validate(job)
        with self.assertRaisesRegex(ValueError, 'locked'):
            c._validate(dict(self.job, gate=dict(self.job['gate'], holds=['inspect'])))

    def test_forward_game_and_subtitle_gaps(self):
        game = Mock(return_value=Mock(mode='RGB', size=(1080, 1080)))
        editor = self.editor(game)
        with patch.object(c, 'label') as label, patch.object(c.cut, 'captioned') as sub:
            out = editor.pair(0)
            game.assert_called_once_with('G1', 64842*256)
            out.paste.assert_any_call('black', c.TILE)
            out.paste.assert_any_call(game.return_value.resize.return_value, c.PANEL)
            out.paste.reset_mock()
            self.assertIs(editor.frame(2), sub.return_value)
            self.assertEqual(out.paste.call_count, 1)
            self.assertIs(editor.frame(63, captioned=False), out.crop.return_value)
            out.crop.assert_called_once_with(c.CLEAN)
            out.paste.assert_any_call('black', c.TILE)
            label.assert_called_once()
            with self.assertRaises(ValueError):
                editor.pair(self.job['frames'])
            game.return_value.size = (1920, 1080)
            with self.assertRaises(ValueError):
                editor.pair(65)

    def test_measurement_drives_reveal_and_held_frame(self):
        editor = self.editor(Mock(side_effect=AssertionError('Unexpected game call')))
        with patch.object(c.Native, 'read') as read, patch.object(c.labels, 'panel') as panel:
            for i in (14, 15, 39, 40):
                cue = self.job['cues'][i-1]
                f = cue['anchorFrame']
                editor._panel(cue, f-1)
                self.assertFalse(panel.call_args.kwargs['reached'])
                editor._panel(cue, f)
                self.assertTrue(panel.call_args.kwargs['reached'])
                if i in (14, 15):
                    count = read.call_count
                    editor._panel(cue, f+1)
                    self.assertEqual(read.call_count, count)
                    self.assertEqual(panel.call_args.kwargs['tick'], c.labels.ANCHORS[i][1]+1)
                    self.assertEqual(panel.call_args.kwargs['frame'], 46 if i == 14 else 51)
                else:
                    self.assertFalse(panel.call_args.kwargs['value_reached'])
                    editor._panel(cue, cue['valueFrame'])
                    self.assertTrue(panel.call_args.kwargs['value_reached'])


if __name__ == '__main__':
    unittest.main()
