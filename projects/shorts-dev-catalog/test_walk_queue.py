import unittest
from unittest.mock import patch

import walk_queue as h
import pilot128 as pilot


class OnePilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key,cls.cfg,_,_=pilot.prepare()

    def test_single_key(self):
        item=h.prepare(128,self.key)
        self.assertEqual(item['count'],217)
        self.assertEqual(item['proof'],'walk128-'+self.key+'-check.json')
        self.assertFalse(self.cfg['gameplayIncluded'])
        self.assertEqual(self.cfg['source'],'B82')

    def test_reject_wrong_keys_and_exclusions(self):
        for n in [100,101,102,104,105,107,108,109,126,129]:
            with self.assertRaises(ValueError):
                h.prepare(n,self.key)
        with self.assertRaises(ValueError):
            h.prepare(128,'0'*16)
        with self.assertRaises(ValueError):
            h.prepare(128,self.key+'/')

    def test_do_not_retry_incomplete_pilot(self):
        with patch.object(h.prior,'launch_file') as marker:
            marker.return_value.exists.return_value=True
            self.assertTrue(h.prior.started(dict(n=128,kind='pilot',proof='check.json')))

    def test_reject_diagnostic_flags(self):
        job=dict(n=128,kind='pilot',count=1,proof='check.json')
        with patch.object(h.prior,'read',return_value=dict(flags=['lamp'],humanApproved=False)):
            with self.assertRaises(AssertionError):
                h.prior.validate(job)
