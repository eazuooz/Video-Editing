import unittest
from math import radians,sin,cos
import guide186 as guide
import score186 as score
import pilot186
import checks186 as checks


class Bird(unittest.TestCase):
    def test_study(self):
        key,cfg,_,poses=pilot186.prepare()
        self.assertEqual(len(key),16)
        self.assertEqual([cfg['count'],len(poses.splitlines())],[363,363])
        self.assertEqual(cfg['source'],['A05','C37'])
        self.assertFalse(cfg['gameplayIncluded'])

    def test_input(self):
        seq=[score.pose(i,60) for i in (30,31,32)]
        self.assertEqual([r['clock'] for r in seq],[11,12,15])
        self.assertEqual([[b['lift'] for b in checks.expected(r).values()]for r in seq],
                         [[0,0],[0,46],[169,169]])
        with self.assertRaises(ValueError):checks.expected(dict(seq[2],clock=12))

    def test_all_labels(self):
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    for text,x,y,font,_ in guide.layout(r,lang):
                        a,b,c,d=font.getbbox(text)
                        self.assertTrue(38<=x+a<x+c<=1042)
                        self.assertTrue(0<=y+b<y+d<150 or 930<=y+b<y+d<=1080)

    def test_geometry(self):
        for row in score.poses():
            for j,b in enumerate(checks.expected(row).values()):
                offset=.165-2.2*j+b['lift']*.001
                top=offset+.607+b['body']*.001+.335+.26+.09
                hi=539.5-(top*cos(radians(7))+.64*sin(radians(7)))*checks.SCALE
                lo=539.5-((offset-.18)*cos(radians(7))-.45*sin(radians(7)))*checks.SCALE
                self.assertTrue(150<hi<lo<930,(row,j,hi,lo))
                x=539.5+(2.53-b['belt']*.001)*checks.SCALE
                self.assertTrue(98<x<982)

    def test_review(self):
        ids={(r['id'],r['tick']):i for i,r in enumerate(score.poses())}
        self.assertLessEqual(set(score.KEYS),set(ids))
        self.assertEqual({score.pose(i,60)['clock']for i in (21,22,23)},{3,5,60})
        flags=[]
        fake=[dict(orientation=1,bottom=[0]*32,left=[0]*32) for _ in ids]
        checks.comparisons(ids,fake,{f'{i:05}.png':'same'for i in ids.values()},flags)
        self.assertEqual({f[0]for f in flags},{'Jump response','Conveyor rate','Missing contrast'})
