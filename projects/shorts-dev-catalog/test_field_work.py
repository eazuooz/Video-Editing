from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import field_work as q


class FieldWork(TestCase):
    def test_specialists(self):
        self.assertEqual(len(q.TASKS),9)
        self.assertEqual(len(set(q.marker(*t)for t in q.TASKS)),9)
        for kind,n in q.TASKS:
            args,out = q.paths(kind,n)
            self.assertNotIn(n,q.earlier.queue.external)
            self.assertNotIn('encode',args)
            self.assertIn(args[0].name,list(q.PINS)+['field_work.py'])
            self.assertTrue(out.is_relative_to(q.D) or n==103)
        with self.assertRaises(ValueError):
            q.paths('lock',101)

    def test_no_study_without_previous_evidence(self):
        with TemporaryDirectory(dir=q.D/'temp') as temp:
            # Exercise the sheet check independently of the live episode lock.
            with patch.object(q.earlier,'inputs'), patch.object(q.lock103,'GUIDE',Path(temp)):
                with self.assertRaises(FileNotFoundError):
                    q.check('lock',103)
                (Path(temp)/'overview.json').touch()
                (Path(temp)/'overview.png').write_bytes(b'not reviewed')
                with self.assertRaises(AssertionError):
                    q.check('lock',103)

    def test_existing_plan_prevents_another_lock(self):
        with TemporaryDirectory(dir=q.D/'temp') as folder:
            root = Path(folder)
            (root/'plans').mkdir()
            (root/'plans/103.json').write_text('{}')
            with patch.multiple(q,P=root,Q=root/'review',W=root/'work'):
                self.assertTrue(q.seen('lock',103))

    def test_incomplete_suppresses_relaunch(self):
        with TemporaryDirectory(dir=q.D/'temp') as folder:
            r=Path(folder)
            with patch.multiple(q,Q=r/'review',D=r,P=r/'files',W=r/'work'),patch.object(q.lock103,'ARCHIVE',r/'archive.json'):
                for kind,n in q.TASKS:
                    m=q.marker(kind,n)
                    m.parent.mkdir(parents=True,exist_ok=True)
                    self.assertFalse(q.seen(kind,n))
                    m.touch()
                    self.assertTrue(q.seen(kind,n))

    def test_lead_is_metadata_only(self):
        item=q.details120()
        self.assertFalse(item['approved'])
        self.assertEqual(item['id'],q.MEDIA)
        self.assertTrue(item['formats'])
