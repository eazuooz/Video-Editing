"""Read-only diagnosis and CPU checks. No simulated receipts are saved."""
from collections import Counter
from copy import deepcopy
from math import hypot
import re
import unittest
from unittest.mock import patch

from PIL import Image
import checks117 as sensor
import pilot117_v3 as v3
from test_pilot117 import trial


def controls():
    result=[]
    for h,x,y,c,a in v3.PROBES:
        red,green,blue=v3.channels(c)
        result.append(dict(h=h,x=x,y=y,linear=dict(r=v3.linear(red),g=v3.linear(green),b=v3.linear(blue),a=a),
                           red=red,green=green,blue=blue))
    return result


class ExposureRepair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg,cls.trace=v3.previous.prepare()
        cls.rows=list(v3.score.pilot())
        cls.checks,cls.flags,cls.offsets=v3.previous.inspect_trace(cls.rows,cls.trace)

    def test_keep_frozen_attempt_and_original_scene(self):
        key,cfg,settings,data=v3.prepare()
        self.assertNotEqual(key,v3.PREVIOUS)
        self.assertEqual(cfg['previous'],v3.PREVIOUS)
        self.assertEqual(cfg['entry'],'Yamyam117.Exposure117.RunV3')
        self.assertEqual(cfg['count'],134)
        self.assertEqual(set(cfg['unity'])-set(self.cfg['unity']),set(v3.staged))
        for name,value in self.cfg['unity'].items():
            self.assertEqual(value,cfg['unity'][name])
        self.assertEqual(settings,v3.previous.FOLDER.with_suffix('.txt').read_bytes())
        self.assertEqual(data,v3.previous.FOLDER.with_suffix('.jsonl').read_bytes())
        self.assertEqual(self.cfg['support'],cfg['support'])
        with patch.object(v3,'V2','changed'):
            with self.assertRaises(AssertionError):
                v3.prepare()

    def test_local_vertical_reflection_explains_original_trace(self):
        self.assertEqual(len(self.trace),244)
        self.assertEqual(len(self.flags),437)
        self.assertEqual(Counter(f[2] for f in self.flags),
                         {'Marker or source toy missing':176,'spotAlpha':64,'tipAlpha':64,
                          'postAlpha':64,'Unexpected contrast':69})
        for t in self.trace:
            if t['topMass']:
                mass,x,y=t['topMass']
                u,v=t['tipXY']
                self.assertLess(hypot(x-u,540-y-v),.8)
                self.assertTrue(44<=mass<=57)
        self.assertAlmostEqual(self.trace[0]['topMass'][2],430,places=3)
        self.assertEqual(self.trace[0]['tipXY'][1],110)
        for k in ('spotAlpha','tipAlpha','postAlpha'):
            self.assertEqual(sum(self.offsets[73][0][k]),0.)

    def test_original_png_orientation_and_nearest_crops(self):
        for i in (0,73,128):
            with Image.open(v3.previous.FOLDER/f'{i:05}.png') as source:
                rgb=source.convert('RGB')
            peaks,flags=v3.image_checks(rgb,self.rows[i],self.offsets[i],i)
            self.assertLess(max(peaks),.015)
            self.assertEqual({v[1] for v in flags},
                             {'Wheel center'} if i else {'Toy or handle orientation'})
            self.assertEqual(len(peaks),6 if i==128 else 2)
            if i==0:
                self.assertEqual(rgb.getpixel((270,429)),(255,220,48))
                self.assertEqual(rgb.getpixel((540,332)),(255,218,106))
                self.assertEqual(rgb.getpixel((270,665)),(218,245,236))
                self.assertLess(rgb.getpixel((270,110))[0],40)
            elif i==73:
                self.assertEqual(rgb.getpixel((540,229)),(255,215,67))
                self.assertGreater(rgb.getpixel((604,440))[0],230)
                self.assertLess(rgb.getpixel((540,310))[0],40)
                self.assertLess(rgb.getpixel((604,99))[0],60)

    def test_shader_only_changes_local_clip_y(self):
        src=(v3.P/'Exposure117.shader.txt').read_text('utf8')
        before=src.replace('Exposure117"','Exposure117_v3"').replace('float4(p.xy,z,1)','float4(p.x,-p.y,z,1)')
        after=(v3.P/'Exposure117_v3.shader.txt').read_text('utf8')
        def tokens(s):
            return re.sub(r'\s','',re.sub(r'//[^\n]*','',s))
        self.assertEqual(tokens(after),tokens(before))
        stage=(v3.P/'Stage117.cs.txt').read_text('utf8')
        self.assertIn('1-p.y/270',stage)
        for y in (0,99,110,207,310,539):
            clip=1-(y+.5)/270
            self.assertAlmostEqual((-clip+1)*270,y+.5)
            self.assertAlmostEqual((clip+1)*270,539-y+.5)

    def test_active_texture_and_real_calibration_calls(self):
        src=(v3.P/'Exposure117_v3.cs.txt').read_text('utf8')
        self.assertIn('EXPOSURE117_V3_KEY',src)
        self.assertIn('Assets/Editor/Exposure117_v3.shader',src)
        self.assertIn('exposure117-v3-',src)
        self.assertIn('target.Integrate(s,readings)',src)
        self.assertLess(src.index('CalibrationV3(folder'),src.index('foreach(string line'))
        self.assertLess(src.index('RenderTexture.active=saved'),src.index('car?.Dispose()'))
        self.assertIn('RenderTextureFormat.ARGBFloat',src)
        self.assertIn('TextureFormat.RGBAFloat',src)
        self.assertIn('GL.Viewport(new Rect(0,0,1080,target.h))',src)
        calls=[(int(x),int(y),int(c,16),int(a or 0)) for x,y,c,a in
               re.findall(r'At\((\d+),(\d+),0x([0-9a-f]+)(?:,(\d))?\)',src)]
        self.assertEqual(calls,[probe[1:] for probe in v3.PROBES])

    def test_sensor_boundary_and_display_are_separate_checks(self):
        valid=controls()
        self.assertEqual(len(v3.check_axis(valid)),20)
        with self.assertRaises(ValueError):
            v3.check_axis(valid[:-1])
        for j in range(len(valid)):
            for key in ('a','g','green','y'):
                bad=deepcopy(valid)
                if key=='y':
                    bad[j]['y']+=1
                elif key=='green':
                    bad[j][key]-=8
                else:
                    bad[j]['linear'][key]+=.02
                with self.assertRaises(ValueError):
                    v3.check_axis(bad)

    def test_original_linear_thresholds_and_each_boundary_still_apply(self):
        for i,row in enumerate(self.rows):
            self.assertFalse(sensor.assess(row,i,trial(i,row))[1])
        for i in (0,73,128):
            row=self.rows[i]
            for key in (('spotAlpha','tipAlpha','postAlpha') if row['road'] else ('spotAlpha',)):
                logs=trial(i,row)
                values=logs[0][key]
                border=next(j for j,v in enumerate(values) if v>.1)
                values[border]-=.095
                self.assertTrue(any(f[2]==key for f in sensor.assess(row,i,logs)[1]))

    def test_sensor_crops_cover_exact_readback_rows(self):
        for w,h,k in ((540,540,5),(360,270,3)):
            # Source array indexes grow upward, Pillow coordinates downward.
            for y in (99,310):
                for j in range(h):
                    v=540-y+(h-1-j-h//2+540)//k-540//k
                    self.assertEqual(539-v,y+(j-h//2)//k)
            for i in range(w):
                u=(i-w//2+540)//k-540//k
                self.assertEqual(u,(i-w//2)//k)


if __name__=='__main__':
    unittest.main()
