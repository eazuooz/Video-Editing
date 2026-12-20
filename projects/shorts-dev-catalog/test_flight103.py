import unittest
from PIL import Image
import flight103 as m
from select103 import CONTACTS,CUTS,VIEW,LOWER_Y,window
from series import read

class Framing(unittest.TestCase):
    def setUp(self):
        data=read(CONTACTS)
        pages={p['start']:p for p in data['pages']}
        self.shots={k:dict(viewport=VIEW,probes=[[1180,230],[1180,LOWER_Y[k]]],
                  pts=window(pages[s],a,b)) for k,(s,a,b) in CUTS.items()}

    def test_clocks(self):
        self.assertEqual([len(m.indices(k,v))for k,v in self.shots.items()],[210,180,240])
        for k,c in self.shots.items():
            self.assertRaises(ValueError,m.indices,k,dict(c,pts=c['pts'][1:]))

    def test_centre_survives(self):
        for info in self.shots.values():
            pts=m.screen_points(info)
            img=Image.new('RGB',(984,984),(30,90,188))
            m.stamp_draw(img,pts)
            for x,y in pts:
                self.assertEqual(img.crop((x-5,y-5,x+6,y+6)).getcolors(),[(121,(30,90,188))])
                self.assertNotEqual(img.getpixel((x,y-20)),(30,90,188))

    def test_fade_ends_clear(self):
        cut=self.shots['G3']
        rgb=Image.new('RGB',(1920,1080),(30,90,188))
        n=len(cut['pts'])
        cut.update(fullFrameHashes=[m.sha256(rgb.tobytes()).hexdigest()]*n,
                   pixels=[m.sha256(Image.new('RGB',(720,720),(30,90,188)).tobytes()).hexdigest()]*n,
                   probeMedian9x9=[[[30,90,188]]*2]*n)
        a=m.panel(rgb,'G3',cut,n-13)
        b=m.panel(rgb,'G3',cut,n-12)
        self.assertNotEqual(a.tobytes(),b.tobytes())
        self.assertEqual(b.crop((60,60,924,924)).getcolors(),[(864**2,(30,90,188))])
        rgb.putpixel((0,0),(0,0,0))
        self.assertRaises(ValueError,m.panel,rgb,'G3',cut,n-1)

if __name__=='__main__':
    unittest.main()
