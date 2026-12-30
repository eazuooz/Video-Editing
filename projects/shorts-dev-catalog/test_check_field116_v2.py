"""Synthetic field trial. No native inputs, editor, media or file writes."""
from io import BytesIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

import check_field116_v2 as check
import checks116 as base
import field116_v2 as field
import reeds116
import score116 as score


def panel(i,row,j):
    rec = base.header(i,row,j)
    for key in ('shot','cueIds','requiredFeatures','nearestMetres','peakTicks','windXZ'):
        rec[key] = row.get(key,[])
    rec.update(phaseIndex=row.get('phaseIndex',0),phaseTick=row.get('phaseTick',0),
               primarySurface=row.get('primarySurface',0),flagTriangles=0,flagXY=[])
    if not j and row['shot']=='D12':
        v = np.asarray(row['flagXYZ']).reshape(-1,3)
        rec.update(flagTriangles=24,flagXY=[c for p in v for c in score.project(row['top'],p)])
    return rec


def corners(row,j):
    if j or 'rootLight' not in row:
        return base.reference(row,j).astype('<f4').tobytes()
    # Reproduce the shader's 9x8 lookup independently of centreline/ribbon.
    points = []
    for x,z,layer in np.asarray(row['roots']).reshape(-1,3):
        k = int(9*layer+round(x*2))
        dx,dz = row['rootOffsetXZ'][2*k:2*k+2]
        for vertex in range(10):
            y = (vertex//2)/4
            points.append([x+(-.04 if vertex%2==0 else .04)+dx*y*y,
                           y,z+dz*y*y,row['rootLight'][k]])
    return np.asarray(points,'<f4').tobytes()


def synthetic(row):
    """Only the projected test regions, never an actual rendered sample."""
    a = np.zeros((1080,1080,3),np.uint8)
    a[:,:145] = (71,93,192)
    a[:,150:] = (22,183,40)
    def put(xy,color):
        x,y = map(round,xy)
        a[y-3:y+4,x-3:x+4] = color
    if row['shot']=='D3':
        for k,x in enumerate((453,540,627)):
            put((x,1031),(255,195,83) if k==row['phaseIndex'] else (88,120,131))
    if row['shot'] in ('D1','D11','D12'):
        for x in (.082,2.082,4.082):
            for j in ((0,1) if row['shot']=='D1' else (1,)):
                cam = row['bottom' if j else 'top']
                p = score.project(cam,[x,-.013,0 if j else -.5],j)
                q = score.strength(row,x) if row['shot']=='D1' else row['rootLight'][round(x*2)]
                put(p,255*(np.array([.09,.139,.22])+q*np.array([.87,.841,.65])))
    if row['shot']=='D12':
        a[148:164,458:474] = (199,84,55)
    return a


class RevisedField(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = check.packets()
        cls.folder = Path('field116-v2-0123456789abcdef')
        records = [panel(i,r,j) for i,r in enumerate(cls.rows) for j in (0,1)]
        raw = b''.join(corners(r,j) for r in cls.rows for j in (0,1))
        draft = check.DRAFT.read_bytes()
        path, = json.loads(draft)['assetSelection']['active']
        asset = Path(path).relative_to('unity/VideoEditing').as_posix()
        prop = dict(file=asset,meshes=1,vertices=1168,triangles=838,
                    height=.5854099988937378,width=.5799999833106995)
        def encode(obj):
            return json.dumps(obj,separators=(',',':'),allow_nan=False).encode()
        f = cls.folder
        cls.files = {check.DRAFT:draft,f/'done.txt':b'6000.6.0f1 37',
                     f/'trace.jsonl':b'\r\n'.join(map(encode,records)),f/'corners.f32':raw,
                     f/'prop.json':encode(prop),f.with_suffix('.txt'):(asset+'\n').encode(),
                     f.with_suffix('.f32'):np.array([[reeds116.texel(x,z) for x in range(256)]
                                                     for z in range(8)],'<f4').tobytes(),
                     f.with_suffix('.jsonl'):b''.join(encode(r)+b'\n' for r in cls.rows)}
        cls.files.update({f/f'{i:05}.png':bytes([i]) for i in range(37)})

    def fake(self,files,black=None):
        names = [p for p in files if p.suffix=='.png']
        def decode(b):
            return np.zeros((1080,1080,3),np.uint8) if b[0]==black else synthetic(self.rows[b[0]])
        with patch.object(Path,'read_bytes',lambda path:files[path]), \
             patch.object(Path,'glob',lambda path,pattern:names),patch.object(check,'decode',decode):
            return check.check(self.folder)

    def test_complete_trial_and_pixel_hold(self):
        report = self.fake(self.files)
        self.assertTrue(report['ok'],report['flags'])
        self.assertEqual((report['count'],report['traceCount'],report['vertices']),(37,74,38884))
        self.assertFalse(report['humanApproved'] or report['finalCapture'])
        json.dumps(report,allow_nan=False)
        bad = self.fake(self.files,black=21)
        self.assertFalse(bad['ok'])
        self.assertEqual([i for i,_ in bad['flags']],[21])

    def test_bad_inventory_and_inputs(self):
        f = self.folder
        for p in [f/'done.txt',f/'trace.jsonl',f/'corners.f32',f/'prop.json',
                  f.with_suffix('.jsonl'),f.with_suffix('.txt'),f.with_suffix('.f32')]:
            with self.subTest(path=p):
                self.assertRaises(ValueError,self.fake,{**self.files,p:self.files[p]+b'X\n'})
        files = dict(self.files)
        files[f/'00037.png'] = files.pop(f/'00008.png')
        self.assertRaises(ValueError,self.fake,files)

    def test_order_clock_direction_and_flag_projection(self):
        for name,tick,key,value in [
            ('D1',0,'primarySurface',1),('D1',0,'tick',False),('D3',121,'phaseIndex',2),
            ('D3',242,'phaseTick',121),('D5',30,'peakTicks',[0,60]),
            ('D9',30,'nearestMetres',[0]*4),('D9',29,'counts',[512,512,128,128]),
            ('D11',68,'windXZ',[0,1]),('D12',60,'flagTriangles',0),
            ('D12',90,'flagXY',[0]*52),('D12',90,'cueIds',[47,46])]:
            row = field.packet(name,tick)
            a,b = [panel(2,row,j) for j in (0,1)]
            with self.subTest(key=key):
                self.assertRaises(ValueError,check.header,2,row,0,{**a,key:value})
                self.assertRaises(ValueError,check.measure,2,row,[b,a],BytesIO(corners(row,0)))

    def test_revised_corners_and_evidence(self):
        for row in self.rows:
            if 'rootLight' not in row:
                continue
            actual = np.frombuffer(corners(row,0),'<f4').reshape(-1,4)
            for col,delta in [(0,.00011),(1,np.nan),(2,.02),(3,.00021)]:
                bad = actual.copy()
                bad[-1,col] += delta
                self.assertRaises(ValueError,check.compare,row,0,bad)
            self.assertRaises(ValueError,check.compare,row,0,actual[:-1])
        for shot,tick in [('D1',0),('D3',121),('D11',68),('D12',90)]:
            row = field.packet(shot,tick)
            rgb = synthetic(row)
            check.guides(rgb,row)
            if shot=='D12':
                rgb[:540] = 0
            else:
                rgb[:] = 0
            self.assertRaises(ValueError,check.guides,rgb,row)


if __name__=='__main__':
    unittest.main()
