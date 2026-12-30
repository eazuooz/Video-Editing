"""Text metrics and mocked panel calls. No image creation, decode or playback."""
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import labels115 as labels


def pose(cue, tick):
    if 12 <= cue <= 15:
        return labels.drop115.pose(cue, tick)
    return labels.score115.pose(cue if cue <= 11 else cue-4, tick)


def strings(cue, tick, yes, lang='ko', **kw):
    return labels.captions(pose(cue, tick), lang, cue=cue, reached=yes, **kw)


class Labels115(unittest.TestCase):
    def test_anchors_and_text_widths(self):
        lesson = json.loads((Path(__file__).parent/'drafts/115-lesson-v2.json').read_bytes())
        lines = [x for x in lesson['lines'] if x['shot'].startswith('D')]
        self.assertEqual(list(labels.ANCHORS), [x['id'] for x in lines])
        for item in lines:
            i = item['id']
            word, t = labels.ANCHORS[i]
            self.assertEqual(word, lesson['cueActions'][str(i)]['spokenKo'])
            self.assertEqual(t == 0, item['ko'].startswith(word))
            for lang in ('ko', 'en'):
                for k, yes in [(0, False), (max(t-1, 0), False), (t, True), (60, True)]:
                    names = strings(i, k, yes, lang)
                    widths = (860, 860) if len(names) == 2 else (860, 395, 395)
                    for j, (s, width) in enumerate(zip(names, widths, strict=True)):
                        x, _, r, _ = labels.guide.font(38 if j else 39).getbbox(s)
                        self.assertLessEqual(r-x, width, (i, s))

    def test_reveal_only_when_spoken(self):
        for lang, side, mark, line in [('ko', '옆으로', '흰 점', '한 줄'), ('en', 'sideways', 'White dot', 'in a row')]:
            self.assertNotIn(side, strings(11, 23, False, lang)[1])
            self.assertIn(side, strings(11, 24, True, lang)[1])
            self.assertNotIn(mark, strings(23, 60, True, lang)[0])
            self.assertNotIn(mark, strings(24, 35, False, lang)[0])
            self.assertIn(mark, strings(24, 36, True, lang)[0])
            self.assertNotIn(line, strings(15, 35, True, lang)[0])
            self.assertNotIn(line, strings(15, 36, False, lang)[0])
            self.assertIn(line, strings(15, 36, True, lang)[0])
            self.assertEqual(strings(15, 0, False, lang)[1:], strings(15, 36, True, lang)[1:])
            self.assertNotIn('12', strings(43, 29, False, lang)[1])
            self.assertIn('12', strings(43, 30, True, lang)[1])
            self.assertNotIn('99', strings(39, 0, True, lang, value_reached=False)[1])
            self.assertIn('99', strings(39, 60, True, lang, value_reached=True)[1])
            self.assertNotIn('9', strings(39, 60, True, lang)[2])
            self.assertNotIn('9', strings(40, 0, True, lang, value_reached=False)[2])
            self.assertIn('9', strings(40, 60, True, lang)[2])
        self.assertNotIn('남은', strings(14, 47, True)[0])
        self.assertIn('남은', strings(14, 48, True)[0])

    def test_preserve_frame_and_trace_on_hold(self):
        row = pose(6, 0)
        trace = [{}, {'boards': [{'origin': [540, 225], 'scale': 45}]}]
        image = object()
        pen = Mock()
        with patch.object(labels.guide_drop115, 'panel') as panel, \
             patch.object(labels.ImageDraw, 'Draw', return_value=pen), patch.object(labels.guide, 'text'):
            for tick in (0, 20, 40):
                out = labels.panel(image, row, trace, frame=12, cue=6, reached=True, tick=tick)
                self.assertIs(out, panel.return_value)
                panel.assert_called_with(image, row, trace, 'ko', frame=12)
        centers = [c.args[0][0] for c in pen.rectangle.call_args_list if c.kwargs.get('outline')]
        self.assertEqual(len(centers), 3)
        self.assertTrue(centers[1] < centers[0] < centers[2])
        self.assertEqual(row['tick'], 0)
        with self.assertRaises(ValueError):
            labels.requested(pose(13, 2), 17, 2)
        with self.assertRaises(ValueError):
            labels.requested(pose(12, 0), 12, 12)
        with self.assertRaises(ValueError):
            strings(40, 10, False, value_reached=True)
        with self.assertRaises(ValueError):
            strings(45, 1, 1)


if __name__ == '__main__':
    unittest.main()
