"""Reject incomplete encodes and existing outputs before starting a decoder or model."""
import tempfile
import unittest
from pathlib import Path

import finish110 as f
from series import P, W, store, sha


class Finish(unittest.TestCase):
    def test_no_partial_pairs(self):
        with tempfile.TemporaryDirectory(dir=W) as tmp:
            q=Path(tmp)
            store(q/'begin-encode.json',dict(preview=f.mix.verify.PREVIEW))
            store(q/'encoded.json',dict(frames=8712))
            with self.assertRaises(FileNotFoundError):
                f.prior(q,0)
            h=sha(q/'encoded.json')
            store(q/'end-encode.json',dict(start=sha(q/'begin-encode.json'),encoded=h))
            self.assertEqual(h,f.prior(q,0))
            store(q/'decoded.json',dict(encoded=h))
            with self.assertRaises(ValueError):
                f.prior(q,0)
            with self.assertRaises(FileNotFoundError):
                f.prior(q,1)
            verified=sha(q/'decoded.json')
            store(q/'decode-checked.json',dict(encoded=h,decoded=verified))
            self.assertEqual(verified,f.prior(q,1))
            (q/'mix-readback').mkdir()
            with self.assertRaises(ValueError):
                f.prior(q,1)

    def test_bind_clock_and_model(self):
        self.assertEqual(f.mix.verify.ASSEMBLY,P/'trials/110-assembly-source.json')
        f.mix.sources()
        d=dict(n=110,encoded='rec',assembly='light',sources=f.mix.verify.PINS,
               verifier=f.mix.SOURCES['verify110.py'],localReviewOnly=True,humanApproved=False,
               publicUseConfirmed=False,registered=False,decodedListening=False,fullPlayback=False,
               images=[0]*118,checks=[0]*59,audio=dict(takes=[0]*59))
        f.mix.identity(d,'rec','light')
        for change in [dict(n=106),dict(encoded='other'),dict(images=[0]*116),
                       dict(registered=True),dict(assembly='old'),dict(humanApproved=True)]:
            with self.assertRaises(ValueError):
                f.mix.identity(dict(d,**change),'rec','light')
