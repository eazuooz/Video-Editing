"""Check what the viewer sees, independently from the solver unit tests."""
from unittest import TestCase
import score047 as s

def last(i):
    return s.pose(i,s.span(i)[1])

class RoutePictures(TestCase):
    def test_comparison(self):
        a,b=last(16),last(26)
        self.assertEqual(a['walls'],b['walls'])
        self.assertEqual(a['segments'],b['segments'])
        self.assertEqual(a['actors'],b['actors'])
        self.assertEqual((a['steps'],b['steps']),(13,13))
        self.assertEqual((a['colors'].count(s.BLUE),b['colors'].count(s.AQUA)),(68,31))
        self.assertEqual(last(35)['checked'],10)
    def test_barrier(self):
        self.assertEqual(set(last(30)['walls'])-set(last(26)['walls']),{29})
        self.assertEqual(last(33)['steps'],15)
        self.assertEqual(last(33)['checked'],60)
        self.assertEqual(last(36)['walls'],last(26)['walls'])
        self.assertEqual(last(36)['actors'][0]['x'],2)
        self.assertEqual(last(38)['steps'],14)
    def test_no_teleport(self):
        for i in (15,26,33,38,44):
            old={}
            for k in range(s.span(i)[1]+1):
                row=s.pose(i,k)
                here={}
                for a in row['actors']:
                    x=a['x'];y=a['y'];c=a['color']
                    self.assertNotIn(round(y)*12+round(x),row['walls'])
                    self.assertNotIn((x,y),here.values())
                    if c in old:
                        u,v=old[c]
                        self.assertLess(abs(u-x)+abs(v-y),.21)
                    here[c]=(x,y)
                old=here
    def test_direction(self):
        for e in last(43)['segments']:
            self.assertTrue(e['arrow'])
            a,b=((k%12,k//12)for k in (e['a'],e['b']))
            self.assertEqual(s.DIST[a]-s.DIST[b],1)
        self.assertEqual(len(last(43)['segments']),len(s.DIST)-1)
    def test_comparison_from_turn(self):
        self.assertEqual((len(s.OPEN)-2,len(s.CLOSED)-2),(12,14))
        self.assertEqual([len(p)-1 for p in s.LANES],[13,10,12])
        self.assertEqual(len(last(44)['actors']),1)
    def test_words(self):
        self.assertEqual(last(21)['steps'],8)
        self.assertEqual(last(23)['steps'],10)
        self.assertEqual(len(s.pose(9,0)['tags']),1)
        self.assertEqual(len(last(9)['tags']),5)
        self.assertEqual([e['a']for e in last(14)['segments']],[s.cell(p)for p in s.OPEN[:0:-1]])
