from timing085 import TOTAL, stamp, ticks, expand, validate
from tree085 import tree
from series import P,R,sha,read
import numpy as np
import unittest


class TreeClock(unittest.TestCase):
    def test_all_frames_and_windows(self):
        pts = [stamp(i) for i in range(TOTAL)]
        self.assertEqual(pts[:5],[0,256,512,768,1024])
        self.assertEqual(pts[-1],1221632)
        self.assertEqual(ticks(len(pts)),TOTAL)
        self.assertEqual({b-a for a,b in zip(pts,pts[1:])},{256})
        validate(pts,pts)
        selected=set()
        for shot in read(P/'trials/085-game-study.json')['studyWindows']:
            cut=pts[shot['first']:shot['stop']]
            self.assertEqual(expand(cut),cut)
            self.assertTrue(selected.isdisjoint(cut))
            selected.update(cut)
        self.assertEqual(len(selected),936)
        for a,b in read(P/'trials/085-lead.json')['exclude']:
            self.assertTrue(selected.isdisjoint(pts[a:b]))

    def test_wrong_phase_or_missing_tick(self):
        for bad in ([],[-1],[1],[0,256,513],[256,768],[1221632,1221888],[0.,256]):
            with self.assertRaises(ValueError):
                expand(bad)
        with self.assertRaises(ValueError):
            validate([0,256],[0,0,256])

    def test_tree_anchors(self):
        data=read(P/'trials/085-props.json')
        self.assertEqual(len(set(data['selected'])),4)
        for row in data['props']:
            path=R/row['path']
            self.assertEqual(sha(path),row['sha256'])
            mesh=tree(path)
            xyz=np.array(mesh['xyz']).reshape(-1,3)
            tris=np.array(mesh['indices']).reshape(-1,3)
            base=xyz[:,1]<.03
            self.assertAlmostEqual(xyz[:,1].min(),0)
            self.assertAlmostEqual(xyz[:,1].max(),1)
            self.assertTrue(np.allclose(xyz[base][:,[0,2]].mean(0),0,atol=1e-6))
            trunk,leaf=(set(tris[np.array(mesh['slots'])==i].ravel())for i in (0,1))
            self.assertTrue(trunk.isdisjoint(leaf) and leaf)
            self.assertTrue(set(np.flatnonzero(base))<=trunk)
            a,b,c=xyz[tris].transpose(1,0,2)
            self.assertTrue((np.linalg.norm(np.cross(b-a,c-a),axis=1)>0).all())
