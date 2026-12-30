import tempfile
import unittest
from pathlib import Path
import wave
import resume_voice117 as recovery


class PrefixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=recovery.D/'temp')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ids = ['s01','s02','s03']

    def make(self, name, rate=48000):
        p = self.root/name
        with wave.open(str(p),'wb') as stream:
            stream.setparams((1,2,rate,0,'NONE','not compressed'))
            stream.writeframes(bytes(480))
        return p

    def scan(self):
        return recovery.inventory(self.root,self.ids,recovery.D)

    def test_only_continuous_saved_attempts(self):
        a = self.make('s01.try0.wav')
        b = self.make('s02.try0.wav')
        self.assertEqual(self.scan(),{'s01':recovery.sha(a),'s02':recovery.sha(b)})

    def test_no_prior_attempt(self):
        with self.assertRaises(ValueError):
            self.scan()

    def test_missing_middle(self):
        self.make('s01.try0.wav')
        self.make('s03.try0.wav')
        with self.assertRaises(ValueError):
            self.scan()

    def test_completed_shot(self):
        self.make('s01.wav')
        with self.assertRaises(ValueError):
            self.scan()

    def test_retry_file(self):
        self.make('s01.try1.wav')
        with self.assertRaises(ValueError):
            self.scan()

    def test_truncated(self):
        p = self.make('s01.try0.wav')
        p.write_bytes(p.read_bytes()[:-10])
        with self.assertRaises(ValueError):
            self.scan()

    def test_asr_copy_invalid(self):
        self.make('s01.try0.wav',24000)
        with self.assertRaises(ValueError):
            self.scan()

    def test_key_change(self):
        state = dict(saved={'s01':recovery.PREFIX},missing=['s02'])
        self.assertNotEqual(recovery.digest(state),recovery.digest(dict(state,missing=[])))


if __name__=='__main__':
    unittest.main()
