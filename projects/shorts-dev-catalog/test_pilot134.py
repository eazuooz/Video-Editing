"""CPU-only agreement checks. No engine, media or evidence files created."""
from copy import deepcopy
import json
from math import hypot
import unittest
from unittest.mock import patch

import pilot134 as pilot
import dots134 as m
import checks134 as c
import guide134 as g
import score134 as s


def synthetic_trace(p,index):
    exp=c.expected(p,s.MODEL)
    mask=[0]*16
    for k,v in c.visible(p,exp).items():
        mask[k]=v
    safe=mask[:]
    safe[0]=1024*780-sum(mask)
    mask[0]=1080**2-sum(mask)
    projected={k:dict(x=x,y=y) for k,(x,y) in c.projections(p).items()}
    return dict(frame=index,pose=p,orientation=1,pixels=mask,safe=safe,
                minX=46,maxX=1032,minY=170,maxY=911,**projected,**exp)


class Printer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=s.poses()
        cls.ids={(p['id'],p['tick']):j for j,p in enumerate(cls.rows)}
        cls.logs=[synthetic_trace(p,j) for j,p in enumerate(cls.rows)]

    def test_preflight_and_scope(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[0-9a-f]{16}$')
        self.assertEqual(cfg['count'],223)
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual([json.loads(line) for line in data.splitlines()],self.rows)
        self.assertTrue(settings.rstrip().endswith(b'/EAThe80_ChemBottle_01a.fbx'))
        self.assertFalse(cfg['gameplayIncluded'] or cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(len(cfg['assets']),2)
        for field,value in (('excluded',lambda:{134}),('PLAN','different'),('MODEL','different')):
            with patch.object(pilot,field,value):
                with self.assertRaises(AssertionError):
                    pilot.prepare()

    def test_unity_contract(self):
        shader,driver,scene=[(pilot.P/(n+'.txt')).read_text('utf8') for n in pilot.staged]
        self.assertIn('PRESS134_KEY',driver)
        self.assertIn('Assets/Editor/Press134.shader',driver)
        self.assertIn('MeshUtility.AcquireReadOnlyMeshData',scene)
        self.assertIn('top.r>250 && top.a==9 && bottom.b>250 && bottom.a==10',scene)
        self.assertIn('data[(Size-1-p.y)*Size+p.x].a',driver)
        self.assertIn('long x=row.xs[k]',scene)
        for src in shader,scene,driver:
            self.assertEqual(src.count('{'),src.count('}'))
        for key in self.rows[0]:
            self.assertRegex(driver.split('public class Reading')[0],r'\b'+key+r'\b')
        for uniform in ('_View134','_Pitch134','_Vertices134','_Crop134'):
            self.assertIn(uniform,shader)
            self.assertIn(uniform,scene)

    def test_coverage_and_pose_domain(self):
        self.assertEqual(len(s.VIEWS),51)
        self.assertEqual(set(s.VIEWS.values()),set(range(1,18)))
        self.assertEqual(len(set(s.KEYS)),44)
        self.assertTrue(set(s.KEYS)<=set(self.ids))
        self.assertEqual({s.VIEWS[i] for i,t in s.KEYS},set(range(1,18)))
        self.assertEqual(len(self.ids),len(self.rows))
        self.assertLessEqual(len(self.rows),230)
        for i in s.VIEWS:
            self.assertTrue({(i,0),(i,30),(i,60)}<=set(self.ids))
        for args in ((1,30),(21,30),(43,30),(3,-1),(6,61),(7,True),(7.,0)):
            with self.assertRaises(ValueError):
                s.pose(*args)

    def test_every_cue_every_tick_and_bilingual_bands(self):
        for i in s.VIEWS:
            for t in range(61):
                p=s.pose(i,t)
                c.validate_pose(p)
                exp=c.expected(p,s.MODEL)
                self.assertEqual(exp['enlarged'],sum(p['counts']))
                self.assertEqual(exp['cells'].count(10),exp['inside'])
                x,y=c.projections(p)['pin']
                self.assertTrue(150<x<930 and 235<y<435)
                if p['cross']:
                    self.assertEqual(exp['tipVisible'],1)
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

    def test_bookends_are_exact_first_contacts(self):
        for i in (5,54,55):
            p=s.pose(i,60)
            self.assertEqual(p['counts'],[1,1,0,0,0])
            self.assertEqual(p['xs'],[-1450,1360])
            self.assertEqual(p['zs'],[-670,1340])
            self.assertEqual(p['centersX']+p['centersZ'],[0]*4)
            self.assertEqual(p['clock'],5)
            self.assertEqual(p['y'],0)
        self.assertEqual(sum(s.pose(4,0)['counts']),0)

    def test_only_direction_changes_without_correction(self):
        a,b=s.pose(12,60),s.pose(14,60)
        self.assertEqual((a['scale'],a['origin']),(b['scale'],b['origin']))
        self.assertEqual(a['xs'][:20],b['xs'][:20])
        for x,z,dx,dz in zip(a['centersX'],a['centersZ'],b['centersX'],b['centersZ']):
            self.assertEqual(x*x+z*z,dx*dx+dz*dz)
        self.assertEqual([sum(s.hits(p)) for p in (a,b)],[20,17])
        opposite=s.pose(18,60)
        self.assertEqual(opposite['x'],2*opposite['rawX'])
        self.assertEqual([sum(s.hits(s.pose(i,60))) for i in (17,19,20)],[100,31,100])

    def test_fifth_missed_sixth_impossible(self):
        a,b=s.pose(25,60),s.pose(26,60)
        self.assertEqual((a['stamp'],b['stamp']),(5,6))
        self.assertFalse(s.hits(a)[-1])
        self.assertTrue(hypot(a['x'],a['z'])<8000<hypot(b['x'],b['z']))
        gap=(hypot(b['x'],b['z'])/1000-8)*b['scale']
        self.assertGreater(gap*375/1080,3)
        self.assertEqual((a['origin'],a['scale']),(b['origin'],b['scale']))

    def test_replay_same_scatter_and_resize_in_place(self):
        def offsets(p):
            return [x-c for axis,k in (('xs','centersX'),('zs','centersZ'))
                    for x,c in zip(p[axis],p[k])]
        rows=[s.pose(i,60) for i in (30,33,36,37,39,41,42)]
        self.assertEqual([sum(s.hits(p)) for p in rows],[20,74,100,36,36,100,36])
        for j in (1,2,3,4,6):
            self.assertEqual(offsets(rows[j]),offsets(rows[0]))
        self.assertEqual(set(offsets(rows[5])),{0})
        for k in ('xs','zs','counts','origin','scale'):
            self.assertEqual(rows[2][k],rows[3][k])
        self.assertEqual([rows[j]['ring'] for j in (2,3)],[6000,1200])
        self.assertGreater(rows[4]['scale'],rows[3]['scale'])

    def test_extra_rest_is_after_the_ordinary_period(self):
        for i,t in ((46,51),(49,69)):
            before=s.pose(i,27)
            hit=s.pose(i,28)
            self.assertEqual((before['clock'],hit['clock']),(t-1,t))
            self.assertEqual((sum(before['counts']),sum(hit['counts'])),(4,5))
            self.assertEqual(hit['stamp'],5)
            self.assertEqual((hit['x'],hit['z']),(4800,2400) if i==46 else (0,0))
        self.assertEqual([sum(s.hits(s.pose(i,60))) for i in (50,52)],[24,95])
        self.assertEqual(m.HZ,60)

    def test_reader_rejects_wrong_position_mask_and_ledger(self):
        for j,p in enumerate(self.rows):
            self.assertEqual(c.assess(p,j,self.logs[j],s.MODEL)[1],[])
        j=self.ids[26,60]
        for key in ('pin','detail','cells','safe','orientation','inside','maxY'):
            bad=deepcopy(self.logs[j])
            if key in ('pin','detail'):
                bad[key]['y']+=1
            elif key in ('cells','safe'):
                bad[key][0]+=1
            else:
                bad[key]=0 if key!='maxY' else 930
            self.assertTrue(c.assess(self.rows[j],j,bad,s.MODEL)[1],key)

    def test_comparisons_resist_repeated_frames_and_changed_signs(self):
        fake={f'{i:05}.png':i for i in range(len(self.rows))}
        flags=[]
        c.comparisons(self.ids,self.logs,fake,flags)
        self.assertFalse(flags)
        a,b=(self.ids[i,60] for i in (25,26))
        fake[f'{b:05}.png']=a
        bad=deepcopy(self.logs)
        bad[b]['orientation']=-1
        bad[self.ids[39,60]]['inside']=40
        c.comparisons(self.ids,bad,fake,flags)
        self.assertEqual(len(flags),3)


if __name__=='__main__':
    unittest.main()
