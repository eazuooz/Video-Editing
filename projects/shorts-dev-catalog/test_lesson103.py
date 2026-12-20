import unittest

from PIL import ImageChops
import lesson103 as lesson
from series import read


class Lessons(unittest.TestCase):
    def test_reference_and_voice_ranges(self):
        table = lesson.checked()
        self.assertEqual(len(table),14)
        self.assertEqual(sum(b-a for item in table for a,b in item['cutFrames']),6327)
        for item in table:
            self.assertLess(item['sample'],39.366667)
            self.assertLess(item['ref'][0],item['sample'])
            self.assertLess(item['sample'],item['ref'][1])
            self.assertTrue(any(a<=item['frame']<b for a,b in item['cutFrames']))

    def test_caption_geometry(self):
        experiment = read(lesson.TIMING)
        lines = read(lesson.PLAN)['lines']
        for first,last,shot,term in lesson.CAPTIONS:
            length = sum(row['count'] for row in experiment['cues'][first-1:last])
            self.assertGreater(length,150)
            for i in {first,last}:
                c = experiment['cues'][i-1]
                self.assertEqual(lesson.chapter(c),term)
                self.assertEqual(c['shot'],shot)
                src = lesson.layout.label(c,lines[i-1])
                updated = lesson.label(c, lines[i-1])
                a,b,x,y = ImageChops.difference(src,updated).getbbox()
                self.assertGreaterEqual(a,98)
                self.assertLessEqual(x,982)
                self.assertGreaterEqual(b,300)
                self.assertLessEqual(y,389)
                self.assertLessEqual(abs((x+a)/2-540),5)

    def test_original_label_and_cat(self):
        for i in (2,55):
            c = read(lesson.TIMING)['cues'][i-1]
            line = read(lesson.PLAN)['lines'][i-1]
            self.assertIsNone(ImageChops.difference(lesson.layout.label(c,line),lesson.label(c,line)).getbbox())

    def test_drift(self):
        with self.assertRaises(ValueError):
            lesson.chapter(dict(id=27,shot='D3'))
        j = read(lesson.TIMING)
        j['cues'][5]['start'] += 1
        with self.assertRaises(AssertionError):
            lesson.coverage(j,read(lesson.LISTENED))
