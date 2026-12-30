"""No RGB generation: test actual text metrics and replace the paint calls with spies."""
from copy import deepcopy
import json
import re
import unittest
from unittest.mock import patch

import exposure_cues117 as edit
import prep117_states as prep
import score117 as score


def states():
    for i in score.VIEWS:
        yield i, False, False if i in edit.FIRST else None
        if i in edit.FIRST:
            yield i, False, True
        yield i, True, True if i in edit.FIRST else None


class ExposureLabels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        review = json.loads(prep.pinned(prep.REVIEW, prep.REVIEW_SHA))
        cls.form = json.loads(prep.pinned(prep.DRAFT, review["draft"]))

    def test_whole_word_candidates(self):
        phrases = edit.phrases(self.form)
        self.assertEqual(len(phrases), 71)
        self.assertEqual(phrases[34], ("오른쪽으로", None))
        self.assertEqual(phrases[49], ("예순 장을", "서른 장"))
        self.assertEqual(phrases[61], ("육 도", "서른 장이면"))
        self.assertEqual(phrases[62], ("삼 도가", "예순 장이면"))
        self.assertEqual(phrases[64], ("구십 도로", None))
        for i in [34, 49, 62]:
            bad = deepcopy(self.form)
            bad["lines"][i-1]["ko"] += " " + (phrases[i][1] or phrases[i][0])
            with self.assertRaises(ValueError):
                edit.phrases(bad)

    def test_setup_has_its_own_strip(self):
        for lang in ("ko", "en"):
            after = edit.bands(34, True, lang=lang)
            x, y, word, size, _, box = after[-1]
            self.assertEqual((x, y, size), (492, 520, 38))
            self.assertIn("모형" if lang == "ko" else "Model", word)
            self.assertIn("30", word)
            self.assertIn("1/60", word)
            self.assertNotIn("1/60", " ".join(edit.labels(34, False, lang=lang)))
            self.assertGreater(size*375/1080, 13)
            left, top, right, bottom = box
            x1, x2 = [(z+48)*375/1080 for z in (left, right)]
            y1, y2 = [(z+396)*667/1920 for z in (top, bottom)]
            self.assertTrue(74 <= x1 < x2 <= 301 and 312 <= y1 < y2 <= 327)
            for i in range(35, 47):
                for spoken in (False, True):
                    label = " ".join(edit.labels(i, spoken, lang=lang))
                    self.assertIn("30", label)
                    self.assertIn("1/60", label)
                    if i < 43 or i == 43 and not spoken:
                        self.assertNotIn("16", label)
            self.assertNotIn("1/60", " ".join(edit.labels(47, False, lang=lang)))

    def test_all_guide_cells(self):
        # V3 final canvas is 1080x1920 with the 984 square at (+48,+396).
        # The camera rasters occupy [60,492) and [552,984) in local tile rows.
        self.assertEqual(len(list(states())), 129)
        for i, spoken, first in states():
            ko = edit.bands(i, spoken, first=first)
            en = edit.bands(i, spoken, first=first, lang="en")
            for a, b in zip(ko, en, strict=True):
                self.assertEqual(a[:2], b[:2])
                self.assertEqual(re.findall(r"\d+", a[2]), re.findall(r"\d+", b[2]))
                self.assertNotRegex(b[2], "[가-힣]")
            for cells in (ko, en):
                prev = {}
                for x, y, s, size, _, (left, top, right, bottom) in cells:
                    self.assertGreaterEqual(size*375/1080, 12)
                    self.assertTrue(top >= y-22 and bottom <= y+26, (i, s))
                    self.assertGreaterEqual(left - prev.get(y, 48), 12)
                    prev[y] = right
                    self.assertLessEqual(right, 924)

    def test_no_overlap_at_numeric_reveals(self):
        for i, spoken, first in states():
            v, c = edit._state(i, spoken, first)
            row = prep.resolve(self._fixed(i, spoken), i, 30, spoken)["row"]
            chips = list(edit._chips(row, v, c))
            for x, y, ko, en, color, size, room, chip in chips:
                self.assertNotRegex(en, "[가-힣]")
                self.assertEqual(re.findall(r"\d+", ko), re.findall(r"\d+", en))
                for string in (ko, en):
                    left, top, right, bottom = edit._bbox(x, y, string, size)
                    self.assertLessEqual(right-left, room)
                    self.assertTrue(60 < left <= right < 924)
                    if y == 610:  # The comparison board's first point starts at y=647.
                        self.assertTrue(579 < top and bottom < 647 and not chip)
                    elif y == 640:  # The shutter pointer begins at y=698.
                        self.assertTrue(552 < top-6 and bottom+6 < 698)
                    else:
                        # The frame border ends at 738. The post begins at
                        # 876 - 33*3*.8 = 796.8 in the 3x crop of D16.
                        self.assertTrue(y == 766 and top-6 > 738 and bottom+6 < 796.8)
            if i in (61, 62):
                self.assertEqual(len(chips), i-61+int(spoken))
            if i == 65:
                self.assertEqual(len(chips), 2 if spoken else 0)

    @staticmethod
    def _fixed(i, spoken):
        source = edit.base.source_cue(i, spoken)
        j = next(j for j, z in enumerate(prep.POSES) if z["id"] == source and z["tick"] == 30)
        return {"bindings": {i: {30: ("pilot", j)}}}

    def test_distinct_word_onsets(self):
        for i, first, end in ((49, "30", "60"), (61, "30", "1/60"), (62, "60", "1/120")):
            for lang in ("ko", "en"):
                lines = [" ".join(edit.labels(i, spoken, first=early, lang=lang)) for
                         spoken, early in [(False, False), (False, True), (True, True)]]
                if i == 62:
                    # The first column already contains the preceding 1/60 s.
                    lines = [s.split("|")[1] for s in lines]
                self.assertNotIn(first, lines[0])
                self.assertIn(first, lines[1])
                self.assertNotIn(end, lines[1])
                self.assertIn(end, lines[2])
            for early in (None, False, 1):
                with self.assertRaises(ValueError):
                    edit.labels(i, True, first=early)
        with self.assertRaises(ValueError):
            edit.labels(34, False, first=True)
        with self.assertRaises(ValueError):
            edit.labels(34, True, lang="xx")

    def test_delegate_calls_only(self):
        rgb, wrong, tile = object(), object(), object()
        with patch.object(edit.base, "panel", return_value=tile) as native, \
                patch.object(edit.ImageDraw, "Draw") as draw, patch.object(edit, "text") as paint:
            for i, spoken, first in states():
                row = prep.resolve(self._fixed(i, spoken), i, 30, spoken)["row"]
                for lang in ("ko", "en"):
                    draw.reset_mock()
                    paint.reset_mock()
                    self.assertIs(edit.panel(rgb, row, spoken, cue=i, wrong=wrong, lang=lang, first=first), tile)
                    native.assert_called_with(rgb, row, spoken, cue=i, wrong=wrong)
                    if 34 <= i <= 46:
                        self.assertEqual([c.args[0] for c in draw.return_value.rectangle.call_args_list],
                                         [(0, 0, 983, 59), (0, 492, 983, 551)])
                    if lang == "en":
                        self.assertTrue(paint.called)
                        for call in paint.call_args_list:
                            self.assertNotRegex(call.args[3], "[가-힣]")


if __name__ == "__main__":
    unittest.main()
