"""CPU checks of the revised 106 artwork, no original PNG opens or output files."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from PIL import Image
import guide106 as guide
import pilot106 as pilot
import score106 as score


class GuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(Image,'open',side_effect=AssertionError('No image reads')):
            cls.records=guide.checked_pilot()
        cls.rows=[r['pose'] for r in cls.records]

    def test_sample_identity(self):
        self.assertEqual(len(self.rows),288)
        self.assertEqual(self.rows,pilot.frames('pilot'))
        self.assertEqual(len(guide.KEYFRAMES),32)
        self.assertEqual(tuple(sorted(set(guide.KEYFRAMES))),guide.KEYFRAMES)
        self.assertEqual({self.rows[i]['view'] for i in guide.KEYFRAMES},set(range(1,15)))
        self.assertTrue({43,59,60,61,67,115,129}.issubset(guide.KEYFRAMES))
        proof=guide.manifest('a'*64,self.records)
        self.assertEqual(json.loads(json.dumps(proof)),proof)
        self.assertEqual(proof['check'],guide.CHECK_SHA)
        self.assertFalse(proof['humanApproved'])
        self.assertTrue(proof['sampledOnly'])
        self.assertEqual([x['frame'] for x in proof['frames']],list(guide.KEYFRAMES))
        self.assertEqual((proof['width'],proof['canvas'],proof['insert']),(375,1080,984))
        path=guide.manifest_path()
        self.assertEqual(path.parent.parent,guide.Q/'106')
        self.assertEqual(path.name,'overview.json')
        self.assertTrue(path.parent.name.startswith('guide-'+guide.CHECK_SHA[:8]))

    def test_refuse_reordered_or_changed_pose(self):
        bad=deepcopy(self.rows)
        bad[43]['cost']=0
        with patch.object(pilot,'frames',return_value=bad):
            with self.assertRaises(ValueError):
                guide.checked_pilot()
        with patch.object(guide,'CHECK_SHA','0'*64):
            with self.assertRaises(ValueError):
                guide.checked_pilot()

    def test_font_and_subtraction(self):
        affected=[i for i,row in enumerate(self.rows) if '\u2212' in ''.join(pilot.labels(row))]
        self.assertEqual(affected,list(range(43,62)))
        for i in affected:
            a,b=guide.labels(self.rows[i])
            self.assertNotIn('\u2212',a+b)
            self.assertIn('1.2점 차감' if i<59 else '12 - 1.2 = 10.8점',b)
        self.assertIn('45%',guide.labels(self.rows[61])[0])
        self.assertIn('4.86점',guide.labels(self.rows[61])[1])
        a,b=guide.labels(self.rows[67])
        self.assertIn('따로 갱신',a)
        self.assertIn('1.47점',b)
        with self.assertRaises(ValueError):
            guide.metrics('두 줄\n오류',38)
        with self.assertRaises(ValueError):
            guide.metrics(chr(0xffff),38)

    def test_two_jacks_and_the_two_sources(self):
        first,second=guide.labels(self.rows[115])
        self.assertIn('기억 25·35',first)
        self.assertIn('관측 15·35',first)
        self.assertEqual(second.count('15·35'),2)
        self.assertIn('왼쪽·오른쪽',guide.layout(self.rows[115])[0])
        self.assertIn('30·40',guide.labels(self.rows[129])[1])
        self.assertIn('30·35',guide.labels(self.rows[129])[1])
        self.assertIn('40·40',guide.labels(self.rows[139])[1])
        self.assertNotIn('주황',''.join(''.join(guide.labels(r)) for r in self.rows))
        self.assertIn('22.5·37.5',guide.labels(self.rows[109])[1])
        self.assertIn('18.4°',guide.labels(self.rows[90])[1])

    def test_illustration_is_not_a_learned_score(self):
        self.assertIn('0개',guide.labels(self.rows[163])[1])
        self.assertIn('2개',guide.labels(self.rows[164])[1])
        self.assertEqual(guide.labels(self.rows[227])[1].count('48 cm'),2)
        self.assertIn('첫 자세',guide.labels(self.rows[228])[1])
        for i in (235,274):
            a,b=guide.labels(self.rows[i])
            self.assertIn('본보기 예시',a)
            self.assertIn('다른 동작',a)
            self.assertIn('접지 비교 예시',b)
            self.assertNotIn('점',b)
        self.assertIn('AMP',guide.layout(self.rows[274])[0][2])

    def test_all_ticks_single_line_and_safe_bounds(self):
        for duration in (60,97):
            for cue in score.VIEWS:
                for tick in range(duration+1):
                    previous={}
                    row=score.pose(cue,tick,duration)
                    for x,y,s,color,n,room in guide.layout(row):
                        a,b,c,d=guide.metrics(s,n)
                        self.assertGreaterEqual(n*375/1080,11.8)
                        self.assertGreater(x-(c-a)/2,previous.get(y,0)+6)
                        previous[y]=x+(c-a)/2
                        self.assertLess(previous[y],978)
                        self.assertLess((d-b)/2,26)
                        self.assertNotIn('\u2212',s)

    def test_actual_phone_scale_on_blank_panels(self):
        # A solid calibration image exercises the whole compositor in RAM.
        src=Image.new('RGB',(1080,1080),'white')
        tile=guide.panel(src,self.rows[61])
        self.assertEqual(tile.size,(984,984))
        self.assertEqual(tile.getpixel((60,60)),(255,255,255))
        self.assertEqual(tile.getpixel((60,552)),(255,255,255))
        self.assertEqual(src.getpixel((0,0)),(255,255,255))
        phone=guide.thumbnail(tile)
        self.assertEqual(phone.size,(375,375))
        self.assertEqual(phone.getpixel((12,127)),(0,0,0))
        self.assertEqual(phone.getpixel((22,127)),(16,29,50))
        self.assertEqual(phone.getpixel((42,127)),(255,255,255))
        with self.assertRaises(ValueError):
            guide.panel(phone,self.rows[61])
        with self.assertRaises(ValueError):
            guide.thumbnail(src)
