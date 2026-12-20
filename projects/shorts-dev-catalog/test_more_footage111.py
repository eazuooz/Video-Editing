"""Metadata and integrity checks only."""
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import more_footage111 as m


class MoreSources(unittest.TestCase):
    def test_routes(self):
        rows=m.metadata()
        self.assertEqual(len(set(row['clip'] for row in rows)),4)
        for row in rows:
            lead,fmt=m.candidate(row)
            self.assertEqual(lead['license'],m.scout.media.CC)
            for k,v in [('license','Other'),('is_live',True),('acodec','aac'),('has_drm',True),
                        ('height',720),('protocol','other'),('availability','private')]:
                fresh=dict(lead,**fmt,availability='public',width=1920,height=1080,acodec='none',
                           uploader=lead['author'],channel_url=lead['channel'],webpage_url=lead['url'],protocol='https')
                fresh[k]=v
                with self.assertRaises(AssertionError):
                    m.scout.inspect_source(lead,fmt,fresh)

    def test_no_retry(self):
        row=m.metadata()[0]
        for file in m.paths(row):
            with patch.object(Path,'exists',lambda p:p==file):
                self.assertFalse(m.ready(row))

    def test_reject_changes(self):
        row=deepcopy(m.metadata()[1])
        row['silentVideo']['format_id']='other'
        with self.assertRaises(AssertionError):
            m.candidate(row)
