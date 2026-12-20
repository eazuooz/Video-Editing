"""Synthetic 113 readbacks and CPU projections. Never start an engine or write media."""
import json
from math import dist
import unittest
from unittest.mock import patch

from PIL import Image

import pond113 as cam
import pilot113 as p
import ripple113 as r


GEOMETRY = ('asset,vertices,triangles,walkSeconds,jumpSeconds,walkDeltaMm,jumpDeltaMm,phase,stride,left,right\n'
            'CH_1_1_A_MC.fbx,1200,1001,1.03333,2.46667,220,150,8,300,45,41\n'
            'CH_1_1_B_MC.fbx,1201,1002,1.03333,2.46667,233,169,8,310,45,39\n')


def trace(s, serial, j):
    v, t = cam.layout(s,j), s['frame']
    plate = s['panels'][j]
    run = plate['run']
    h = r.surface(run,t)
    walk = run == 'walk'
    other = 'lateRightOnly' if run == 'latePair' else 'rightOnly'
    actors = []
    events = plate['contacts']
    for slot, e in enumerate([events[t//24]] if walk else events):
        u = (8+t)%48/48 if walk else (42+(t-e['waterTick'])/2)/74
        x,z = e['x'], e['z']
        ground = h[z,x]+(0 if run == 'flat' else 24) if e['atContact'] else 0.
        y = float(e['jumpMm']+ground)
        actors.append(dict(slot=slot,foot=e['foot'] if walk else 0,sample=u,ground=float(ground),
                           waterTick=e['waterTick'],lowest=float(y),sole=float(y),
                           xyz=[(x-60)*50,float(y),(z-60)*50],screen=cam.front(s,j,x,y,z)))
    visible = [0,125*v['width'],3000,3000 if len(actors)==2 else 0,0,0,200*v['width'],0,0,0]
    drops = len(plate['sprayXYZ'])//3
    if drops:
        visible[4] = 55
        visible[9] = 90
    visible[0] = 480*v['width']-sum(visible[:5])
    visible[5] = 600*v['width']-sum(visible[5:])
    x = s.get('probe',{}).get('x',v['axis'])
    probe = []
    if s['view'] == 4:
        a = r.probe(t,x,60)
        probe = [a['previous'],a['current'],a['inertia'],a['push'],a['following'],*a['neighbours']]
    return dict(id=s['id'],tick=s['tick'],frame=t,run=run,serial=serial,column=j,field=cam.field_hash(run,t),
                heights=[float(h[60,60]),r.gauge('leftOnly',t),r.gauge(other,t),float(h[60,45]),float(h[60,75])],
                actors=actors,visible=visible,drops=drops,probe=probe,
                pins=[*cam.overhead(s,j,x,60),*cam.series_point(s,j)])


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(cam.pilot())
        cls.geometry = p.calibration(GEOMETRY)

    def at(self, cue, frame):
        return next(s for s in self.rows if s['id']==cue and s['frame']==frame)

    def test_preflight_no_launch_or_write(self):
        with patch.object(p.subprocess, 'Popen',side_effect=AssertionError), \
             patch.object(p,'write_once',side_effect=AssertionError), \
             patch.object(p,'store',side_effect=AssertionError):
            key, cfg, settings, score = p.prepare()
        self.assertRegex(key,r'^[a-f0-9]{16}$')
        self.assertEqual(cfg['count'],179)
        self.assertEqual(len(cfg['unity']),5)
        self.assertFalse(cfg['gameFootageReviewed'])
        self.assertEqual(len(settings.splitlines()),5)
        self.assertEqual(len(cfg['assets']),10)
        self.assertEqual([json.loads(line) for line in score.splitlines()],self.rows)

    def test_schedule_and_recovery(self):
        keys = [(s['id'],s['frame']) for s in self.rows]
        self.assertEqual(keys, sorted(set(keys)))
        self.assertEqual({s['id'] for s in self.rows},set(r.CLOCK))
        for cue,(a,b) in r.CLOCK.items():
            self.assertIn((cue,a),keys)
            self.assertIn((cue,b),keys)
        final = {s['frame'] for s in self.rows if s['view']==11}
        self.assertTrue(set(cam.SAMPLE_TICKS)<=final)
        self.assertEqual({s['frame'] for s in self.rows if s['view']==9},set(range(45,55)))
        self.assertEqual(sum(len(s['panels']) for s in self.rows),252)

    def test_phone_and_aspect(self):
        for s in self.rows:
            for j in range(len(s['panels'])):
                v = cam.layout(s,j)
                for x,y in cam.envelope(s,j):
                    self.assertGreater(min(x-v['left'],v['left']+v['width']-x,y,1080-y),40)
                h = dist(cam.graph(s,j,60,0),cam.graph(s,j,60,50))
                w = dist(cam.graph(s,j,60,0),cam.graph(s,j,61,0))
                self.assertAlmostEqual(h/w,20)
        sample = self.at(53,45)
        first, delayed = [cam.series_point(sample,j)[1] for j in range(2)]
        self.assertGreater((delayed-first)*375/1080,26)
        self.assertLess(abs(delayed-945)*375/1080,.17)
        self.assertGreater((945-cam.series_point(self.at(54,54),1)[1])*375/1080,9)
        before = self.at(51,0)
        right = before['panels'][1]['contacts'][1]
        self.assertGreater((389-cam.front(before,1,75,right['jumpMm'],60)[1])*375/1080,18)
        with self.assertRaises(ValueError):
            cam.layout(sample,2)

    def test_trace_round_trip(self):
        for serial,s in enumerate(self.rows):
            for j,plate in enumerate(s['panels']):
                result = p.match(s,serial,j,trace(s,serial,j),self.geometry)
                self.assertEqual(result['run'],plate['run'])
                self.assertEqual(result['heights'][0],plate['centreMm'])
                self.assertEqual(result['drops'],len(plate['sprayXYZ'])//3)

    def test_two_controls_and_full_fields(self):
        # Aggregates from the independent Height113 replay. Each constituent
        # hash covers the full 121x121 field at one tick, including both rims.
        expected = dict(flat='32fdc4d39198d8d67cb9e30a208fc10754af2a22b5f7d4a9c75427bba5b361c2',
            leftOnly='37aa0d2d9e3ea66a85926fffbdcb3902b2c6b500553ff1433cbc8256c6609fb9',
            rightOnly='48e4dfd537773644dc1e2b6920e44f8c326d94d81d03a3d8d06eabb818fc5bf0',
            lateRightOnly='da29b40cc0cfe60e1477e17fc4d1e6fd21609fd855daf9354dce34b107fcf6c3',
            together='82587beb4c50c7ac44922e169c020b9ed79c772e76a90f9b11dc52b4ae7797af',
            latePair='5e529787a54b9f668ed3ba72ce18635cd3c3bcc607364c215716fbb88c841965',
            walk='d87f39544bc91e3449fb6ac91608312c393cdb6e949524072688bf99ccd514b2')
        for key, value in expected.items():
            self.assertEqual(p.digest(''.join(cam.field_hash(key,t) for t in range(65)).encode()),value)
        a,b = self.at(7,12)['panels']
        self.assertEqual(a['sprayXYZ'],b['sprayXYZ'])
        self.assertNotEqual(cam.field_hash(a['run'],12),cam.field_hash(b['run'],12))
        a,b = self.at(47,12)['panels']
        self.assertNotEqual(a['sprayXYZ'],b['sprayXYZ'])
        self.assertEqual(cam.field_hash(a['run'],12),cam.field_hash(b['run'],12))

    def test_disallow_bad_binding_contact_and_visibility(self):
        for old,new in [('1.03333','0'),('220','0'),('2.46667','nan'),('300,45,41','300,0,41')]:
            self.assertRaises(ValueError,p.calibration,GEOMETRY.replace(old,new))
        s = self.at(51,9)
        for key,bad in [('waterTick',0),('sole',-24.),('sample',.33),('lowest',-5.),('screen',[610,140])]:
            row = trace(s,0,1)
            row['actors'][1][key] = bad
            self.assertRaises(ValueError,p.match,s,0,1,row,self.geometry)
        for k in ('heights','pins','visible','field'):
            row = trace(s,0,1)
            if k=='field':
                row[k] = cam.field_hash('together',9)
            elif k=='visible':
                row[k][0]+=row[k][3]
                row[k][3]=0
            else:
                row[k][0]=float('nan')
            self.assertRaises(ValueError,p.match,s,0,1,row,self.geometry)
        row = trace(s,0,1)
        self.assertRaises(ValueError,p.match,s,0,0,row,self.geometry)
        self.assertRaises(ValueError,p.pixels375,s,1,Image.new('RGB',(375,375)))

    def test_droplet_switch_requires_visible_change_only_while_active(self):
        synthetic = Image.new('RGB',(1080,1080))
        before, after = self.at(47,12), self.at(48,27)
        self.assertRaises(ValueError,p.compare_controls,before,synthetic)
        self.assertEqual(p.compare_controls(after,synthetic),0)
        synthetic.paste('white',(790,580,820,606))
        self.assertGreater(p.compare_controls(before,synthetic),8)
        self.assertRaises(ValueError,p.compare_controls,after,synthetic)
        self.assertGreater(p.compare_controls(self.at(7,12),synthetic),8)


if __name__ == '__main__':
    unittest.main()
