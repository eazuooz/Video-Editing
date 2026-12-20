"""CPU preflight. No frames are generated, decoded or written."""
from functools import lru_cache
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import guide127 as g
import score127 as s


class Harbour(unittest.TestCase):
    def test_script_order_and_contract(self):
        draft = json.loads((Path(__file__).parent/'drafts/127-pilot.json').read_bytes())
        views = {r['id']:int(r['shot'][1:]) for r in draft['lines'] if r['shot'].startswith('D')}
        self.assertEqual(views,s.VIEWS)
        self.assertEqual(s.CUES,tuple((x['cues'][0],x['cues'][-1]) for x in draft['experiments']))
        rows = s.poses()
        self.assertEqual(rows,json.loads(json.dumps(rows,allow_nan=False)))
        self.assertEqual(len(rows),218)
        order = [(r['id'],r['tick']) for r in rows]
        self.assertEqual(order,sorted(set(order)))
        self.assertTrue({(i,t) for i in views for t in (0,30,60)}<=set(order))
        for row in rows:
            self.assertEqual(set(row),{'id','view','tick','clock'})
            self.assertTrue(all(type(x)==int for x in row.values()))
            self.assertEqual(row,s.pose(row['id'],row['tick']))
        self.assertEqual(len(s.KEYS),44)
        self.assertEqual(s.KEYS,tuple(sorted(set(s.KEYS))))
        self.assertTrue(set(s.KEYS)<=set(order))
        self.assertEqual({views[i] for i,t in s.KEYS},set(range(1,23)))

    def test_clocks(self):
        rows = s.poses()
        for view in range(1,23):
            clocks = [r['clock'] for r in rows if r['view']==view]
            last = (11 if view in (1,22) else 5 if 16<=view<=19 else
                    1 if view==20 else 6 if view==21 else 0)
            self.assertEqual(set(clocks),set(range(last+1)))
            if view!=21:
                self.assertEqual(clocks,sorted(clocks))
        for i,bounds in {51:(0,0),52:(1,5),53:(5,5),54:(0,0),55:(0,5),56:(5,5),
                         60:(0,0),61:(0,0),62:(0,1),63:(1,6),64:(0,1),65:(1,6)}.items():
            self.assertEqual(tuple(s.pose(i,t)['clock'] for t in (0,60)),bounds)

    def test_counts_and_neighbourhood(self):
        q = s.readings(s.pose(35,60))
        self.assertEqual((q['count'],q['center'],q['candidates'],q['neighbours']),(1000,500,35,12))
        self.assertAlmostEqual(q['farthest'],(40**2+24**2)**.5)
        self.assertEqual((q['allTests'],q['localTests'],q['accepted'],q['oneCell']),
                         (999000,31712,11354,999000))
        for i,mark in ((11,'46.6 m'),(14,'999,000'),(26,'0.2 m'),(28,'0.28 m'),
                       (35,'12'),(37,'31,712'),(38,'11,354'),(44,'999,000')):
            for lang in ('ko','en'):
                self.assertIn(mark,' '.join(g.titles(s.pose(i,60),lang)))
        for i in (18,19,20,39,40,41):
            for lang in ('ko','en'):
                title = ' '.join(g.titles(s.pose(i,30),lang))
                self.assertNotRegex(title,r'ms|초|fps|배속')

    def test_decisions_are_not_distance_checks(self):
        readings = [s.readings(s.pose(55,t)) for t in range(0,61,12)]
        for key,want in [('simultaneous',[1000,0,0,0,0,0]),('staggered',[167]*4+[166]*2)]:
            values = [r[key] for r in readings]
            self.assertEqual(values,want)
            self.assertEqual(sum(values),1000)
        self.assertEqual(readings[0]['peak'],(1000,167))
        for i in (3,4,66,67):
            self.assertEqual([s.readings(s.pose(i,t))['group'] for t in range(0,61,12)],list(range(1,7)))
        bar = g.layout(s.pose(59,60))
        self.assertIn('1,000',bar[0][0])
        self.assertIn('1,000',bar[1][0])
        self.assertIn('167',bar[2][0])
        self.assertLess(bar[1][1],540)
        self.assertGreater(bar[2][1],540)

    def test_emergency_is_a_target_only(self):
        for i in (62,63,64,65):
            for t in range(61):
                row = s.pose(i,t)
                clock = row['clock']
                for lang,flag in [('ko','목표 속도 0'),('en','Target speed 0')]:
                    _,a,b = g.layout(row,lang)
                    self.assertEqual((a[-1],b[-1]),(g.GOLD,g.MINT))
                    self.assertEqual(flag in a[0],clock==6)
                    self.assertEqual(flag in b[0],clock>=1)
                    self.assertNotRegex(a[0]+b[0],r'제동 거리|정지 완료|stopped')
        self.assertIn('5장',g.titles(s.pose(63,60))[0])

    def test_phone_metrics_for_all_cues(self):
        @lru_cache(None)
        def metrics(text,face):
            return face.getbbox(text)
        for lang in ('ko','en'):
            for i in s.VIEWS:
                for t in range(61):
                    row = s.pose(i,t)
                    cells = g.layout(row,lang)
                    self.assertEqual(g.titles(row,lang),(cells[0][0],'    '.join(c[0] for c in cells[1:])))
                    w = 1080//(len(cells)-1)
                    for j,(text,x,y,face,color) in enumerate(cells):
                        left,top,right,bottom = metrics(text,face)
                        self.assertTrue(text)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        self.assertGreaterEqual(x+left,(j-1)*w+24 if j else 48)
                        self.assertLessEqual(x+right,j*w-24 if j else 1032)
                        self.assertGreaterEqual(y+top,954 if j else 24)
                        self.assertLessEqual(y+bottom,1056 if j else 126)

    def test_panel_and_contact_dimensions(self):
        frame = Mock(size=(1080,1080),mode='RGB')
        with patch.object(g.ImageDraw,'Draw') as draw,patch.object(g.Image,'new') as new:
            self.assertIs(g.panel(frame,s.pose(39,30)),frame.copy.return_value)
            draw.assert_called_once_with(frame.copy.return_value)
            self.assertEqual([r.args[0] for r in draw.return_value.rectangle.call_args_list],
                             [(0,0,1079,149),(0,930,1079,1079)])
            g.contact_sheet([frame]*44)
            new.assert_called_once_with('RGB',(1500,4125),g.INK)
            self.assertEqual(frame.resize.call_args.args[0],(375,375))
            self.assertEqual(new.return_value.paste.call_args.args[1],(1125,3750))

    def test_bad_input(self):
        for i,t in ((2,0),(45,30),(47,60),(68,0),(3,-1),(3,61),(4,False),(4,0.0)):
            with self.assertRaises(ValueError):
                s.pose(i,t)
        row = s.pose(55,30)
        for change in [dict(clock=99),dict(view=1),dict(other=4),dict(tick=True)]:
            with self.assertRaises(ValueError):
                g.titles(dict(row,**change))
        with self.assertRaises(ValueError):
            g.titles(row,'jp')
        for label in (chr(0x10ffff),'배'*100):
            with self.assertRaises(ValueError):
                g._fit(label,200,46)
        with self.assertRaises(ValueError):
            g.panel(Mock(size=(1080,540)),row)
        with self.assertRaises(ValueError):
            g.contact_sheet([])


if __name__=='__main__':
    unittest.main()
