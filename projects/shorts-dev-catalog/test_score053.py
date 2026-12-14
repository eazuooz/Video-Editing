import unittest
import score053 as m

def end(i):
    return m.pose(i,m.TICKS[i])


class TicketMotion(unittest.TestCase):
    def test_segments(self):
        self.assertEqual(set(m.TICKS),set(range(1,56))-{1,2,15,16,17,18,29,30,37,38,54,55})
        self.assertEqual({p['view'] for p in m.testposes()},set(range(1,14)))
        for p in m.testposes():
            self.assertTrue(p['pieces'])
            self.assertGreater(len(p['pieces']),1)

    def test_replace_and_reset(self):
        self.assertEqual([end(i)['miss'] for i in (7,8,9,10,11,12)],[2,3,8,8,3,0])
        self.assertEqual([end(i)['chance'] for i in (8,9,11,12)],[.25,.25,1,.25])
        for i in (7,8,9):
            for u in range(m.TICKS[i]+1):
                row=m.pose(i,u)
                self.assertEqual(sum(a['kind']==2 for a in row['pieces']),1)
                self.assertEqual(sum(a['kind']==1 for a in row['pieces']),3)

    def test_empty_before_fill(self):
        self.assertEqual([end(i)['left'] for i in (19,20,21,22)],[4,3,2,1])
        self.assertEqual(m.pose(23,43)['left'],0)
        self.assertEqual(end(23)['left'],4)
        self.assertEqual(end(22)['chance'],1)
        self.assertEqual(end(28)['miss'],6)
        self.assertEqual([a['kind'] for a in end(28)['pieces'] if a['kind'] in (1,2)],[2]+[1]*6+[2])

    def test_prd_and_reset(self):
        self.assertAlmostEqual(end(33)['chance'],3*m.C)
        self.assertEqual(m.pose(34,45)['win'],1)
        self.assertEqual(end(34)['chance'],m.C)
        self.assertEqual(end(36)['chance'],.75)
        self.assertAlmostEqual(end(41)['chance'],m.C)

    def test_zoom_has_one_scale(self):
        bars=[p['w'] for p in end(48)['pieces'] if p['z']==-90]
        self.assertEqual(len(bars),2)
        for w,v in zip(bars,(end(47),end(48))):
            self.assertAlmostEqual(w*.12/533,v['chance'])

    def test_limits(self):
        self.assertEqual([end(i)['left'] for i in (42,43,44)],[16,12,9])
        self.assertAlmostEqual(end(47)['chance'],.75**8)
        self.assertAlmostEqual(end(48)['chance'],sum(m.DATA['increasing']['first'][8:]))
        self.assertEqual(sum(a['kind']==5 for a in end(51)['pieces']),22)
        self.assertEqual(end(53)['chance'],4)
