"""No captures or file writes. Simulate the D12 output contract in memory."""
import json
import math
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

import check_drop115 as checks
import drop115 as drop


def rect(img, x, y, w, h, rgb):
    img[round(y-h):round(y+h),round(x-w):round(x+w)] = rgb


def synthetic(row):
    """Only the known color regions, no rendered frame or external media."""
    img = np.zeros((1080,1080,3),np.uint8)
    rect(img,158,270,48,64,(226,164,83))
    for i,b in enumerate(drop.expected(row)):
        off = 0 if i==0 else 540
        size = b['scale']
        gx,gy = b['gate']
        if i:
            for cx,cy in drop.lab.WALLS-{drop.lab.GATE}:
                rect(img,gx+(cx-4)*size,off+gy+(cy-5)*size,.3*size,.3*size,(73,102,124))
        if not i or not b['open']:
            dx,dy = b['drawer'] if not i else b['gate']
            rect(img,dx,off+dy,.31*size,.29*size,(234,180,101))
        azimuth = math.radians(9 if not i else 0)
        pitch = math.radians(8 if not i else 0)
        for uid,(x,y) in enumerate(zip(b['columns'],b['rows'],strict=True)):
            color = (46,207,255) if b['water'] else (255,137,38)
            rect(img,x,y+off,.36*size,.4*size,color)
            if ((row['id']==12 and 12*uid<=row['tick']<12*(uid+1)) or
                    (row['id']==14 and row['tick']>=48 and not b['water'] and uid==3)):
                u = x+.53*size*math.sin(azimuth)
                v = y+off+.53*size*math.sin(pitch)*math.cos(azimuth)
                a = size*.45
                for sign in (-1,1):
                    rect(img,u+sign*a,v,.03*size,a,(255,220,122))
                    rect(img,u,v+sign*a,a,.03*size,(255,220,122))
            if row['id']==15 and row['tick']>=12*uid and (b['water'] or uid<3):
                u = x+.54*size*math.sin(azimuth)
                v = y+off+size*(.57*math.cos(pitch)+.54*math.sin(pitch)*math.cos(azimuth))
                rect(img,u,v,.34*size,.055*size,(152,255,202))
    return img


