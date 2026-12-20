import json
import unittest
from PIL import Image
import take112 as take
import score112 as score
import checks112


class MineTake(unittest.TestCase):
    def test_staged_variant(self):
        meta,source,data=take.prepare()
        rows=[json.loads(line) for line in data.splitlines()]
        self.assertEqual(rows,list(take.samples()))
        self.assertEqual(len(rows),len(score.VIEWS)+60*len(score.MOVING))
        self.assertEqual(meta['count'],len(rows))
        self.assertIn(b'public static class MineTake112 {',source)
        self.assertIn(b'j==1 ? ColorOf(0xa3fffc) : src.GetColor',source)
        self.assertNotIn(b'MINE112_KEY',source)
        self.assertIn(b'new MineWorld112(folder)',source)
        self.assertIn(b'return At(pick.tip);',source)
        with self.assertRaises(ValueError):
            take.camera(source.decode())

    def test_journal(self):
        rows=list(take.samples())
        for n,before,after in [(47,7,8),(48,8,9),(51,10,11)]:
            prev=next(r for r in rows if r['id']==n and r['op']==before)
            end=next(r for r in rows if r['id']==n and r['op']==after)
            self.assertLess(prev['tick'],end['tick'])
            self.assertTrue(checks112.events(prev,end))
        self.assertEqual(score.expected(rows[-1])['cells'],score.expected(score.pose(37,30))['cells'])
        self.assertEqual(score.expected(rows[-1])['resident'],'ABC')
        for first,last in ((18,23),(24,26)):
            fall={r['fall'] for r in rows if first<=r['id']<=last}
            self.assertEqual(fall,set(range(-1,56)))

    def test_pilot_contrast_and_wrong_frame(self):
        samples=take.guide.checked_pilot()
        for n in (103,108):
            item=samples[n]
            row=item['pose']
            log=item['trace'][0]
            with Image.open(take.guide.SOURCE/f'{n:05}.png') as im:
                self.assertLess(abs(take.shaft_delta(im)[1]),15)
                with self.assertRaisesRegex(ValueError,'Handle fades'):
                    take.check_handle(im,row,log)
            fake=Image.new('RGB',(1080,1080),(131,86,60))
            fake.paste('#a3fffc',(575,236,582,255))
            self.assertGreater(take.check_handle(fake,row,log)['minimum'],100)
            with self.assertRaises(ValueError):
                take.check_handle(fake,row,dict(log,tick=17))
            with self.assertRaises(ValueError):
                take.check_handle(fake,row,dict(log,tip=[540,270]))
            with self.assertRaises(ValueError):
                take.check_handle(fake.resize((375,375)),row,log)
            fake.paste((131,86,60),(575,240,582,241))
            with self.assertRaisesRegex(ValueError,'Handle fades'):
                take.check_handle(fake,row,log)


if __name__=='__main__':
    unittest.main()
