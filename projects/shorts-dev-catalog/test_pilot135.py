"""CPU-only cue, projection, receipt and data-integrity checks for the canal."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import blocks135 as m
import pilot135 as pilot
import score135 as s
import guide135 as g
import checks135 as c


def probe(p,index):
    # Synthetic receipts stay in memory. Their masks exercise the reader only.
    exp=c.expected(p,s.MODEL)
    mask=[0]*16
    for tag,count in c.visible(p,exp).items():
        mask[tag]=count
    safe=mask[:]
    mask[0]=1080**2-sum(mask)
    safe[0]=1024*780-sum(safe)
    marks={k:dict(x=x,y=y) for k,(x,y) in c.projections(p,exp).items()}
    return dict(frame=index,pose=p,orientation=1,pixels=mask,safe=safe,
                minX=50,maxX=1028,minY=180,maxY=907,**marks,**exp)


class Underground(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=s.poses()
        cls.ids={(p['id'],p['tick']):j for j,p in enumerate(cls.rows)}
        cls.logs=[probe(p,j) for j,p in enumerate(cls.rows)]

    def test_scope_model_and_evidence(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],215)
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual([json.loads(line) for line in data.splitlines()],self.rows)
        self.assertEqual(len(settings.splitlines()),1)
        self.assertTrue(settings.rstrip().endswith(b'/EA_Wehicule_Boat_01a.fbx'))
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(len(cfg['assets']),2)
        for field,value in (('excluded',lambda:{135}),('PLAN','different'),('MODEL','different')):
            with patch.object(pilot,field,value):
                with self.assertRaises(AssertionError):
                    pilot.prepare()

    def test_questions_do_not_take_any_prior_range(self):
        spec=pilot.read(pilot.plan)
        self.assertEqual(spec['game'],'섀터드 픽셀 던전')
        self.assertEqual(spec['title'].count('#'),5)
        self.assertEqual(spec['inspectSeconds'],[10,530])
        self.assertFalse(spec.get('gameShots'))
        self.assertFalse(any(g['confirmed'] for g in spec['gameCandidates'].values()))
        prior=pilot.read(pilot.P/'plans/061.json')['gameShots']
        self.assertEqual(len(prior),6)
        self.assertEqual(min(x['start'] for x in prior.values()),585.2)
        self.assertTrue(all(x['start']>530 and x['clip']==spec['clip'] for x in prior.values()))

    def test_capture_sources(self):
        shader,driver,scene=[(pilot.P/(n+'.txt')).read_text('utf8') for n in pilot.staged]
        self.assertIn('CANAL135_KEY',driver)
        self.assertIn('Assets/Editor/Canal135.shader',driver)
        self.assertIn('MeshUtility.AcquireReadOnlyMeshData',scene)
        self.assertIn('_LOD0',scene)
        self.assertIn('top.r>250 && top.a==9 && bottom.b>250 && bottom.a==10',scene)
        self.assertIn('log.route=Route(row.nav)',scene)
        self.assertIn('Solid(row.collision[i])',scene)
        self.assertIn('Solid(row.lamp[i])',scene)
        for src in (shader,scene,driver):
            self.assertEqual(src.count('{'),src.count('}'))
        for key in self.rows[0]:
            self.assertRegex(driver.split('public class Reading')[0],r'\b'+key+r'\b')
        for key in c.expected(self.rows[0],s.MODEL):
            self.assertRegex(driver.split('public class Reading')[1],r'\b'+key+r'\b')
        for uniform in ('_View135','_Pitch135','_Vertices135','_Crop135'):
            self.assertIn(uniform,shader)
            self.assertIn(uniform,scene)

    def test_review_coverage_and_time_bounds(self):
        self.assertEqual(len(s.VIEWS),51)
        self.assertEqual(set(s.VIEWS.values()),set(range(1,18)))
        self.assertEqual(len(set(s.KEYS)),44)
        self.assertTrue(set(s.KEYS)<=set(self.ids))
        self.assertEqual({s.VIEWS[i] for i,t in s.KEYS},set(range(1,18)))
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertLessEqual(len(self.rows),230)
        for i in s.VIEWS:
            self.assertTrue({(i,0),(i,30),(i,60)}<=set(self.ids))
        for args in ((1,30),(33,30),(52,30),(3,-1),(6,61),(7,True),(7.,0)):
            with self.assertRaises(ValueError):
                s.pose(*args)

    def test_all_ticks_and_fonts(self):
        for i in s.VIEWS:
            last=-1
            for t in range(61):
                p=s.pose(i,t)
                self.assertLessEqual(last,p['clock'])
                last=p['clock']
                c.validate_pose(p)
                exp=c.expected(p,s.MODEL)
                if exp['boats']:
                    x,y=c.projections(p,exp)['vessel']
                    self.assertTrue(100<x<980 and 250<y<700)
                for lang in ('ko','en'):
                    labels=g.layout(p,lang)
                    self.assertEqual(len(labels),2)
                    for j,(text,x,y,face,colour) in enumerate(labels):
                        l,t0,r,b=face.getbbox(text)
                        self.assertTrue(45<=x+l<x+r<=1035)
                        self.assertTrue(930*j+21<=y+t0<y+b<=930*j+129)
                        self.assertGreaterEqual(face.size*375/1080,14)
        with self.assertRaises(ValueError):
            g.titles(s.pose(3,0),'unknown')

    def test_lift_six_then_return(self):
        self.assertEqual([s.pose(i,60)['clock'] for i in range(6,12)],[0,40,120,120,180,240])
        self.assertEqual(s.pose(6,60)['lift'],[0]*6)
        self.assertEqual(s.pose(8,60)['lift'],[700,1400,2100,2800,3500,4200])
        self.assertEqual(s.pose(11,60)['lift'],[0]*6)
        self.assertEqual(s.pose(6,60)['cells'],s.pose(11,60)['cells'])
        self.assertEqual([s.pose(29,t)['outputs'] for t in (0,18,26,34,42,60)],list(range(6)))
        self.assertEqual(len(m.report()['outputs']),5)

    def test_restore_only_the_faces_and_sail_underneath(self):
        a,b=s.pose(12,60),s.pose(14,60)
        self.assertEqual({k for k,v in a.items() if b[k]!=v},{'id','face'})
        self.assertEqual([c.expected(p,s.MODEL)['faces'] for p in (a,b)],[0,2])
        for i in (16,54):
            p=s.pose(i,60)
            self.assertEqual(p['collision'][23],m.WATER)
            self.assertEqual(m.front(p['cells'],23),2)
            self.assertEqual(c.expected(p,s.MODEL)['hull3'],75)

    def test_two_row_lip_correction(self):
        self.assertEqual(m.section(m.THIN)['window'],m.section(m.CLOSED)['window'])
        self.assertEqual([s.pose(21,t)['reveal'] for t in (21,22)],[0,1])
        a,b=[s.pose(25,t) for t in (21,22)]
        self.assertEqual({k for k,v in a.items() if b[k]!=v},{'tick','look'})
        before,after=[c.expected(p,s.MODEL) for p in (a,b)]
        self.assertEqual([before[k] for k in ('first','second','errors')],[1,1,1])
        self.assertEqual([after[k] for k in ('first','second','errors')],[1,2,0])
        self.assertGreater(.72*14.3*.707*375/1080,2.4)

    def test_brass_pins_and_iteration(self):
        half,done=[c.expected(s.pose(i,60),s.MODEL) for i in (30,32)]
        self.assertNotEqual(half['forward'],half['reverse'])
        self.assertEqual(done['forward'],done['reverse'])
        self.assertEqual(sum(n>0 for n in done['forward']),32)
        self.assertEqual([done['forward'][i] for i in (9,16,18)],[1,2,3])

    def test_light_only_mismatch(self):
        before,after=[s.pose(35,t) for t in (29,30)]
        self.assertEqual({k for k,v in before.items() if after[k]!=v},{'tick','clock','lamp'})
        a,b=[c.expected(s.pose(i,60),s.MODEL) for i in (36,37)]
        self.assertEqual([a['beamEnd'],b['beamEnd']],[55,30])
        self.assertEqual([a['contact'],b['contact']],[24,24])
        self.assertEqual(b['lit'],[22,23])
        self.assertEqual(a['hull3'],b['hull3'])

    def test_latch_then_same_pose_different_collision(self):
        self.assertEqual([s.pose(47,t)['cells'][24] for t in (49,50)],[2,3])
        self.assertEqual([s.pose(47,t)['steps'] for t in (49,50)],[0,4])
        a,b=s.pose(43,60),s.pose(48,36)
        for k in ('clock','cells','lamp','mini','nav','handle','steps'):
            self.assertEqual(a[k],b[k])
        self.assertEqual([a['collision'][24],b['collision'][24]],[2,3])
        aa,bb=[c.expected(p,s.MODEL) for p in (a,b)]
        self.assertEqual([aa['contact'],bb['contact']],[24,-1])
        self.assertEqual([aa['hull3'],bb['hull3']],[84,84])
        self.assertEqual(c.projections(a,aa),c.projections(b,bb))
        self.assertEqual(aa['route'],bb['route'])
        self.assertEqual([c.expected(s.pose(i,60),s.MODEL)['hull3'] for i in (48,49,50)],[105,135,165])

    def test_reader_and_bad_masks(self):
        for j,p in enumerate(self.rows):
            self.assertEqual(c.assess(p,j,self.logs[j],s.MODEL)[1],[])
        j=self.ids[43,60]
        for key in ('beam','stop','vessel','safe','orientation','route','contact','maxY'):
            bad=deepcopy(self.logs[j])
            if key in ('beam','stop','vessel'):
                bad[key]['y']+=1
            elif key in ('safe','route'):
                bad[key][0]+=1
            else:
                bad[key]=0 if key!='maxY' else 930
            self.assertTrue(c.assess(self.rows[j],j,bad,s.MODEL)[1],key)

    def test_comparisons_reject_repeated_frame_or_corrupt_result(self):
        fake={f'{j:05}.png':j for j in range(len(self.rows))}
        flags=[]
        c.comparisons(self.ids,self.logs,fake,flags)
        self.assertFalse(flags)
        fake[f"{self.ids[14,60]:05}.png"]=self.ids[12,60]
        bad=deepcopy(self.logs)
        bad[self.ids[25,60]]['errors']=1
        bad[self.ids[48,36]]['contact']=24
        c.comparisons(self.ids,bad,fake,flags)
        self.assertEqual(len(flags),3)


if __name__=='__main__':
    unittest.main()
