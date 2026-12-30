"""Use actual text receipts, simulated word timings and mocked media readers only."""
from copy import deepcopy
import unittest
from unittest.mock import Mock, patch

import compose120 as view
from test_clock120 import clock, fake_record, simulated


class TokenViews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = clock.takes_plan()
        data = simulated(cls.plan)
        with fake_record(data):
            cls.job = clock.build(data)[0]
        cls.routes,cls.bank = view.resolve()

    def compositor(self):
        with patch.object(view,'resolve',return_value=(self.routes,self.bank)):
            return view.Composer(self.job,game=Mock())

    def test_title_and_breaks(self):
        widths,longest,rows = view.layout(self.plan)
        self.assertLessEqual(max(longest,*widths),884)
        self.assertEqual([54,60,68],[i for i,lines in rows.items() if len(lines)==2])
        self.assertEqual(rows[68],['많아야 열두 개예요.','늦어도 열세 번째엔 막대가 나와요.'])
        self.assertEqual(len(rows),68)
        self.assertNotIn('열두',view.prompts(self.plan)['D11'])
        self.assertRaises(ValueError,view.layout,dict(self.plan,title='다른 영상'))

    def test_both_native_sources(self):
        self.assertEqual((len(self.routes),len(self.bank)),(3812,232+746))
        self.assertEqual(len({s for k,s in self.routes.values() if k=='pilot'}),112)
        self.assertEqual({s for k,s in self.routes.values() if k=='missing'},set(range(746)))
        self.assertNotIn((39,30),self.routes)
        for key in ((11,29),(11,30),(25,30),(39,29),(40,0),(42,29),(42,31),(54,12),(54,24),
                    (58,18),(60,24),(62,60),(63,0),(68,60)):
            native = self.bank[self.routes[key]]
            for camera in (0,1):
                self.assertEqual(view.score.scene(*key,camera)['items'],
                                 view.score.scene(*native.pose,camera)['items'])
        a,b = [self.bank[self.routes[42,t]] for t in (29,31)]
        self.assertNotEqual(a.pose,b.pose)
        self.assertEqual(a.digest,b.digest)
        with patch.object(view.inspect_pairs,'read_frame',return_value=(None,'0'*64)):
            self.assertRaisesRegex(ValueError,'Changed token',a.read)

    def test_secondary_words_change_the_guide(self):
        editor = self.compositor()
        with patch.object(view.Native,'read',return_value=object()) as read, \
             patch.object(view,'panel',side_effect=lambda _,labels:' '.join(labels)):
            c = editor._cues[67]
            a,b = [m['frame'] for m in c['events']]
            self.assertIn('12',editor._panel(c,a))
            self.assertNotIn('13',editor._panel(c,b-1))
            self.assertIn('13',editor._panel(c,b))
            self.assertNotIn('13',editor._panel(c,a))
            read.assert_called_once()
            c = editor._cues[53]
            a,b = [m['frame'] for m in c['events']]
            self.assertNotIn('별',editor._panel(c,a-1))
            self.assertIn('별',editor._panel(c,a))
            self.assertNotIn('10%',editor._panel(c,b-1))
            self.assertIn('10%',editor._panel(c,b))

    def test_held_poses_and_areas(self):
        editor = self.compositor()
        with patch.object(view.Native,'read',return_value=object()), \
             patch.object(view,'panel',side_effect=lambda _,labels:' '.join(labels)):
            for i,t in [(40,29),(62,60),(63,60)]:
                c = editor._cues[i-1]
                a = c['anchorFrame']
                prev = c if c['start']<a else editor._cues[i-2]
                editor._panel(prev,a-1)
                self.assertEqual(editor._last,self.routes[i-1,t])
                labels = editor._panel(c,a)
                self.assertEqual(editor._last,self.routes[i,c['tick']])
                self.assertNotIn('1%',labels)
            c = editor._cues[63]
            self.assertNotIn('1%',editor._panel(c,c['anchorFrame']-1))
            self.assertIn('1%',editor._panel(c,c['anchorFrame']))

    def test_silent_game_reader_and_range(self):
        editor = self.compositor()
        rgb = editor._game.return_value
        rgb.mode,rgb.size = 'RGB',(1080,1080)
        for i,pts in ((2,159684),(27,442333)):
            c = editor._cues[i-1]
            editor._panel(c,c['anchorFrame'])
            editor._game.assert_called_with(c['shot'],pts)
        rgb.size = (1080,1079)
        self.assertRaises(ValueError,editor._panel,c,c['anchorFrame'])
        for n in (-1,True,editor._total):
            self.assertRaises(ValueError,editor.pair,n)

    def test_reject_stale_times_or_unreviewed_gate(self):
        for i,mutate in ((1,lambda c:c['sourcePts'].__setitem__(0,1)),
                         (39,lambda c:c['clockFrames'].__setitem__(-1,30)),
                         (54,lambda c:c['events'].pop()),
                         (68,lambda c:c['events'][1].update(phrase='열세'))):
            job = deepcopy(self.job)
            mutate(job['cues'][i-1])
            self.assertRaises(ValueError,view._validate,job)
        self.assertRaises(ValueError,view._validate,dict(self.job,gate=dict(self.job['gate'],listened=False)))


if __name__=='__main__':
    unittest.main()
