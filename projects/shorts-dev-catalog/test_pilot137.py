"""CPU only. No media, stage, approval, trace or output file is produced."""
from copy import deepcopy
import json
from math import dist, pi
import unittest

import checks137 as checks
import guide137 as guide
import hearing137 as model
import pilot137 as pilot
import score137 as score


def end(i):
    return score.expected(score.pose(i,60))


class HearingPilot(unittest.TestCase):
    def test_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],202)
        self.assertEqual(cfg['source'],'B92')
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertTrue(settings.endswith(b'/Box_1.fbx\n'))
        self.assertEqual([json.loads(x) for x in data.splitlines()],score.poses())
        spec=pilot.read(pilot.plan)
        self.assertEqual(len(spec['lines']),58)
        self.assertEqual(len(spec['experiments']),18)
        self.assertTrue(all(not item['confirmed'] for item in spec['gameCandidates'].values()))
        self.assertEqual(spec['status'],'draft')

    def test_stops_and_continuity(self):
        samples=score.poses()
        self.assertLessEqual(len(samples),230)
        self.assertEqual(len(samples),len(set((r['id'],r['tick']) for r in samples)))
        self.assertTrue(set(score.KEYS)<={(r['id'],r['tick']) for r in samples})
        for i,v in score.VIEWS.items():
            clocks=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(sorted(clocks),clocks)
            self.assertEqual((clocks[0],clocks[-1]),score.SCENES[v][1][i%3:i%3+2])
            if score.VIEWS.get(i+1)==v:
                self.assertEqual(end(i),score.expected(score.pose(i+1,0)))
        for a,b in ((5,6),(23,24),(29,30),(32,33),(35,36),(44,45),(47,48),(50,51),(53,54)):
            self.assertEqual(score.frame(score.pose(a,60)),score.frame(score.pose(b,0)))

    def test_narrated_edges(self):
        self.assertEqual([end(i)['emitted'] for i in (6,7,8)],[0,1,0])
        self.assertEqual([end(i)['edges'] for i in (10,11,22,23,24)],[0,6,0,2,10])
        self.assertEqual([end(i)['reach'] for i in (14,17,20,26,29,41)],[4,8,12,8,12,12])
        self.assertEqual([end(i)['distance'] for i in (14,17,20,26,29,41)],[6,6,6,10,10,-1])
        for i in (14,26,41):
            s=end(i)
            self.assertEqual((s['target'],s['guard']['travel'],s['heard']),([],0.,0))
        self.assertEqual(end(41)['route'],[])
        self.assertEqual(end(17)['guard'],end(20)['guard'])
        self.assertNotEqual(end(17)['delivery'],end(20)['delivery'])

    def test_pivot_contact_and_stops(self):
        p=end(31)['guard']
        self.assertEqual((p['travel'],p['yaw']),(0.,0.))
        self.assertAlmostEqual(p['rotation'][0],-.17*pi/2/.08)
        self.assertAlmostEqual(p['rotation'][1],-p['rotation'][0])
        for i,point in ((32,[-3,2]),(34,[0,2]),(35,[3,2]),(38,[3,0]),(53,[0,2]),(55,[1,2])):
            self.assertEqual(end(i)['guard']['position'],point)
        self.assertEqual(end(38)['delivery']['position'],[3,-3])
        for row in score.poses():
            for name in ('guard','delivery'):
                cart=score.expected(row)[name]
                left,right=cart['rotation']
                self.assertAlmostEqual(model.WHEEL*(left+right)/2,cart['travel'])

    def test_toss(self):
        self.assertEqual([end(i)['nutPhase'] for i in (42,43,45,46,49)],[0,1,1,2,3])
        self.assertEqual([end(i)['emitted'] for i in (45,46,48,49)],[0,1,0,0])
        self.assertGreater(end(45)['nut'][1],model.NUT_RADIUS)
        self.assertEqual(end(46)['nut'][:3],[1.,.08,2.])
        self.assertEqual(end(45)['source'],[])
        self.assertTrue(all(end(i)['target']==[1,2] for i in range(46,57)))
        self.assertAlmostEqual(dist(end(49)['nut'][0:3:2],end(55)['guard']['position']),1.)
        self.assertAlmostEqual(model.NUT_RADIUS*(end(49)['nut'][3]-end(46)['nut'][3]),1.)

    def test_all_projection_and_text_bounds(self):
        labels=set()
        for i in score.VIEWS:
            for tick in range(61):
                row=score.pose(i,tick)
                checks.expected(row)
                for lang in ('ko','en'):
                    k=(lang,guide.titles(row,lang),guide.clockline(row,lang))
                    if k in labels:
                        continue
                    labels.add(k)
                    for text,x,y,font,_ in guide.layout(row,lang):
                        a,b,c,d=font.getbbox(text)
                        self.assertTrue(28<=a+x<c+x<=1052,text)
                        self.assertTrue(0<=b+y<d+y<150 or 930<=b+y<d+y<=1080,text)
                        self.assertGreaterEqual(font.size*375/1080,13)
        self.assertGreater(len(labels),500)

    def test_invalid_clock_or_changed_samples(self):
        for args in ((1,0),(57,0),(5,-1),(5,61),(5,True),(5,1.5)):
            with self.assertRaises(ValueError):
                score.pose(*args)
        pose=score.pose(27,60)
        for key in ('layout','clock','shown','mode','view'):
            with self.assertRaises(ValueError):
                checks.expected({**pose,key:pose[key]+1})
        for name in ('source','target','nut','route'):
            want=end(55)
            changed=deepcopy(want)
            changed[name][0]+=.1
            with self.assertRaises(AssertionError):
                checks.compare(changed,want)
        with self.assertRaises(ValueError):
            guide.titles(pose,'other')

    def test_reject_mask_and_motion_errors(self):
        # A deliberately blank mask must fail visibility even with exact
        # coordinates. No simulated capture is ever saved as review evidence.
        pose=score.pose(55,60)
        trace=dict(pose=pose,state=end(55),frame=0,orientation=1,parcels=1,seconds=432/60,
                   pixels=[1080**2]+[0]*31,safe=[1024*780]+[0]*31,
                   left=[0]*32,right=[0]*32,top=[0]*32,bottom=[0]*32)
        trace.update(zip(('cx','cz','span','elevation'),score.camera(pose)))
        report=model.report()
        _,flags=checks.assess(pose,0,trace,report)
        for tag in (3,10,11,23):
            self.assertTrue(any(x[1:3]==['Visibility',tag] for x in flags))
        trace['state']['guard']['rotation'][0]+=.01
        with self.assertRaises(AssertionError):
            checks.assess(pose,0,trace,report)


if __name__=='__main__':
    unittest.main()
