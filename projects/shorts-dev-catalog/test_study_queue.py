import unittest
from unittest.mock import patch, Mock
from pathlib import Path
import tempfile
import study_queue as q


class Studies(unittest.TestCase):
    def test_exclusive_target_set(self):
        self.assertEqual(list(q.JOBS), [103, 110, 111, 112, 118])
        self.assertEqual(len({q.paths(n)[4] for n in q.JOBS}), 5)
        for n in q.JOBS:
            self.assertNotIn(n, q.queue.external)
            self.assertNotIn(n, range(1, 13))
            program, arg, pin, output, launch = q.paths(n)
            self.assertEqual(q.sha(program), pin)
            self.assertTrue(output.is_relative_to(q.D))
            self.assertTrue(launch.is_relative_to(q.Q/str(n)))

    def test_dont_repeat_incomplete_launch(self):
        with tempfile.TemporaryDirectory(dir=q.D/'temp') as folder:
            root = Path(folder)
            with patch.object(q,'W',root/'work'), patch.object(q,'Q',root/'review'), patch.object(q,'D',root):
                for n in q.JOBS:
                    self.assertFalse(q.started(n))
                    *_, marker = q.paths(n)
                    marker.parent.mkdir(parents=True)
                    marker.touch()
                    self.assertTrue(q.started(n))

    def test_previous_pilots_and_shared_lease_take_precedence(self):
        g = Mock()
        with patch.object(q.earlier,'WAIT') as wait, patch.object(q.earlier,'idle',return_value=True):
            for a,b in [(True,False),(False,True),(True,True),(False,False)]:
                wait.exists.return_value=a
                g.LEASE.exists.return_value=b
                self.assertEqual(q.idle(g),not (a or b))

    def test_unchecked_result(self):
        for n in (111,112):
            with patch.object(q,'read',return_value={'frames':[]}):
                with self.assertRaises(AssertionError):
                    q.inspect(n, None)