class TraceAndPixels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(drop.pilot())
        cls.fixture = Path('drop115-0000000000000000')
        data = drop.prepare()
        prop = json.loads((drop.P/'trials/115-pilot-review-v1.json').read_bytes())['evidence']['prop']
        cls.lines = [dict(frame=i,pose=row,boards=drop.expected(row)) for i,row in enumerate(cls.rows)]
        cls.fake = {
            cls.fixture.with_suffix('.txt'):data['settings'].encode(),
            cls.fixture.with_suffix('.jsonl'):data['score'].encode(),
            cls.fixture/'done.txt':b'6000.6.0f1 54',
            cls.fixture/'prop.json':json.dumps(prop).encode(),
            cls.fixture/'trace.jsonl':'\n'.join(map(json.dumps,cls.lines)).encode('utf-8-sig'),
            **{cls.fixture/f'{i:05}.png':str(i).encode() for i in range(len(cls.rows))},
        }

    def run_fixture(self, changes=None, corrupt=None):
        mapping = self.fake.copy()
        if changes:
            mapping.update(changes)
        real = Path.read_bytes

        def read(path):
            if path in mapping:
                return mapping[path]
            if path.parent==self.fixture:
                raise FileNotFoundError(path)
            return real(path)

        def decode(raw):
            i = int(raw)
            return np.zeros((1080,1080,3),np.uint8) if corrupt==i else synthetic(self.rows[i])

        pngs = [p for p in mapping if p.suffix=='.png']
        with patch.object(Path,'read_bytes',read), patch.object(Path,'glob',return_value=pngs), \
                patch.object(checks,'decode',side_effect=decode):
            return checks.check(self.fixture)

    def test_synthetic_54_rows_and_viewer_boundaries(self):
        d = self.run_fixture()
        self.assertTrue(d['ok'])
        self.assertEqual(d['flags'],[])
        self.assertEqual(len(d['frames']),54)
        self.assertEqual(d['checks'][-1]['floor'],[3,4])
        self.assertEqual([b['bars'] for b in d['checks'][-1]['pixels']['boards']],
                         [[0,1,2,3],[0,1,2],[0,1,2,3]])
        self.assertTrue(d['traceCompared'] and d['sampledOnly'])
        self.assertFalse(any(d[k] for k in ('humanApproved','visualReview','continuousPlayback',
                                             'gameplayReviewed','finalCapture','videoComplete')))
        json.dumps(d,allow_nan=False)

    def test_missing_guide_or_occluded_particle(self):
        row = drop.pose(15,60)
        for x,y,reason in ((158,270,'hourglass'), (277,945,'missing particle'),
                           (668,990,'missing particle'), (803,1016,'teaching mark')):
            img = synthetic(row)
            if reason=='teaching mark':
                rect(img,x,y,19,3,(0,0,0))
            else:
                radius = 73 if reason=='hourglass' else 17
                rect(img,x,y,radius,radius,(0,0,0))
            with self.assertRaisesRegex(ValueError,reason):
                checks.visible(img,row)
        row = drop.pose(14,60)
        img = synthetic(row)
        gold = np.all(img==(255,220,122),axis=2)
        img[gold] = 0
        with self.assertRaisesRegex(ValueError,'teaching mark'):
            checks.visible(img,row)

    def test_wrong_wall_gate_material_and_stale_position(self):
        row = drop.pose(15,60)
        for x,y,clr,why in ((277,810,(234,180,101),'blocked'),
                            (232,810,(0,0,0),'wrong wall'),
                            (277,945,(46,207,255),'wrong material'),
                            (277,675,(255,137,38),'extra particle'),
                            (803,990,(0,0,0),'missing particle')):
            bad = synthetic(row)
            rect(bad,x,y,18,18,clr)
            with self.assertRaisesRegex(ValueError,why):
                checks.visible(bad,row)
        start = drop.pose(12,0)
        gate = synthetic(start)
        rect(gate,803,810,20,20,(0,0,0))
        with self.assertRaisesRegex(ValueError,'drawer'):
            checks.visible(gate,start)
        self.assertRaises(ValueError,checks.visible,np.flipud(synthetic(row)),row)

    def test_trial_identity_and_trace_fail_closed(self):
        trial = self.fixture
        for p,raw in ((trial/'done.txt',b'6000.6.0f1 53'),(trial/'99999.png',b'extra'),
                      (trial/'prop.json',b'{}'),(trial/'trace.jsonl',b'{}'),
                      (trial.with_suffix('.txt'),b'old'),(trial.with_suffix('.jsonl'),b'old')):
            self.assertRaises(ValueError,self.run_fixture,{p:raw})
        self.assertRaises(ValueError,checks.check,Path('sand115-0000000000000000'))
        for key,bad in [('water',0),('cells',[40,31,22,15]),('scale',45),('x',[4,4,4,3.95]),
                        ('columns',[695,695,695,697]),('floorCount',2)]:
            first = json.loads(json.dumps(self.lines[0]))
            first['boards'][0][key] = bad
            changed = '\n'.join(map(json.dumps,[first,*self.lines[1:]])).encode()
            with self.assertRaisesRegex(ValueError,'trace 0'):
                self.run_fixture({trial/'trace.jsonl':changed})

    def test_visual_flags_never_pass(self):
        d = self.run_fixture(corrupt=7)
        self.assertFalse(d['ok'])
        self.assertEqual(d['flags'],[[7,'Missing shared hourglass']])
        self.assertIsNone(d['checks'][7]['pixels'])
        self.assertEqual(len(d['checks']),54)


if __name__=='__main__':
    unittest.main()
