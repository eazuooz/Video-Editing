import unittest
import labels114 as l


class Signs(unittest.TestCase):
    def test_font(self):
        for ch in set('－-0123456789.'):
            font=l.guide.font(36)
            self.assertNotEqual(bytes(font.getmask(ch)),bytes(font.getmask(chr(0xffff))))

    def test_depth(self):
        self.assertEqual([l.number(a)for a in (-1,-.02,0,.75,1.75)],['－1','－0.02','0','0.75','1.75'])

    def test_tick(self):
        self.assertEqual(l.number(l.guide.state(l.native.film.score.pose(24,59))['picture']),'－0.02')
        self.assertEqual(l.number(l.guide.state(l.native.film.score.pose(24,60))['picture']),'0')
