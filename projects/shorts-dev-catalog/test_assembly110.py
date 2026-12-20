import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import assembly110 as a
from series import D,sha,store


class Assembly(unittest.TestCase):
    def test_reject_unfinished_or_changed_stage(self):
        with TemporaryDirectory(dir=D/'temp') as folder:
            qa=Path(folder)
            store(qa/'inputs.json',dict(n=110))
            with patch.object(a,'SOURCE',qa/'inputs.json'):
                mode,file,start,finish,previous=a.next_stage(qa)
                self.assertEqual(mode,'preview')
                store(start,dict(previous=previous,preflight=previous))
                with self.assertRaises(ValueError):
                    a.next_stage(qa)
                store(file,dict(picture=True))
                store(finish,dict(start=sha(start),result=sha(file)))
                self.assertEqual(a.next_stage(qa)[0],'mix')
                file.write_bytes(b'{}')
                with self.assertRaises(ValueError):
                    a.next_stage(qa)

    def test_scoped_local_preview(self):
        spec=a.inventory()
        self.assertIn('guide110.py',spec['programs'])
        self.assertEqual(spec['capture'],a.edit.CAPTURE_SHA)
        self.assertTrue(spec['localReviewOnly'])
        self.assertFalse(spec['encoded'] or spec['humanApproved'] or spec['publicUseConfirmed'])
        self.assertEqual([k for k,_ in a.STEPS],['preview','mix','inspection'])
