import tempfile
from pathlib import Path
import unittest

import film110 as f


class AtticFilm(unittest.TestCase):
    def test_all_ticks_in_original_order(self):
        poses=f.flight.poses()
        old=list(f.attic.pilot())
        origins,fresh=f.partition(poses,old)
        self.assertEqual(len(fresh),966)
        restore={'new':fresh,'pilot':old}
        self.assertEqual([restore[k][j] for k,j in origins],poses)
        self.assertEqual(len(set(origins)),1074)

    def test_wrong_key_duplicate_or_wrong_dust(self):
        poses=f.flight.poses()
        old=list(f.attic.pilot())
        for bad in [old[1:],old[:-1]+old[:1],[dict(old[0],dust=-1),*old[1:]],
                    [dict(old[0],id=-1),*old[1:]]]:
            with self.assertRaises(ValueError):
                f.partition(poses,bad)

    def test_resolve_and_recheck_bytes(self):
        with tempfile.TemporaryDirectory(dir=f.W) as root:
            path=Path(root)/'00009.png'
            path.write_bytes(b'test')
            doc=dict(origins=[('new',9)],folders=dict(new=root),hashes={'00000.png':f.sha(path)})
            self.assertEqual(path,f.frame_path(doc,0))
            path.write_bytes(b'changed')
            with self.assertRaises(ValueError): f.frame_path(doc,0)

    def test_reject_timing_key_without_gate(self):
        with self.assertRaises((FileNotFoundError,ValueError)):
            f.run('unreviewed')
