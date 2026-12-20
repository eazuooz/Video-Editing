"""CPU arithmetic, synthetic traces and local input hashes. Never stages or opens Unity."""
from copy import deepcopy
import json
import unittest

import numpy as np
import checks115 as checks
import guide115 as guide
import hourglass115 as h
import pilot115 as pilot
from score115 import VIEWS, PASSES, anchors, expected, index, pose
from score115 import pilot as shots


def pair(frame,row):
    # Synthetic records exist only in this test's memory.
    result = []
    for panel in (0,1):
        boards = []
        for j in range(2 if panel==1 and row['view']==10 else 1):
            state = expected(row,j==1)
            boards.append(dict(state,**anchors(row,state,panel,j==1)))
        result.append(dict(frame=frame,id=row['id'],tick=row['tick'],view=row['view'],
                           panel=panel,boards=boards))
    return result


class Pilot115(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(shots())

    def test_read_only_package_and_scope(self):
        key,config,settings,data = pilot.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual([json.loads(line) for line in data.splitlines()],self.rows)
        self.assertEqual(config['count'],len(self.rows))
        self.assertEqual(config['source'],'B66')
        self.assertFalse(config['gameplayIncluded'])
        self.assertEqual(set(config['unity']),{'Hourglass115.cs','SandLab115.cs'})
        self.assertEqual(len(settings.splitlines()),1)
        self.assertTrue(settings.startswith(b'Assets/ThirdParty/YamyamAssetLibrary/003-'))
        self.assertTrue(settings.endswith(b'EA03_Items_Alch_HourGlass_01a.fbx\n'))
        self.assertEqual(set(VIEWS),set(range(3,42))-{22,23})
        for args in ((2,0),(22,1),(23,4),(42,0),(3,-1),(3,61),(3,.5),(3,True)):
            self.assertRaises(ValueError,pose,*args)

    def test_real_boundaries_and_phone_geometry(self):
        keys = [(s['id'],s['tick']) for s in self.rows]
        self.assertEqual(keys,sorted(set(keys)))
        self.assertTrue(set(guide.KEYS)<=set(keys))
        self.assertEqual({VIEWS[i] for i,t in guide.KEYS},set(range(1,12)))
        for frame,row in enumerate(self.rows):
            samples = pair(frame,row)
            info = checks.match(row,frame,samples)
            self.assertEqual(len(info),3 if row['view']==10 else 2)
            self.assertGreater(info[0]['phoneDiameter'],20)
            self.assertGreater(info[1]['phoneDiameter'],11)
            self.assertLess(info[0]['phoneDiameter'],26)
            for lang in ('ko','en'):
                top,bottom = guide.captions(row,lang)
                self.assertLess(guide.font(39).getlength(top),860)
                self.assertLess(guide.font(38).getlength(bottom),860)
        for i in VIEWS:
            self.assertTrue({(i,k) for k in (0,30,60)}<=set(keys))

    def test_every_pass_exposed_and_exact_at_completion(self):
        done = {}
        for s in self.rows:
            for second in range(2 if s['view']==10 else 1):
                b = expected(s,second)
                if b['done']:
                    done[b['op']] = b
        self.assertEqual(set(done),set(PASSES))
        for op,rec in PASSES.items():
            b = done[op]
            _,kind,pos = rec['after']['particles'][0]
            self.assertEqual((b['cell'],b['x'],b['y'],b['water']),(index(pos),*pos,kind==h.WATER))
            self.assertEqual(b['visits'],rec['checked'])
            self.assertEqual(b['order'],list(map(index,rec['order'])))
            self.assertEqual(b['following'],sorted(map(index,rec['following'])))
            for k in ('processed','skipped','moves'):
                self.assertEqual(b[k],len(rec[k]))

    def test_door_lift_slide_and_no_move_during_open(self):
        for i,n in [(4,45),(12,24),(27,45),(33,45)]:
            for t in range(n):
                s = pose(i,t)
                b = expected(s)
                self.assertFalse(b['ready'] or b['open'] or b['moves'])
                self.assertEqual((b['x'],b['y']),(4,4))
            end = expected(pose(i,n))
            self.assertTrue(end['open'] and end['ready'])
            self.assertEqual(end['cell'],40)
        x = [anchors(pose(4,t),expected(pose(4,t)),0)['drawer'][0] for t in range(46)]
        self.assertGreater(max(x),x[0])  # Pull clear of neighbouring slabs first.
        self.assertLess(x[-1],x[0]-200)
        for i in (5,28,29,30):
            b = expected(pose(i,60))
            self.assertEqual((b['visits'],b['moves'],b['cell']),(0,0,40))

    def test_initial_rules_and_material_reset(self):
        for i,goal in [(7,49),(8,50),(10,40),(11,39)]:
            self.assertEqual(expected(pose(i,0))['cell'],40)
            b = expected(pose(i,60))
            self.assertEqual((b['cell'],b['visits'],b['gap'],b['water']),(goal,1,i==8,i==11))
        self.assertFalse(expected(pose(12,0))['water'])

    def test_one_grain_repeat_scan_and_clear_stamp_for_later_turn(self):
        down = [expected(pose(i,t)) for i in (12,13,14) for t in range(61)]
        self.assertEqual(sorted(set(b['moves'] for b in down)),list(range(6)))
        y = [b['y'] for b in down]
        self.assertEqual(y,sorted(y))
        self.assertEqual((down[-1]['moves'],down[-1]['processed'],down[-1]['cell']),(5,6,85))
        self.assertIn('다시',guide.captions(pose(15,30))[0])
        up = expected(pose(17,32))
        self.assertEqual(up['cell'],49)
        self.assertIn(49,up['order'][:up['visits']])
        stamped = expected(pose(21,10))
        later = expected(pose(21,32))
        self.assertEqual((stamped['skipped'],stamped['moves'],stamped['dot']),(1,1,True))
        self.assertEqual((later['cell'],later['turn'],later['dot']),(49,2,False))
        self.assertEqual(expected(pose(21,60))['cell'],58)

    def test_no_push_then_one_cell_reactivation(self):
        initial = expected(pose(26,60))
        self.assertEqual((initial['visits'],initial['following'],initial['open']),(99,[],False))
        states = [expected(pose(i,t)) for i,t in ((27,60),(29,60),(31,24),(31,25),(32,60))]
        self.assertEqual([s['turn'] for s in states],[2,3,4,4,4])
        self.assertEqual([s['order'] for s in states],[[],[],[],[40],[40]])
        self.assertEqual([s['cell'] for s in states],[40,40,40,40,49])
        self.assertTrue(all(s['open'] for s in states))

    def test_full_and_near_have_independent_orders_and_equal_heights(self):
        for i in range(33,38):
            for t in range(61):
                row = pose(i,t)
                full,near = expected(row),expected(row,True)
                self.assertAlmostEqual(full['y'],near['y'],places=4)
                self.assertEqual(full['cell'],near['cell'])
                if full['ready']:
                    self.assertEqual((len(full['order']),len(near['order'])),(99,9))
        self.assertEqual((full['cell'],near['cell']),(49,49))
        self.assertEqual(full['following'],near['following'])
        self.assertEqual(len(near['following']),12)
        stacked = h.stack_limit()
        self.assertNotEqual(stacked['full'][0]['after'],stacked['near'][0]['after'])

    def test_following_sets_and_last_idle_pass(self):
        rows = [expected(pose(i,t)) for i,t in (
            (37,60),(39,60),(40,29),(40,60),(41,29),(41,46),(41,52))]
        self.assertEqual([s['visits'] for s in rows],[99,12,12,12,12,12,0])
        self.assertEqual([s['cell']//9 for s in rows],[5,6,7,8,9,9,9])
        self.assertEqual([len(s['following']) for s in rows],[12,12,12,12,12,0,0])
        for a,b in zip(rows,rows[1:]):
            self.assertEqual(sorted(b['order']),a['following'])

    def test_wrong_view_shift_wrong_list_or_stale_gate_fail(self):
        row = pose(37,60)
        both = pair(15,row)
        for key,value in [('visits',99),('order',[]),('following',[]),('open',False),
                          ('cell',40),('grain',[540,270]),('drawer',[0,0]),('scale',44)]:
            bad = deepcopy(both)
            bad[1]['boards'][1][key] = value
            self.assertRaises(ValueError,checks.match,row,15,bad)
        self.assertRaises(ValueError,checks.match,row,14,both)
        self.assertRaises(ValueError,checks.match,row,15,both[::-1])
        self.assertRaises(ValueError,checks.match,row,15,both[:1])
        self.assertRaises(ValueError,expected,dict(row,other=0),True)

    def test_colour_filter_distinguishes_the_two_materials_and_brass(self):
        for color,counts in [((255,137,38),(16,0)),((46,207,255),(0,16)),((234,180,101),(0,0))]:
            patch = np.full((4,4,3),color,dtype=np.uint8)
            self.assertEqual(tuple(checks.count_particle(patch,water) for water in (False,True)),counts)

    def test_measure_highlighted_cells_independently_of_order(self):
        # Synthetic strips only. No capture, images or files.
        board = dict(origin=(73,73),scale=5)
        samples = np.zeros((145,145,3),np.uint8)
        self.assertEqual(checks.outlined(samples,board),[])
        # Increase pitch and tile dimensions so the two strips are independent.
        board = dict(origin=(145,145),scale=25)
        samples = np.zeros((320,320,3),np.uint8)
        for x in (120,145,170):
            for y in (145,170,195):
                for sign in (-1,1):
                    e = y+11*sign
                    samples[e-1:e+2,x-10:x+10] = (98,245,207)
        self.assertEqual(checks.outlined(samples,board),[39,40,41,48,49,50,57,58,59])
        samples[154:159,135:155] = 0
        self.assertNotIn(40,checks.outlined(samples,board))


if __name__=='__main__':
    unittest.main()
