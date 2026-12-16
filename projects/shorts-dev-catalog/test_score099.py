"""Check screen registration, timing and teaching states before launching Unity."""
import unittest
from score099 import *
from odds099 import histogram


class Illustrations(unittest.TestCase):
    def test_span(self):
        self.assertEqual(len(SCENES),41)
        self.assertEqual(set(range(1,77))-set(TICKS),{1,6,22,44,59})
        self.assertEqual({i:j for j,(a,b) in enumerate(SCENES,1)for i in range(a,b+1)},VIEWS)
        self.assertEqual(len(list(testposes())),355)
        for i,last in TICKS.items():
            self.assertEqual(set(range(last+1)),{tick_for(i,k,89,8,81) for k in range(89)})
        for case in [(2,59,59,0,53),(2,0,59,0,35),(2,0,59,0,59)]:
            with self.assertRaises(ValueError):tick_for(*case)
        with self.assertRaises(ValueError):pose(22,0)

    def test_every_tick(self):
        for i,l in TICKS.items():
            for tick in range(l+1):
                s=pose(i,tick)
                self.assertEqual(sum(s['weights']),s['total'])
                self.assertEqual(len(s['marks']),18)
                for panel,cam in enumerate((s['above'],s['below'])):
                    for p in markers(s,panel):
                        x,y=project(cam,p,panel)
                        self.assertGreater(min(x,1080-x,y-panel*540,540+panel*540-y),52)
                a=s['people'][0]
                self.assertLessEqual(abs(a['x']),4)
                self.assertTrue(0<=a['blend']<=1)
            if i+1 in VIEWS:
                self.assertEqual(pose(i,l)['people'][0]['x'],pose(i+1,0)['people'][0]['x'])

    def test_number_94(self):
        a,b=pose(34,36),pose(35,36)
        self.assertEqual([a['pick'],b['pick']],['junk','treasure'])
        self.assertEqual(markers(a,1)[2],markers(b,1)[2])
        self.assertEqual(a['ticket'],b['ticket'])
        self.assertEqual([a['total'],b['total']],[100,97])
        self.assertEqual(len({tuple(table_point(t))for t in range(1,101)}),100)
        for bad in (0,101):
            with self.assertRaises(ValueError):table_point(bad)

    def test_payouts(self):
        self.assertEqual(pose(52,36)['amounts'],[1,1,2,3,4])
        self.assertEqual({pose(52,j)['active']for j in range(37)},set(range(1,6)))
        self.assertEqual(pose(54,36)['active'],2)
        for i in (5,48):
            self.assertEqual([pose(i,j)['lift'] for j in (0,36)],[0.,1.])

    def test_double_count(self):
        def counts(i):
            blocks=pose(i,36)['boxes']
            out=[]
            for j in range(0,len(blocks),4):
                x,y,w,h=blocks[j:j+4]
                out.extend((a,b) for a in range(x,x+w)for b in range(y,y+h))
            return len(out),len(set(out))
        self.assertEqual(counts(69),(100,histogram()['junk']))
        self.assertEqual(counts(72),(1000,975))
        self.assertEqual(counts(73),(975,histogram()['treasure']))


if __name__=='__main__':unittest.main()
