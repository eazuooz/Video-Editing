"""Prove release, wait, reacquire and recheck before another frame may be read."""
import unittest
from contextlib import contextmanager
from unittest.mock import patch,Mock
import windowed_checks as w


class WindowTest(unittest.TestCase):
    def setUp(self):
        self.log=[]
        self.src=Mock(n=115)
        self.src.resource=self.hold
        self.src.owned.side_effect=lambda phase:self.log.append('check')
        self.src.editor=self.editor
        self.src.pair.side_effect=lambda i:self.log.append(i)
        self.h=dict(preview='p',encoded='e',copy='c')
        self.gate=w.Window(self.src,self.h)
        self.lock=Mock()
        self.stop=Mock()
        self.stop.exists.return_value=False
        self.lock.exists.return_value=False
        self.inspect=Mock(return_value=self.h)
        for p in [patch.object(w,'LOCK',self.lock),patch.object(w,'STOP',self.stop),
                  patch.object(w,'other_render',return_value=False),
                  patch.object(w,'stable',side_effect=self.wait),
                  patch.object(w.finish,'inspect',self.inspect)]:
            p.start()
            self.addCleanup(p.stop)

    def wait(self,n,stage):
        self.assertEqual((n,stage),(115,'decode'))
        if not self.lock.exists():
            return
        self.assertEqual(self.log[-1],'release')
        self.lock.exists.return_value=False
        self.log.append('wait')

    @contextmanager
    def hold(self,phase):
        self.assertEqual(phase,'decode-115')
        self.log.append('reserve')
        try:
            yield
        finally:
            self.log.append('release')

    @contextmanager
    def editor(self,job,rows):
        yield self.src,None

    def read(self):
        with self.gate.resource('decode-115'),self.gate.editor(None,None) as (reel,reader):
            reel.pair(0)
            self.lock.exists.return_value=True
            reel.pair(1)
            reel.pair(2)

    def test_window(self):
        self.read()
        self.assertEqual(self.log,['reserve',0,'release','wait','reserve','check',1,2,'release'])
        self.inspect.assert_called_once_with(self.src,'p','e','c')

    def test_changed_media(self):
        self.inspect.return_value={}
        with self.assertRaisesRegex(ValueError,'Changed pair'):
            self.read()
        self.assertEqual(self.log,['reserve',0,'release','wait','reserve','release'])

    def test_stop_or_lost_ownership(self):
        self.stop.exists.return_value=True
        with self.assertRaisesRegex(ValueError,'Stop requested'):
            self.read()
        self.assertEqual(self.log,['reserve','release'])
        self.stop.exists.return_value=False
        self.src.owned.side_effect=ValueError('worker lost')
        with self.assertRaisesRegex(ValueError,'worker lost'):
            self.read()
        self.assertNotIn(1,self.log)

    def test_encode_is_not_pauseable(self):
        with self.assertRaisesRegex(ValueError,'Decoder only'):
            with self.gate.resource('encode-115'):
                self.fail()


if __name__=='__main__':
    unittest.main()
