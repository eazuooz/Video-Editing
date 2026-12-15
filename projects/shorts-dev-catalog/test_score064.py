import unittest
from score064 import VIEWS, TICKS, pose, testposes, GAME


class ShaderStudy(unittest.TestCase):
    def test_cue_coverage(self):
        self.assertEqual(GAME,{1,2,14,15,28,29,49,50,64,65,73,74})
        self.assertEqual(set(VIEWS.values()), set(range(1,11)))
        poses = list(testposes())
        pairs = {(r['id'],r['tick']) for r in poses}
        self.assertEqual(len(pairs),len(poses))
        for i,last in TICKS.items():
            self.assertIn((i,0),pairs)
            self.assertIn((i,last),pairs)
        for i,t in ((2,0),(3,-1),(4,33),(7,1.5)):
            with self.assertRaises(ValueError): pose(i,t)

    def test_missed_presentation(self):
        pictures = {pose(4,k)['source']:pose(4,k) for k in range(TICKS[4]+1)}
        self.assertEqual([pictures[n]['prior'] for n in range(58,63)],[58,59,59,60,61])
        self.assertEqual([pictures[n]['cached'] for n in range(58,63)],[58,59,60,61,62])
        self.assertEqual(pictures[59]['dropA'],pictures[60]['dropA'])
        self.assertEqual(pictures[60]['dropB'],0.)
        self.assertGreater(pictures[60]['dropA'],0.)

    def test_two_distinct_changes(self):
        study = list(testposes())
        shape = [r for r in study if r['view']==3]
        light = [r for r in study if r['view']==4]
        self.assertEqual({r['light'] for r in shape},{1})
        self.assertEqual({r['seconds'] for r in light},{.5})
        self.assertEqual((light[0]['light'],light[-1]['light']),(1,-1))
        self.assertTrue(all(a['seconds']<=b['seconds']+1e-14 for a,b in zip(shape,shape[1:])))
        self.assertTrue(all(a['light']>=b['light'] for a,b in zip(light,light[1:])))

    def test_input_and_output(self):
        for i in (8,10,13,32,33,36,38,39,40,41,42,44):
            seq = [pose(i,k) for k in range(TICKS[i]+1)]
            self.assertTrue(all(0<=s['laneA']==s['laneB']<=1 for s in seq))
            self.assertTrue(all(s['laneA']<=t['laneA'] for s,t in zip(seq,seq[1:])))
        self.assertEqual(pose(46,64)['laneB'],0)
        self.assertEqual(pose(48,64)['laneB'],1)

    def test_bar_positions(self):
        self.assertEqual(pose(56,32)['baseMs'],10.)
        self.assertEqual(pose(58,64)['prepMs'],18.)
        self.assertEqual(pose(58,64)['drawMs'],0.)
        for i in (59,61,66,72):
            s=pose(i,TICKS[i])
            self.assertAlmostEqual(60*s['limitMs'],1000)
            self.assertEqual(s['prepMs']+s['drawMs'],28)
            self.assertLess(s['baseMs'],s['limitMs'])
            self.assertTrue(s['limitMs']<28<2*s['limitMs'])
