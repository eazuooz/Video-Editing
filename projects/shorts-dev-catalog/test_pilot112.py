"""Pure CPU tests of the 112 shot list, projected marks and evidence validation."""
from itertools import groupby
import json
from pathlib import Path
import struct
import unittest

from PIL import Image
import checks112 as checks
import guide112 as guide
import score112 as score
from score112 import pose, expected, display


def sample(frame,row,prev=None):
    """Synthetic trace for tests only. It is never persisted as Unity evidence."""
    pair = []
    for j in (0,1):
        kind,shown = display(row,j)
        pair.append(dict(expected(row),frame=frame,panel=j,id=row['id'],tick=row['tick'],op=row['op'],
                         x=row['x'],view=row['view'],kind=kind,shown=shown,events=checks.events(prev,row),
                         netFaces=(1 if row['op']==3 else 5) if kind=='net' else 0,tipError=0,
                         **checks.anchors(row,j)))
    return pair


class Pilot112(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot = list(score.pilot())

    def test_every_draft_demo_and_phone_key(self):
        draft = json.loads((Path(__file__).parent/'drafts/112-pilot.json').read_bytes())
        ids = {s['id']:s['view'] for s in self.pilot}
        self.assertEqual(ids,{r['id']:int(r['shot'][1:]) for r in draft['lines'] if r['shot'].startswith('D')})
        poses = [(r['id'],r['tick']) for r in self.pilot]
        self.assertEqual(len(poses),129)
        self.assertEqual(sorted(set(poses)),poses)
        self.assertTrue(set(guide.KEYS)<=set(poses))
        self.assertEqual(set(ids[k] for k,t in guide.KEYS),set(range(1,13)))

    def test_scope_and_framing(self):
        a,b = pose(4,30),pose(7,30)
        self.assertEqual(checks.anchors(a,0),checks.anchors(b,0))
        self.assertEqual(display(a,0),display(b,0))
        self.assertEqual((display(a,1),display(b,1)),(('map','ABCDE'),('map','ABC')))
        self.assertEqual(expected(a)['counts'][1],expected(b)['counts'][1])
        self.assertEqual(checks.events(a,b),'read A A|read B AB|read C ABC')
        self.assertEqual(checks.events(b,b),'')

    def test_actual_hit_timing(self):
        for i in (15,18,24,37):
            before,hit,after = (pose(i,k) for k in (29,30,31))
            self.assertEqual(before['op']+1,hit['op'])
            self.assertEqual(hit['op'],after['op'])
            points = checks.anchors(hit,0)
            self.assertEqual(points['tip'],points['aim'])
            self.assertEqual(hit['swing'],1)
        self.assertEqual(expected(pose(15,29))['cells'][:3],[1,1,1])
        self.assertEqual(expected(pose(15,30))['cells'][:3],[1,0,1])

    def test_same_fall_distinct_contact(self):
        paths = []
        for a,b in ((18,23),(24,26)):
            history = {}
            for i in range(a,b+1):
                for tick in range(61):
                    r = pose(i,tick)
                    state = expected(r)
                    if state['moving']:
                        self.assertEqual(state['cells'][4:6],[0,0])
                        self.assertFalse(state['pickup'])
                        history[r['fall']] = state['height']
            paths.append(history)
        self.assertEqual(paths[0],paths[1])
        self.assertEqual(list(paths[0]),list(range(55)))
        self.assertGreater(paths[0][54],1.5)
        for i,goal,pick in ((23,3,0),(26,0,1)):
            landed = expected(pose(i,30))
            self.assertEqual((landed['moving'],landed['cells'][5],landed['pickup']),(0,goal,pick))

    def test_face_count_and_map(self):
        self.assertEqual([expected(pose(i,t))['pairFaces'] for i,t in
                          ((31,0),(31,1),(33,59),(33,60))],[10,12,12,10])
        old,new = [expected(pose(37,t))['counts'] for t in (29,30)]
        self.assertEqual([b-a for a,b in zip(old,new)],[0,4,0,0,0])
        self.assertEqual(new,expected(pose(42,60))['counts'])
        self.assertEqual(new,expected(pose(52,60))['counts'])
        self.assertNotEqual(checks.anchors(pose(41,0),0)['aim'],checks.anchors(pose(42,60),0)['aim'])

    def test_exact_replay_and_release(self):
        route = [pose(45,t) for t in range(61)]
        for t in range(45):
            self.assertEqual(score.travel(45,t),score.travel(46,t))
        self.assertEqual([k for k,_ in groupby(expected(r)['active'] for r in route)],list('BCD'))
        self.assertEqual([k for k,_ in groupby(expected(r)['resident'] for r in route)],
                         ['ABC','ABCD','BCD','BCDE','CDE'])
        self.assertEqual(checks.events(route[0],route[-1]),
                         'read D ABCD|release A BCD|read E BCDE|save B BCDE|release B CDE')
        self.assertEqual(expected(pose(47,15))['saved'],0)
        self.assertEqual(expected(pose(47,16))['saved'],5)
        self.assertEqual(expected(pose(48,15))['retiring'],'B')
        self.assertEqual(expected(pose(48,16))['released'],'B')
        self.assertEqual(expected(pose(48,16))['cells'],[-1]*7)
        self.assertEqual(expected(pose(48,16))['counts'][1],0)

    def test_revisit_original_is_control_only(self):
        start,raw,after,end = pose(49,0),pose(50,30),pose(51,20),pose(52,60)
        self.assertEqual(checks.events(start,end),
                         'read B BCDE|restore B BCDE|release E BCD|read A ABCD|release D ABC')
        self.assertEqual((expected(raw)['staged'],expected(raw)['cells'][-1]),('B',2))
        self.assertEqual((expected(after)['staged'],expected(after)['cells'][-1]),('',0))
        self.assertEqual(checks.anchors(raw,1)['aim'],checks.anchors(after,1)['aim'])
        for r in self.pilot:
            if r['op']==10:
                self.assertEqual(display(r,1),('control','B'))
                self.assertNotIn('B',display(r,0)[1])
        edits = score.reference()[2]
        self.assertEqual(edits,[(125,3),(350,0),(356,0),(413,0),(509,0)])
        self.assertEqual(len(b''.join(struct.pack('<HB',*a) for a in edits)),15)

    def test_all_ticks_draw_only_loaded_zones(self):
        for i in score.VIEWS:
            for tick in range(61):
                row = pose(i,tick)
                state = expected(row)
                groups = ''.join(state[k] for k in ('active','ready','retiring','staged'))
                self.assertEqual(sorted(groups),list(state['resident']))
                for j in (0,1):
                    self.assertTrue(set(display(row,j)[1])<=set(groups))
                if row['view']>=10:
                    self.assertIn(state['active'],display(row,0)[1])
                if state['released']:
                    self.assertNotIn(state['released'],groups)
                if state['active']:
                    self.assertEqual(state['active'],'ABCDE'[int(row['x']//12)])

    def test_native_coordinates_and_journal_validation(self):
        prev = None
        for i,r in enumerate(self.pilot):
            pair = sample(i,r,prev)
            proof = checks.match(r,i,pair,prev)
            self.assertEqual(proof['loadedCount'],len(pair[0]['resident']))
            self.assertEqual(proof['visibleCounts'],[len(v['shown']) for v in pair])
            prev = r
        row = pose(37,30)
        for key,value in [('events',''),('counts',[0]*5),('tipError',.004),('aim',[0,0]),('active','C')]:
            pair = sample(0,row)
            pair[0][key] = value
            with self.assertRaises(ValueError):
                checks.match(row,0,pair)
        pair = sample(0,row)
        pair[1]['netFaces'] = 4
        with self.assertRaises(ValueError):
            checks.match(row,0,pair)

    def test_mobile_guides_and_camera_order(self):
        blank = Image.new('RGB',(1080,1080),'#112235')
        frames = []
        for i,row in enumerate(self.pilot):
            for lang in ('ko','en'):
                self.assertLessEqual(max(guide.font(36).getlength(t) for t in guide.captions(row,lang)),860)
            if (row['id'],row['tick']) in guide.KEYS:
                insert = guide.panel(blank,row,sample(i,row))
                self.assertEqual(insert.size,(984,984))
                frames.append(insert)
        self.assertEqual(guide.contact_sheet(frames[:4]).size,(1500,375))
        row = pose(45,10)
        guide.panel(blank,row,sample(0,row),'en')
        with self.assertRaises(ValueError):
            guide.panel(blank,row,sample(0,row)[::-1])
        with self.assertRaises(ValueError):
            guide.panel(blank,row,sample(0,pose(45,11)))
        with self.assertRaises(ValueError):
            guide.contact_sheet([])

    def test_bad_positions(self):
        for i,t in ((1,30),(28,30),(53,30),(15,-1),(17,61),(20,True),(21,1.5)):
            with self.assertRaises(ValueError):
                pose(i,t)
        with self.assertRaises(ValueError):
            expected(dict(pose(50,30),op=11))


if __name__=='__main__':
    unittest.main()
