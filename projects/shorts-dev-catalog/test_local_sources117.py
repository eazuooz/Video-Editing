import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import local_sources117 as tool
from series import D


class LocalCopies(unittest.TestCase):
    def test_same_archive_and_verified_evidence(self):
        with patch.object(tool.obs,'pending'),patch.object(tool,'reserve',side_effect=AssertionError):
            for n in (117,118,119):
                info=tool.prepare(n)
                self.assertTrue(info['localReviewOnly'] and info['silentVideoOnly'])
                self.assertFalse(info['publicUseConfirmed'] or info['uploaded'])
                self.assertEqual(Path(info['target']),D/'game'/info['clip'])
                self.assertEqual(set(info['files']),{'game.mp4','evidence.json'})
                with self.assertRaises(ValueError):
                    tool.stage(n,'unverified')

    def test_preserve_existing(self):
        with tempfile.TemporaryDirectory(dir=D/'temp') as temp:
            a,b=Path(temp)/'input.dat',Path(temp)/'copy.dat'
            payload=b'example'
            pin=hashlib.sha256(payload).hexdigest()
            a.write_bytes(payload)
            tool.duplicate(a,b,pin,lambda:None)
            self.assertEqual(b.read_bytes(),payload)
            tool.duplicate(a,b,pin,lambda:None)
            b.write_bytes(b'other')
            with self.assertRaises(ValueError):
                tool.duplicate(a,b,pin,lambda:None)
            self.assertEqual(a.read_bytes(),payload)
            self.assertEqual(b.read_bytes(),b'other')

    def test_unknown_episode(self):
        with self.assertRaises(ValueError):
            tool.prepare(116)


if __name__=='__main__':
    unittest.main()
