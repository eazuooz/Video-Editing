"""CPU-only tests for preserved samples and the selected TABS clock."""
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import resume_decode119 as resume
from series import D, sha


class ResumeTest(unittest.TestCase):
    def test_private_clock(self):
        self.assertIs(resume.verifier.clock119.motion,resume.ticks119)
        self.assertIs(resume.verifier.clock119.game,resume.selected.clock.game)
        self.assertIs(resume.verifier.clock119.build,resume.selected.clock.build)
        self.assertNotIn(3, resume.solver.motion.VIEWS)
        self.assertEqual(resume.solver.motion.VIEWS[4],1)

    def test_bytes_and_timestamp_unchanged(self):
        with TemporaryDirectory(dir=D/'temp') as temp:
            q = resume.Path(temp)
            test = np.zeros((64,64,3),dtype=np.uint8)
            first = resume.compare_or_save(q, 700, test)
            saved = {p:p.stat().st_mtime_ns for p in q.iterdir()}
            self.assertEqual(first,resume.compare_or_save(q,700,test))
            with self.assertRaises(ValueError):
                resume.compare_or_save(q,700,255-test)
            self.assertEqual(saved,{p:p.stat().st_mtime_ns for p in q.iterdir()})
            self.assertEqual(first,{p.name:sha(p) for p in q.iterdir()})

    def test_reject_skipped_checkpoint_or_mismatched_image(self):
        with TemporaryDirectory(dir=D/'temp') as temp:
            q = resume.Path(temp)
            preview = [50,150]
            pins = resume.compare_or_save(q,50,np.zeros((64,64,3),dtype=np.uint8))
            good = dict(ticket=resume.TICKET,driver=resume.DRIVER,frames=100,
                        checks={'1':dict(count=100)},images=pins)
            mark = q/'mock.json'
            resume.encoder._write(mark,good)
            mark = mark.rename(q/f'resume-check-0100-{sha(mark)}.json')
            self.assertEqual(resume.resume(q,preview),(100,good['checks'],pins))
            with self.assertRaises(ValueError):
                resume.resume(q,preview+[85])
            with (q/next(iter(pins))).open('ab') as f:
                f.write(b'changed')
            with self.assertRaises(ValueError):
                resume.resume(q,preview)
            mark.rename(q/mark.name.replace('0100-','0200-'))
            with self.assertRaises(ValueError):
                resume.resume(q,preview)


if __name__=='__main__':
    unittest.main()
