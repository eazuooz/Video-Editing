"""Do not load a model. Use D: scratch for partial-output tests."""
import tempfile
import unittest
from pathlib import Path

import voice114 as v
from series import D,read


class RecoveryTest(unittest.TestCase):
    def setUp(self):
        self.row=dict(job=[114,'narrate.py','114',v.PLAN],ended=1797810477.173351,
                      status='inspect',reason='RuntimeError')

    def test_only_identified_failure(self):
        self.assertEqual(v.prior([self.row]),self.row)
        for other in [[],[self.row]*2,[dict(self.row,status='started')],[dict(self.row,ended=3)],
                      [dict(self.row,reason='TimeoutError')],[dict(self.row,job=[114,'narrate.py','114','old'])]]:
            with self.assertRaises(ValueError):
                v.prior(other)

    def test_partial_audio_or_review_block(self):
        with tempfile.TemporaryDirectory(dir=D/'temp') as tmp:
            root=Path(tmp)
            dest=root/'audio'
            v.clean(root,dest)
            dest.mkdir()
            for p in [root/'voice-start-1.json',dest/'profile.json',dest/'114-025.wav',
                      root/'monitor-a',root/'blind-b']:
                p.touch()
                with self.assertRaises(FileExistsError):
                    v.clean(root,dest)
                p.unlink()

    def test_correct_voice(self):
        self.assertEqual(v.base.profile(),read(v.A/'111/profile.json'))
        self.assertNotEqual(v.base.ENGINE,v.SHARED)
        self.assertEqual(v.restore103.original(),v.base.ARCHIVE.read_bytes())

    def test_sources(self):
        self.assertEqual(v.PLAN,v.sha(v.lesson.PLAN))
        self.assertEqual(v.recording.wait,v.W/'voice114-wait.json')
        self.assertEqual(v.START,v.Q/'114/voice-start-1.json')
        self.assertEqual(v.DEST,v.A/'114')
