"""106 CPU checks using existing JPEG evidence and in-memory test colours only."""
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import patch

from PIL import Image, ImageColor, ImageDraw

import flight106 as flight
import gameview106 as view
import guide106 as guide
from series import P, read, sha


class GameView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = read(flight.LOG)
        cls.shots = cls.record['shots']

    def test_pins_and_confirmation_scope(self):
        pins = view.evidence()
        self.assertEqual(pins['method'],sha(P/'gameview106.py'))
        self.assertEqual(pins['study'],sha(P/'trials/106-observation-v2.json'))
        self.assertEqual(pins['fullFrameLog'],sha(flight.LOG))
        self.assertEqual(pins['acquisition'],self.record['evidence'])
        self.assertEqual(pins['source'],self.record['source'])
        self.assertFalse(pins['originalAudio'])
        self.assertEqual(len(pins['sheets']),9)
        with patch.object(view,'sha',return_value='other'),self.assertRaises(ValueError):
            view.evidence()

    def test_every_exposure_and_dark_features_in_the_review(self):
        # These are coarse JPEG contrast checks only. They cannot establish a
        # foot contact, identify damage, or establish how the game is animated.
        ranges = {'G1': [(0,47,65816,66600),(84,139,67217,68135)],
                  'G2': [], 'G3': [(72,155,43093,44478)]}
        totals = {}
        for name,sections in ranges.items():
            shot = self.shots[name]
            on = set()
            for start,end,a,b in sections:
                self.assertEqual((shot['pts'][start],shot['pts'][end]),(a,b))
                on.update(range(start,end+1))
            totals[name]=len(on)
            with Image.open(flight.LOG.parent/shot['review']) as im:
                gray=im.convert('L')
            for i in range(len(shot['pts'])):
                self.assertIs(view.active(name,shot,i),i in on)
                if i not in on:
                    continue
                u,v=view.focus(name,shot,i)
                x,y=(round((a-60+.5)*112/864-.5) for a in (u,v))
                x+=i%18*112
                y+=i//18*128
                self.assertLess(gray.getpixel((x,y)),175,(name,i))
                dark,light=gray.crop((x-6,y-6,x+7,y+7)).getextrema()
                self.assertGreater(light-dark,30,(name,i))
        self.assertEqual(totals,{'G1':104,'G2':0,'G3':84})

    def test_occlusion_and_duplicate_are_unmarked(self):
        obs=read(flight.STUDY)
        for key,expected in [('G1',[False,True,False,False]),('G2',[False]*3),('G3',[False]*3)]:
            shot=self.shots[key]
            anchors=obs['frameReview']['shots'][key]['anchors']
            self.assertEqual([view.active(key,shot,p['index']) for p in anchors],expected)
        first=self.shots['G1']
        self.assertEqual(first['pixels'][79],first['pixels'][80])
        self.assertNotEqual(first['fullFrameHashes'][79],first['fullFrameHashes'][80])
        self.assertEqual(first['pts'][79:81],[67134,67151])
        self.assertTrue(all(view.focus('G1',first,i) is None for i in (49,50,79,80,146,177,178)))

    def test_invalid_frames_or_replacement_evidence(self):
        shot=self.shots['G1']
        for i in (False,True,-1,180,1.,None):
            self.assertRaises(ValueError,view.active,'G1',shot,i)
        self.assertRaises(ValueError,view.active,'D2',shot,0)
        self.assertRaises(ValueError,view.active,'G2',shot,0)
        for field in ('viewport','pixels','fullFrameHashes','pts','cues','after'):
            changed=deepcopy(shot)
            changed[field][-1]='x'
            self.assertRaises(ValueError,view.active,'G1',changed,0)
        for stub in (None,Image.new('RGB',(1080,1080)),Image.new('RGBA',(1920,1080))):
            self.assertRaises(ValueError,view.panel,stub,'G1',shot,0)
        self.assertRaisesRegex(ValueError,'Full frame',view.panel,Image.new('RGB',(1920,1080)),'G1',shot,0)

    def test_rgb_proof_and_exact_square_even_under_both_arrows(self):
        # Inject the synthetic frame clock at this seam only. The actual
        # packet list, guard bands and review hashes are checked separately.
        image=Image.new('RGB',(1920,1080),'#224466')
        pen=ImageDraw.Draw(image)
        for x in range(12,1920,59):
            pen.line((x,0,1919-x,1079),fill='#f7e38b',width=8)
        pen.rectangle((538,184,1359,1023),outline='red',width=5)
        full=sha256(image.tobytes()).hexdigest()
        gold=ImageColor.getrgb(guide.GOLD)
        for name,index in (('G1',16),('G2',67),('G3',117),('G3',195)):
            cut=deepcopy(self.shots[name])
            x,y,w,h=cut['viewport']
            cropped=image.crop((x,y,x+w,y+h))
            cut['fullFrameHashes'][index]=full
            cut['pixels'][index]=sha256(cropped.tobytes()).hexdigest()
            with patch.object(flight,'indices',return_value=range(len(cut['pts']))):
                out=view.panel(image,name,cut,index)
                point=view.focus(name,cut,index)
                cut['pixels'][index]='different'
                self.assertRaisesRegex(ValueError,'Crop differs',view.panel,image,name,cut,index)
            self.assertEqual((out.size,out.mode),((984,984),'RGB'))
            expected=cropped.resize((864,864),Image.Resampling.LANCZOS)
            self.assertEqual(out.crop((60,60,924,924)).tobytes(),expected.tobytes())
            self.assertEqual(full,sha256(image.tobytes()).hexdigest())
            if point is not None:
                u,v=point
                a=34 if name=='G1' else 949
                self.assertEqual(out.getpixel((a,v)),gold)
                self.assertEqual(out.getpixel((u,949)),gold)
                # Check the ink survives reduction inside a 1080-wide frame.
                small=out.resize((342,342),Image.Resampling.LANCZOS)
                for px,py in [(a,v),(u,949)]:
                    r,g,b=small.getpixel((int(px*342/984),int(py*342/984)))
                    self.assertGreater(min(r,g),200)
                    self.assertLess(b,160)
            else:
                for bounds in [(0,60,60,924),(924,60,984,924),(0,924,984,984)]:
                    self.assertEqual(out.crop(bounds).getcolors()[0][1],ImageColor.getrgb(guide.INK))
                    self.assertEqual(len(out.crop(bounds).getcolors()),1)


if __name__=='__main__':
    unittest.main()
