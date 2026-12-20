"""CPU checks for the four-call island demo, including the entire finite seed range."""
import json
import unittest

import seed185 as m


class SeedIslands(unittest.TestCase):
    def test_integer_feedback(self):
        calls=m.frame('shared',120)['calls']
        self.assertEqual([c['digits'] for c in calls],['74','71','08','85','02','59','56','93'])
        self.assertEqual([c['raw'] for c in calls[:4]],[374,1571,1508,185])
        self.assertEqual([c['before'] for c in calls],[17,74,71,8,85,2,59,56])
        states=set()
        x=17
        for _ in range(100):
            states.add(x)
            x=m.draw(x)
        self.assertEqual((len(states),x),(100,17))

    def test_clock_and_no_future_placement(self):
        for case in m.CASES:
            last=m.frame(case,120)
            for t in range(121):
                f=m.frame(case,t)
                self.assertEqual(f['calls'],last['calls'][:t//15])
                for j,name in enumerate(f['order']):
                    a=f['islands'][name]
                    n=min(4,max(0,t//15-4*j))
                    self.assertEqual(len(a['draws']),n)
                    self.assertEqual(bool(a['cells']),n>=1)
                    self.assertEqual(a['peak'] is not None,n>=2)
                    if n==1:
                        self.assertEqual({h for _,_,h in a['cells']},{1})
                    self.assertEqual(a['tree'] is not None,'tree' in a['uses'])
                    self.assertEqual(a['enemy'] is not None,'enemy' in a['uses'])
        self.assertIsNone(m.frame('shared',59)['islands']['B']['seed'])
        self.assertEqual(m.frame('shared',60)['islands']['B']['seed'],85)

    def test_all_choices_are_on_dry_unique_cells(self):
        for seed in range(100):
            for case in m.CASES:
                for a in m.frame(case,120,seed)['islands'].values():
                    ground={(x,z):h for x,z,h in a['cells']}
                    self.assertEqual(len(ground),24)
                    self.assertEqual(len(set(map(tuple,a['slots']))),10)
                    self.assertTrue(all(tuple(site) in ground for site in a['slots']))
                    self.assertTrue(all(-3<=x<=3 and -3<=z<=3 for x,z in ground))
                    self.assertEqual([list(k) for k,v in ground.items() if v==3],[a['peak']])
                    for k in ('tree','enemy'):
                        actor=a[k]
                        x,z=a['slots'][actor['slot']]
                        self.assertEqual((actor['x'],actor['z'],actor['level']),(x,z,ground[x,z]))
                    self.assertNotEqual(a['tree']['slot'],a['enemy']['slot'])
        a=m.frame('shared',120,18)['islands']['A']
        self.assertEqual([a[k]['proposed'] for k in ('tree','enemy')],[6,6])
        self.assertEqual(a['enemy']['slot'],7)

    def test_two_independent_permutations(self):
        base,reverse,swap=[m.frame(k,120) for k in ('shared','reverse','swap')]
        for k in (reverse,swap):
            self.assertEqual([c['value'] for c in base['calls']],[c['value'] for c in k['calls']])
        for key,other in (('A','B'),('B','A')):
            a=base['islands'][key]
            b=reverse['islands'][key]
            c=swap['islands'][key]
            self.assertEqual(a['coord'],b['coord'])
            self.assertEqual(a['cells'],reverse['islands'][other]['cells'])
            self.assertEqual(m.compare(a,b),dict(terrain=16,tree=True,enemy=True))
            self.assertEqual(m.compare(a,c),dict(terrain=0,tree=True,enemy=True))
            self.assertEqual((a['tree'],a['enemy']),(c['enemy'],c['tree']))

    def test_split_is_order_invariant_but_not_collision_free(self):
        self.assertEqual([m.local_seed(17,x,0) for x in (0,1)],[17,54])
        self.assertEqual(m.local_seed(17,0,0),m.local_seed(17,100,0))
        for seed in range(100):
            a,b=[m.frame(k,120,seed) for k in ('split','split_reverse')]
            self.assertEqual(a['islands'],b['islands'])
            self.assertNotEqual(a['order'],b['order'])
            self.assertEqual(a['islands']['A'],m.frame('shared',120,seed)['islands']['A'])
        self.assertEqual(m.frame('split',120)['islands']['B']['draws'],[51,88,65,82])

    def test_stable_json_and_invalid_inputs(self):
        for data in [m.report()]+[m.frame(k,t) for k in m.CASES for t in (0,35,60,120)]:
            self.assertEqual(data,json.loads(json.dumps(data,allow_nan=False)))
        for x in (-1,100,3.14,True,None):
            with self.assertRaises(ValueError):
                m.draw(x)
        for case,tick in (('unknown',0),('split',False),('split',-1),('shared',15.5),('shared',121)):
            with self.assertRaises(ValueError):
                m.frame(case,tick)
        for x,z in ((.5,0),(0,True)):
            with self.assertRaises(ValueError):
                m.local_seed(17,x,z)


if __name__=='__main__':
    unittest.main()
