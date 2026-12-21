import unittest
from pathlib import Path
import readback114 as r


class Pairing(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(id=3,tick=30),dict(id=4,tick=1)]
        self.banks={name:(Path(name),{'00000.png':'abc'},[dict(frame=0,**row)]*2)
                    for name,row in zip(('pilot','film'),self.rows)}
        self.layout=[['pilot',0],['film',0]]

    def test_local_numbers_can_repeat(self):
        pairs=list(r.locate(self.layout,self.rows,self.banks))
        self.assertEqual([p[0].as_posix() for p in pairs],['pilot/00000.png','film/00000.png'])

    def test_wrong_bank_or_frame(self):
        for layout in [self.layout[::-1],self.layout[:1]*2,[['pilot',-1],['film',0]]]:
            with self.assertRaises(ValueError):
                list(r.locate(layout,self.rows,self.banks))

    def test_missing_poses(self):
        with self.assertRaises(ValueError):
            list(r.locate(self.layout[:1],self.rows[:1],self.banks))

    def test_unpaired_detail(self):
        self.banks['film'][2].pop()
        with self.assertRaises(ValueError):
            list(r.locate(self.layout,self.rows,self.banks))

    def test_mismatched_clock(self):
        self.rows[1]['tick']=2
        with self.assertRaises(ValueError):
            list(r.locate(self.layout,self.rows,self.banks))
