"""Check that the first run and interrupted or incomplete playbacks stay on hold."""
from unittest import TestCase

import deliver100 as delivery


class ReplayTests(TestCase):
    def setUp(self):
        self.example = dict(decoded=9640,dropped=0,drops=[],callbacks=9640,rate=1,ended=True,
            audioBytes=1000,outputMuted=True,humanPlayback=False,
            events=[['playing',0],['pause',160.667],['ended',160.667]],
            elapsed=160.7,dimensions=[1080,1920])

    def test_clean(self):
        self.assertTrue(delivery.valid(self.example))

    def test_first_playback(self):
        self.assertFalse(delivery.valid(dict(self.example,dropped=2,callbacks=9638,drops=[[.920017,2]])))

    def test_incomplete(self):
        for key,bad in [('audioBytes',0),('elapsed',155),('rate',1.1),('ended',False),
            ('dimensions',[1080,1080]),('decoded',9639),('callbacks',9638),
            ('outputMuted',False),('humanPlayback',True),('drops',[[3,1]]),('dropped',1)]:
            with self.subTest(key=key):
                self.assertFalse(delivery.valid(dict(self.example,**{key:bad})))

    def test_seek(self):
        self.example['events'].insert(1,['seeking',1])
        self.assertFalse(delivery.valid(self.example))
