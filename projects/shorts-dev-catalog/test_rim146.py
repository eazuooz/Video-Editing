from unittest import TestCase
from unittest.mock import patch
import rim146 as r


class RimTest(TestCase):
    def test_visible_key(self):
        self.assertEqual(len(r.shape()),322)
        self.assertIn((11,6),r.shape())
        self.assertNotIn((20,12),r.shape())
        self.assertEqual(len(r.shape(True)),81)

    def test_three_stages(self):
        self.assertEqual(r.frame('double',49)['steps'],['ink'])
        self.assertEqual(r.frame('double',50)['steps'],['ink','ink'])
        self.assertEqual(r.frame('double',100)['steps'],['ink','ink','face'])
        self.assertEqual(len(r.frame('double',180)['paint']),322)
        self.assertEqual(len(r.frame('wrong',180)['paint']),5)

    def test_contrast(self):
        for mode,holes,extra in [('single',72,1),('double',10,4),('fixed',0,0),('wide',30,199)]:
            frame=r.frame(mode,180)
            self.assertEqual([len(frame['holes']),len(frame['extras'])],[holes,extra])
            self.assertEqual(len(frame['ink'])-extra,frame['expected']-holes)
            self.assertFalse(set(frame['paint']) & set(frame['ink']))

    def test_two_copy_limit(self):
        self.assertFalse(r.frame('miss',149)['markGaps'])
        self.assertTrue(r.frame('miss',150)['markGaps'])
        self.assertEqual(r.frame('far',180)['inkOffsets'],r.frame('double',180)['inkOffsets'])
        self.assertEqual(r.report()['examples']['fixed']['calls'],5)

    def test_repeat_or_reuse(self):
        with patch.object(r,'shape',wraps=r.shape) as draw:
            once=r.frame('double',180)
            self.assertEqual(draw.call_count,1)
            draw.reset_mock()
            again=r.frame('recompute',180)
            self.assertEqual(draw.call_count,3)
        for k in ['paint','ink','calls','holes','extras']:
            self.assertEqual(once[k],again[k])

    def test_invalid(self):
        for n in (-1,True,None,181):
            with self.assertRaises(ValueError):
                r.frame('miss',n)
        with self.assertRaises(ValueError):
            r.frame('none',0)
