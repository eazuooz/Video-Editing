"""Local fixtures only. No capture, files, reservations, or voice work."""
import unittest
from unittest.mock import patch

import prep119 as p


class Evidence(unittest.TestCase):
    def test_only_positive_support_for_the_requested_part(self):
        def hit(method='solver', force=2, item=11, normal=1, tread=0):
            return dict(method=method, item=item, impulse={'y':force}, normal={'y':normal}, tread=tread)
        frames = [dict(tick=54,hits=[hit('offset'), hit('overlap'), hit(force=0), hit(normal=-1)]),
                  dict(tick=55,hits=[hit(item=10), hit(force=0), hit(tread=1)])]
        self.assertEqual(p.support(frames,11),(55,1))
        with self.assertRaises(ValueError):
            p.support(frames,12)

    def test_actual_impulses_align_with_separate_cues_and_the_next_start(self):
        starts = dict(levelBalls=32,stairs=34)
        for cue, limits in {34:(0,33),35:(33,33),36:(33,35),37:(35,56),
                            38:(0,32),39:(32,35),40:(35,38),41:(38,68)}.items():
            observed = [p.scheduled(cue,pos,starts)[1] for pos in range(61)]
            self.assertEqual((observed[0],observed[-1]),limits)
            self.assertEqual(sorted(observed),observed)
        for cue,pos,tick in ((34,59,32),(37,18,41),(41,20,48),(41,34,55)):
            self.assertEqual(p.scheduled(cue,pos,starts)[1],tick)
        self.assertEqual(p.score119.resolve(p.score119.pose(34,60),starts),32)
        with self.assertRaises(ValueError):
            p.scheduled(39,61,starts)

    def test_new_pilot_rows_do_not_claim_a_reused_frame(self):
        lesson = dict(lines=[dict(shot='D9',ko='두 인형 모두 오른발부터,') for _ in range(39)])
        sample = dict(id=40,time=35,view=9,frame=124,exposures=[35]*4)
        with patch.object(p,'EVENTS',{39:('오른발부터',(35,))}):
            result, = p.landmarks(lesson,[sample],{'stairs':34})
            self.assertEqual(result['sampleCandidates'],[])
            self.assertEqual(result['adjacentCandidates'],[124])
            self.assertFalse(result['needsSample'])
            for update in [dict(time=34),dict(id=38),dict(view=8),dict(exposures=[0,35,0,35])]:
                result, = p.landmarks(lesson,[dict(sample,**update)],{'stairs':34})
                self.assertTrue(result['needsSample'])
            lesson['lines'][-1]['ko']='다른 말'
            with self.assertRaises(ValueError):
                p.landmarks(lesson,[sample],{'stairs':34})

    def test_game_candidate_is_not_an_observed_timestamp(self):
        prior = dict(src=p.CLIP,crop=[620,20,954,880],sourceSec=[303.,306.866667],f60=[0,232])
        game = dict(clip=p.CLIP,confirmed=False,cues=[1,2,3],reshoot='find one soldier',
                    oldCrop=prior['crop'],sourceFrames60=[18180,18412],sourceSec=prior['sourceSec'],
                    nominalPtsFrameRange=[18162,18394])
        slot = p.candidate('G1',game,prior)
        self.assertEqual(slot['viewportXYWH'],[605,0,984,984])
        self.assertFalse(slot['confirmed'])
        self.assertFalse(slot['sourceAudio'])
        self.assertIsNone(slot['sourcePts'])
        for update in [dict(confirmed=True),dict(clip='other'),dict(nominalPtsFrameRange=[18180,18412]),
                       dict(sourceFrames60=[18180,18413])]:
            with self.assertRaises(ValueError):
                p.candidate('G1',dict(game,**update),prior)

    def test_text_order_and_spoken_game_name(self):
        shots = p.ORDER + ['G3']*(67-len(p.ORDER))
        lines = [dict(id=i,shot=shot,ko='질문',en='Question') for i,shot in enumerate(shots,1)]
        lesson = dict(n=119,game='탭스',gameEn='Totally Accurate Battle Simulator',lines=lines,
                      title='탭스에서 왜? #a #b #c #d #e',titleEn='Why in TABS? #a #b #c #d #e')
        self.assertEqual(len(p.scenes(lesson)),18)
        with self.assertRaises(ValueError):
            p.scenes(dict(lesson,title='왜? #탭스 #b #c #d #e'))
        lines[-1]['en']=' '
        with self.assertRaises(ValueError):
            p.scenes(lesson)


if __name__ == '__main__':
    unittest.main()
