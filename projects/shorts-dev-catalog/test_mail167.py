from itertools import combinations
import json
import unittest

import mail167 as m


class TestPost(unittest.TestCase):
    def test_detour_and_schedule(self):
        r=m.report()['trials']
        self.assertEqual((m.DUE-m.START)/m.FPS,4)
        self.assertEqual(r['detour']['initialPath'],r['wait']['initialPath'])
        self.assertNotIn(7,r['detour']['walked'])
        for case,steps,arrival in (('clear',4,150),('detour',6,210),('wait',4,300),('move',4,270)):
            v=r[case]
            self.assertEqual((v['steps'],v['arrived']),(steps,arrival))
            self.assertEqual(v['onTime'],arrival<=270)
            self.assertIsNone(m.frame(case,arrival-1)['arrived'])
            self.assertEqual(m.frame(case,arrival)['action'],'delivered')
            for a,b in zip(v['walked'],v['walked'][1:]):
                self.assertEqual(abs(a%5-b%5)+abs(a//5-b//5),1)
        self.assertEqual(m.frame('wait',330)['lateTicks'],30)

    def test_wait_for_owner(self):
        self.assertEqual(m.report()['trials']['wait']['waitTicks'],150)
        for t in range(60,210):
            f=m.frame('wait',t)
            self.assertEqual(f['personCm'],m.position(6))
            self.assertEqual(f['action'],'wait' if t<180 else 'owner')
            self.assertEqual(f['cells'],[7])
        self.assertEqual(m.frame('wait',210)['cells'],[2])
        self.assertEqual(m.frame('wait',210)['target'],7)

    def test_wall_and_no_spare_are_different(self):
        r=m.report()['trials']
        self.assertEqual(m.frame('wall',0)['cells'],m.frame('move',0)['cells'])
        for case,reason,reachable in (('wall','noRoute',[0,5]),('full','noSpare',[5])):
            self.assertEqual(r[case]['reason'],reason)
            self.assertEqual(r[case]['initialPath'],[])
            self.assertEqual(r[case]['reachable'],reachable)
            self.assertIsNone(r[case]['arrived'])
            self.assertEqual(m.frame(case,330)['cells'],m.frame(case,0)['cells'])
        self.assertEqual(r['wall']['startFree'],[0])
        self.assertEqual(r['full']['startFree'],[])

    def test_single_spare_reused(self):
        moves=m.report()['trials']['move']['moves']
        self.assertEqual([a['source'] for a in moves],[6,7,8,9])
        self.assertEqual([a['target'] for a in moves],[0,5,6,7])
        for i,t in enumerate((30,90,150,210)):
            a=m.frame('move',t)
            self.assertEqual(a['action'],'lift')
            self.assertEqual(a['free'],[a['target']])
            self.assertEqual(a['cells'][a['box']],a['person']+1)
            self.assertEqual(a['cells'],m.frame('move',t+29)['cells'])
            b=m.frame('move',t+30)
            self.assertEqual(b['action'],'walk')
            self.assertEqual(b['cells'][a['box']],a['target'])
            self.assertEqual(b['free'],[a['person']+1])
            self.assertEqual(m.frame('move',t+60)['free'],[a['person']])
        self.assertEqual(m.frame('move',270)['free'],[8])

    def test_clearance_and_trajectory(self):
        # The second crate crosses directly over the courier.
        f=m.frame('move',105)
        self.assertEqual(f['boxesCm'][f['box']],[100,180,100])
        self.assertEqual(f['personCm'],[100,0,100])
        self.assertEqual(m.report()['clearanceCm'],45)
        for case in m.CASES:
            old=None
            count=len(m.frame(case,0)['cells'])
            for tick in range(m.END+1):
                g=m.frame(case,tick)
                cells=g['cells']+[g['person']]+g['free']
                self.assertEqual(sorted(cells),list(range(15)))
                self.assertEqual(len(g['boxesCm']),count)
                p=g['personCm']
                for x,y,z in g['boxesCm']:
                    self.assertTrue(y>=135 or abs(x-p[0])>=60 or abs(z-p[2])>=60)
                    self.assertTrue(0<=x<=400 and 0<=y<=180 and 0<=z<=200)
                for a,b in combinations(g['boxesCm'],2):
                    self.assertTrue(any(abs(x-y)>=70 for x,y in zip(a,b)))
                now=[p,*g['boxesCm']]
                if old:
                    # At most one body moves. Every sub-step stays on one
                    # axis except horizontal travel at full grabber height.
                    self.assertLessEqual(sum(a!=b for a,b in zip(old,now)),1)
                    for a,b in zip(old,now):
                        self.assertTrue(all(abs(x-y)<=30 for x,y in zip(a,b)))
                        if a[1]!=b[1]:
                            self.assertEqual(a[::2],b[::2])
                        if a!=old[0] and a[::2]!=b[::2]:
                            self.assertEqual(a[1],180)
                old=now

    def test_json_and_copy(self):
        r=m.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
        f=m.frame('move',105)
        f['cells'].clear()
        f['boxesCm'][0][0]=999
        self.assertEqual(len(m.frame('move',105)['cells']),13)
        self.assertNotEqual(m.frame('move',105)['boxesCm'][0][0],999)
        for args in (('unknown',0),('move',-1),('full',331),('wall',1.),('wait',True)):
            self.assertRaises(ValueError,m.frame,*args)


if __name__=='__main__':
    unittest.main()
