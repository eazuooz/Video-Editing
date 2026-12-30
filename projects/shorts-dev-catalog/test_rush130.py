"""Exercise the reader against the metadata and a synthetic edit. No media decoding."""
import copy
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from PIL import Image
import rush130 as rush
import test_clock130 as fixtures


class Sources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        item=fixtures.Clock()
        item.setUpClass()
        item.setUp()
        cls.template=item.run_clock()[0]
        cls.shots=rush.read(rush.LOG)['shots']
        cls.slots=item.plan['sourceSlots']

    def setUp(self):
        self.job=copy.deepcopy(self.template)

    def index(self):
        return rush.index(self.job,self.slots,self.shots)

    def test_framing_and_coverage(self):
        rows=self.index()
        self.assertEqual(len(rows),self.job['gameFrames'])
        self.assertEqual({key[0] for key in rows},{'door','hall','wall'})
        for shot in self.job['shots']:
            if shot['shot'].startswith('G'):
                pts=self.shots[shot['window']]['pts']
                self.assertEqual(rows[shot['window'],shot['anchor'],pts[shot['anchor']]]['frame'],
                                 shot['anchorFrame'])

    def test_no_substitutes(self):
        for key,value in [('sourceAudio',True),('viewport',[0,0,1080,1080]),('anchorFrame',0)]:
            with self.subTest(key=key):
                self.job=copy.deepcopy(self.template)
                self.job['shots'][0][key]=value
                with self.assertRaises(ValueError):
                    self.index()

    def test_repeated_pts(self):
        seq=self.job['cues'][0]['sourcePts']
        seq[1]=seq[0]
        with self.assertRaises(ValueError):
            self.index()

    def test_crop_and_validation(self):
        full=Image.new('RGB',(1920,1080),'red')
        full.paste('green',(420,0,1500,1080))
        center=Image.new('RGB',(1080,1080),'green')
        row=dict(frame=12,full=rush.sha256(full.tobytes()).hexdigest(),
                 crop=rush.sha256(center.tobytes()).hexdigest())
        def source(t):
            yield SimpleNamespace(pts=t,to_image=lambda:full)
        with patch.object(rush,'frames',source):
            reader=rush.Reader({('door',1,256):row})
            self.assertEqual(reader('door',1,256).tobytes(),center.tobytes())
            self.assertEqual(reader.seen,{12})
            row['crop']='other'
            with self.assertRaises(ValueError):
                reader('door',1,256)
            reader.close()


if __name__=='__main__':
    unittest.main()
