"""Check the intended narration against the raw timeline before accepting any rendered pair."""
import unittest
import lesson110 as lesson
from series import P, read, sha


class LightStudy(unittest.TestCase):
    def setUp(self):
        self.plan=read(lesson.PLAN)
        gate=read(P/'trials/110-voice-gate.json')
        self.cues=read(lesson.ROOT/gate['timingPath'])['cues']
        self.reference=[dict(id=c['id'],ko=line['ko'],start=c['start'],end=c['start']+c['count'])
                        for c,line in zip(self.cues,self.plan['lines'],strict=True)]

    def test_intervals_and_clocks(self):
        study=lesson.compare(self.reference)
        self.assertEqual(len(study['comparison']),8)
        self.assertEqual([(s['first'],s['last']) for s in study['gameWindows']],[(0,203),(4402,4761)])
        self.assertEqual(study['gameWindows'][1]['startMs'],43900)
        self.assertEqual(study['gameWindows'][1]['lastMs'],49883.33333)
        self.assertEqual(study['comparison'][-1]['cutFrames'][-1][-1],8712)

    def test_plank_cue_cannot_move(self):
        self.reference[51]['start']+=1
        with self.assertRaises(ValueError):
            lesson.compare(self.reference)

    def test_game_is_a_question_not_an_offscreen_claim(self):
        self.reference[31]['ko']='해가 화면에서 사라졌어요.'
        with self.assertRaises(ValueError):
            lesson.compare(self.reference)

    def test_original_audio_and_repeated_pts(self):
        cue=self.cues[0]
        cue['sourceAudio']=True
        with self.assertRaises(ValueError):
            lesson.game_windows(self.plan['gameShots'],self.cues)
        cue['sourceAudio']=False
        cue['sourcePts'][2]=cue['sourcePts'][1]
        with self.assertRaises(ValueError):
            lesson.game_windows(self.plan['gameShots'],self.cues)

    def test_copy_and_credit(self):
        info=read(P/'trials/110-copy-v1.json')
        self.assertEqual(info['plan'],sha(lesson.PLAN))
        self.assertEqual(info['ko']['title'],self.plan['title'])
        for lang in ('ko','en'):
            text=info[lang]['description']
            self.assertIn('Replay Library · Zyphon',text)
            self.assertIn('https://www.youtube.com/watch?v=n-K89JlUang',text)
            self.assertIn('https://www.youtube.com/shorts/J8X7_iSKYw8',text)
            self.assertTrue(text.endswith('Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'))
            self.assertEqual(info[lang]['title'].count('#'),5)
            self.assertLessEqual(len(info[lang]['title']),100)
