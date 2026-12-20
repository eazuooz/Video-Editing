"""CPU tests for desk projection and orientation. No editor, capture or persistent probes."""
from copy import deepcopy
import json
import math
import unittest
from unittest.mock import patch

import pilot118 as original
import pilot118_v2 as v2
import table118 as ref


def probe(sign):
    # Synthetic colour response only. This cannot be used as a capture.
    correct=[0xff0000,3,255,4,0xffff00,255,0xffff,255]
    inverted=[255,4,0xff0000,3,0xffff,255,0xffff00,255]
    a,b=[3,0,4,0],[0,3,0,4]
    if sign<0:
        correct,inverted,a,b=inverted,correct,b,a
    return dict(sign=sign,plus=correct,minus=inverted,plusPaper=a,minusPaper=b)


class DeskAxis(unittest.TestCase):
    def test_evidence_and_original_score(self):
        with patch.object(v2.subprocess,'Popen',side_effect=AssertionError), \
             patch.object(v2,'write_once',side_effect=AssertionError), \
             patch.object(v2,'once',side_effect=AssertionError):
            key,cfg,settings,score=v2.prepare()
        self.assertNotEqual(key,v2.PREVIOUS)
        self.assertEqual(cfg['previous'],v2.PREVIOUS)
        self.assertEqual(cfg['count'],208)
        self.assertEqual(cfg['entry'],'Yamyam118.Desk118.RunV2')
        self.assertEqual(set(cfg['unity']),set(original.staged)|set(v2.staged))
        self.assertFalse(set(original.staged)&set(v2.staged))
        self.assertEqual([json.loads(line) for line in score.splitlines()],list(ref.pilot()))
        self.assertEqual(v2.digest(score),cfg['score'])
        self.assertEqual(v2.digest(settings),cfg['settings'])
        self.assertIs(v2.match,original.match)
        self.assertIs(v2.pixels375,original.pixels375)
        self.assertIs(v2.geometry,original.geometry)

    def test_first_failure_projection(self):
        shot=next(ref.pilot())
        self.assertEqual((shot['id'],shot['tick'],shot['stack']),(3,0,0))
        for j in (0,1):
            x,y=ref.project(shot,j,0,0)
            self.assertEqual(x,(75.5,623.5)[j])
            self.assertEqual(math.floor(y),157)
            self.assertEqual(1079-math.floor(y),922)
            self.assertGreater(1079-math.floor(y),ref.project(shot,j,127,127)[1]+2)
            self.assertEqual(1079-(1079-math.floor(y)),math.floor(y))

    def test_fixed_screen_depth_and_clip_clearance(self):
        name='desk118-'+v2.PREVIOUS
        raw=(v2.W/name/'geometry.csv').read_text('utf-8-sig')
        mesh=v2.geometry(raw)
        self.assertEqual([int(mesh[k]) for k in ('x','y','z','front','top')],[2,1,0,1,1])
        maximum=466*float(mesh['depth'])-23
        self.assertLess(maximum,36)
        sine,cosine=math.sin(ref.BETA),math.cos(ref.BETA)
        # At fixed projected y, depth = (y - 333) tan(beta) + worldZ / cos(beta).
        def depth(y,z):
            local=(y-333+z*sine)/cosine
            return local*sine+z*cosine
        for stack in range(7):
            s=dict(next(ref.pilot()),stack=stack)
            for j in (0,1):
                z=42+(3*stack if j else 0)
                for iy in (0,64,127):
                    y=ref.project(s,j,0,iy)[1]
                    self.assertGreater(depth(y,z),depth(y,maximum))
                    self.assertAlmostEqual(depth(y,z)-depth(y,z-6),6/cosine)

    def test_projected_cell_roundtrip_for_every_stack(self):
        # Raster samples are at half-integers. Compare the exact paper
        # texture index recovered by each platform sign and readback order.
        sine,cosine=math.sin(ref.BETA),math.cos(ref.BETA)
        count=0
        for stack in range(7):
            s=dict(next(ref.pilot()),stack=stack)
            for j in (0,1):
                left=ref.BOARD[j]-192
                z=42+(3*stack if j else 0)
                top=333-174*cosine-z*sine
                for cy in range(128):
                    for cx in range(128):
                        x,y=ref.project(s,j,cx,cy)
                        u=math.floor((math.floor(x)+.5-left)/3)
                        sy=math.floor(y)
                        v=math.floor((sy+.5-top)/(3*cosine))
                        self.assertEqual((u,v),(cx,cy))
                        for device in (1,-1):
                            clip_y=device*(1-y/540)
                            memory_y=(1+device*clip_y)*540
                            self.assertEqual(math.floor(memory_y),1079-sy)
                        count+=1
        self.assertEqual(count,229376)

    def test_both_signs_must_cohere(self):
        for sign in (-1,1):
            response=probe(sign)
            self.assertEqual(v2.orientation(response)['sign'],sign)
            for name,row in response.items():
                for j in range(1 if name=='sign' else len(row)):
                    bad=deepcopy(response)
                    if name=='sign':
                        bad[name]=-sign
                    else:
                        bad[name][j]^=1
                    with self.assertRaises(ValueError):
                        v2.orientation(bad)
            for sign_value in (True,0,float(sign)):
                with self.assertRaises(ValueError):
                    v2.orientation(dict(response,sign=sign_value))
            with self.assertRaises(ValueError):
                v2.orientation(dict(response,plus=response['minus']))

    def test_shader_keeps_depth_and_ink_row_directions(self):
        old=(v2.P/'Desk118.shader.txt').read_text('utf8')
        new=(v2.P/'Desk118_v2.shader.txt').read_text('utf8')
        self.assertEqual(old[old.index('    o.tint='):],new[new.index('    o.tint='):])
        self.assertIn('p.x/540-1,_Desk118Axis*(1-p.y/540),d,1',new)
        self.assertIn('float d=.5+p.z/2600',new)
        self.assertEqual(new.count('#pragma vertex Project118'),2)
        driver=(v2.P/'Desk118_v2.cs.txt').read_text('utf8')
        self.assertIn('var row=Frame(s,serial++',driver)
        self.assertNotIn('static string ReadCanvas(',driver)
        self.assertIn('if(probe.sign==0)throw',driver)


if __name__=='__main__':
    unittest.main()
