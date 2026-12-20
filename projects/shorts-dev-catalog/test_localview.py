"""Read-only failure tests for the fixed PC page. No files or processes are created."""
import unittest
from unittest.mock import patch
import localview as view


class ReviewTest(unittest.TestCase):
    def test_no_reuse_of_failed_player(self):
        p=view.stage.FIRST if view.stage.FIRST.exists() else view.stage.PLAYER
        self.assertEqual(view.sha(p),view.stage.ORIGINAL)
        report=view.read(p)
        self.assertFalse(view.deliver100.valid(report))
        self.assertEqual(report['drops'],[[.920017,2]])
        with self.assertRaises(AssertionError):
            view.validate('board',report,report['source'])

    def test_pending(self):
        with patch.object(view.deliver100,'RECEIPT',view.Q/'100/no-such-receipt.json'):
            if (view.W/'deliver100-wait.json').exists():
                self.assertFalse(view.ready())
            else:
                with self.assertRaises(ValueError):
                    view.ready()

    def test_pins(self):
        with patch.dict(view.PROGRAMS,{'staged100.py':'mismatch'}):
            with self.assertRaises(ValueError):
                view.ready()


if __name__=='__main__':
    unittest.main()
