import copy
import unittest
from PIL import Image
import close112 as c


def traces(tick):
    row=c.RESTORED
    result=[]
    for panel in range(2):
        kind,shown=c.score.display(row,panel)
        points=c.checks.anchors(row,panel)
        if not panel:
            # Independent endpoint check using the actual shift in world units.
            scale,shift={0:(1080/9.5,.2),30:(1080/8.5,.375),60:(144,.55)}[tick]
            for name,coords in points.items():
                points[name]=[(540+scale*((v-540)/90-shift) if i%2==0 else
                               270+scale*(v-270)/90) for i,v in enumerate(coords)]
        result.append(dict(c.score.expected(row),**points,id=52,tick=60,view=12,op=14,closing=tick+1,
                           kind=kind,shown=shown,events='',frame=tick,x=row['x'],netFaces=0,panel=panel))
    return result


class TestClose(unittest.TestCase):
    def test_sequence(self):
        rows=list(c.rows())
        self.assertEqual(rows[-62],c.RESTORED)
        self.assertEqual([c.key(r) for r in rows[-61:]],[(55,t) for t in range(61)])
        self.assertEqual(len(rows),len(set(map(c.key,rows))))
        self.assertTrue(all(c.framing(t)[0]>c.framing(t+1)[0] for t in range(60)))
        self.assertEqual(c.score.expected(c.RESTORED)['cells'][6],0)

    def test_readback(self):
        rgb=Image.new('RGB',(1080,1080))
        for tick in (0,30,60):
            row=dict(c.RESTORED,closing=tick+1)
            prev=dict(c.RESTORED,closing=tick) if tick else c.RESTORED
            pair=traces(tick)
            before=copy.deepcopy(pair)
            self.assertEqual(c.match(row,tick,pair,prev)['cameraTick'],tick)
            for lang in ('ko','en'):
                self.assertEqual(c.panel(rgb,row,pair,lang).size,(984,984))
            self.assertEqual(pair,before)

    def test_drift(self):
        row=dict(c.RESTORED,closing=1)
        for j,name,value in [(0,'aim',[0,0]),(1,'sections',[0,0]),(0,'events','read A'),(1,'resident','ABCD'),
                             (0,'closing',2),(1,'op',9),(1,'cells',[0]*7)]:
            bad=traces(0)
            bad[j][name]=value
            with self.assertRaises(ValueError):
                c.match(row,0,bad,c.RESTORED)
        with self.assertRaises(ValueError):
            c.match(row,0,traces(0),None)
        for step in (0,-1,False,True,62,.11):
            with self.assertRaises(ValueError):
                c.key(dict(c.RESTORED,closing=step))

    def test_csharp(self):
        original=c.take.camera((c.P/'MineLab112.cs.txt').read_text('utf8'))
        code=c.camera(original)
        self.assertIn(b't.resident!="ABC"',code)
        self.assertIn(b'0xa3fffc',code)
        with self.assertRaises(ValueError):
            c.camera(code)
