"""CPU-only contract tests. Never produce pictures, captures or acceptance records."""
import json
import unittest

import checks148 as checks
import guide148 as guide
import phase148 as model
import pilot148 as pilot
import score148 as score


def end(i):
    return checks.expected(score.pose(i,60))


class PlazaPilot(unittest.TestCase):
    def test_inputs_and_sampling(self):
        key,cfg,settings,rows=pilot.prepare()
        self.assertRegex(key,r'^[0-9a-f]{16}$')
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['count'],216)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(r) for r in rows.splitlines()],score.poses())
        script=pilot.read(pilot.plan)
        self.assertEqual(len(script['lines']),58)
        self.assertEqual(len(script['experiments']),18)
        self.assertEqual(script['title'].count('#'),5)
        self.assertTrue(all(not s['confirmed'] for s in script['gameCandidates'].values()))
        self.assertEqual({s['id'] for s in script['lines'] if s['shot'].startswith('G')},{1,2,57,58})

    def test_independent_lookups_for_three_vehicles(self):
        for mode in range(4):
            bits=score.matrix(mode)
            g=1 if mode in (0,3) else 2
            objects=[model.Actor(name,group,True,j not in (3,5),j not in (3,5))
                     for j,(name,group) in enumerate(zip(score.NAMES,(g,g,1,1,3,2)))]
            for a,observer in enumerate(objects[:3]):
                for b,item in enumerate(objects):
                    code=bits[6*a+b]
                    if a==b:
                        self.assertEqual(code,-1)
                    else:
                        self.assertEqual([bool(code&k) for k in (1,2,4)],
                                         model.project(observer,item,view_only=mode==1))
        self.assertEqual(score.matrix(0),score.matrix(3))

    def test_changes_have_a_sample_on_each_side(self):
        index={(r['id'],r['tick']):r for r in score.poses()}
        self.assertEqual(len(index),len(score.poses()))
        for i,(a,b) in score.CHANGES.items():
            self.assertEqual(index[i,29]['mode'],a)
            self.assertEqual(index[i,30]['mode'],b)
            if i!=25:
                self.assertNotEqual(checks.expected(index[i,29])['visible'],checks.expected(index[i,30])['visible'])
        before,after=(checks.expected(index[25,t]) for t in (29,30))
        self.assertEqual(before['visible'],after['visible'])
        self.assertEqual([before['rules'],after['rules']],[[6,6],[0,0]])
        self.assertEqual([before['locks'],after['locks']],[[1,1],[0,0]])

    def test_identical_drive_and_first_encounter(self):
        def path(first):
            return {r['clock']:checks.expected(r)
                    for i in range(first,first+(6 if first==18 else 3))
                    for t in range(61) for r in (score.pose(i,t),)}
        faulty,fixed=path(18),path(27)
        for k in sorted(faulty.keys()&fixed.keys()):
            a,b=faulty[k],fixed[k]
            self.assertEqual((a['want'],b['want']),(350+4*k,350+4*k))
            self.assertEqual(a['x'],min(542,b['want']))
            self.assertEqual(a['blocked'],int(k>=48))
            self.assertFalse(b['blocked'])
            self.assertEqual(b['x'],b['want'])
            self.assertAlmostEqual(b['wheelRadians'],-4*k/14)
        self.assertEqual(faulty[48]['x']+54,650-54)
        self.assertEqual(end(13)['x'],faulty[48]['x'])
        self.assertTrue(fixed[75]['coincident'])
        self.assertEqual(end(29)['x']-end(23)['x'],408)
        self.assertEqual(faulty[48]['wheelRadians'],faulty[150]['wheelRadians'])
        self.assertEqual([end(i)['rules'] for i in (14,23,26)],[[7,7],[6,6],[0,0]])
        self.assertEqual([end(i)['locks'] for i in (22,23,26)],[[0,0],[1,1],[0,0]])

    def test_special_objects_and_both_directions(self):
        self.assertEqual([score.pose(i,60)['viewers'] for i in (32,35)],[[0,1],[1,2]])
        self.assertEqual([end(i)['rules'] for i in (32,35)],[[7,7],[0,0]])
        self.assertEqual([end(i)['locks'] for i in (32,35)],[[1,1],[0,0]])
        self.assertEqual(end(36)['rules'],[1,1])
        self.assertEqual(end(38)['rules'],[0,1])
        self.assertEqual(end(41)['rules'],[7,7])
        self.assertEqual(end(44)['rules'],[1,0])
        self.assertEqual(end(44)['locks'],[0,0])
        self.assertEqual([end(i)['rules'] for i in (51,53,54)],[[0,0],[1,0],[0,0]])
        self.assertEqual(end(3),end(56))
        self.assertEqual([end(i)['x'] for i in (48,49,50)],[350,650,650])
        self.assertTrue(end(50)['coincident'])
        r=end(28)
        self.assertEqual(r['visible'],[1,1,0,0,1,1,0,0,1,1,1,0])
        self.assertEqual(score.point(r,0,0)[0],score.point(r,1,2)[0])

    def test_all_phases_bounds_and_native_label_clearance(self):
        seen=set()
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                state=checks.expected(row)
                for j in range(2):
                    vis=state['visible'][6*j:6*j+6]
                    # The two real near-lane roofs never obscure each other
                    # in the same panel, even at equal world positions.
                    if vis[0] and vis[2]:
                        self.assertGreaterEqual(650-state['x'],108)
                    self.assertEqual(vis[4],1)
                    self.assertNotEqual(vis[3],vis[5])
                for lang in ('ko','en'):
                    group=lang,guide.words(row,lang),tuple(row['viewers']),tuple(row['targets']),row['mode']
                    if group in seen:
                        continue
                    seen.add(group)
                    boxes=[]
                    for s,x,y,font,_ in guide.layout(row,lang):
                        a,b,c,d=font.getbbox(s)
                        self.assertGreaterEqual(font.size*375/1080,12.8)
                        l,r,top,low=x+a,x+c,y+b,y+d
                        self.assertTrue(28<=l<r<=1052 and 0<=top<low<=1080)
                        if len(boxes)<3:
                            self.assertTrue(low<150 or top>=930)
                        else:
                            self.assertTrue(34<=l<r<=266)
                            if (len(boxes)-3)%5>=2:
                                self.assertGreater(l,100)
                        for u,v,p,q in boxes:
                            self.assertTrue(u>=r or v<=l or p>=low or q<=top,(s,lang,i))
                        boxes.append((l,r,top,low))
                    self.assertEqual(len(boxes),13)

    def test_inverted_panel_or_wrong_group(self):
        row=score.pose(23,60)
        class Sample:
            def __init__(self,swap):
                self.swap=swap
            def getpixel(self,point):
                return (80,57,103) if (point[1]<540)!=self.swap else (31,67,86)
        guide.orientation(Sample(False),row)
        with self.assertRaises(ValueError):
            guide.orientation(Sample(True),row)

    def test_empty_masks_and_hidden_geometry_fail(self):
        row=score.pose(23,60)
        record=dict(frame=0,pose=row,state=end(23),orientation=1,parcels=2,cx=0,cz=0,span=1080,
                    elevation=53.130102,seconds=2.5,badIndicators=1,
                    pixels=[1080**2-1,0,0,1]+[0]*28,safe=[1024*780-1,0,0,1]+[0]*28,
                    **{k:[0]*32 for k in ('left','right','top','bottom','colours')})
        _,issues=checks.assess(row,0,record,model.report())
        self.assertIn([0,'Unexpected pixels',3,1],issues)
        self.assertIn([0,'Incorrect check or cross colour',1],issues)
        self.assertTrue(any(m[1]=='Coverage' for m in issues))
        record['state']['x']=950
        with self.assertRaises(AssertionError):
            checks.assess(row,0,record,model.report())

    def test_no_claim_from_still_comparisons(self):
        # Equal placeholder identities should always fail the transition tests.
        rows=score.poses()
        ids={(r['id'],r['tick']):n for n,r in enumerate(rows)}
        trace=[dict(orientation=1,state=checks.expected(r)) for r in rows]
        flags=[]
        checks.comparisons(ids,trace,{f'{n:05}.png':None for n in range(len(rows))},flags)
        self.assertIn([25,'Group switch not seen'],flags)
        self.assertIn([22,23,'Missing change'],flags)

    def test_bad_input(self):
        for a,b in ((1,0),(57,0),(6,-1),(14,61),(15,False),(5,.2)):
            with self.assertRaises(ValueError):
                score.pose(a,b)
        row=score.pose(29,60)
        for corrupt in (dict(clock=75),dict(aim=1),dict(mode=1),dict(viewers=[0,1])):
            with self.assertRaises(ValueError):
                checks.expected(dict(row,**corrupt))


if __name__=='__main__':
    unittest.main()
