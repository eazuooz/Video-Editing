import unittest
from PIL import Image
from guide114 import font
import pilot114_v3 as v3
import score114
import tankview114 as guide


class Readback(unittest.TestCase):
    def test_two_cameras_keep_their_order(self):
        im = Image.new('RGB',(1080,1080))
        for i,y in enumerate((0,539,540,1079),start=1):
            im.putpixel((17,y),(i,0,0))
        result = guide.upright(im)
        self.assertEqual([result.getpixel((17,y))[0] for y in (0,539,540,1079)],[2,1,4,3])
        self.assertEqual(guide.upright(result).tobytes(),im.tobytes())
        for bad in (im.convert('L'),im.crop((0,0,1080,540))):
            with self.assertRaises(ValueError):
                guide.upright(bad)

    def test_wrong_orientation_or_pair(self):
        im = Image.new('RGB',(1080,1080))
        im.putpixel((571,180),(240,145,124))
        pair = [dict(panel=0,frame=8,camera='tank',switchXY=(540,359)),dict(panel=1,frame=8)]
        result = guide.screen(im,pair)
        self.assertEqual(result.getpixel((571,359)),(240,145,124))
        with self.assertRaises(ValueError):
            guide.screen(result,pair)
        pair[1]['frame'] += 1
        with self.assertRaises(ValueError):
            guide.screen(im,pair)

    def test_minus_and_slots(self):
        def signature(char):
            mask = font(36).getmask(char)
            return mask.size,bytes(mask)
        missing = signature(chr(0x10ffff))
        chars = set('-－끝점End')
        for row in score114.pilot():
            for lang in ('ko','en'):
                for title in guide.titles(row,lang):
                    chars.update(title)
                    self.assertLessEqual(font(36).getlength(title),840)
        self.assertNotIn('−',chars)
        self.assertEqual({x for x in chars if signature(x)==missing},set())
        self.assertIn('4 － 6 = -2',guide.titles(score114.pose(17,60))[1])


class ExistingPilotSamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _,_,cls.trace,cls.hashes = v3.inputs()
        cls.rows = list(score114.pilot())

    def sample(self,i):
        data = (v3.pilot.CAPTURE/f'{i:05}.png').read_bytes()
        pair = self.trace[2*i:2*i+2]
        return v3.inspect(i,data,self.rows[i],pair,self.hashes)

    def test_delayed_and_synchronous_switch(self):
        before = self.sample(9)[1]
        after = self.sample(10)[1]
        self.assertEqual((before['id'],before['tick'],after['id'],after['tick']),(5,59,5,60))
        self.assertEqual(before['before'][0][1],after['before'][0][1])
        self.assertGreater(after['lamps'][0][1]-before['lamps'][0][1],65)
        for i in (121,131,141):
            check = self.sample(i)[1]
            self.assertEqual(check['state']['centre'],2)
            self.assertEqual(check['state']['picture'],1 if i==121 else 2)
            self.assertEqual(check['lamps'][0][0],1)

    def test_three_ranges(self):
        _,entry = self.sample(102)
        _,finish = self.sample(107)
        self.assertEqual([v[0] for v in entry['lamps']],[0,0,0,0])
        self.assertEqual([v[0] for v in finish['lamps']],[0,1,0,0])
        a,b,c = [v[1] for v in finish['lamps'][1:]]
        self.assertGreater(a-max(b,c),65)

    def test_missed_end_then_segment(self):
        for i in (62,65,71,74,79):
            rgb,result=self.sample(i)
            self.assertEqual(result['state']['score'],int(i==79))
            for lang in ('ko','en'):
                plate=guide.panel(rgb,self.rows[i],self.trace[2*i:2*i+2],lang)
                self.assertEqual(plate.size,(984,984))

    def test_other_file_rejected(self):
        data = (v3.pilot.CAPTURE/'00010.png').read_bytes()
        with self.assertRaisesRegex(ValueError,'Changed tank pose'):
            v3.inspect(9,data,self.rows[9],self.trace[18:20],self.hashes)


if __name__=='__main__':
    unittest.main()
