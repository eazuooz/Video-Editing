from dataclasses import replace
import unittest
import mask142 as demo


class MaskTest(unittest.TestCase):
    def test_same_scene(self):
        self.assertEqual(demo.frame('all',72)['panel'],[1,2,3,4,5])
        self.assertEqual(demo.frame('deny-shards',72)['panel'],[1,3,4,5])
        self.assertEqual(demo.frame('allowed',71)['panel'],[1,2])
        self.assertEqual(demo.frame('allowed',72)['panel'],[1])

    def test_matching_art_is_not_permission(self):
        cart, lamp, guide, spent, poster = demo.scene(0)
        self.assertEqual(poster.skin, cart.skin)
        self.assertEqual(spent.skin, lamp.skin)
        for obj in (guide,spent,poster,replace(cart,visible=False)):
            self.assertFalse(demo.permits(obj))
            self.assertEqual(demo.apply(obj,[obj]),'courier')

    def test_apply_before_and_after(self):
        old = demo.scene(48)[1]
        self.assertEqual(demo.apply(old,demo.scene(71)),'beacon')
        self.assertEqual(demo.apply(old,demo.scene(72)),'courier')
        self.assertEqual(demo.apply(old,[]),'courier')
        self.assertEqual(demo.apply(old,[replace(old,version=3)]),'courier')
        self.assertEqual(demo.apply(old,[replace(old,state='spent')]),'courier')

    def test_stale_target(self):
        self.assertEqual(demo.frame('stale',89)['draw'],'courier')
        self.assertEqual(demo.frame('stale',90)['draw'],'glass')
        self.assertEqual(demo.frame('recheck',90)['draw'],'courier')
        self.assertEqual(demo.frame('allowed',90)['draw'],'parcel')

    def test_path_invariant(self):
        for t in range(180):
            snapshots=[demo.frame(m,t) for m in demo.MODES]
            self.assertEqual(len({s['playerXZ'][0] for s in snapshots}),1)
            self.assertTrue(all(s['role']=='courier' and not s['markerVisible'] for s in snapshots))
        self.assertEqual(demo.frame('allowed',120)['playerXZ'],[0,0])
        self.assertTrue(demo.frame('allowed',150)['overlayRevealsDriver'])

    def test_invalid(self):
        for t in (-1,180,True,90.25):
            with self.assertRaises(ValueError):
                demo.frame('all',t)
        with self.assertRaises(ValueError):
            demo.frame('',0)


if __name__=='__main__':
    unittest.main()
