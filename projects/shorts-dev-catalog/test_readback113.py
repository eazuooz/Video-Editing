"""The clocks are not interchangeable across cues, even at identical model times."""
from pathlib import Path
import unittest

import readback113 as work


class Mapping(unittest.TestCase):
    def setUp(self):
        self.shot=dict(id=32,frame=45,tick=60,panels=[{}])
        self.trace=dict(id=32,frame=45,tick=60)
        self.banks={'pilot':(Path('pilot'),{'00000.png':'x'},[[self.trace]],{},[])}
        self.layout=[['pilot',0]]
        self.rows=[self.shot]

    def resolved(self):
        return list(work.locate(self.layout,self.rows,self.banks))

    def test_exact_cue(self):
        result=self.resolved()
        self.assertEqual(result[0][:2],(Path('pilot/00000.png'),'x'))

    def test_wrong_performer_pair(self):
        self.trace['id']=36
        with self.assertRaises(ValueError):
            self.resolved()

    def test_wrong_model_time(self):
        self.trace['frame']=44
        with self.assertRaises(ValueError):
            self.resolved()

    def test_missing_column(self):
        self.shot['panels'].append({})
        with self.assertRaises(ValueError):
            self.resolved()

    def test_repeated(self):
        self.layout*=2
        self.rows*=2
        with self.assertRaises(ValueError):
            self.resolved()

    def test_omitted(self):
        self.banks['film']=self.banks['pilot']
        with self.assertRaises(ValueError):
            self.resolved()

    def test_negative(self):
        self.layout[0][1]=-1
        with self.assertRaises(ValueError):
            self.resolved()
