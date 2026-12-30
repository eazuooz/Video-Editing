"""119 native game PTS and model holds use different caching rules."""
import unittest

import encode119 as codec
import game119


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
    def test_reviewed_pair_writer(self):
        self.assertEqual(codec.PINS,{119:game119.PLAN})
        self.assertEqual(codec.sha(codec.P/'encode118.py'),
                         '7308632a7e9ab02b647a861bcec475968fb24fa69b1dc1782e6f21e10b332e03')
        self.assertEqual(codec.FILES,{'ko.srt','en.srt','clean.mp4','captioned.mp4'})

    def test_never_repeat_a_game_frame_or_skip_an_annotation(self):
        reel = Reel()
        game = dict(id=43,start=0,count=4,shot='G2')
        d = dict(id=45,start=4,count=8,shot='D10',clockFrames=[0,0,0,0,1,1,2,2],
                 captionStart=5,captionEnd=11,anchorFrame=7)
        stacks = list(codec.stacks(dict(frames=12,cues=[game,d]),reel,{}))
        self.assertEqual(reel.calls,[0,1,2,3,4,5,7,8,10,11])
        self.assertEqual([n for n,c,f in stacks],list(range(12)))
        self.assertIs(stacks[5][2],stacks[6][2])
        self.assertIsNot(stacks[6][2],stacks[7][2])
        self.assertIsNot(stacks[10][2],stacks[11][2])

    def test_incomplete_clock(self):
        with self.assertRaises(ValueError):
            list(codec.stacks(dict(frames=2,cues=[dict(id=43,start=0,count=1,shot='G2')]),Reel(),{}))
