import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import solo106 as s
from series import D,store,P,sha


class AudioEntry(unittest.TestCase):
    def test_only_after_decoded_before_monitor(self):
        s.source()
        with TemporaryDirectory(dir=D/'temp') as folder:
            qa=Path(folder)
            prev=s.PREVIEW
            for i,(name,_,result) in enumerate(s.pair.STAGES):
                p=qa/f'pair-{i}-started.json'
                store(p,dict(inputs=dict(input=prev,preview=s.PREVIEW,program=sha(P/name))))
                if i<2:
                    store(qa/result,dict(index=i))
                    prev=sha(qa/result)
                    store(qa/f'pair-{i}-finished.json',dict(start=sha(p),output=prev))
            self.assertEqual(s.proof(qa)['decoded'],prev)
            s.fresh(qa)
            (qa/'mix-readback').mkdir()
            with self.assertRaises((ValueError,RuntimeError)):
                s.fresh(qa)
            (qa/'decoded.json').write_bytes(b'{}')
            with self.assertRaises((ValueError,RuntimeError)):
                s.proof(qa)
