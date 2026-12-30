"""Check the lesson-to-clock and review page before the master is staged."""
from copy import deepcopy
import unittest

import package113 as packet
import lesson113 as lesson
from series import read,sha,P

class Lesson(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=read(lesson.PLAN)
        cls.subs=read(packet.finish.QA/'subtitles.json')
        cls.cues=read(lesson.CLOCK)['cues']

    def test_reference_map(self):
        proof=lesson.compare(self.subs)
        self.assertEqual(len(proof['comparison']),8)
        self.assertEqual(sum(x['unique'] for x in proof['gameWindows']),569)
        self.assertEqual(proof['comparison'][-1]['cutFrames'][-1][-1],5906)
        self.assertEqual(sha(packet.finish.encoder.STUDY),packet.finish.PINS['trials/113-assembly-source.json'])
        self.assertEqual(sha(lesson.CLOCK),read(packet.finish.encoder.STUDY)['timing'])

    def test_unbound_cut(self):
        cues=deepcopy(self.cues)
        cues[2]['sourcePts'][0]+=256
        with self.assertRaisesRegex(ValueError,'Different cut'):
            lesson.game_windows(self.plan['gameShots'],cues)

    def test_titles(self):
        packet.check_sources()
        raw=packet.page(self.plan['title'],packet.FILES).decode('utf8')
        self.assertIn('1분 38.43초',raw)
        links=packet.Links()
        links.feed(raw)
        self.assertEqual({p.name for p in links.paths},packet.FILES)
        self.assertTrue(all(p.parent==packet.FOLDER for p in links.paths))

    def test_safe_paths(self):
        qa,folder=packet.locate(packet.KEY)
        self.assertEqual(qa,packet.finish.QA)
        self.assertEqual(folder.resolve(),packet.D.resolve()/'work'/('edition113-'+packet.KEY))
        with self.assertRaisesRegex(ValueError,'key'):
            packet.locate('00000000000000000000')

    def test_subtitle_drift(self):
        wrong=deepcopy(self.subs)
        wrong[35]['start']+=1
        with self.assertRaisesRegex(ValueError,'Changed cue'):
            lesson.compare(wrong)

if __name__=='__main__':
    unittest.main()
