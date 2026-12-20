"""No Unity, decoder or staging. Supply synthetic measurements to exercise rejection paths."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from PIL import Image
import checks114 as ck
import guide114 as guide
import score114 as s


def synthetic(i,row):
    pair = []
    for j in (0,1):
        tags = [0]+[1200]*8
        if not row['reveal']:
            tags[5]=0
        tags[0] = 360*540-sum(tags)
        pair.append(dict(id=row['id'],tick=row['tick'],view=row['view'],frame=i,panel=j,
                         camera=s.camera(row,j)[-1],state=s.state(row),comparison=ck.comparison(row,j),
                         tagMask=tags*3,visible=[3*k for k in tags],**s.anchors(row,j)))
    return pair


class TankPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(s.pilot())

    def test_all_11_experiments_no_game(self):
        spec = json.loads((Path(__file__).parent/'drafts/114-pilot.json').read_bytes())
        self.assertEqual({r['id']:r['view'] for r in self.rows},
                         {r['id']:int(r['shot'][1:]) for r in spec['lines'] if r['shot'].startswith('D')})
        self.assertEqual(set(s.VIEWS.values()),set(range(1,12)))
        keys = [(r['id'],r['tick']) for r in self.rows]
        self.assertEqual(len(keys),142)
        self.assertEqual(keys,sorted(set(keys)))
        self.assertTrue(set(s.KEYS)<=set(keys))

    def test_timing_and_two_views(self):
        a,b,c = [s.pose(i,60) for i in (5,43,45)]
        self.assertEqual([r['time'] for r in (a,b,c)],[2.25]*3)
        self.assertEqual([r['reveal'] for r in (a,b,c)],[False,True,True])
        self.assertEqual(s.state(a),s.state(b))
        self.assertEqual(s.state(a)['picture'],1)
        self.assertEqual(s.state(c)['picture'],2)
        self.assertEqual([s.state(r)['score'] for r in (a,b,c)],[1]*3)
        self.assertEqual([s.state(s.pose(i,59))['score'] for i in (5,43,45)],[0]*3)
        for j in (0,1):
            self.assertEqual(s.anchors(a,j),s.anchors(b,j))
            self.assertEqual(s.anchors(c,j)['pictureXY'],s.anchors(c,j)['centreXY'])
            self.assertEqual(s.anchors(c,j)['lampXY'],s.anchors(a,j)['lampXY'])
        self.assertEqual(s.anchors(b,1)['centreXY'][1]-s.anchors(b,1)['pictureXY'][1],150)

    def test_tracks_and_speed_controls(self):
        start,end = [s.anchors(s.pose(9,t),1) for t in (0,60)]
        self.assertAlmostEqual(end['airXY'][0]-start['airXY'][0],4*(end['trackXY'][0]-start['trackXY'][0]))
        for i,gain,speed in [(13,1.25,.25),(17,2,-2),(19,1,1)]:
            q = s.state(s.pose(i,60))
            self.assertEqual((q['gain'],q['speed'],q['picture']),(gain,speed,speed))
            self.assertEqual(q['splashes'],0)
        self.assertEqual(s.state(s.pose(15,0))['picture'],0)
        self.assertEqual(s.state(s.pose(18,0))['picture'],0)

    def test_surface_wrong_prediction_and_split(self):
        p = s.proof('air')
        self.assertEqual(p['moves'][-3:],[3,3,2])
        self.assertEqual(p['contact'],.75)
        self.assertEqual(s.state(s.pose(21,44))['score'],0)
        self.assertEqual(s.state(s.pose(21,45))['score'],1)
        self.assertEqual(s.state(s.pose(24,59))['splashes'],0)
        self.assertEqual(s.state(s.pose(24,60))['splashes'],1)
        self.assertEqual(s.state(s.pose(25,60))['picture'],.75)

    def test_lost_hit_and_segment(self):
        self.assertEqual(s.state(s.pose(28,15))['centre'],2)
        self.assertEqual(s.state(s.pose(28,15))['score'],0)
        self.assertEqual(s.state(s.pose(28,60))['centre'],2.75)
        self.assertEqual(s.proof('ends')['casts'],0)
        self.assertEqual(s.proof('normal')['casts'],3)
        self.assertEqual(s.state(s.pose(31,59))['score'],0)
        self.assertEqual(s.state(s.pose(31,60))['score'],1)
        self.assertEqual(s.state(s.pose(32,60))['centre'],2)
        xy=s.anchors(s.pose(29,30),1)
        self.assertGreater((xy['bottomXY'][1]-xy['switchXY'][1])*.8*375/984,7)

    def test_distance_caps_and_identical_splash(self):
        q=s.state(s.pose(34,60))
        self.assertEqual((q['remaining'],q['picture'],q['score']),(0,1,0))
        for i,t,splashes in [(36,59,0),(36,60,1),(37,60,1)]:
            branches=ck.comparison(s.pose(i,t),1)
            self.assertEqual([b['splashes'] for b in branches],[splashes]*3)
        self.assertEqual([b['score'] for b in branches],[1,0,0])
        self.assertEqual([b['centre'] for b in branches],[2,1,0])
        self.assertEqual([s.proof(k)['casts'] for k in ('normal','short','zero')],[3,2,0])

    def test_wrapped_all_ticks_safe_hero_positions(self):
        for i in s.VIEWS:
            for t in range(61):
                row = s.pose(i,t)
                pts = s.anchors(row,0)
                for field in ('pictureXY','lampXY','switchXY'):
                    x,y = pts[field]
                    self.assertTrue(25<x<1055 and 24<y<516,(row,field,x,y))
                if row['reveal']:
                    for field in ('pictureXY','centreXY'):
                        x,y = s.anchors(row,1)[field]
                        self.assertTrue(30<x<1050 and 36<y<504,(row,field,x,y))

    def test_physics_paths_and_mutations(self):
        paths = [s.proof(k) for k in s.CASES]
        ck.compare_paths(paths)
        for k,bad in [('particles',15),('casts',4),('entry',.24),('bursts',2),('contact',None)]:
            changed=deepcopy(paths)
            changed[0][k]=bad
            with self.assertRaises((ValueError,TypeError)):
                ck.compare_paths(changed)
        paths[1]['moves'][-1] = 3
        with self.assertRaises(ValueError):
            ck.compare_paths(paths)

    def test_log_contract_and_rejections(self):
        for i,row in enumerate(self.rows):
            pair=synthetic(i,row)
            item=ck.match(row,i,pair)
            self.assertEqual(item['state'],s.state(row))
            self.assertFalse(ck.coverage(row,pair))
        r=s.pose(43,60)
        for k,bad in [('tick',59),('pictureXY',[540,400]),('camera','surface'),('visible',[0]*9)]:
            pair=synthetic(0,r)
            pair[1][k]=bad
            with self.assertRaises(ValueError):
                ck.match(r,0,pair)
        pair=synthetic(0,r)
        pair[0]['state']['score']=0
        with self.assertRaises(ValueError):
            ck.match(r,0,pair)
        pair=synthetic(0,r)
        pair[0]['visible'][5]=0
        self.assertTrue(ck.coverage(r,pair))

    def test_mobile_keys_and_guide_safety(self):
        blank = Image.new('RGB',(1080,1080),'#112235')
        images = []
        for lang in ('ko','en'):
            for row in self.rows:
                titles = guide.titles(row,lang)
                self.assertLessEqual(max(guide.font(36).getlength(t) for t in titles),830)
            for i,(cue,tick) in enumerate(s.KEYS):
                row=s.pose(cue,tick)
                panel=guide.panel(blank,row,synthetic(i,row),lang)
                self.assertEqual(panel.size,(984,984))
                if i%8==0 and lang=='ko':
                    images.append(panel)
        self.assertEqual(guide.contact_sheet(images).size,(1500,375))
        with self.assertRaises(ValueError):
            guide.panel(blank,row,synthetic(i,row)[::-1])
        with self.assertRaises(ValueError):
            guide.contact_sheet([])

    def test_exclude_invalid_cues_and_states(self):
        for i,t in ((1,2),(38,5),(39,5),(48,0),(29,-1),(37,61),(7,False),(8,3.5)):
            with self.assertRaises(ValueError):
                s.pose(i,t)
        with self.assertRaises(ValueError):
            s.state(dict(s.pose(35,30),mode='normal'))
        with self.assertRaises(ValueError):
            s.camera(s.pose(34,30),2)


if __name__=='__main__':
    unittest.main()
