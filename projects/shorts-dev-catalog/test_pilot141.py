"""CPU score, timing, projection and negative verification controls. No captures."""
import json
import unittest

import checks141 as checks
import guide141 as guide
import pilot141 as pilot
import score141 as score
import tiles141 as model


def end(i):
    return checks.expected(score.pose(i,60))


class PanelPilot(unittest.TestCase):
    def test_pins_and_catalog(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual((cfg['count'],cfg['source']),(216,'C05'))
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/EAThe80_Prop_Light_Switch_01a.fbx\n'))
        self.assertEqual([json.loads(v) for v in data.splitlines()],score.poses())
        draft=pilot.read(pilot.plan)
        self.assertEqual((len(draft['lines']),len(draft['experiments'])),(58,18))
        self.assertEqual(draft['status'],'draft')
        self.assertTrue(all(not c['confirmed'] for c in draft['gameCandidates'].values()))

    def test_clock_and_types(self):
        rows=score.poses()
        self.assertEqual(len(rows),len({(r['id'],r['tick']) for r in rows}))
        self.assertTrue(set(score.KEYS)<={(r['id'],r['tick']) for r in rows})
        for row in rows:
            for field in ('angle','slide','lift'):
                self.assertIs(type(row[field]),float)
            self.assertTrue(0<=row['angle']<=82)
            self.assertTrue(0<=row['slide']<=16)
        for i,v in score.VIEWS.items():
            clocks=[score.pose(i,k)['clock'] for k in range(61)]
            self.assertEqual(sorted(clocks),clocks)
            self.assertEqual((clocks[0],clocks[-1]),score.SCENES[v][1][i%3:i%3+2])
            if score.VIEWS.get(i+1)==v:
                a,b=score.pose(i,60),score.pose(i+1,0)
                for field in set(a)-{'id','tick'}:
                    self.assertEqual(a[field],b[field],(i,field))

    def test_registered_plate(self):
        self.assertEqual(end(5)['hidden'],0)
        self.assertEqual(end(8)['hidden'],256)
        self.assertEqual(end(8),end(56))
        self.assertEqual(sum(end(8)['sampled']),768)
        self.assertEqual(end(8)['same'],256)
        self.assertEqual(end(8)['sameColor'],48)
        self.assertEqual(end(10)['sameColor'],256)
        for i in (6,7,8,54,55,56):
            for t in range(61):
                row=score.pose(i,t)
                status=checks.expected(row)
                self.assertTrue(0<=status['hidden']<=256)
                self.assertEqual(sum(status['sampled'][4:8]),256)
                self.assertEqual(sum(status['sampled'][8:]),512)
                self.assertEqual(sum(status['sampled'])+status['hidden'],1024)
        start=next(iter(checks.centers(score.pose(6,0))))
        self.assertEqual(start[:4],(0,0,0,106))
        self.assertLess(start[4],540)

    def test_bit_order_and_detail(self):
        self.assertEqual(end(22)['reading'],[-1]*8)
        self.assertEqual(end(23)['reading'],[0,0,1,2,2,3,3,3])
        self.assertEqual(end(23)['packed'][8],0b0000011010111111)
        self.assertEqual(sum(end(23)['sampled']),64)
        self.assertEqual(end(23)['sampled'][4:],[0]*12)
        for i in (18,21,22,23,26):
            row=score.pose(i,60)
            self.assertEqual(score.frame(row)['reveal']['bytesShown'],row['shown'])
            self.assertEqual(score.expected(row)['reading'],score.frame(row)['reveal']['combined'][16:24])

    def test_alternative_in_reclaimed_slot(self):
        costs=[end(i)['bytesUsed'] for i in (29,30,31,32,36,37,38,39)]
        self.assertEqual(costs,[256,192,128,64,64,80,80,64])
        self.assertNotIn(score.EXTRA,model.PATTERNS)
        a,b=score.pose(37,29),score.pose(37,30)
        self.assertEqual(bytes(b['bank'][64:]),score.EXTRA)
        self.assertEqual(a['bank'],b['bank'][:64])
        self.assertEqual(score.panel(a),score.panel(b))
        self.assertEqual(max(b['names']),3)
        self.assertEqual(end(37)['variants'],4)
        self.assertEqual(end(49)['variants'],5)
        self.assertEqual(end(37)['rackChecks'],1024)

    def test_palette_spill_and_glint(self):
        base=score.panel(score.pose(32,60))
        for i,indices,colors in ((43,0,208),(46,16,16),(49,4,4)):
            current=score.panel(score.pose(i,60))
            for field,count in (('indices',indices),('colors',colors)):
                self.assertEqual(sum(a!=b for a,b in zip(base[field],current[field])),count)
        self.assertEqual(end(43)['selector'][:4],[0,0,2,2])
        self.assertEqual(end(43)['selector'][4:8],[0,0,2,2])
        self.assertEqual(end(46)['bytesUsed'],64)
        self.assertEqual(end(49)['bytesUsed'],80)
        self.assertEqual(end(53)['bytesUsed'],64)

    def test_guide_margins(self):
        # Test all 3,294 review phases. Reuse type measurements for identical
        # sets of titles and controls; projection is independent of labels.
        seen=set()
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                for lang in ('ko','en'):
                    label=lang,row['view'],guide.titles(row,lang),guide.subtitle(row,lang)
                    key=label,row['shown'],row['arrow'],len(row['bank'])
                    if key in seen:
                        continue
                    seen.add(key)
                    boxes=[]
                    for text,x,y,font,_ in guide.layout(row,lang):
                        a,b,c,d=font.getbbox(text)
                        box=a+x,b+y,c+x,d+y
                        self.assertTrue(28<=box[0]<box[2]<=1052,text)
                        self.assertTrue(0<=box[1]<box[3]<=150 or 380<=box[1]<box[3]<=919
                                        or 930<=box[1]<box[3]<=1080,text)
                        if 380<=box[1]<919:
                            self.assertTrue(box[0]>775 or (row['view'] in score.DETAIL and box[1]>736),text)
                        self.assertGreaterEqual(font.size*375/1080,13)
                        for u,v,w,h in boxes:
                            self.assertTrue(w<=box[0] or u>=box[2] or h<=box[1] or v>=box[3],text)
                        boxes.append(box)
        self.assertGreater(len(seen),70)

    def test_orientation_and_incomplete_masks(self):
        class Pins:
            def __init__(self,inverted):
                self.inverted=inverted
            def getpixel(self,pos):
                return (65,198,245) if (pos[1]<540)!=self.inverted else (255,154,62)
        guide.orientation(Pins(False))
        with self.assertRaises(ValueError):
            guide.orientation(Pins(True))
        # Deliberately absent pixels and one erroneous sample must raise flags.
        row=score.pose(8,60)
        bad=dict(frame=0,pose=row,orientation=1,switches=1,state=dict(end(8),errors=1,firstError=19),
                 cx=540,cz=0,span=1080,elevation=70,seconds=1,
                 pixels=[1080**2]+[0]*31,safe=[1024*780]+[0]*31,
                 left=[0]*32,right=[0]*32,top=[0]*32,bottom=[0]*32)
        _,issues=checks.assess(row,0,bad,model.report())
        self.assertTrue(any('depth' in issue[1] for issue in issues))
        for tag in (2,3,12,13,14,15,30,31):
            self.assertTrue(any(issue[1:3]==['Visibility',tag] for issue in issues))
        bad['state']['sampled'][12]+=1
        with self.assertRaises(AssertionError):
            checks.assess(row,0,bad,model.report())

    def test_reject_corruption(self):
        for args in ((2,0),(57,0),(3,False),(4,-1),(5,61)):
            with self.assertRaises(ValueError):
                score.pose(*args)
        for field in ('names','bank','palette','lookup'):
            row=score.pose(31,60)
            row[field][0]+=1
            with self.assertRaises(ValueError):
                checks.expected(row)
        for field in ('attr','lift','clock','angle','focus','arrow'):
            row=score.pose(31,60)
            row[field]+=1
            with self.assertRaises(ValueError):
                checks.expected(row)


if __name__=='__main__':
    unittest.main()
