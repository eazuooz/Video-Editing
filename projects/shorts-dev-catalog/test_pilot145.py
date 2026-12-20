"""Read-only checks for the 145 lesson. No images, staging, editor or approvals."""
import json
import unittest

import checks145 as checks
import guide145 as guide
import paint145
import pilot145 as pilot
import score145 as score


def end(i):
    return score.pose(i,60)


def pixels(i,field):
    row=end(i)
    return round(score.frame(row)['views'][score.camera(row)][field]*row['scale']**2)


class FloorPilot(unittest.TestCase):
    def test_read_only_preflight(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,r'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],218)
        self.assertEqual(set(cfg['unity']),set(pilot.staged))
        self.assertEqual(cfg['source'],'C12')
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertTrue(settings.endswith(b'/Bucket_1_A_1.fbx\n'))
        self.assertEqual([json.loads(s) for s in data.splitlines()],score.poses())
        spec=pilot.read(pilot.plan)
        self.assertEqual([r['id'] for r in spec['lines']],list(range(1,59)))
        self.assertFalse(any(c['confirmed'] for c in spec['gameCandidates'].values()))
        study=pilot.read(pilot.P/spec['candidateFile'])
        self.assertEqual(spec['title'].split(' #')[0],study['title'].replace(
            '콜 오브 듀티 콜드 워',study['game'],1))
        self.assertEqual(spec['title'].count('#'),5)

    def test_timing_and_endpoints(self):
        rows=score.poses()
        self.assertEqual(sorted(set(r['view'] for r in rows)),list(range(1,19)))
        self.assertEqual(len({(r['id'],r['tick']) for r in rows}),len(rows))
        for i,v in score.VIEWS.items():
            _,stops=score.SCENES[v]
            a,b=stops[i%3:i%3+2]
            series=[score.pose(i,t)['clock'] for t in range(61)]
            self.assertEqual(series,sorted(series))
            self.assertEqual(series[:6],[a]*6)
            self.assertEqual(series[-6:],[b]*6)
            self.assertTrue({0,30,60}.issubset({r['tick'] for r in rows if r['id']==i}))
            if score.VIEWS.get(i+1)==v and i not in (7,28,31,51):
                left,right=end(i),score.pose(i+1,0)
                self.assertEqual(score.expected(left),score.expected(right))
                self.assertEqual(score.bounds(left),score.bounds(right))
        for bad in ((1,0),(57,0),(3,-1),(3,61),(3,0.5),(3,True),(3.,0)):
            with self.assertRaises(ValueError):
                score.pose(*bad)
        for attr,value in (('clock',42),('cx',0.),('scale',300),('trial',0)):
            with self.assertRaises(ValueError):
                checks.expected({**end(14),attr:value})

    def test_direction_and_cover(self):
        self.assertEqual([score.expected(end(i))['front'] for i in (7,8,9)],[1,-1,1])
        self.assertEqual(score.bounds(end(7)),score.bounds(end(8)))
        self.assertEqual(set(score.bounds(end(9))),{8})
        self.assertEqual(set(score.bounds(end(11))),{8,10})
        self.assertEqual(score.bounds(end(11)),score.bounds(end(35)))
        self.assertEqual([end(i)['clock'] for i in range(14,18)],[60,89,90,120])
        self.assertEqual([pixels(i,'topContrastM2') for i in range(14,18)],[19200,640,0,0])
        self.assertEqual(pixels(20,'projectedRobotM2'),40800)
        self.assertEqual(pixels(20,'changedM2'),0)
        self.assertEqual(score.expected(end(20)),score.expected(end(21)))
        self.assertGreater(pixels(21,'sideContrastM2'),0)
        self.assertGreater(pixels(21,'topContrastM2'),0)
        self.assertEqual(len(guide.cues(end(18))),8)
        for i in (16,17,20,29,47,51):
            self.assertEqual(guide.cues(end(i)),[])

    def test_height_and_colour_controls(self):
        self.assertEqual([pixels(i,'sideContrastM2') for i in (26,28)],[6480,58320])
        self.assertEqual(score.expected(end(28)),score.expected(end(29)))
        self.assertEqual(pixels(29,'changedM2'),0)
        self.assertEqual(score.bounds(end(29)),score.bounds(end(32)))
        self.assertEqual(pixels(31,'topContrastM2'),0)
        self.assertEqual(pixels(32,'topContrastM2'),86400)

    def test_raising_painting_lowering_and_shadow(self):
        self.assertEqual([end(i)['clock'] for i in (38,40,41,42,43,44,46,49)],
                         [30,60,90,150,210,240,270,300])
        self.assertEqual([score.expected(end(i))['spray'] for i in (39,40,43,44)],[0,1,1,0])
        self.assertEqual(score.expected(end(44))['patch'],[-.6,-.6,2.4,.6])
        self.assertEqual(score.frame(end(44))['coverage']['paintedM2'],3.6)
        self.assertEqual([pixels(i,'changedM2') for i in (45,47,50,51,52)],[5400,0,6480,0,10800])
        self.assertEqual(pixels(52,'exposedShadowM2'),10800)
        self.assertEqual(score.bounds(end(51)),score.bounds(end(52)))
        self.assertEqual(score.expected(end(51)),dict(score.expected(end(52)),shade=[]))
        for a,b in ((44,54),(46,55),(49,56)):
            self.assertEqual(score.expected(end(a)),score.expected(end(b)))

    def test_clearance_at_all_phases_and_type_sizes(self):
        labels=set()
        for i in score.VIEWS:
            for t in range(61):
                row=score.pose(i,t)
                checks.expected(row)
                for segment in guide.cues(row):
                    for x,y in segment:
                        self.assertTrue(71<=x<=1009 and 266<=y<=853,(i,t,x,y))
                for lang in ('ko','en'):
                    stamp=(lang,guide.titles(row,lang),guide.subtitle(row,lang),
                           round(score.frame(row)['height']*100))
                    if stamp in labels:
                        continue
                    labels.add(stamp)
                    for j,(s,x,y,face,_) in enumerate(guide.layout(row,lang)):
                        l,a,r,b=face.getbbox(s)
                        self.assertGreaterEqual(face.size*375/1080,13)
                        self.assertTrue(28<=x+l<x+r<=1052)
                        low,high=((0,79),(79,150),(930,1080),(172,245))[j]
                        self.assertTrue(low<=y+a<y+b<=high,(s,y+a,y+b))
                        if j==3:
                            self.assertTrue(454<=x+l<x+r<=785)
        with self.assertRaises(ValueError):
            guide.titles(end(45),'xx')

    def test_inverted_markers_fail(self):
        class Probe:
            def __init__(self,invert):
                self.invert=invert
            def getpixel(self,xy):
                return (65,198,245) if (xy[1]<540)!=self.invert else (255,154,62)
        guide.orientation(Probe(False))
        with self.assertRaises(ValueError):
            guide.orientation(Probe(True))

    def test_missing_geometry_is_not_a_colour_match(self):
        # An all-empty buffer has no colour difference either. It must fail.
        row=end(20)
        trace=dict(frame=0,pose=row,state=score.expected(row),cx=row['cx'],cz=0.,
                   span=1080/row['scale'],elevation=90.,seconds=row['clock']/60,
                   orientation=1,buckets=1,pixels=[1080**2]+[0]*31,safe=[1024*780]+[0]*31,
                   changedTop=0,changedSide=0,changedShade=0,paintSeen=0,blockedPaint=0,badRGB=1,
                   **{k:[0]*32 for k in ('left','right','top','bottom')})
        _,flags=checks.assess(row,0,trace,paint145.report())
        self.assertTrue({'Unexpected colour','Calibration mark','Drawn face area','Projected area'}
                        <= {v[1] for v in flags})
        trace['state']['height']=0.
        with self.assertRaises(AssertionError):
            checks.assess(row,0,trace,paint145.report())


if __name__=='__main__':
    unittest.main()
