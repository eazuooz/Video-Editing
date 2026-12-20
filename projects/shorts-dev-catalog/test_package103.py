import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import package103 as player
from series import D, P, sha, store


class TestLessonPlayer(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory(dir=D/'temp')
        self.addCleanup(temp.cleanup)
        self.key='d'*20
        self.root=Path(temp.name)
        self.dest=self.root/'output/103'
        self.qa=self.root/'review/103/terms'/('edition-'+self.key)
        self.qa.mkdir(parents=True)
        self.dest.mkdir(parents=True)
        self.plan=self.root/'plans'
        self.plan.mkdir()
        title='하늘 <색> & 경계'
        store(self.plan/'103.json',dict(title=title))
        files={}
        for name in player.verify.ENCODED|player.verify.EXTRAS:
            path=self.dest/name
            path.write_bytes(('fixture '+name).encode())
            files[name]=sha(path)
        self.doc=dict(episode=103,files=files,validation='e'*64)
        self.player=self.dest/'player.html'
        self.proof=self.qa/'stage-for-playback.json'
        changes=patch.multiple(player,FOLDER=self.dest,P=self.root,ROOT=self.qa.parent,W=self.root/'work')
        changes.start()
        self.addCleanup(changes.stop)
        self.raw=player.page(title,files)
        self.player.write_bytes(self.raw)
        store(self.proof,dict(self.doc,page=hashlib.sha256(self.raw).hexdigest()))
        self.pin=sha(self.proof)

    def test_page_utf8_and_files(self):
        self.assertIn('하늘 &lt;색&gt; &amp; 경계',self.raw.decode())
        with patch.object(player,'evidence',return_value=self.doc):
            self.assertEqual(player.staged(self.key,self.pin)['files'],self.doc['files'])

    def test_subtitle_change(self):
        (self.dest/'en.srt').write_bytes(b'changed')
        with patch.object(player,'evidence',return_value=self.doc):
            with self.assertRaises(AssertionError):
                player.staged(self.key,self.pin)

    def test_page_replacement(self):
        self.player.write_bytes(self.raw+b' ')
        with patch.object(player,'evidence',return_value=self.doc):
            with self.assertRaises(AssertionError):
                player.staged(self.key,self.pin)

    def test_stale_receipt(self):
        with self.assertRaises(AssertionError):
            player.staged(self.key,'a'*64)

    def test_no_restage(self):
        with self.assertRaises(FileExistsError):
            player.stage(self.key,self.doc['validation'])

    def test_key_scope(self):
        for k in ('../'+self.key,self.key+'/','0'*19,'A'*20):
            with self.assertRaises(ValueError):
                player.locate(k)


class TestProbe(unittest.TestCase):
    def test_pinned(self):
        player.check_sources()
        s=player.PROBE.read_text('utf8')
        self.assertIn("assert.equal(id,'103')",s)
        self.assertIn("join(root,'review',id,'terms','edition-'+key)",s)
        self.assertIn("assert.equal(frames,6327)",s)
        self.assertIn("assert.equal(spans.length,55)",s)
        self.assertIn("route.abort()",s)
        self.assertIn("flag:'wx'",s)
        self.assertIn("data.ended",s)
        self.assertIn("data.rate===1",s)


if __name__=='__main__':
    unittest.main()
