"""No encoders or models in the admission tests."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from series import D, read, sha, store
import paired100 as worker


class Pair(unittest.TestCase):
    def test_sources_and_review_scope(self):
        pins=worker.sources()
        self.assertTrue(all(n in pins for n,p in worker.STEPS))
        self.assertFalse({'release100.py','board.py','package100.py'} & {n for n,p in worker.STEPS})
        self.assertEqual(len({p for n,p in worker.STEPS}),6)

    def test_prior_or_partial(self):
        with self.assertRaises(ValueError):
            worker.checked(worker.assembly.ROOT/'edition-19ffeee10fab0f8c7d9c','f'*64)
        with TemporaryDirectory(dir=D/'temp') as d:
            root=Path(d)
            staging=root/'dest'
            staging.mkdir()
            for file in ['en.srt','ko.srt']:(staging/file).touch()
            worker.clean_start(root,staging)
            (staging/'captioned.mp4').touch()
            with self.assertRaises(AssertionError):worker.clean_start(root,staging)
            (root/'edit100_v2.py.start.json').touch()
            with self.assertRaises(FileExistsError):worker.clean_start(root,staging)

    def test_changed_evidence(self):
        with TemporaryDirectory(dir=D/'temp') as d:
            home=Path(d)
            qa=home/'edition-test'
            qa.mkdir()
            record=qa/'preview-check.json'
            assembly=home/'proof.json'
            watch=read(worker.recut100.SOURCES)['watch']
            review=dict(holds=[],humanApproved=False,inspectedG2=watch['G2'],inspectedG3=watch['G3'])
            for key in ('inputs','preview','grid','patch','levels'):
                file=qa/(('inspection' if key=='grid' else key)+'.json')
                store(file,dict(source=key))
                review[key]=sha(file)
            store(assembly,dict(grid=dict(sha256=review['grid']),patch=review['patch']))
            review['assembly']=sha(assembly)
            store(record,review)
            with patch.object(worker.assembly,'ROOT',home),patch.object(worker.recut100,'EVIDENCE',assembly):
                worker.checked(qa,sha(record))
                with self.assertRaises(AssertionError):worker.checked(qa,'0'*64)
                (qa/'patch.json').write_text('{}')
                with self.assertRaises(AssertionError):worker.checked(qa,sha(record))
