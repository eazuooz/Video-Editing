"""Read-only tests on the two sources of evidence and the final return to the mine."""
import unittest
from copy import deepcopy
from unittest.mock import patch

import select112 as lock
from series import read


class MineReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc=read(lock.REVIEW)
        cls.draft=read(lock.DRAFT)
        cls.frames=read(lock.LOG)
        cls.meta,_=lock.source.prepare()

    def test_return_to_mine(self):
        lock.check_story(self.doc,self.draft)
        for cue,value in ((28,'D8'),(54,'D12'),(55,'G3')):
            other=deepcopy(self.doc)
            other['lines'][cue-1]['shot']=value
            with self.assertRaises(ValueError):
                lock.check_story(other,self.draft)

    def test_source_clock(self):
        cuts=lock.checked_windows(self.doc,self.frames,self.meta)
        self.assertEqual([cuts[k]['frames'] for k in ('G1','G2','G3')],[123,174,91])
        self.assertEqual(cuts['G2']['cuts'][0]['pts'][103],19511492)
        for key in ('startPts','stopPts'):
            other=deepcopy(self.doc)
            other['gameShots']['G2'][key]+=1001
            with self.assertRaises(ValueError):
                lock.checked_windows(other,self.frames,self.meta)

    def test_identity_is_flat(self):
        changed=dict(self.frames,identity=self.meta,clip='wrong')
        with self.assertRaises(ValueError):
            lock.checked_windows(self.doc,changed,self.meta)
        with self.assertRaises(ValueError):
            lock.checked_windows(self.doc,dict(self.frames,decoded=False),self.meta)

    def test_no_early_lock(self):
        with patch.object(lock,'read',return_value={'n':111,'plan':'other'}):
            with self.assertRaises(ValueError):
                lock._reserved('plan')

    def test_review_pin(self):
        with self.assertRaises(ValueError):
            lock.documents('a'*64)
