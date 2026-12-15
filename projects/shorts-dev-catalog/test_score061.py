import unittest
from score061 import pose, TICKS, GAME, VIEWS, testposes
from maze061 import STORY, OTHER, hallway, pixel

class Score(unittest.TestCase):
    def test_story(self):
        self.assertEqual(set(range(1,68)),GAME|set(TICKS))
        self.assertEqual(len(GAME),12)
        all_rows=list(testposes())
        self.assertEqual(len(all_rows),len({(x['id'],x['tick']) for x in all_rows}))
        for cue,count in TICKS.items():
            for tick in range(count+1):
                r=pose(cue,tick)
                if not r['person']:continue
                at=round(r['px'])+7*round(r['py'])
                self.assertIn(at,set(r['halls'])|{8,10,12,22,24,26,36,38,40})
                self.assertEqual(len(set(r['seen'])),len(r['seen']))
                for a,b in zip(r['trail'],r['trail'][1:]):
                    x,y=hallway(a,b)
                    self.assertIn(x+7*y,r['halls'])

    def test_frontier(self):
        final=lambda i:pose(i,TICKS[i])
        s=final(35)
        self.assertEqual((s['options'],s['seen']),([],[0,1,4,7,6,3]))
        for i in (43,45,48,49):
            self.assertEqual(s['halls'],final(i)['halls'])
        self.assertEqual(final(44)['options'],[])
        self.assertEqual(final(45)['options'],[8])
        self.assertEqual(final(50)['halls'][-1],39)
        self.assertEqual(final(57)['hallCount'],8)
        self.assertFalse(final(57)['showTrail'])
        self.assertEqual(final(53)['halls'],final(59)['halls'])
        self.assertEqual(final(53)['seen'],list(STORY[-1].visited))
        self.assertEqual(final(65)['seen'],list(OTHER[-1].visited))
        self.assertNotEqual(set(final(53)['halls']),set(final(63)['halls']))

    def test_idle_order(self):
        for i in (3,31,33,34,43,45,50,52,60,61,62,63,64):
            self.assertGreater(sum(pose(i,j)['blend']>.8 for j in range(TICKS[i])),12)
        for i in (32,33,34,35,43,44,45,49,50,51,52,53,60,61,62,63,64,65):
            if i-1 not in TICKS:continue
            before=pose(i-1,TICKS[i-1]);after=pose(i,0)
            if i==60:continue
            self.assertEqual([before[k]for k in ('px','py','halls')],[after[k]for k in ('px','py','halls')])
