import unittest,math
import score075 as s

def end(i):
    return s.pose(i,s.TICKS[i])['stats']

class Layout(unittest.TestCase):
    def test_keeps_robot_and_cargo_on_screen(self):
        for i,length in s.TICKS.items():
            for k in range(length+1):
                q=s.pose(i,k)
                self.assertEqual(len(q['things'])%9,0)
                self.assertEqual(len(q['lines'])%8,0)
                self.assertGreaterEqual(len(q['marks']),3)
                pitch=math.radians(q['pitch'])
                yaw=math.radians(q['yaw'])
                for n in range(0,len(q['marks']),3):
                    x,y,z=q['marks'][n:n+3]
                    px=540+q['scale']*(x*math.cos(yaw)-z*math.sin(yaw))
                    py=462-q['scale']*((y-q['focus'])*math.cos(pitch)+(z*math.cos(yaw)+x*math.sin(yaw))*math.sin(pitch))
                    self.assertTrue(15<px<1065 and 102<py<834,(i,k,px,py))

    def test_three_ways_in(self):
        self.assertEqual(end(49),s.TOTALS)
        self.assertEqual(end(43),[2,1,0])
        self.assertEqual(end(45),[2,7,0])
        self.assertEqual(end(48),[5,7,0])
        self.assertEqual(end(49),[5,7,9])

    def test_scored_attempts(self):
        self.assertEqual([end(i)[0]for i in (77,78,79)],[2,3,12])
        self.assertEqual(end(92),[s.EXAMPLE['lower']['final']])
        self.assertEqual(end(79),[s.EXAMPLE['detour']['final']])
        self.assertEqual(s.SEARCH[2][:3],(['front_open'],3,2))

    def test_controlled_comparison(self):
        a,b=end(71),end(89)
        self.assertEqual(a[5],b[5])
        self.assertEqual(a[:2],b[:2])
        self.assertGreater(a[2],a[5])
        self.assertLess(b[2],b[5])
        self.assertGreater(end(93)[2],end(93)[5])

    def test_preconditions(self):
        for i in [15,18,26,34,51,75,90,94,97]:
            for k in range(s.TICKS[i]+1):
                x,z,top,_,front,side,_=s.pose(i,k)['stats']
                if s.bay.crosses('front',(x,z)):
                    self.assertEqual(front,1.)
                if s.bay.crosses('side',(x,z)):
                    self.assertGreaterEqual(side,top)

    def test_box_reaches_same_platform(self):
        for i in (13,15,19,34,51,76,90):
            x,z,top,cz,*_=end(i)
            self.assertEqual((x,z),s.DOCK)
            self.assertEqual((x,cz),s.TRAY)
            self.assertEqual(top,.82)

    def test_complete_pilot(self):
        samples=list(s.testposes())
        self.assertEqual(len(samples),629)
        self.assertEqual(set(s.VIEWS),{p['id']for p in samples})
        for i,t in s.TICKS.items():
            self.assertIn((i,t),[(r['id'],r['tick'])for r in samples])
        for i in (1,28,69,83,100):
            with self.assertRaises(ValueError):s.pose(i,0)
