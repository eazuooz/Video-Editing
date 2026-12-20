"""Read-only CPU checks. No capture, sound synthesis, preview or media files."""
import json
import unittest

import bell136 as model
import checks136 as checks
import guide136 as guide
import pilot136 as pilot
import score136 as score


def end(i):
    return checks.expected(score.pose(i,60))


class BellPilot(unittest.TestCase):
    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual((cfg['source'],cfg['count']),('B91',179))
        self.assertFalse(cfg['gameplayIncluded'] or cfg['audioRendered'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Bell_1 Asia.fbx\n'))
        self.assertEqual([json.loads(s) for s in data.splitlines()],score.poses())
        draft=pilot.read(pilot.plan)
        self.assertEqual((len(draft['lines']),len(draft['experiments'])),(55,17))
        self.assertEqual(draft['status'],'draft')
        self.assertTrue(all(not s['confirmed'] for s in draft['gameCandidates'].values()))
        self.assertFalse(score.REPORT['spatialFilterMeasured'])

    def test_boundaries(self):
        rows=score.poses()
        self.assertEqual(len(rows),len({(r['id'],r['tick']) for r in rows}))
        self.assertTrue(set(score.KEYS)<={(r['id'],r['tick']) for r in rows})
        for i,v in score.VIEWS.items():
            starts=[score.pose(i,j) for j in range(61)]
            clocks=[r['clock'] for r in starts]
            self.assertEqual(sorted(clocks),clocks)
            if v<=4:
                self.assertEqual((clocks[0],clocks[-1]),score.FRAMES[v][i%3:i%3+2])
            if (score.VIEWS.get(i+1)==v and i!=37) or i==5:
                self.assertEqual(end(i),checks.expected(score.pose(i+1,0)))
        self.assertEqual(end(35),end(53))
        self.assertLess(end(3)['hammer'],0)
        self.assertEqual((end(4)['hammer'],end(4)['flash']),(0.,1))

    def test_video_and_sample_grids(self):
        self.assertEqual([end(i)['audible'] for i in (7,8,10,11,13,14)],[0,1,0,1,0,1])
        for i,n in ((8,4800),(11,48000),(14,55977)):
            before=end(i-1)
            after=end(i)
            self.assertTrue(before['light'] and after['light'])
            self.assertEqual(after['arrival'],n)
            self.assertLess(before['elapsed'],n)
            self.assertEqual(after['elapsed']-n,23 if i==14 else 0)
            self.assertLess(before['progress'],856)
            self.assertEqual(after['progress'],856)
        self.assertEqual(end(14)['marks'],[210.,910.])

    def test_levels_and_two_partials(self):
        self.assertAlmostEqual(end(17)['values'][1],52.0412,places=4)
        self.assertAlmostEqual(end(20)['values'][1],20)
        self.assertAlmostEqual(end(23)['values'][0],20)
        self.assertAlmostEqual(end(23)['values'][1],8)
        self.assertEqual(end(26)['partialHz'],[440,3520])
        self.assertEqual(end(26)['values'],[0.,-6.])
        self.assertEqual(end(29)['values'],[0.,-24.])
        self.assertEqual(end(26)['marks'],[880.,760.])
        self.assertEqual(end(29)['marks'],[880.,400.])

    def test_both_onsets_on_same_ruler(self):
        for i in range(30,54):
            for t in range(61):
                pose=score.pose(i,t)
                self.assertEqual(pose['clock'],0)
                state=checks.expected(pose)
                self.assertEqual(state['arrival'],-1)
                self.assertEqual(state['elapsed'],-1)
                self.assertEqual((state['flash'],state['light'],state['audible']),(0,0,0))
                self.assertEqual(state['lr'],end(i)['lr'])
                self.assertEqual(state['marks'],end(i)['marks'])
        self.assertEqual(end(37)['lr'],[4812,4788])
        self.assertEqual(end(38)['lr'],[4788,4812])
        self.assertEqual(end(35)['marks'],[880.,280.])
        self.assertEqual(end(38)['marks'],[280.,880.])
        self.assertEqual(end(35)['values'][0]/model.RATE,.0005)
        self.assertEqual(end(41)['lr'],[4800,4800])
        self.assertEqual(end(44)['lr'],end(41)['lr'])
        self.assertEqual(end(41)['marks'],end(44)['marks'])
        self.assertLess(end(41)['bell'][1],397)
        self.assertGreater(end(44)['bell'][1],397)
        self.assertEqual([end(i)['folds'] for i in (44,47,50,53)],[0,1,2,0])

    def test_full_text_and_instrument_margins(self):
        seen=set()
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                checks.expected(row)
                for lang in ('en','ko'):
                    label=lang,guide.titles(row,lang),guide.subtitle(row,lang)
                    if label in seen:
                        continue
                    seen.add(label)
                    boxes=[]
                    for text,x,y,font,_ in guide.layout(row,lang):
                        a,b,c,d=font.getbbox(text)
                        box=(a+x,b+y,c+x,d+y)
                        self.assertTrue(28<=box[0]<box[2]<=1052,text)
                        self.assertTrue(0<=box[1]<box[3]<=150 or 614<=box[1]<box[3]<=913
                                        or 930<=box[1]<box[3]<=1080,text)
                        self.assertGreaterEqual(font.size*375/1080,13)
                        for u,v,w,h in boxes:
                            self.assertTrue(w<=box[0] or u>=box[2] or h<=box[1] or v>=box[3],text)
                        boxes.append(box)
        self.assertGreater(len(seen),200)

    def test_vertical_flip_guard(self):
        class Pins:
            def __init__(self,inverted):
                self.inverted=inverted
            def getpixel(self,pos):
                x,y=pos
                return (65,198,245) if (y<540)!=self.inverted else (255,154,62)
        guide.orientation(Pins(False))
        with self.assertRaises(ValueError):
            guide.orientation(Pins(True))

    def test_mutations_and_empty_masks(self):
        for i,t in ((2,0),(54,0),(3,-1),(3,61),(4,0.),(True,0)):
            with self.assertRaises(ValueError):
                score.pose(i,t)
        pose=score.pose(35,60)
        for k in ('view','clock','tenths','direction','focus'):
            with self.assertRaises(ValueError):
                checks.expected({**pose,k:pose[k]+1})
        # Deliberately absent pixels, including both orientation targets.
        trace=dict(frame=0,pose=pose,orientation=1,bells=1,lenses=[],state=end(35),
                   cx=540,cz=0,span=1080,elevation=30,seconds=0,
                   pixels=[1080**2]+[0]*31,safe=[1024*780]+[0]*31,
                   left=[0]*32,right=[0]*32,top=[0]*32,bottom=[0]*32)
        _,flags=checks.assess(pose,0,trace,model.report())
        for tag in (2,10,11,18,19,30,31):
            self.assertTrue(any(x[1:3]==['Visibility',tag] for x in flags))
        trace['state']['lr'][0]+=800
        with self.assertRaises(AssertionError):
            checks.assess(pose,0,trace,model.report())
        self.assertEqual(score.REPORT,model.report())


if __name__=='__main__':
    unittest.main()
