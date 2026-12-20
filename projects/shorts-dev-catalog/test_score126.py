"""CPU checks only. Use real font metrics and synthetic projected points without drawing."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import crowd126 as model
import guide126 as guide
import score126 as score


def readings(row):
    result = []
    for j in (0,1):
        marks = [210,210,430,210,650,210,870,210]
        state = score.expected(row)
        if j and row['view']==12:
            marks = [220,100,220,210,220,320,220,430]
        if j and row['view']==9:
            marks[:4] = [780,270,780+36*(state['distance']-1500),270]
        result.append(dict(panel=j,state=state,marks=marks,
                           **{k:row[k] for k in ('id','view','tick','clock')}))
    return result


def snapshot(i,t=30):
    return score.expected(score.pose(i,t))


class CrowdScore(unittest.TestCase):
    def test_draft_and_keys(self):
        path = Path(__file__).parent/'drafts/126-pilot.json'
        draft = json.loads(path.read_bytes())
        self.assertEqual(score.VIEWS,{line['id']:int(line['shot'][1:]) for line in draft['lines']
                                     if line['shot'].startswith('D')})
        self.assertEqual(score.CUES,tuple((r['cues'][0],r['cues'][-1]) for r in draft['experiments']))
        rows = list(score.pilot())
        self.assertEqual(rows,json.loads(json.dumps(rows,allow_nan=False)))
        order = [(r['id'],r['tick']) for r in rows]
        self.assertEqual(len(order),142)
        self.assertEqual(order,sorted(set(order)))
        self.assertEqual({i for i,t in order},set(score.VIEWS))
        self.assertTrue(set(score.KEYS)<=set(order))
        self.assertEqual(len(set(score.KEYS)),36)
        self.assertEqual({score.VIEWS[i] for i,t in score.KEYS},set(range(1,19)))
        for row in rows:
            q = score.expected(row)
            self.assertEqual(len(q),17)
            self.assertTrue(all(type(v)==int for v in q.values()))

    def test_visibility_and_motion_are_independent(self):
        initial = snapshot(5,0)
        hidden = snapshot(9,60)
        frozen = snapshot(12)
        self.assertEqual(initial,frozen)
        self.assertEqual((initial['drawn'],initial['updates']),(4096,0))
        self.assertEqual((hidden['drawn'],hidden['updates']),(0,4096*120))
        self.assertEqual((hidden['x'],hidden['z']),(32980,32620))
        self.assertEqual([(snapshot(i)['drawn'],snapshot(i)['updates'])
                          for i in (13,14,15,16)],[(4096,245760),(0,245760),(4096,0),(4096,245760)])
        for r in model.fleet():
            moved = model.advance(r,120)
            self.assertEqual([x//1000 for x in r[:2]],[x//1000 for x in moved[:2]])

    def test_frozen_search_and_rotation(self):
        r = snapshot(27)
        self.assertEqual((r['drawn']-1,r['candidates'],r['nearby']),(4095,35,8))
        phases = [score.pose(29,t) for t in range(0,61,20)]
        self.assertEqual([r['phase'] for r in phases],[0,1,2,3])
        for t,r in enumerate(phases,40):
            state = score.expected(r)
            self.assertEqual((state['phaseSize'],state['updates']),(1024,t*4096))
        self.assertEqual(snapshot(29,60),snapshot(30,0))

    def test_delay_and_guide(self):
        rows = [score.pose(31,0)]+[score.pose(32,t) for t in range(0,61,20)]
        series = [score.expected(row) for row in rows]
        self.assertEqual([r['distance'] for r in series],[1502,1498,1494,1490,1486])
        self.assertEqual([r['current'] for r in series],[0,1,1,1,1])
        self.assertEqual([r['remembered'] for r in series],[0,0,0,0,1])
        self.assertIn('아직 모름',guide.titles(rows[1])[0])
        self.assertIn('3 ticks late',guide.titles(rows[4],'en')[1])
        self.assertIn('급한 충돌',guide.titles(score.pose(33,30))[0])

    def test_address_model(self):
        self.assertEqual([score.pose(37,t)['step'] for t in range(0,61,15)],list(range(5)))
        self.assertEqual(snapshot(38)['packed'],0)
        self.assertEqual(snapshot(41)['packed'],1)
        for n,t in enumerate(range(0,61,20),1):
            self.assertEqual(snapshot(44,t)['scattered'],n)
            self.assertEqual(snapshot(47,t)['packed'],1)
        r = snapshot(51)
        self.assertEqual((r['same'],r['packed'],r['scattered'],r['strided']),(1,1024,4096,4096))
        self.assertEqual(r['updates'],0)
        self.assertEqual(snapshot(63,60)['updates'],4096*120)

    def test_eviction_and_return(self):
        self.assertEqual([snapshot(53,t)['action'] for t in (6,12,18,24,60)],[0,4,8,12,4092])
        self.assertEqual((snapshot(54,60)['action'],snapshot(54,60)['strided']),(1,1025))
        full,gone = snapshot(55,60),snapshot(56,60)
        self.assertEqual((full['resident'],full['first'],full['strided']),(64,1,64))
        self.assertEqual((gone['resident'],gone['first'],gone['strided']),(64,0,65))
        for n,t in enumerate((15,30,45),1):
            self.assertEqual(snapshot(57,t-1)['first'],0)
            self.assertEqual(snapshot(57,t)['first'],1)
            self.assertEqual(snapshot(57,t)['action'],n)
            self.assertEqual(snapshot(57,t)['strided'],1024*n+1)
        self.assertEqual(snapshot(57,60)['strided'],4096)

    def test_batch_timing_has_no_default_numbers(self):
        samples = dict(both=5.73,hidden=2.12,paused=4.06)
        for i,mode in [(13,'both'),(14,'hidden'),(15,'paused'),(16,'both')]:
            row = score.pose(i,30)
            self.assertNotIn(' ms',guide.titles(row)[0])
            self.assertIn(str(samples[mode])+' ms',guide.titles(row,'en',samples)[0])
        for bad in ({},dict(samples,both=0),dict(samples,hidden=float('nan')),dict(samples,paused=True)):
            with self.assertRaises(ValueError):
                guide.titles(row,'ko',bad)
        self.assertNotIn(' ms',' '.join(guide.titles(score.pose(59,30),'en',samples)))

    def test_all_phone_text_glyphs_and_width(self):
        for lang in ('ko','en'):
            unique = {s for i in score.VIEWS for t in range(61)
                      for s in guide.titles(score.pose(i,t),lang)}
            self.assertFalse(set(map(ord,''.join(unique)))-guide._cmap())
            self.assertLessEqual(max(guide.font(36).getlength(s) for s in unique),830)

    def test_phone_layout_using_font_metrics_only(self):
        draw = Mock()
        draw.textbbox.side_effect = lambda xy,s,font,anchor: tuple(
            round(z+xy[k%2]) for k,z in enumerate(font.getbbox(s,anchor=anchor)))
        rgb = Mock(size=(1080,1080))
        with patch.object(guide.Image,'new') as new,patch.object(guide.ImageDraw,'Draw',return_value=draw):
            for row in score.pilot():
                logs = readings(row)
                for lang in ('ko','en'):
                    guide.panel(rgb,row,logs,lang,dict(both=10.5,hidden=2,paused=9))
                if row['id']==38:
                    strings = {c.args[1] for c in draw.text.call_args_list}
                    self.assertTrue({'x 500','z 500','dx 2','dz -1'}<=strings)
                draw.reset_mock()
            new.assert_called_with('RGB',(984,984),guide.INK)
            tile = Mock(size=(984,984))
            guide.contact_sheet([tile]*12)
            new.assert_called_with('RGB',(1500,1125),guide.INK)
            self.assertEqual(tile.resize.call_args.args[0],(342,342))
            for marks in ([0]*8,[410,210]*4,[float('nan')]*8):
                row = score.pose(38,30)
                logs = readings(row)
                logs[1]['marks'] = marks
                with self.assertRaises(ValueError):
                    guide.panel(rgb,row,logs)
            with self.assertRaises(ValueError):
                guide._label(draw,490,25,chr(0x10ffff))

    def test_reject_invalid_pose_and_stale_labels(self):
        for i,t in ((1,0),(34,30),(35,60),(64,0),(7,-1),(7,61),(7,False)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        row = score.pose(9,60)
        for change in [dict(draw=0),dict(phase=1),dict(clock=119),dict(move=False)]:
            with self.assertRaises(ValueError):
                score.expected(dict(row,**change))
        with self.assertRaises(ValueError):
            guide.titles(row,'jp')
        logs = readings(row)
        for field,value in [('tick',0),('panel',0),('view',8),('state',dict(logs[1]['state'],x=0))]:
            wrong = deepcopy(logs)
            wrong[1][field] = value
            with self.assertRaises(ValueError):
                guide.panel(Mock(size=(1080,1080)),row,wrong)
        with self.assertRaises(ValueError):
            guide.contact_sheet([])


if __name__=='__main__':
    unittest.main()
