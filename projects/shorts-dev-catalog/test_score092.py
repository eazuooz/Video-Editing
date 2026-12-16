import unittest
from score092 import *
import numpy as np


class Sampling(unittest.TestCase):
    def test_bake(self):
        volume=np.memmap(oven092.RAW,'uint8','r').reshape(-1,*oven092.SHAPE,4)
        rows=fields()
        for k in ['cross','gust']:
            before=rows[k][6]
            self.assertEqual(before['sha'],rows['upright' if k=='cross' else 'idle'][6]['sha'])
        for key in rows:
            for f in rows[key]:
                data=volume[f['frame']]
                self.assertEqual(oven092.hashlib.sha256(data).hexdigest(),f['sha'])
                if f['shape']!='none':
                    mask=oven092.Prop(f['shape'],f['cx'],f['cy']).cells()
                    self.assertFalse(data[mask].any())
        def cell(k):return int(volume[rows['cross'][k]['frame'],8,14,17,0])
        self.assertGreater(cell(32),80)
        self.assertEqual(cell(42),0)
        self.assertLess(cell(50),70)
        self.assertGreater(volume[rows['upright'][50]['frame'],8,14,17,0],200)
        self.assertGreater(cell(87),90)
        self.assertGreater(max(r['lamp'][0] for r in rows['gust']),6)
        for k in ('pot','steak'):
            s=volume[rows[k][56]['frame'],:,13:20,:,0]
            self.assertGreater(s[:,:,:12].max(),55)
            self.assertGreater(s[:,:,23:].max(),55)

    def test_poses(self):
        self.assertEqual(len(VIEWS),68)
        self.assertEqual(len(set(VIEWS.values())),52)
        self.assertEqual(list(TICKS),sorted(set(range(1,75))-{1,9,33,46,55,71}))
        with self.assertRaises(ValueError):pose(2,-1)
        self.assertEqual(pose(4,0)['slot'],pose(4,TICKS[4])['slot'])
        self.assertEqual(pose(7,0)['slot'],pose(7,TICKS[7])['slot'])
        self.assertNotEqual(pose(7,0)['above'],pose(7,TICKS[7])['above'])
        for i,last in TICKS.items():
            for j in range(last+1):
                s=pose(i,j)
                for side,cam in enumerate([s['above'],s['below']]):
                    for point in markers(s,side):
                        x,y=project(cam,point,side)
                        self.assertGreater(min(x,1080-x,y-side*540,(side+1)*540-y),8)


if __name__=='__main__':unittest.main()
