import unittest
from copy import deepcopy

import checks142 as checks
import guide142 as guide
import mask142 as model
import score142 as score


class Pilot142Test(unittest.TestCase):
    def test_pose_list(self):
        rows=score.poses()
        self.assertEqual(len(rows),193)
        self.assertEqual(len(set((r['id'],r['tick']) for r in rows)),193)
        self.assertTrue(set(score.KEYS)<={(r['id'],r['tick']) for r in rows})

    def test_positions_and_text_at_all_phases(self):
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                checks.expected(row)
                for lang in ('ko','en'):
                    a,b,c=guide.layout(row,lang)
                    for txt,x,y,font,colour in (a,b,c):
                        x0,y0,x1,y1=font.getbbox(txt)
                        self.assertGreaterEqual(x+x0,50)
                        self.assertLessEqual(x+x1,1030)
                        self.assertTrue(0<=y+y0<y+y1<=150 or 930<=y+y0<y+y1<=1080)

    def test_menu_and_order(self):
        def end(i):
            return score.expected(score.pose(i,60))
        self.assertEqual([len(end(i)['allowed']) for i in [29,33,41,42]], [5,4,2,1])
        self.assertEqual([end(i)['skin'] for i in [5,31,36,47,50,51]],[1,2,3,2,0,1])
        self.assertEqual([end(i)['reveal'] for i in [5,6,52,53]],[0,1,0,1])

    def test_two_shots_same_trajectory(self):
        for i in (45,46,47):
            for t in range(61):
                a,b=score.pose(i,t),score.pose(i+3,t)
                self.assertEqual(score.camera(a),score.camera(b))
                x,y=score.expected(a),score.expected(b)
                if a['clock']>=90:
                    self.assertEqual(x.pop('skin'),2)
                    self.assertEqual(y.pop('skin'),0)
                self.assertEqual(x,y)

    def test_break_and_confirm_are_sampled(self):
        rows=score.poses()
        for v in (15,16):
            self.assertTrue({71,72,89,90}<={r['clock'] for r in rows if r['view']==v})

    def test_rejects_wrong_readings(self):
        row=score.pose(47,60)
        for key in ('focus','mode','clock'):
            bad=deepcopy(row)
            bad[key]+=1
            with self.assertRaises(ValueError):
                checks.expected(bad)
        with self.assertRaises(ValueError):
            score.pose(54,15)
        with self.assertRaises(ValueError):
            guide.titles(row,'de')

    def test_blank_image_cannot_pass(self):
        # In-memory negative fixture only.
        p=score.pose(50,60)
        trace=dict(pose=p,state=score.expected(p),frame=0,orientation=-1,parcels=2,
                   seconds=p['clock']/60,pixels=[1080**2]+[0]*31,safe=[1024*780]+[0]*31,
                   left=[0]*32,right=[0]*32,top=[0]*32,bottom=[0]*32)
        trace.update(zip(('cx','cz','span','elevation'),score.camera(p)))
        _,flags=checks.assess(p,0,trace,model.report())
        for tag in [2,3,4,11,12,13,14,15,16,17,18,19,20,21,22]:
            self.assertTrue(any(x[1:3]==['Visibility',tag] for x in flags))
        trace['state']['skin']=2
        with self.assertRaises(AssertionError):
            checks.assess(p,0,trace,model.report())


if __name__=='__main__':
    unittest.main()
