import unittest
from PIL import Image, ImageDraw
import float114 as tip


def sample(x,y,wire=True):
    image=Image.new('RGB',(300,120),(40,60,190))
    d=ImageDraw.Draw(image)
    d.rectangle((x-5,y-5,x+5,y+5),fill='white')
    d.rectangle((x-5,y-1,x+5,y+1),fill='#bb3939')
    if wire:
        d.line((x,y+4,x+4,y+21),fill='#080810',width=2)
    return image


class NativeFloat(unittest.TestCase):
    def test_has_stripe_highlight_and_wire(self):
        self.assertEqual(tip.locate(sample(150,62)),(150,62))
        self.assertIsNone(tip.locate(sample(150,62,False)))
        self.assertIsNone(tip.locate(sample(150,3)))
        with self.assertRaises(ValueError):
            tip.locate(sample(150,62).resize((375,150)))

    def test_no_nearest_or_previous_guess(self):
        self.assertEqual(tip.locate(sample(80,40)),(80,40))
        image=sample(80,40)
        image.paste(sample(190,41).crop((165,0,230,120)),(165,0))
        self.assertIsNone(tip.locate(image))
        self.assertIsNone(tip.locate(Image.new('RGB',(300,120))))

    def test_keep_hud_separate(self):
        frame=Image.new('RGB',(1920,1080))
        frame.paste(sample(150,75),(810,437))
        _,pt,why=tip.measure(frame,'G2')
        self.assertEqual(pt,[960,512])
        self.assertEqual(why,'near-crosshair')
        frame.paste(sample(150,54),(810,437))
        self.assertEqual(tip.measure(frame,'G2')[1:],([960,491],None))
