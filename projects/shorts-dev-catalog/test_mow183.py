"""Independent stamp and world-space lookup checks for the toy lawn."""
import json
import math
import unittest

import mow183 as m


class TestMask(unittest.TestCase):
    def test_anchor_and_orientation(self):
        self.assertEqual(m.texel(0,0),(0,0))
        self.assertEqual(m.texel(255.99,191.99),(63,47))
        self.assertEqual(m.texel(3.99,4),(0,1))
        for p in [(-.01,0),(256,0),(40,192),(4,-1)]:
            self.assertRaises(ValueError,m.texel,*p)
        f=m.frame('grass',30)
        self.assertEqual(f['mask'][14*64+6],255)
        self.assertEqual(f['mask'][(47-14)*64+6],0)
        self.assertEqual(len(m.ROOTS),192)
        self.assertTrue(all(x%4==z%4==2 for x,z in m.ROOTS))

    def test_sampling_uses_the_root(self):
        grass=m.frame('grass',126)
        mask=grass['mask']
        self.assertEqual(m.grass_cm(mask,90,74),8)
        self.assertEqual(m.grass_cm(mask,90,86),36)
        self.assertEqual(grass['heightsCm'][m.ROOTS.index((90,74))],8)
        self.assertEqual(m.grass_cm(mask,90,90),36)
        # A new root can read an old trace without registering another plant.
        self.assertEqual(m.grass_cm(mask,91,75),8)

    def test_first_and_last_brush_edges(self):
        self.assertEqual(m.stamp('grass',29),None)
        self.assertEqual(m.stamp('grass',30),[26,58])
        self.assertEqual(m.stamp('grass',126),[218,58])
        self.assertEqual(m.stamp('grass',127),None)
        self.assertEqual(m.stamp('grass',188),[218,122])
        self.assertEqual(m.stamp('grass',284),[26,122])
        self.assertEqual(m.stamp('grass',285),None)
        for t,expected in [(52,36),(53,8),(71,8),(72,36)]:
            self.assertEqual(m.frame('clear',t)['probeCm'][0],expected)
        self.assertEqual(m.frame('grass',72)['probeCm'][0],8)
        self.assertEqual(m.frame('grass',242)['probeCm'][2],36)
        self.assertEqual(m.frame('grass',243)['probeCm'][2],8)

    def test_union_instead_of_repainting(self):
        self.assertFalse(any(m.frame('grass',29)['mask']))
        first=m.frame('grass',126)
        self.assertEqual((first['lit'],first['short']),(501,41))
        self.assertEqual(m.frame('grass',187)['mask'],first['mask'])
        self.assertEqual(m.frame('clear',187)['lit'],0)
        end=m.frame('grass',m.END)
        self.assertEqual((end['lit'],end['short']),(1002,82))
        self.assertEqual(end['probeCm'],[8,36,8])
        self.assertEqual(end['mask'],m.frame('grass',284)['mask'])
        self.assertEqual(m.frame('clear',m.END)['short'],0)
        # The swept disks form two disjoint capsules. Check every texel
        # independently of the incremental integer-paint implementation.
        for j in range(m.H):
            for i in range(m.W):
                x,z=4*i+2,4*j+2
                d=math.hypot(x-min(218,max(26,x)),min(abs(z-58),abs(z-122)))
                self.assertEqual(end['mask'][64*j+i],255 if d<=18 else 0)

    def test_robot_motion_and_field_lifetime(self):
        old=m.frame('grass',0)
        for t in range(1,m.END+1):
            f=m.frame('grass',t)
            self.assertLessEqual(math.dist(old['robotCm'],f['robotCm']),2)
            if f['stampCm']:
                self.assertEqual(f['robotCm'][::2],f['stampCm'])
            else:
                self.assertEqual(f['mask'],old['mask'])
            self.assertTrue(all(a<=b for a,b in zip(old['mask'],f['mask'])))
            self.assertEqual(f['short'],f['heightsCm'].count(8))
            old=f
        self.assertEqual(m.frame('snow',0)['lit'],0)

    def test_sole_marks_only_on_plant(self):
        prev=m.frame('snow',0)
        landed=0
        for t in range(1,m.END+1):
            f=m.frame('snow',t)
            if t in (30,60,90,120,150,180):
                foot=f['bootsCm'][landed%2]
                self.assertEqual(foot[1],0)
                self.assertEqual(foot[::2],f['stampCm'])
                landed+=1
            else:
                self.assertIsNone(f['stampCm'])
                self.assertEqual(f['mask'],prev['mask'])
            self.assertEqual(f['prints'],landed)
            self.assertEqual(f['lit'],47*landed)
            self.assertTrue(all(b[1]>=0 for b in f['bootsCm']))
            prev=f
        self.assertEqual(prev['histogram'],[2790,120,108,54])
        self.assertTrue(all(b[1]>0 for b in prev['bootsCm']))
        self.assertEqual(prev['mask'],m.frame('snow',180)['mask'])

    def test_snow_brightness_and_max_blending(self):
        for t in [30,87,180,m.END]:
            f=m.frame('snow',t)
            self.assertEqual([m.sample(f['mask'],*p) for p in m.SNOW_PROBES],[255,170,85,0])
            self.assertEqual(f['probeCm'],[9,6,3,0])
        mask=bytearray(m.W*m.H)
        m._paint(mask,54,118,True)
        before=mask[:]
        m._paint(mask,54,118,True)
        self.assertEqual(mask,before)
        m._paint(mask,34,118,True)
        self.assertEqual(m.footprint(8,0),170)
        self.assertEqual(m.sample(mask,42,118),255)

    def test_json_round_trip_and_private_copies(self):
        r=m.report()
        self.assertEqual(json.loads(json.dumps(r)),r)
        f=m.frame('grass',126)
        self.assertEqual(json.loads(json.dumps(f)),f)
        f['mask'][0]=255
        self.assertEqual(m.frame('grass',126)['mask'][0],0)
        self.assertEqual(m.report(),r)
        for args in [('snow',-1),('clear',True),('clear',1.),('other',1),('grass',331)]:
            self.assertRaises(ValueError,m.frame,*args)


if __name__=='__main__':
    unittest.main()
