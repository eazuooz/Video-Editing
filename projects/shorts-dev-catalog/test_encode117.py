"""Caption edges, moving gameplay and both spoken values survive a static tick."""
from types import SimpleNamespace
import unittest
import encode117
from series import P, Q, sha, read
import finish117


class Test117(unittest.TestCase):
    def test_different_words_at_identical_pose(self):
        tested = []
        def pair(n):
            tested.append(n)
            return SimpleNamespace(mode='RGB', size=(1080,2160))
        cues = [dict(start=0, count=9, shot='D11', clockFrames=[0]*9,
                     firstFrame=2, anchorFrame=5, captionStart=1, captionEnd=8),
                dict(start=9,count=3,shot='G3')]
        job = dict(cues=cues,frames=12)
        rows = list(encode117.stacks(job, SimpleNamespace(pair=pair), {}))
        self.assertEqual(len(rows), 12)
        self.assertEqual(tested, [0,1,2,5,8,9,10,11])
        self.assertIs(rows[3][2],rows[4][2])
        self.assertIsNot(rows[4][2],rows[5][2])

    def test_actual_cover_and_copy(self):
        job = read(Q/'117/edition-783b9d834a7416955d4a/timeline.json')
        _,cover,edits = finish117.metadata(job,sha(P/'trials/117-copy-v1.json'))
        self.assertEqual((cover['frame'],cover['sourceFrame'],cover['pts']),(65,29142,7460352))
        self.assertEqual(len(edits),3)
        self.assertEqual(sum(w['endPts']-w['firstPts'] for w in edits),489*256)
        with self.assertRaises(ValueError):
            finish117._window(job,read(P/'plans/117.json'),0)
