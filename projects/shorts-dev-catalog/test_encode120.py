"""Synthetic words, addresses and paired buffers. No media, files or workers."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import encode120 as codec
from test_clock120 import simulated, fake_record


class Stack:
    size = (1080,2160)
    mode = 'RGB'


class Reel:
    def __init__(self):
        self.calls = []

    def pair(self,n):
        self.calls.append(n)
        return Stack()


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        selection = simulated(codec.clock.takes_plan())
        with fake_record(selection):
            cls.job = codec.clock.build(selection)[0]

    def test_pinned_writer_and_timing(self):
        self.assertEqual(codec.PINS,{120:codec.clock.PLAN})
        for name,pin in codec.TOOLS.items():
            self.assertEqual(codec.sha(codec.P/name),pin,name)
        self.assertEqual(codec.FILES,{'ko.srt','en.srt','clean.mp4','captioned.mp4'})
        required = codec._timing(self.job)
        self.assertTrue(set(codec.clock.game.samples(self.job))<=required)
        self.assertTrue({c['anchorFrame'] for c in self.job['cues']}<=required)
        events = [m['frame'] for c in self.job['cues'] for m in c.get('events',[])]
        self.assertEqual(len(events),68)
        self.assertTrue(set(events)<=required)

    def test_both_switches_in_either_order_and_the_last_shared_pose(self):
        untouched = deepcopy(self.job)
        reel = Reel()
        stacks = list(codec.stacks(self.job,reel,{}))
        self.assertEqual([at for at,c,s in stacks],list(range(self.job['frames'])))
        for i in (14,45,53,54,68):
            c = self.job['cues'][i-1]
            a,b = [m['frame'] for m in c['events']]
            self.assertEqual(c['anchorFrame'],a if i in (54,68) else b)
            self.assertIs(stacks[b][1],c)
            self.assertIn(a,reel.calls)
            self.assertIn(b,reel.calls)
            self.assertIsNot(stacks[b-1][2],stacks[b][2])
        self.assertEqual(c['clockFrames'][b-c['start']-1:b-c['start']+1],[60,60])
        self.assertEqual(self.job,untouched)

    def test_each_game_frame_and_caption_transition(self):
        reel = Reel()
        for at,c,stack in codec.stacks(self.job,reel,{}):
            if c['shot'] in codec.clock.game.WINDOWS or at in (c['captionStart'],c['captionEnd']):
                self.assertEqual(at,reel.calls[-1])
        self.assertLess(len(reel.calls),self.job['frames'])
        self.assertEqual(len(set(reel.calls)),len(reel.calls))

    def test_missing_event_or_changed_timeline(self):
        bad = deepcopy(self.job)
        bad['cues'][67]['events'].pop()
        self.assertRaises(ValueError,codec._timing,bad)
        bad = deepcopy(self.job)
        bad['cues'][44]['events'].reverse()
        self.assertRaises(ValueError,codec._cache_job,bad)
        for key,value in [('paddingSamples',2),('shots',self.job['shots'][:-1]),
                          ('humanApproved',True),('sourceAudio',True)]:
            with self.subTest(key=key):
                self.assertRaises(ValueError,codec._timing,dict(self.job,**{key:value}))

    def test_no_launch_with_wrong_inputs(self):
        qa=codec.Q/'120/edition-no'
        bundle=('a'*64,{},self.job,(),b'',qa,None,None)
        with patch.object(codec.writer,'_stream') as worker:
            self.assertRaises(ValueError,codec._timing,dict(self.job,n=119))
            with patch.object(codec,'_proof',side_effect=ValueError('Pending preview')):
                app = unittest.mock.Mock()
                app.inputs.return_value=bundle
                self.assertRaisesRegex(ValueError,'Pending preview',codec.make,app,'f'*64)
                app.resource.assert_not_called()
            worker.assert_not_called()


if __name__=='__main__':
    unittest.main()
