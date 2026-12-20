import unittest

import contrast103 as contrast
import lesson103 as lesson
from series import read


class CutTests(unittest.TestCase):
    def setUp(self):
        self.job = read(lesson.TIMING)
        self.lines = read(lesson.PLAN)['lines']

    def test_flight_continuity_and_false_repeat(self):
        rows = [dict(frame=cue['start']+j,shot=cue['shot'],sourcePts=t)
                  for cue in self.job['cues'] for j,t in enumerate(cue.get('sourcePts',[]))]
        films = dict(decision=dict(fullFrameLog=self.job['fullFrameLog'],scale='1/90000',
                                   originalAudio=False),frames=rows)
        windows = contrast.map_cuts(self.job,films)
        self.assertEqual([(p['first'],p['last'])for p in windows],[(0,209),(210,389),(6087,6326)])
        rows[-3]['sourcePts']=rows[-1]['sourcePts']
        with self.assertRaises(AssertionError):
            contrast.map_cuts(self.job,films)

    def test_each_term_survives_caption_tile(self):
        for first,last,shot,title in lesson.CAPTIONS:
            c = self.job['cues'][first-1]
            line = self.lines[first-1]
            frame = lesson.layout.captioned(lesson.label(c,line))
            check = contrast.check_title(frame,c,line)
            self.assertEqual(check['chapter'],title)
            self.assertEqual(check['overlap'],1)
            with self.assertRaises(ValueError):
                contrast.check_title(lesson.layout.label(c,line),c,line)
