"""193 CPU-only checks. No captures, media, staging, or persisted diagnostic data."""
import json
import math
import unittest
from unittest.mock import patch

import checks193 as checks
import guide193 as guide
import pilot193 as driver
import raft193 as model
import score193 as score


def probe(row,z):
    slope=row['slopeMilli']/1000
    x,y=score.point(0,model.height(0,row['clock']),z,slope)
    return checks.core(row,x,y)


def clock_fixture(row,i):
    s=score.state(row)
    samples=score.markers(row['mode']) if row['dots'] else ()
    return dict(frame=i,orientation=-1,pose=row,seconds=row['clock']/60,state=s,crates=1,
                inside=probe(row,0),front=probe(row,-1.5),target=probe(row,row['zMilli']/1000),
                sampleTags=[checks.core(row,x,y) for x,y,_,_ in samples],
                dotRgb=[checks.dot_color(row['dots'],g,v) for _,_,g,v in samples])


class Pilot193(unittest.TestCase):
    def test_protected_check_and_inputs(self):
        with patch('native_square.capture',side_effect=AssertionError), \
             patch('native_square.reserve',side_effect=AssertionError), \
             patch('native_square.write_once',side_effect=AssertionError), \
             patch('native_square.subprocess.Popen',side_effect=AssertionError):
            key,cfg,settings,data=driver.prepare()
        self.assertEqual(cfg['count'],328)
        self.assertEqual(key,driver.digest(json.dumps(cfg,sort_keys=True).encode())[:16])
        self.assertFalse(cfg['gameplayIncluded'] or cfg['generatedAudio'])
        self.assertTrue(settings.decode().strip().endswith('/Box_1.fbx'))
        self.assertEqual([json.loads(line) for line in data.splitlines()],score.poses())
        self.assertEqual(cfg['score'],driver.digest(data))
        self.assertEqual(set(cfg['unity']),set(driver.staged))
        self.assertEqual(len(cfg['titles']),64)
        draft=driver.read(driver.plan)
        self.assertEqual(len(draft['refmap']['B06']),7)
        self.assertEqual(draft['title'].split()[-1],'#서브노티카')
        self.assertFalse(any(a['confirmed'] for a in draft['gameCandidates'].values()))
        self.assertEqual(draft['lines'][0]['shot'],'G1')
        self.assertEqual(draft['lines'][-1]['shot'],'G2')

    def test_track_and_equal_water_profiles(self):
        rows=score.poses()
        ids=[(row['id'],row['tick']) for row in rows]
        self.assertEqual(ids,sorted(set(ids)))
        self.assertEqual(len(score.KEYS),66)
        self.assertTrue(set(score.KEYS)<=set(ids))
        self.assertEqual({r['view'] for r in rows},set(range(1,19)))
        for r in rows:
            checks.validate_pose(r)
            s=score.state(r)
            self.assertEqual(s['visible'],probe(r,r['zMilli']/1000)==1)
            self.assertEqual(s['level'],model.height(0,r['clock']))
            self.assertEqual(s['sideY'],806-120*s['level'])
            self.assertAlmostEqual(s['sideX'],505+.12*r['zMilli'])
        for i in (16,32,35,47,55,56):
            first,last=(score.pose(j,60) for j in (i-1,i))
            self.assertNotEqual(first['mode'],last['mode'])
            self.assertEqual(score.state(first)['profile'],score.state(last)['profile'])
            self.assertEqual(first['slopeMilli'],last['slopeMilli'])
        for args in ((2,0),(57,0),(True,0),(18,-1),(18,61),(25,1.1)):
            self.assertRaises(ValueError,score.pose,*args)

    def test_real_rays_and_strict_seam(self):
        for i,order,visible in ((32,'behind',False),(34,'front',False),
                                (35,'front',True),(38,'equal',True)):
            row=score.pose(i,60)
            s=score.state(row)
            self.assertEqual((s['order'],s['visible']),(order,visible))
            self.assertAlmostEqual(s['distance']-s['panel'],s['delta'])
            self.assertAlmostEqual(abs(s['delta']),0 if i==38 else .75*math.hypot(1,.5))
            self.assertEqual(probe(row,row['zMilli']/1000)==1,visible)
            x,y=score.point(0,.5*(row['zMilli']/1000+.75),-.75,.5)
            self.assertAlmostEqual(x,s['x'])
            self.assertAlmostEqual(y,s['y'])
        for tick in range(61):
            r=score.pose(22,tick)
            self.assertEqual(r['clock'],30)
            self.assertEqual(r['zMilli'],-2250)
            self.assertEqual(score.state(r)['visible'],tick<40)
            self.assertEqual(probe(r,-2.25)==1,tick<40)
        src=(driver.P/'Raft193.shader.txt').read_text('utf8')
        self.assertIn('dot(p-panel,cross(_Across193.xyz,_Up193.xyz))',src)
        self.assertIn('|| delta>0))discard;',src)
        self.assertNotIn('delta>=0',src)

    def test_480_projected_centres_before_decoration(self):
        for cue,totals in ((44,[354,126,0,0]),(46,[194,190,96,0]),(47,[258,190,32,0])):
            row=score.pose(cue,60)
            markers=score.markers(row['mode'])
            tags=[checks.core(row,x,y) for x,y,g,v in markers]
            self.assertEqual([tags.count(t) for t in (1,2,3,4)],totals)
            self.assertEqual(len(markers),480)
            self.assertEqual([sum(a[2]==g for a in markers) for g in (1,2,3,4)],[194,96,64,126])
            for n,(x,y,g,v) in enumerate(markers):
                self.assertEqual(v,tags[n]==1)
                if g==4:
                    self.assertEqual(tags[n],2)
                self.assertGreater(min(x-28,1052-x,y-154,646-y),6.6)
                self.assertEqual(score.state(row)['profile'][10+4*(n//24)],
                                 model.height((n//24-9.5)/4,30))
        # Revealing 64 additional wall pixels must not inflate the original
        # count of 126 wall-blocked world positions.
        wall=score.pose(48,60)
        r=clock_fixture(wall,0)
        self.assertEqual(r['sampleTags'].count(2),190)
        self.assertEqual(r['dotRgb'].count(score.WALL),126)

    def test_bilingual_label_bounds(self):
        smallest=1000
        for i in score.VIEWS:
            for t in range(61):
                r=score.pose(i,t)
                for lang in ('ko','en'):
                    labels=guide.layout(r,lang)
                    self.assertEqual(len(labels),6)
                    for n,(value,x,y,face,tone) in enumerate(labels):
                        smallest=min(smallest,face.size)
                        left,top,right,bottom=face.getbbox(value)
                        if n<3:
                            self.assertTrue(28<=x+left<x+right<=1052)
                            self.assertTrue(y+bottom<150 if n<2 else y+top>930)
                        else:
                            self.assertTrue(715<=x+left<x+right<1040)
                            self.assertTrue(669<=y+top<y+bottom<911)
        self.assertGreaterEqual(smallest,40)
        self.assertRaises(ValueError,guide.layout,score.pose(5,60),'zz')

    def test_incomplete_masks_and_wrong_visibility_are_rejected(self):
        row=score.pose(47,60)
        r=clock_fixture(row,0)
        # Empty masks intentionally fail all minimum coverage checks.
        r.update(left=[1080]*48,top=[1080]*48,bottom=[-1]*48,right=[-1]*48,
                 pixels=[1080**2]+[0]*47,safe=[1024*780]+[0]*47,
                 clear=[1024*780-325*242]+[0]*47,scene=2,section=16)
        item,flags=checks.assess(row,0,r,score.MODEL)
        self.assertTrue(flags)
        self.assertEqual(item['grid']['drawn'],258)
        self.assertFalse(any('sample' in str(f) for f in flags))
        r['sampleTags'][0]=0
        r['dotRgb'][120]=-1
        r['inside']=1
        _,flags=checks.assess(row,0,r,score.MODEL)
        self.assertTrue(any('Fixed sample' in str(f) for f in flags))
        self.assertTrue(any('revealed surface' in str(f) for f in flags))
        r['state']['level']+=.01
        self.assertRaises(AssertionError,checks.assess,row,0,r,score.MODEL)

    def test_comparison_contract_identical_and_changed_shots(self):
        rows=score.poses()
        ids={(r['id'],r['tick']):i for i,r in enumerate(rows)}
        trace=[clock_fixture(r,i) for i,r in enumerate(rows)]
        # Symbolic inputs only. No images or attempt records.
        def signature(r):
            return (r['clock']%120,r['slopeMilli'],r['zMilli'],r['mode'],r['dots'],
                    r['net'],r['ray'],r['outline'],r['hatch'],r['id']>=12)
        symbols={f'{i:05}.png':signature(r) for i,r in enumerate(rows)}
        flags=[]
        comp=checks.comparisons(ids,trace,symbols,flags)
        self.assertEqual(flags,[])
        self.assertEqual(comp['waterSampleCounts'],[354,194,258])
        symbols[f'{ids[55,60]:05}.png']=symbols[f'{ids[54,60]:05}.png']
        checks.comparisons(ids,trace,symbols,flags)
        self.assertTrue(flags)


if __name__=='__main__':
    unittest.main()
