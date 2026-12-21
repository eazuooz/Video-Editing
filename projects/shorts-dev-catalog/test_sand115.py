import unittest
import sand115
from media_recovery113 import Hold


class Source(unittest.TestCase):
    def setUp(self):
        self.lead=dict(id=sand115.CLIP,license=sand115.CC,channel='sample',title='A',
                       duration=254,description='Game',author='B',url='sample-url')
        self.row=dict(self.lead,channel_url='sample',uploader='B',webpage_url='sample-url',
                      width=1920,height=1080,format_id='137',ext='mp4',vcodec='avc1.640028',
                      acodec='none',protocol='https',fps=30,filesize=sand115.SIZE,availability='public')

    def test_match(self):
        sand115.match(self.row,self.lead)

    def test_changed_media(self):
        for k,v in dict(license=None,availability='private',description='Changed',channel_url=None,
                        filesize=1,height=720,acodec='aac',fps=24,has_drm=True,is_live=True).items():
            with self.subTest(k=k),self.assertRaises(Hold):
                sand115.match(dict(self.row,**{k:v}),self.lead)
