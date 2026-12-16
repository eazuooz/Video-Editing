from timing086 import TOTAL, stamp, ticks, expand, validate
from series import P,R,sha,read
import numpy as np
import unittest


class FieldClock(unittest.TestCase):
    def test_all_frames_and_windows(self):
        pts = [stamp(i) for i in range(TOTAL)]
        self.assertEqual(pts[:5],[0,256,512,768,1024])
        self.assertEqual(pts[-1],383744)
        self.assertEqual(ticks(len(pts)),TOTAL)
        self.assertEqual({b-a for a,b in zip(pts,pts[1:])},{256})
        validate(pts,pts)
        selected=set()
        for shot in read(P/'trials/086-game-study.json')['studyWindows']:
            cut=pts[shot['first']:shot['stop']]
            self.assertEqual(expand(cut),cut)
            self.assertTrue(selected.isdisjoint(cut))
            selected.update(cut)
        self.assertEqual(len(selected),984)

    def test_wrong_phase_or_missing_tick(self):
        for bad in ([],[-1],[1],[0,256,513],[256,768],[383744,384000],[0.,256]):
            with self.assertRaises(ValueError):
                expand(bad)
        with self.assertRaises(ValueError):
            validate([0,256],[0,0,256])

    def test_axle_and_spokes(self):
        from cart086 import cart
        lib=R/'unity/VideoEditing/Assets/ThirdParty/YamyamAssetLibrary'
        mesh=cart(lib)
        xyz=np.array(mesh['xyz']).reshape(-1,3)
        tris=np.array(mesh['indices']).reshape(-1,3)
        slots=np.array(mesh['slots'])
        self.assertAlmostEqual(xyz[:,1].min(),-mesh['radius'],places=6)
        self.assertEqual(len(tris),1098)
        self.assertEqual(set(slots),{0,1,2})
        self.assertGreater(xyz[tris[slots==1],0].min(),.4)
        self.assertLess(xyz[tris[slots==2],0].max(),-.4)
        a,b,c=xyz[tris].transpose(1,0,2)
        self.assertTrue((np.linalg.norm(np.cross(b-a,c-a),axis=1)>0).all())
