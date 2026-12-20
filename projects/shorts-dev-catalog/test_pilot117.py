"""Analytic coverage fixtures only. Never submit these as render readbacks."""
import json
import math
from pathlib import Path
import unittest
from PIL import Image
import checks117 as ck
import guide117 as guide
import score117 as s


def trial(frame,row):
    result = []
    for j,l in enumerate(s.validate(row)):
        n=l['count']
        t=dict(l,frame=frame,id=row['id'],view=row['view'],tick=row['tick'],lane=j)
        if row['road']:
            t['spotAlpha'] = list(ck.moving_cut(l['filterTravel'],n,'star'))
            t['tipAlpha'] = list(ck.moving_cut(l['filterTravel'],n,'tip'))
            t['postAlpha'] = list(ck.moving_cut(l['postTravel'],n,'post'))
            t['postLuma'] = [.04+.53*a for a in t['postAlpha']]
        else:
            t.update(topMass=[50,*l['tipXY']],toyPixels=800,spotAlpha=list(ck.dot(l['sweep'],n)))
        t['spotLuma'] = [.02+.69*a for a in t['spotAlpha']]
        result.append(t)
    return result


class ExposurePilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(s.pilot())

    def test_script_and_review_order(self):
        root = Path(__file__).parent
        spec = json.loads((root/'drafts/117-pilot.json').read_bytes())
        self.assertEqual({r['id']:r['view'] for r in self.rows},
                         {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')})
        keys = [(r['id'],r['tick']) for r in self.rows]
        self.assertEqual(keys,sorted(set(keys)))
        self.assertEqual(len(keys),134)
        self.assertTrue(set(s.KEYS)<=set(keys))
        self.assertEqual(set(s.VIEWS[i] for i,t in s.KEYS),set(range(1,17)))

    def test_stepped_photos_and_centered_edges(self):
        self.assertEqual([s.pose(6,t)['lanes'][0]['frame'] for t in range(0,61,15)],[0,6,12,18,24])
        first,next_shot = s.validate(s.pose(12,30))
        self.assertEqual(first['nextXY'],next_shot['tipXY'])
        self.assertEqual(next_shot['center']-first['center'],15)
        self.assertEqual(first['sweep'],7.5)
        self.assertEqual((first['count'],first['angles'][16]),(33,first['center']))
        self.assertTrue(first['center']-3.75<first['angles'][0]<first['angles'][-1]<first['center']+3.75)
        a,b,c = [s.pose(i,t) for i,t in ((16,0),(16,60),(17,30))]
        self.assertEqual([r['phase'] for r in (a,b,c)],[0,.5,1])
        self.assertEqual(s.validate(a),s.validate(c))
        self.assertEqual(s.validate(a)[0]['count'],1)

    def test_true_30_hz_holds_and_60_hz_comparison(self):
        for i in (23,35,66):
            for j in range(0,60,2):
                a,b,c = [s.pose(i,j+t)['lanes'] for t in range(3)]
                self.assertEqual(a,b)
                self.assertNotEqual(b,c)
        for t in range(61):
            instant,blur = s.validate(s.pose(23,t))
            self.assertEqual((instant['center'],instant['sweep'],blur['sweep']),(blur['center'],0,6))
            slow,fast = s.validate(s.pose(47,t))
            self.assertEqual(fast['center']-slow['center'],6*(t%2))
            slow,fast = s.validate(s.pose(51,t))
            self.assertEqual(fast['center'],2*slow['center'])

    def test_both_shutter_dials(self):
        a,b = s.validate(s.pose(61,30))
        self.assertEqual([a['sweep'],b['sweep']],[6,3])
        self.assertEqual(a['center'],b['center'])
        c,d = s.validate(s.pose(65,30))
        self.assertEqual(c['step'],2*d['step'])
        self.assertEqual(c['seconds'],1/120)
        self.assertEqual(c['angles'],d['angles'])
        self.assertEqual(c['zoomEdges'],d['zoomEdges'])
        self.assertEqual(d,b)

    def test_signed_screen_motion_and_rolling_wheels(self):
        fixed,follow,wrong,restored = [s.validate(s.pose(i,30))[0] for i in (34,37,40,46)]
        self.assertEqual((fixed['carTravel'],fixed['postTravel']),(16,0))
        self.assertEqual((follow['carTravel'],follow['postTravel']),(0,-16))
        self.assertEqual((wrong['carTravel'],wrong['filterTravel']),(0,-16))
        self.assertEqual((restored['carTravel'],restored['filterTravel']),(0,0))
        self.assertEqual(len(set(wrong['wheelAngles'])),1)
        self.assertEqual(len(set(restored['wheelAngles'])),33)
        self.assertEqual(set(follow['starXs']),{540})
        self.assertTrue(all(a>b for a,b in zip(follow['postXs'],follow['postXs'][1:])))
        for r in self.rows:
            if r['road']:
                for k in s.validate(r):
                    self.assertTrue(min(k['starXs'])>180 and max(k['starXs'])<900)
                    self.assertTrue(380<=k['post']<=700)

    def test_three_exposures_consistent_center(self):
        zero,short,full=s.validate(s.pose(67,30))
        self.assertEqual([k['postTravel'] for k in (zero,short,full)],[0,-8,-16])
        self.assertEqual([k['count'] for k in (zero,short,full)],[1,33,33])
        self.assertEqual(len({k['post'] for k in (zero,short,full)}),1)
        self.assertEqual(len({k['wheel'] for k in (zero,short,full)}),1)
        for k in (zero,short,full):
            self.assertAlmostEqual(sum(k['postXs'])/k['count'],k['post'])

    def test_zoomed_finite_disk_and_sharp_versus_smeared(self):
        profiles = [ck.dot(v,33 if v else 1) for v in (0,3,6,7.5)]
        self.assertTrue(all(list(signal)==list(reversed(signal)) for signal in profiles))
        self.assertEqual(sum(profiles[0]),64)
        widths = [sum(x>.01 for x in p) for p in profiles]
        self.assertTrue(all(a<b for a,b in zip(widths,widths[1:])))
        self.assertGreater(widths[-1]-64,154)
        sharp = ck.moving_cut(0,1,'star')
        blur = ck.moving_cut(-16,33,'star')
        self.assertGreater(ck.edge(sharp),10*ck.edge(blur))
        for delta in (0,-8,-16):
            self.assertAlmostEqual(sum(ck.moving_cut(delta,33,'post')),16)

    def test_readbacks_and_failures(self):
        for i,r in enumerate(self.rows):
            _,flags = ck.assess(r,i,trial(i,r))
            self.assertFalse(flags,flags)
        r=s.pose(13,30)
        traces=trial(0,r)
        traces[0]['angles'][0]-=1
        with self.assertRaises(ValueError):
            ck.assess(r,0,traces)
        for key,override in [('spotLuma',[0.]*320),('spotAlpha',[1.]*320),('toyPixels',0),('topMass',[50,1,2])]:
            logs=trial(0,r)
            logs[0][key]=override
            self.assertTrue(ck.assess(r,0,logs)[1],key)
        r=s.pose(46,30)
        logs=trial(0,r)
        logs[0]['spotLuma']=trial(0,s.pose(40,30))[0]['spotLuma']
        self.assertTrue(ck.assess(r,0,logs)[1])
        with self.assertRaises(ValueError):
            ck.edge([1,math.nan])

    def test_375_phone_guide(self):
        mock=Image.new('RGB',(1080,1080))
        frames=[]
        for lang in ('ko','en'):
            for k,(i,t) in enumerate(s.KEYS):
                r=s.pose(i,t)
                view=guide.panel(mock,r,trial(k,r),lang)
                self.assertEqual(view.size,(984,984))
                if k%8==0 and lang=='ko':
                    frames.append(view)
        self.assertEqual(guide.contact_sheet(frames).size,(1500,375))
        with self.assertRaises(ValueError):
            guide.panel(mock,r,list(reversed(trial(k,r))))
        with self.assertRaises(ValueError):
            guide.contact_sheet([])

    def test_invalid_poses(self):
        for i,t in ((1,0),(30,5),(70,10),(4,-1),(5,True),(6,61),(7,3.0)):
            with self.assertRaises(ValueError):
                s.pose(i,t)
        r=s.pose(15,30)
        r['lanes'][0]['shutter']=90
        with self.assertRaises(ValueError):
            s.validate(r)


if __name__=='__main__':
    unittest.main()
