from unittest import TestCase
from jump040 import F, jump, roll, landing, EDGE

class JumpExample(TestCase):
    def test_only_ground_braking_changes(self):
        glide,brake=roll(False),roll(True)
        self.assertEqual(glide[0],brake[0])
        self.assertEqual((glide[-1],brake[-1]),((F(39,20),0),(F(7,10),0)))
        self.assertTrue(all(v>0 for track in (glide,brake) for x,v in track[:-1]))

    def test_launch_speed_keeps_vertical_path(self):
        short,long=jump(4),jump(6)
        self.assertEqual([s[1::2] for s in short],[s[1::2] for s in long])
        self.assertEqual((landing(short[-1][0]),landing(long[-1][0])),('short','long'))
        self.assertEqual(len(short)-1,47)

    def test_release_changes_ascent_only(self):
        full,low=jump(6),jump(6,release=5)
        self.assertEqual(full[:6],low[:6])
        self.assertEqual([s[0] for s in low],[s[0] for s in full[:len(low)]])
        self.assertEqual(max(s[1] for s in low),F(2,3))
        self.assertEqual(max(s[1] for s in full),F(23,15))
        self.assertEqual(jump(6,release=32),full)

    def test_air_brake_keeps_height(self):
        normal,adjusted=jump(6),jump(6,brake=26)
        self.assertEqual(normal[:27],adjusted[:27])
        self.assertEqual([s[1] for s in normal],[s[1] for s in adjusted])
        self.assertEqual(adjusted[-1][0],F(393,100))
        self.assertEqual(landing(adjusted[-1][0]),'on')

    def test_both_edges_and_one_millimetre(self):
        l,r=EDGE
        self.assertEqual([landing(x) for x in (l-F(1,1000),l,r,r+F(1,1000))],['short','on','on','long'])
