import unittest
from score058 import GAME,VIEWS,TICKS,testposes,pose


def end(i):
    return pose(i,TICKS[i])


class Demo(unittest.TestCase):
    def test_full_range(self):
        self.assertEqual(set(VIEWS)|GAME,set(range(1,66)))
        self.assertEqual(len(VIEWS),52)
        for i in VIEWS:
            with self.assertRaises(ValueError):
                pose(i,TICKS[i]+1)
            for tick in range(TICKS[i]+1):
                p=pose(i,tick)
                self.assertEqual(p['view'],VIEWS[i])
                self.assertIn(p['lit'],range(10))
                self.assertEqual(p['lit'],p['lamps'].count(1))

    def test_demonstrated_inputs(self):
        self.assertEqual(end(6)['pathA'][1],-1)
        self.assertEqual(end(7)['pathA'][2],0)
        self.assertEqual([end(i)['travel']for i in (13,14,15)],[2,3,5])
        self.assertEqual(end(8)['pathA'],end(15)['pathA'])

    def test_timings(self):
        a,b=end(20)['pathA'],end(20)['pathB']
        self.assertEqual([i for i in range(6) if a[i]!=b[i]],[2])
        self.assertEqual((a[2],b[2]),(-2,0))
        self.assertEqual((a[5],b[5]),(-3,-3))
        self.assertEqual([end(i)['travel']for i in range(19,23)],[1,2,3,5])

    def test_next_instruction_and_input(self):
        self.assertEqual([end(i)['phase']for i in (29,30)],[0,1])
        self.assertEqual([end(i)['index']for i in (29,30)],[0,0])
        self.assertEqual([end(i)['phase']for i in (45,46,47)],[0,1,0])
        self.assertEqual(end(48)['index'],1)
        self.assertEqual(end(52)['lamps'][:3],[0,0,1])

    def test_switches(self):
        self.assertEqual(end(39)['lamps'],[-1]*10)
        self.assertEqual(end(40)['lamps'],[0,0,1,0,0]+[-1]*5)
        self.assertEqual(end(42)['lamps'],[0,0,1,0,0,0,1,0,0,0])
        self.assertEqual(end(55)['lit'],1)

    def test_one_row_at_a_time(self):
        samples=[p for p in testposes() if 56<=p['id']<=59]
        self.assertEqual({p['count']for p in samples},set(range(26)))
        for p in samples:
            self.assertEqual(p['lamps'].count(-1),25-p['count'])
        self.assertEqual(end(57)['lamps'][10:15],[1]*5)

    def test_five_rows_at_once(self):
        samples=[p for p in testposes() if 60<=p['id']<=63]
        self.assertEqual({p['count']for p in samples},set(range(6)))
        for p in samples:
            self.assertEqual(p['lamps'].count(-1),25-5*p['count'])
        self.assertEqual(end(59)['lamps'],end(62)['lamps'])
        self.assertEqual(end(63)['lit'],9)
        self.assertEqual([i for i,x in enumerate(end(63)['lamps']) if x],[2,8,10,11,12,13,14,18,22])
