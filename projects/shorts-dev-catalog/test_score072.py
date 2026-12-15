import math, unittest
from score072 import *

def end(i):return pose(i,TICKS[i])
def fields(row):
    props=row['things']
    return [props[j:j+9]for j in range(0,len(props),9)]

class CourierTests(unittest.TestCase):
    def test_order(self):
        self.assertEqual(len(TICKS),68)
        self.assertEqual(sorted(set(VIEWS.values())),list(range(1,15)))
        self.assertTrue(all(TICKS[k]>=30 for k in VIEWS))
        self.assertRaises(ValueError,pose,29,-1)
    def test_positions(self):
        for i,t in TICKS.items():
            for j in range(t+1):
                row=pose(i,j)
                self.assertEqual(len(row['things'])%9,0)
                self.assertEqual(len(row['lines'])%8,0)
                self.assertEqual(len(row['marks'])%2,0)
                for x,y,z,w,h,d,a,paint,form in fields(row):
                    self.assertTrue(min(w,h,d)>0)
                    self.assertTrue(0<=paint<=9 and 0<=form<=9)
                    pitch=radians(row['pitch'])
                    ix=540+row['scale']*x
                    iy=462-row['scale']*((y+h/2-row['focus'])*cos(pitch)+z*sin(pitch))
                    self.assertTrue(83<=ix<=997 and 82<=iy<=858,(i,j,form,ix,iy))
    def test_peak(self):
        self.assertEqual(end(6)['stats'][1],2)
        self.assertEqual(end(8)['stats'][:2],[0,0])
        self.assertTrue(any(u[-1]==FLAG for u in fields(end(3))))
        self.assertEqual(end(12)['step'],7)
    def test_streams(self):
        self.assertEqual(end(18)['stats'],[-1,20,1])
        self.assertEqual(end(20)['stats'],[20,9,0])
        self.assertEqual(end(25)['stats'],[54,20,1])
        self.assertEqual(PATHS[0],PATHS[-1])
    def test_routes(self):
        self.assertEqual(end(31)['stats'][1],1)
        self.assertEqual(end(32)['stats'][1],2)
        self.assertEqual(end(32)['flags'],1)
        self.assertEqual([(round(n[0],2),round(n[2],2)) for n in fields(end(31)) if n[-2]==CORAL],[(-1.37,-.82),(-1.37,.01)])
    def test_draw(self):
        self.assertEqual(end(39)['stats'],[10,3])
        self.assertEqual(end(41)['stats'],[11,6,2,1])
        self.assertEqual(end(42)['stats'][:2],[10000,2719])
        self.assertEqual(sum(x[-2]==GOLD for x in fields(end(37))),1)
    def test_cargo(self):
        self.assertEqual([end(i)['step'] for i in [49,50,51,53,54,55,56]],[4,8,6,10,11,12,12])
        self.assertEqual(sum(r[-2]==GREEN for r in fields(end(56))),2)
    def test_cycle(self):
        self.assertEqual(end(57)['stats'],[1,1,0])
        self.assertEqual(end(59)['stats'],[1,1,1])
        self.assertEqual(end(64)['stats'],[1,1,3])
        self.assertEqual(end(66)['stats'],[1,0,1])
    def test_cohorts(self):
        self.assertEqual(end(70)['marks'][1::2],[74,26])
        self.assertEqual(end(74)['marks'][1::2],[20,20,80,80])
    def test_second_run(self):
        self.assertEqual(end(77)['stats'],[0,0,0])
        self.assertEqual(end(78)['stats'],[0,0,1])
        self.assertGreater(end(80)['stats'][0],0)
if __name__=='__main__':unittest.main()
