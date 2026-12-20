"""No engine, images or media inputs. Exercise the score, guards and trace contract."""
import json
import re
import unittest
from copy import deepcopy
from unittest.mock import patch

import pilot131 as pilot
import score131 as s
import checks131 as c
import guide131 as g
import mosaic131 as m


def fake_trace(p,i):
    # Minimum foreground masks only, for exercising the reader, never saved.
    exp=c.expected(p,s.MODEL)
    mask=[0]*16
    for k,n in c.visible(p,exp).items():
        mask[k]=n
    safe=mask[:]
    safe[0]=1024*780-sum(mask)
    mask[0]=1080**2-sum(mask)
    x,y=c.cart(p,exp['route'])
    return dict(pose=p,frame=i,orientation=1,safe=safe,pixels=mask,
                minX=40,maxX=1040,minY=175,maxY=915,cart=dict(x=x,y=y),**exp)


class Greenhouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=s.poses()
        cls.ids={(r['id'],r['tick']):i for i,r in enumerate(cls.rows)}
        cls.traces=[fake_trace(p,i) for i,p in enumerate(cls.rows)]

    def test_cpu_inputs_and_no_game(self):
        key,cfg,settings,data=pilot.prepare()
        self.assertRegex(key,'^[a-f0-9]{16}$')
        self.assertFalse(cfg['gameplayIncluded'])
        self.assertFalse(cfg['gameAndReferenceMediaRehashed'])
        self.assertEqual(cfg['count'],207)
        self.assertEqual([json.loads(r) for r in data.splitlines()],self.rows)
        self.assertEqual(cfg['score'],pilot.digest(data))
        self.assertEqual(len(settings.splitlines()),1)
        self.assertTrue(settings.rstrip().endswith(b'/PlantPot_1_A.fbx'))
        self.assertEqual(len(cfg['assets']),2)

    def test_scope_and_input_guards(self):
        with patch.object(pilot,'excluded',return_value={131}):
            with self.assertRaises(AssertionError):
                pilot.prepare()
        with patch.object(pilot,'PLAN','different'):
            with self.assertRaises(AssertionError):
                pilot.prepare()
        with patch.object(pilot,'MODEL','different'):
            with self.assertRaises(AssertionError):
                pilot.prepare()

    def test_capture_and_shader_binding(self):
        first,driver,garden=[(pilot.P/(name+'.txt')).read_text('utf8') for name in pilot.staged]
        self.assertIn('GARDEN131_KEY',driver)
        self.assertIn('Assets/Editor/Garden131.shader',driver)
        self.assertIn('MeshUtility.AcquireReadOnlyMeshData',garden)
        self.assertIn('if(top.r>250 && top.a==9 && bottom.b>250 && bottom.a==10)',garden)
        for uniform in ('_View131','_Pitch131','_Vertices131'):
            self.assertIn(uniform,first)
            self.assertIn(uniform,garden)
        rack=re.search(r'int\[\] Rack=\{([0-9,]+)\}',garden).group(1)
        self.assertEqual(tuple(map(int,rack.split(','))),s.RACK)
        for field in self.rows[0]:
            self.assertRegex(driver.split('public class Reading')[0],r'\b'+field+r'\b')
        for src in (first,driver,garden):
            self.assertEqual(src.count('{'),src.count('}'))

    def test_frames_and_review_keys(self):
        self.assertEqual(set(s.VIEWS.values()),set(range(1,19)))
        self.assertEqual(len(s.VIEWS),50)
        self.assertEqual(len(set(s.KEYS)),44)
        self.assertEqual(len(self.rows),len(self.ids))
        self.assertLessEqual(len(self.rows),230)
        self.assertTrue(set(s.KEYS)<=set(self.ids))
        self.assertEqual({s.VIEWS[i] for i,t in s.KEYS},set(s.VIEWS.values()))
        for i in s.VIEWS:
            self.assertTrue({(i,0),(i,30),(i,60)}<=set(self.ids))
        for args in ((1,20),(24,30),(49,60),(5,-1),(5,61),(5,True),(3.,1)):
            with self.assertRaises(ValueError):
                s.pose(*args)

    def test_all_ticks_bilingual_safe_areas(self):
        for i in s.VIEWS:
            for tick in range(61):
                row=s.pose(i,tick)
                c.validate_pose(row)
                c.expected(row,s.MODEL)
                for lang in ('ko','en'):
                    labels=g.layout(row,lang)
                    self.assertEqual(len(labels),2)
                    for j,(text,x,y,face,colour) in enumerate(labels):
                        self.assertTrue(text.strip())
                        self.assertGreaterEqual(face.size*375/1080,14)
                        l,t,r,b=face.getbbox(text)
                        self.assertTrue(45<=x+l<x+r<=1035)
                        self.assertTrue(930*j+21<=y+t<y+b<=930*j+129)
        with self.assertRaises(ValueError):
            g.titles(s.pose(5,30),'unknown')

    def test_two_beds_are_not_an_empty_choice(self):
        self.assertEqual((s.tile(0),s.tile(s.FULL),s.tile(s.BED)),(-2,-1,0))
        for i,broken,passage in ((4,[0,1],False),(5,[],True),(7,[],False)):
            p=s.pose(i,60)
            self.assertEqual(c.inspect(p,p['cells']),(1,broken))
            result=m.inspect(2,1,list(map(s.tile,p['cells'])),0,1)
            self.assertEqual(bool(result['route']),passage)
        p=s.pose(5,30)
        self.assertTrue(0<p['turn']<90)
        self.assertEqual(c.inspect(p,p['cells']),(0,[]))

    def test_focus_and_directions(self):
        self.assertEqual(sorted(s.RACK),list(m.TILES))
        self.assertEqual([s.pose(i,60)['clock'] for i in range(8,12)],[3,7,11,12])
        for i,options in zip((13,16,19,20),m.focus()['choices'],strict=True):
            row=s.pose(i,60)
            self.assertEqual(row['cells'][4],s.domain(options))
        for i,side in ((17,m.S),(18,m.N)):
            p=s.pose(i,60)
            choices=[t for t in s.RACK if p['cells'][p['focus']]&(1<<t)]
            self.assertEqual(len(choices),5)
            self.assertTrue(all(not t&side for t in choices))

    def test_ordered_collapse(self):
        events=m.garden()['events']
        for n,e in enumerate(events):
            self.assertEqual(s._events(n)[e['cell']],s.domain(e['before']))
            self.assertEqual(s._events(n+1)[e['cell']],s.domain(e['after']))
        clocks={s.pose(i,t)['clock'] for i in (21,22,23) for t in range(61)}
        self.assertEqual(clocks,set(range(20,80)))
        self.assertEqual(s.pose(23,60)['cells'],s.fixed(m.garden()))

    def test_independent_halves_and_conflict(self):
        strip=m.halves()
        self.assertEqual(s.pose(27,60)['cells'],s.fixed(strip['independent']))
        self.assertEqual(strip['border'],[False,True,False])
        self.assertEqual(s.pose(30,17)['cells'][12],1)
        self.assertEqual(s.pose(30,18)['cells'][12],0)
        self.assertEqual(s.pose(30,18)['cells'][15],1)
        self.assertEqual(s.pose(31,0)['cells'][12:16],[s.TWO]*4)
        self.assertEqual(s.pose(33,60)['cells'],s.fixed(strip['repaired']))
        self.assertEqual(s.pose(48,60)['cells'],s.fixed(strip['whole']))
        self.assertEqual([e['cell'] for e in strip['propagation']],list(range(9,16)))

    def test_same_seam_count_different_passage(self):
        split=s.pose(38,60)
        joined=s.pose(42,60)
        self.assertEqual([i for i in range(24) if split['cells'][i]!=joined['cells'][i]],[8,9])
        for p,n,end,steps in ((split,6,8,3),(joined,12,11,6),(s.pose(51,60),16,11,8)):
            exp=c.expected(p,s.MODEL)
            self.assertEqual(exp['seams'],38)
            self.assertEqual(exp['broken'],[])
            self.assertEqual(len(exp['reached']),n)
            self.assertEqual(exp['route'][-1],end)
            self.assertEqual(len(exp['route']),steps)
            self.assertEqual(p['walk'],60*(steps-1))
        self.assertEqual(s.pose(52,60)['hot'],[14,15,20,21])
        self.assertEqual(s.pose(51,60)['cells'],s.pose(23,60)['cells'])

    def test_two_batches_equal_but_both_broken(self):
        p=s.pose(45,60)
        self.assertEqual(p['cells'],p['second'])
        self.assertEqual(p['cells'],s.fixed(m.coordinate_control()))
        self.assertEqual(c.inspect(p,p['second']),(37,[13,14]))

    def test_trace_rejects_wrong_reach_masks_and_cart(self):
        for i,p in enumerate(self.rows):
            self.assertFalse(c.assess(p,i,self.traces[i],s.MODEL)[1])
        i=self.ids[42,60]
        for k,v in (('reached',[6]),('maxY',930),('route',[6,11]),('pixels',[0]*16),
                    ('orientation',0),('cart',dict(x=540,y=540))):
            t=deepcopy(self.traces[i])
            t[k]=v
            self.assertTrue(c.assess(self.rows[i],i,t,s.MODEL)[1],k)
        self.assertTrue(c.assess(self.rows[i],i,self.traces[i],s.MODEL)[0]['arrived'])
        i=self.ids[38,60]
        self.assertFalse(c.assess(self.rows[i],i,self.traces[i],s.MODEL)[0]['arrived'])

    def test_repeated_frames_are_flagged(self):
        hashes={f'{i:05}.png':str(i) for i in range(len(self.rows))}
        flags=[]
        out=c.comparisons(self.ids,self.traces,hashes,flags)
        self.assertFalse(flags)
        a,b=out['join']
        hashes[f'{b:05}.png']=hashes[f'{a:05}.png']
        c.comparisons(self.ids,self.traces,hashes,flags)
        self.assertEqual(flags[0][1],'join')


if __name__=='__main__':
    unittest.main()
