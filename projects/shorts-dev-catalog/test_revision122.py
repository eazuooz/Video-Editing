"""CPU regression checks for the saved railway review. No recapture or new output."""
from copy import deepcopy
from pathlib import Path
import unittest

from PIL import Image, ImageChops, ImageColor

import revision122 as r


class RailwayReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof = r.inputs()
        cls.records = list(r.retained())

    def raw(self,n):
        src = r.RAW/f'{n:05}.png'
        self.assertEqual(r.sha(src),self.proof['frames'][src.name])
        with Image.open(src) as im:
            return im.convert('RGB')

    def panel(self,n,lang='ko'):
        j,row,pair = self.records[n]
        self.assertEqual(j,n)
        return r.panel(self.raw(n),row,pair,lang)

    def test_ids_and_story(self):
        prior = r.read(r.DRAFT)['lines']
        after = r.proposal()
        self.assertEqual(len(after),68)
        self.assertEqual([(x['id'],x['shot']) for x in prior],[(x['id'],x['shot']) for x in after])
        self.assertEqual([x['id'] for x in after if x['shot'].startswith('G')],[1,2,3,54,55])
        self.assertEqual(after[3],prior[3])
        self.assertIn('shade',after[54]['en'])
        self.assertIn('가림막',after[56]['ko'])
        self.assertIn('thirteen',after[44]['en'])
        self.assertIn('두 채',after[63]['ko'])
        self.assertEqual(prior,r.read(r.DRAFT)['lines'])

    def test_per_camera_y_not_x_or_camera_order(self):
        im = Image.new('RGB',(1080,1080))
        points = ((0,0),(1079,0),(0,539),(1079,539),(0,540),(1079,540),(0,1079),(1079,1079))
        for j,xy in enumerate(points):
            im.putpixel(xy,(j+1,100,0))
        halves = r.upright(im)
        for j,(x,y) in enumerate(points):
            self.assertEqual(halves[y//540].getpixel((x,539-y%540)),(j+1,100,0))
            self.assertEqual(im.getpixel((x,y)),(j+1,100,0))
        with self.assertRaises(ValueError):
            r.upright(halves[0])

    def test_map_trees_and_mesh_unchanged(self):
        for n,box in ((44,(140,552,844,799)),(49,(140,552,844,799)),
                      (65,(420,560,566,860)),(69,(420,560,566,860))):
            raw = r.upright(self.raw(n))[1].resize((704,352),Image.Resampling.LANCZOS)
            area = raw.crop((box[0]-140,box[1]-552,box[2]-140,box[3]-552))
            for lang in ('ko','en'):
                delta = ImageChops.difference(self.panel(n,lang).crop(box),area)
                self.assertIsNone(delta.getbbox(),(n,lang))
        self.assertEqual(sum(x>0 for x in self.records[44][2][1]['visible'][10:16]),6)

    def test_timing_and_cost(self):
        gold = ImageColor.getrgb(r.GOLD)
        self.assertNotEqual(self.panel(56).getpixel((750,958)),gold)
        self.assertNotEqual(self.panel(67).getpixel((750,958)),gold)
        self.assertEqual(self.panel(69).getpixel((750,958)),gold)
        for n,total in ((39,16),(40,18),(44,24),(56,23),(58,16),(69,23),(71,15),(79,16)):
            _,row,logs = self.records[n]
            self.assertEqual(r.score.expected(row)['total'],total)
            self.assertEqual(logs[0]['state']['late'],total>1000/60)
        for lang in ('ko','en'):
            self.assertIn('?',r.titles(self.records[56][1],lang)[0])
            self.assertNotIn('7 ms',' '.join(r.titles(self.records[56][1],lang)))
            self.assertIn('8 + 7 = 15',r.titles(self.records[71][1],lang)[1])

    def test_distance_and_village(self):
        for tick,active,changes in ((53,True,1),(54,False,2),(60,False,2)):
            state = r.score.expected(r.score.pose(45,tick))
            self.assertEqual((state['active'],state['changes']),(active,changes))
            self.assertEqual(-state['front'],11 if active else 13)
        for n,done,missing,show in ((143,6,0,False),(145,6,0,True),(153,4,0,False),
                                    (154,4,2,False),(159,2,0,False),(164,6,0,False),(166,6,0,True)):
            _,row,pair = self.records[n]
            state = r.score.expected(row)
            self.assertEqual((state['completed'],state['missing'],state['showNext']),(done,missing,show))
            self.assertEqual(sum(x>0 for x in pair[1]['visible'][16:]),done)
            self.assertEqual(any(pair[0]['visible'][16:]),show)
        self.assertIn('hidden',r.titles(self.records[154][1],'en')[0])
        self.assertIn('2×',r.titles(self.records[166][1],'en')[0])

    def test_reject_changed_state_and_camera(self):
        _,row,pair = self.records[44]
        raw = self.raw(44)
        wrong = deepcopy(pair)
        wrong[1]['state']['trees'] = 3
        for logs in (pair[:1],pair[::-1],wrong):
            with self.assertRaises(ValueError):
                r.panel(raw,row,logs)
        with self.assertRaises(ValueError):
            r.titles(row,'bad')
        with self.assertRaises(ValueError):
            r.samples('ko',[(1,0)])

    def test_all_headings(self):
        self.assertEqual(r.check(),dict(poses=168,layouts=63*61*2))

    def test_saved_sheet_pixels_when_available(self):
        source = r.sha(Path(r.__file__))
        root = r.Q/'122'/f'guide-v2-{source[:16]}'
        if not root.exists():
            self.skipTest('Optional derived contact sheets not stored here')
        receipt = r.read(root/'receipt.json')
        self.assertEqual(receipt['implementation'],source)
        self.assertEqual(receipt['check'],r.PINS[r.PROOF])
        self.assertFalse(receipt['gameplayIncluded'])
        for name,info in receipt['sheets'].items():
            self.assertEqual(r.sha(root/name),info['sha'])
        for lang in ('ko','en'):
            frames = []
            for j in range(14):
                name = f'{lang}-sheet-{j:02}.png'
                with Image.open(root/name) as sheet:
                    self.assertEqual(sheet.size,(1500,1125))
                    for cell,n in enumerate(receipt['sheets'][name]['frames']):
                        frames.append(n)
                        _,row,logs = self.records[n]
                        raw = self.raw(n)
                        target = r.panel(raw,row,logs,lang)
                        self.assertEqual(target.size,(984,984))
                        # Check the phone sheet against this exact frame and raw row order
                        # independently of the implementation of upright().
                        for k in (0,1):
                            w,h,x,y = (704,352,140,552) if k and 4<=row['view']<=9 else (864,432,60,60+492*k)
                            original = raw.crop((0,k*540,1080,k*540+540))
                            rows = original.transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((w,h),Image.Resampling.LANCZOS)
                            # Only D1/2 have white zone dividers in this upper map strip.
                            region = (0,0,300 if k and row['view']<=2 else w,132 if k else h)
                            self.assertEqual(rows.crop(region).tobytes(),
                                             target.crop((x,y,x+w,y+h)).crop(region).tobytes())
                        x,y = cell%4*375,cell//4*375
                        actual = sheet.crop((x,y,x+375,y+375))
                        self.assertIsNone(ImageChops.difference(actual,target.resize((375,375),Image.Resampling.LANCZOS)).getbbox())
            self.assertEqual(frames,list(range(168)))
