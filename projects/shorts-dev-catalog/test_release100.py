import hashlib
import tempfile
import unittest
import wave
from pathlib import Path
from series import D
from release100 import listened


class AudioReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=D/'temp')
        self.addCleanup(tmp.cleanup)
        self.wav = Path(tmp.name)/'slices.wav'
        blocks = (b'\x12\x00' * 24000, b'\x13\x00' * 400)
        with wave.open(str(self.wav), 'wb') as out:
            out.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
            out.writeframes(b''.join(blocks))
        self.parts = [dict(start=i, samples=len(b)//2, pcm=hashlib.sha256(b).hexdigest())
                      for i, b in enumerate(blocks)]

    def test_tail_is_required(self):
        listened(self.wav, 61, self.parts)
        with self.assertRaises(AssertionError):
            listened(self.wav, 61, self.parts[:1])
        with self.assertRaises(AssertionError):
            listened(self.wav, 60, self.parts)

    def test_duplicate_or_skipped_samples(self):
        for start in (0, 0.9, 1.1):
            with self.assertRaises(AssertionError):
                listened(self.wav, 61, [self.parts[0], dict(self.parts[1], start=start)])

    def test_different_clip(self):
        self.parts[-1]['pcm'] = self.parts[0]['pcm']
        with self.assertRaises(AssertionError):
            listened(self.wav, 61, self.parts)
