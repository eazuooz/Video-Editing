"""Numerical tests for episode 116. No staging, rendering, media decoding or writes."""
from io import BytesIO
import json
from math import floor
import unittest

import numpy as np
import checks116 as checks
import guide116 as guide
import pilot116 as pilot
import score116 as s


WIND = np.frombuffer(pilot.wind(),'<f4').reshape(8,256)


def emulate(page,panel):
    """Read the Unity packet and the serialized RFloat field independently."""
    mode = page['modes'][panel]
    corners = []
    for _,segments,indices in checks.layout(page,panel)[1]:
        for k in indices:
            x,z,r = page['roots'][3*k:3*k+3]
            if mode=='lamp':
                q = max(0,1-((x-page['lampX'])**2+z*z)/2.25)**2
            elif mode in ('straight','slide','bend'):
                q = page['amount']
            else:
                offset = x if mode=='wind' else 0 if mode=='uniform' else ((x*37+r*103)*19)%256/32
                address = ((offset-page['shift'])/8)%1*256
                a = floor(address)
                source = WIND[r if mode=='wind' else 0]
                q = source[a%256]+(address-a)*(source[(a+1)%256]-source[a%256])
            for n in range((segments+1)*2):
                y = (n//2)/segments
                at = x+(.04 if n%2 else -.04)+.4*q*(1+(y*y-1)*page['fixed'])
                xyz = [at,y,z]
                if page['modeStage']=='individual':
                    j = (10*k+n)*3
                    xyz = page['updatedXYZ'][j:j+3]
                corners.append([*xyz,q])
    return np.asarray(corners,'<f4').reshape(-1,4)


class ReedPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key,cls.cfg,cls.settings,data = pilot.prepare()
        cls.rows = s.pilot_rows()
        cls.pages = [json.loads(line) for line in data.splitlines()]

    def test_inputs_and_pilot_scope(self):
        self.assertEqual(len(self.key),16)
        self.assertEqual(len(self.pages),220)
        self.assertEqual(self.cfg['count'],len(self.rows))
        self.assertEqual(self.cfg['source'],'B67')
        self.assertEqual(self.cfg['wind'],pilot.digest(pilot.wind()))
        self.assertFalse(self.cfg['gameplayIncluded'])
        self.assertEqual(set(self.cfg['unity']),{'ReedGeometry116.cs','ReedLab116.cs','ReedWind116.shader'})
        self.assertEqual(len(self.settings.splitlines()),1)
        self.assertIn(b'/Reed_1.fbx',self.settings)
        self.assertEqual(set(s.VIEWS),set(range(1,65))-set(s.GAME))
        self.assertTrue(set(guide.KEYS)<={(r['id'],r['tick']) for r in self.rows})
        self.assertEqual({s.VIEWS[i] for i,t in guide.KEYS},set(range(1,15)))
        self.assertEqual(WIND.shape,(8,256))
        self.assertEqual((WIND[0,0],WIND[0,128]),(1.,0.))

    def test_every_corner_of_every_exposure_both_views(self):
        vertices = 0
        for frame,(row,page) in enumerate(zip(self.rows,self.pages,strict=True)):
            with self.subTest(frame=frame):
                headers = [checks.header(frame,row,j) for j in (0,1)]
                data = BytesIO(b''.join(emulate(page,j).tobytes() for j in (0,1)))
                probes = checks.measure(frame,row,headers,data)
                self.assertEqual(data.read(),b'')
                for panel,p in enumerate(probes):
                    self.assertLess(p['maxPosition'],1e-5)
                    self.assertLess(p['maxBrightness'],1e-5)
                    self.assertEqual(p['vertices'],headers[panel]['vertices'])
                    self.assertLessEqual(p['vertices'],4096)
                    vertices += p['vertices']
                    for mark in p['marks']:
                        x,y = mark['pixels'][3]
                        self.assertTrue(8<x<1072 and 8<y-540*panel<532)
        self.assertGreater(vertices,100000)

    def test_shared_geometry_matches_individual_control(self):
        for tick in (0,15,29,30,45,60):
            for i in (41,42,43):
                a,b = (s.pose(k,tick) for k in (i,i+3))
                cpu,gpu = (emulate(s.scene(r),0) for r in (a,b))
                self.assertEqual(cpu.shape,gpu.shape)
                np.testing.assert_allclose(cpu,gpu,atol=1e-6,rtol=0)
                self.assertEqual(checks.header(0,a,0)['uploads'],720)
                self.assertEqual(checks.header(0,b,0)['uploads'],0)
                self.assertEqual(checks.header(0,b,1)['vertices'],0)

    def test_close_slide_pin_and_quadratic_offsets(self):
        for i,offsets in [(20,[0]*5),(22,[.4]*5),(25,[0,.025,.1,.225,.4])]:
            row = s.pose(i,60)
            probes = checks.compare(row,1,emulate(s.scene(row),1))
            mark = probes['marks'][0]
            np.testing.assert_allclose([p[0] for p in mark['positions']],offsets,atol=1e-6)
            fixed = s.project(row['bottom'],[0,0,0],1)
            self.assertAlmostEqual(mark['pixels'][0][0]-fixed[0],offsets[0]*400,places=4)

    def test_pair_and_reversed_pattern_at_native_speed(self):
        for i,k,end,lag in [(35,0,1,60),(37,0,1,30),(62,0,1,60),(64,1,0,60)]:
            hits = {}
            for tick in range(lag+1):
                r = s.pose(i,tick)
                gpu = emulate(s.scene(r),1)
                self.assertEqual(gpu.shape,(20,4))
                for index in (0,1):
                    if gpu[10*index,3]==1:
                        hits.setdefault(index,tick)
            self.assertEqual(hits,{k:0,end:lag})
        for i in (35,37,62,64):
            r = s.pose(i,60)
            x,y,u,v = checks.header(0,r,1)['anchor']
            self.assertAlmostEqual(u-x,2*1080/3.65)
            self.assertEqual(y,v)

    def test_hidden_root_lod_and_volume_exit_not_the_same(self):
        cases = [(48,0,1,512),(51,0,4,2048),(55,29,4,2048),(55,30,4,1280),
                 (57,24,4,1280),(57,25,3,1152),(57,51,3,1152),(57,52,3,1152)]
        for i,t,groups,triangles in cases:
            row = s.pose(i,t)
            top,base = [checks.header(0,row,j) for j in (0,1)]
            self.assertEqual((top['groups'],top['triangles']),(groups,triangles))
            self.assertEqual((base['groups'],base['triangles']),(0,0))
            self.assertEqual(top['blades'],64*groups)
            info = checks.compare(row,0,emulate(s.scene(row),0))
            if i==55:
                self.assertEqual(info['blocked'],[1,0])
                self.assertTrue(all(79<x<1001 and 79<y<461 for x,y in info['sight']))
            if i==57:
                self.assertEqual(top['behind'][3],int(t>=52))
                self.assertEqual(top['partialBoxes'][3],int(t==24))

    def test_guide_and_reference_projection(self):
        for r in self.rows:
            upper,lower = s.labels(r)
            self.assertLess(guide.font(35).getlength(upper),650)
            self.assertLess(guide.font(36).getlength(lower),864)
            if not r['field']:
                x,y = checks.header(0,r,0)['prop']
                self.assertTrue(40<x<1030 and 70<y<535,(r['id'],x,y))
        self.assertEqual(s.labels(s.pose(57,25))[1],'3묶음  ·  삼각형 1,152개')
        self.assertIn('0.5초',s.labels(s.pose(37,30))[1])

    def test_bad_shader_outputs_and_mislabeled_cameras(self):
        row = s.pose(56,10)
        a,b = [checks.header(2,row,panel) for panel in (0,1)]
        raw = emulate(s.scene(row),0)
        for col,value in [(0,1.),(1,.0002),(2,np.nan),(3,.1)]:
            bad = raw.copy()
            bad[34,col] += value
            self.assertRaises(ValueError,checks.compare,row,0,bad)
        for name,bad in [('groups',3),('triangles',2048),('batches',[0,1,2]),
                         ('tick',9),('partialBoxes',[1]*4),('panel',1)]:
            self.assertRaises(ValueError,checks.verify_header,2,row,0,dict(a,**{name:bad}))
        self.assertRaises(ValueError,checks.measure,2,row,[a,b],BytesIO(raw.tobytes()[:-1]))
        self.assertRaises(ValueError,checks.measure,2,row,[b,a],BytesIO(raw.tobytes()))


if __name__=='__main__':
    unittest.main()
