import unittest
from unittest.mock import patch

import watch130 as w


class MediaSourceTests(unittest.TestCase):
    def setUp(self):
        self.lead = dict(license=w.media.CC, id='test', url='url', author='maker',
                         title='Test capture', duration=91, channel='channel')
        self.fmt = dict(format_id='299', vcodec='avc1.64002A', filesize=1234, ext='mp4',fps=60)
        self.info = dict(self.lead, **self.fmt, availability='public', uploader='maker', channel_url='channel',
                         webpage_url='url', width=1920, height=1080, acodec='none',protocol='https')
        self.stream = dict(codec_type='video',codec_name='h264',width=1920,height=1080,avg_frame_rate='60000/1001')

    def test_remote_evidence(self):
        w.inspect_source(self.lead,self.fmt,self.info)
        for k,v in dict(availability='unlisted',license='other',title='New',age_limit=18,
                        is_live=True,has_drm=True,width=1280,uploader='other',acodec='aac',
                        format_id='137',channel_url='different',filesize=910).items():
            with self.subTest(key=k), self.assertRaises(AssertionError):
                w.inspect_source(self.lead,self.fmt,{**self.info,k:v})

    def test_full_hd_video_only(self):
        def examine(streams,size=1234,duration=91.5):
            w.inspect_file(self.lead,self.fmt,dict(streams=streams,format=dict(duration=duration)),size)
        examine([self.stream])
        for k,v in dict(height=720,codec_name='av1',avg_frame_rate='30/1').items():
            with self.subTest(key=k), self.assertRaises(AssertionError):
                examine([{**self.stream,k:v}])
        with self.assertRaises(ValueError):
            examine([self.stream,dict(codec_type='audio')])
        with self.assertRaises(AssertionError):
            examine([self.stream],size=1233)
        with self.assertRaises(AssertionError):
            examine([self.stream],duration=90)

    def test_only_current_three(self):
        self.assertEqual(set(w.STUDIES),{130,131,132})
        with patch.object(w.media.studies,'inputs',side_effect=RuntimeError('moved')):
            with self.assertRaises(RuntimeError):
                w.candidate(130)

    def test_no_repeated_transfers(self):
        with patch.object(type(w.Q),'glob',return_value=[w.Q/'watch130-start.json']):
            with patch.object(w,'candidate') as lookup:
                self.assertFalse(w.fresh(130))
                lookup.assert_not_called()
