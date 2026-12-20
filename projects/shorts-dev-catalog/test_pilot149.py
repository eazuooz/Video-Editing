"""Synthetic pixel records exercise diagnostic failures without an editor or capture."""
import unittest
from base64 import b64encode, b64decode

import checks149 as checks
import guide149 as guide
import score149 as score
import bits149 as model


def fixture(row):
    i,t=row['id'],row['tick']
    s=score.expected(row)
    rgb,grid=bytearray(),score.grid(row)
    pixels=[0]*32
    bounds={k:[0]*32 for k in ('left','top','right','bottom')}
    def box(tag,x,y,w,h,area=None):
        if not w:
            return
        pixels[tag]=w*h if area is None else area
        for name,value in zip(bounds,(x,y,x+w-1,y+h-1)):
            bounds[name][tag]=value
    for v in grid:
        rgb.extend((0x263d54,*score.COLORS)[v].to_bytes(3,'big'))
    for tag in range(1,5):
        ps=[(k%32,k//32) for k,v in enumerate(grid) if v==tag]
        if ps:
            x,y=zip(*ps)
            box(tag,446+16*min(x),178+16*min(y),16*(max(x)-min(x)+1),
                16*(max(y)-min(y)+1),256*len(ps))
    digits=[-1]*8
    colors=[0x102137]*4
    for k,ink in enumerate(score.inks(row)):
        colors[k]=score.COLORS[ink]
        w=48 if s['bits'] else 118
        box(5+k,467+157*k-(60 if w==48 else 59),722,w,58)
        if s['bits']:
            digits[2*k+1]=ink%2
        if s['bits']==2:
            digits[2*k]=ink//2
    for k,n in enumerate((812,420)):
        box(9+k,440,722,568,58,n*digits.count(k))
    if s['lit']:
        for k in range(11,15):
            box(k,120,245,100,100)
    for k,x in enumerate((128,298)):
        box(15+k,x-50,600,100,90)
        box(17+k,x-63,734,126,52)
    x=90
    for k,n in enumerate(checks.portions(row,s),19):
        box(k,x,840,3*n,40)
        x+=3*n
    if s['need']>300:
        box(23,1007,838,28,44)
    if not s['valid']:
        box(24,165,330,96,96)
    if s['sample']:
        box(25,420,162,562,542,1664)
    if 24<=i<=26:
        box(26,402,801,max(12,t*10) if i==24 else 600,8)
    if i==35:
        box(27,942,815,32,21,330)
    if 18<=i<=22 or i in (28,29):
        box(28,404,801,126,8)
    if i in (28,29):
        for k,n in enumerate(score.COLORS[min(3,t//15)].to_bytes(3,'big')):
            box(29+k,85,549+16*k,n,12)
    safe=list(pixels)
    pixels[0]=1080**2-sum(pixels)
    safe[0]=1024*780-sum(safe)
    return dict(pose=row,frame=0,pixels=pixels,safe=safe,state=s,parcels=2,orientation=1,
                seconds=row['clock']/60,cx=0,cz=0,span=1080,elevation=90,
                paints=colors,digits=digits,
                switches=[0xfffae7 if s[k] else 0x101f32 for k in ('stored','lit')],
                cells=b64encode(grid).decode(),rgb=b64encode(rgb).decode(),
                card=b64encode(score.DATA if s['valid'] else score.DATA[:-1]).decode(),**bounds)


class TestReader(unittest.TestCase):
    def test_clocks_and_edges(self):
        samples=score.poses()
        keys={(r['id'],r['tick']) for r in samples}
        self.assertEqual(len(keys),len(samples))
        self.assertLessEqual(len(samples),230)
        self.assertTrue(set(score.KEYS)<=keys)
        self.assertEqual(list(score.VIEWS),[*range(3,51),*range(53,59)])
        for i in score.CUES:
            last=None
            for t in range(61):
                r=score.pose(i,t)
                s=checks.expected(r)
                edges=(s['valid'],s['sample'],s['lit'],s['need']>300)
                if last is not None and last!=edges and i!=32:
                    self.assertTrue({(i,t-1),(i,t)}<=keys)
                last=edges
                self.assertEqual(sum(checks.portions(r,s)),s['used'])
        for i,t in [(1,60),(51,0),(False,0),(3,True),(3,61),(3,-1),(59,0)]:
            with self.assertRaises(ValueError):
                score.pose(i,t)

    def test_correct_readbacks(self):
        for row in score.poses():
            _,flags=checks.assess(row,0,fixture(row),model.report())
            self.assertFalse(flags,(row,flags))

    def test_label_bands(self):
        seen=set()
        for r in score.poses():
            for lang in ('ko','en'):
                for text,x,y,font,_ in guide.layout(r,lang):
                    a,b,c,d=font.getbbox(text)
                    self.assertTrue(52<=x+a<x+c<=1028,text)
                    self.assertTrue(0<=y+b<y+d<=150 or 930<=y+b<y+d<1080,text)
                    self.assertGreaterEqual(font.size*375/1080,13)
                    seen.add((r['view'],lang))
        self.assertEqual(len(seen),36)

    def test_real_lane_order(self):
        data=model.card(model.NAME)
        self.assertEqual(data[67],249)
        self.assertEqual(tuple(model.sprite()[268:272]),(1,2,3,3))
        self.assertEqual(score.inks(score.pose(24,30)),(1,2,3,3))
        self.assertEqual(fixture(score.pose(24,60))['digits'],[0,1,1,0,1,1,1,1])
        self.assertEqual(len(data),279)
        self.assertEqual(data[268:270],bytes([9,0]))

    def test_card_reveal(self):
        f=lambda i,t=60:score.grid(score.pose(i,t))
        self.assertEqual(f(13)[:300],f(11)[:300])
        self.assertEqual(f(13)[300:],bytes(724))
        self.assertEqual(f(37,0),bytes(1024))
        for t in range(61):
            self.assertEqual(sum(bool(x) for x in f(37,t))%4,0)
        for i in (38,47,56,58):
            self.assertEqual(f(11),f(i))
        for i in (40,44,45,57):
            self.assertEqual(f(i),bytes(1024))

    def test_length_failure_and_trigger(self):
        e=lambda i,t=60:score.expected(score.pose(i,t))
        self.assertEqual([e(i)['used'] for i in (26,29,31,32,35,40,42)],[256,268,277,279,279,278,279])
        self.assertEqual([e(39,j)['match'] for j in (29,30)],[1024,0])
        self.assertEqual([e(i)['valid'] for i in (38,41,42)],[1,0,1])
        self.assertEqual([e(i)['lit'] for i in (45,47,57,58)],[0,1,0,1])
        self.assertTrue(all(e(i)['stored'] for i in (45,47,55,57,58)))
        self.assertEqual(e(55)['need'],558)
        self.assertEqual(e(55)['used'],279)

    def test_reject_corruption(self):
        r=score.pose(24,60)
        for field in ('digits','paints','switches'):
            src=fixture(r)
            src[field][0]^=1
            self.assertTrue(checks.assess(r,0,src,model.report())[1],field)
        for key in ('rgb','cells'):
            src=fixture(r)
            src[key]=b64encode(b64decode(src[key])[::-1]).decode()
            self.assertTrue(checks.assess(r,0,src,model.report())[1],key)
        src=fixture(r)
        src['card']=b64encode(score.DATA[:-1]).decode()
        with self.assertRaises(AssertionError):
            checks.assess(r,0,src,model.report())

    def test_reject_clipping(self):
        r=score.pose(35,60)
        for tag in (1,11,14,16,19,22,27):
            src=fixture(r)
            src['safe'][tag]-=1
            src['safe'][0]+=1
            self.assertTrue(checks.assess(r,0,src,model.report())[1])
        src=fixture(r)
        src['left'][1]+=1
        self.assertTrue(checks.assess(r,0,src,model.report())[1])


if __name__=='__main__':
    unittest.main()
