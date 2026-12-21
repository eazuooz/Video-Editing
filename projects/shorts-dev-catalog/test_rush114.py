import copy
import unittest
from PIL import Image
import rush114 as rush


class Game(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved=rush.read(rush.native.film.INPUT)['parameters']
        cls.job=rush.read(rush.ROOT/saved['timingPath'])
        cls.log=rush.read(rush.focus.REPORT)
        cls.field=rush.read(rush.RECORD)

    def test_boundary(self):
        rows=rush.layout(self.job,self.log,self.field)
        self.assertEqual(len(rows),320)
        for n,point in [(45,46),(215,216)]:
            self.assertEqual(rows[n-1]['file'],rows[n]['file'])
            self.assertNotEqual(rows[n-1]['id'],rows[n]['id'])
            self.assertNotEqual(rows[n]['file'],rows[point]['file'])
        for name,(a,b) in rush.RINGS.items():
            self.assertEqual([r['sourceIndex']for r in rows[::2]if r['shot']==name and r['point']],list(range(a,b)))

    def test_ambiguity(self):
        for fields in [dict(hold='near-crosshair'),dict(point=[960,540]),dict(point=None),dict(pts=-2)]:
            tips=copy.deepcopy(self.field)
            tips['shots']['G1'][24].update(fields)
            with self.assertRaises(ValueError):
                rush.layout(self.job,self.log,tips)

    def test_wrong_decoded_frame(self):
        job=copy.deepcopy(self.job)
        job['cues'][1]['sourcePts'][0]+=3003
        with self.assertRaises(ValueError):
            rush.layout(job,self.log,self.field)

    def test_crop_and_open_center(self):
        im=Image.new('RGB',(1920,1080),'#275196')
        detail=im.crop(rush.tip.VIEWS['G1'])
        panel=rush.panel(im,detail,'G1',[914,587])
        self.assertEqual(panel.size,(984,984))
        self.assertEqual(panel.crop((0,0,984,554)).getextrema(),((39,39),(81,81),(150,150)))
        self.assertEqual(panel.getpixel((651,906)),(39,81,150))
        self.assertEqual(panel.getpixel((651,955)),(39,81,150))
        self.assertEqual(panel.getpixel((651,859)),(255,226,108))
