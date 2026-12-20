"""Press invariants, image-space coverage and independently corrupted readback tests."""
from base64 import b64encode
import unittest

import checks146 as checks
import guide146 as guide
import rim146 as model
import score146 as score


def trace_fixture(row):
    grid=score.grid(row)
    areas=[0]*32
    for k in (2,3,4):
        areas[k]=grid.count(k)*256
    for k in range(1+len(model.passes(score.frame(row)['case']))):
        areas[6+k]=680
    areas[11]=28000
    areas[12]=500 if score.frame(row)['markGaps'] else 0
    areas[13]=350 if row['focus'] else 0
    areas[14]=areas[15]=6600
    safe=list(areas)
    areas[0]=1080**2-sum(areas)
    safe[0]=1024*780-sum(safe)
    edges=[0]*32
    edges[14:16]=[109,266]
    return dict(pose=row,state=score.expected(row),pixels=areas,safe=safe,orientation=1,
                parcels=2,seconds=row['clock']/60,cx=0,cz=0,elevation=90,span=1080,
                left=edges,right=edges,frame=0,cells=b64encode(grid).decode('ascii'))


class TestPress(unittest.TestCase):
    def test_phase(self):
        rows=score.poses()
        keys={(r['id'],r['tick']) for r in rows}
        self.assertEqual(len(keys),len(rows))
        self.assertTrue(set(score.KEYS)<=keys)
        for i in score.VIEWS:
            previous=None
            for j in range(61):
                row=score.pose(i,j)
                s=score.frame(row)
                current=(s['steps'],s['markGaps'])
                if previous!=current and j:
                    self.assertIn((i,j),keys)
                    self.assertIn((i,j-1),keys)
                previous=current

    def test_sheets(self):
        for row in score.poses():
            for lang in ('en','ko'):
                for text,x,y,font,color in guide.layout(row,lang):
                    a,b,c,d=font.getbbox(text)
                    self.assertGreaterEqual(x+a,52)
                    self.assertLessEqual(x+c,1028)
                    self.assertTrue(0<=y+b<=y+d<=150 or 930<=y+b<=y+d<=1079)

    def test_unmodified_fixture(self):
        report=model.report()
        for row in score.poses():
            _,flags=checks.assess(row,0,trace_fixture(row),report)
            self.assertEqual(flags,[])

    def test_displaced_pixels(self):
        row=score.pose(38,60)
        trace=trace_fixture(row)
        pixels=score.grid(row)
        a,b=pixels.index(4),pixels.index(3)
        pixels[a],pixels[b]=pixels[b],pixels[a]
        trace['cells']=b64encode(pixels).decode('ascii')
        _,flags=checks.assess(row,0,trace,model.report())
        self.assertEqual(flags[0][2],2)

    def test_subpixel_loss(self):
        row=score.pose(29,60)
        trace=trace_fixture(row)
        for key in ('safe','pixels'):
            trace[key][3]-=1
            trace[key][0]+=1
        _,flags=checks.assess(row,0,trace,model.report())
        self.assertIn('Cell area',[f[1] for f in flags])

    def test_reused_shape(self):
        def end(i):
            return score.pose(i,60)
        self.assertEqual(score.grid(end(49)),score.grid(end(50)))
        self.assertEqual([score.expected(end(i))['built'] for i in (49,50)],[3,1])
        self.assertEqual([score.expected(end(i))['calls'] for i in (52,53)],[3,5])
        self.assertEqual(score.expected(end(29))['gold'],5)
        self.assertEqual(score.expected(end(38))['miss'],10)
        self.assertEqual(score.expected(end(53))['miss'],0)

    def test_invalid_cue(self):
        for k in [(3,61),(True,0),(1,0),(55,0),(3,-1)]:
            with self.assertRaises(ValueError):
                score.pose(*k)
        row=dict(score.pose(3,60),mode=7)
        with self.assertRaises(ValueError):
            checks.expected(row)

    def test_all_modes_visible(self):
        self.assertEqual({score.frame(r)['case'] for r in score.poses()},set(model.CASES))


if __name__=='__main__':
    unittest.main()
