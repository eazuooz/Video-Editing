"""Deterministic replay, boundary and independent failure tests."""
import json
import unittest

import lap199 as lap


class ToyTrack(unittest.TestCase):
    def test_saved_record_and_views(self):
        header=json.loads(lap.tape())
        self.assertEqual(set(header),{'rules','hz','start','events'})
        self.assertEqual(header['rules'],lap.RULES)
        self.assertEqual(header['start'],[0,0,0])
        self.assertEqual(len(header['events']),6)
        self.assertEqual(lap.report()['matchingStates'],211)
        for t in range(lap.END+1):
            start=lap.frame('original',t)
            replay=lap.frame('replay',t)
            self.assertEqual(start,replay)
            self.assertEqual(lap.project(replay,'top'),[start['x']/1000,start['z']/1000])
            u,v=lap.project(replay,'stand')
            self.assertAlmostEqual(.6*u-.8*v/.6,start['x']/1000)
            self.assertAlmostEqual(.8*u+.6*v/.6,start['z']/1000)
            self.assertEqual(start,replay)

    def test_edges_apply_before_motion(self):
        self.assertEqual(lap.frame('original',29)['held'],[])
        self.assertEqual(lap.frame('original',30)['events'],['L+'])
        self.assertEqual(lap.frame('original',30)['x'],0)
        self.assertEqual(lap.frame('original',31)['x'],-2)
        self.assertEqual(lap.frame('original',60)['x'],-510)
        self.assertEqual(lap.frame('original',60)['events'],['L-'])
        self.assertEqual(lap.frame('original',75)['x'],-600)
        self.assertEqual(lap.frame('original',105)['held'],[])
        self.assertEqual(lap.frame('original',114)['x'],0)

    def test_one_millimetre_is_a_boundary_case(self):
        for t in range(121):
            a,b=[lap.frame(k,t) for k in ('original','offset')]
            self.assertEqual(a['x']-b['x'],1)
            self.assertEqual((a['events'],a['z'],a['vx']),(b['events'],b['z'],b['vx']))
        self.assertEqual(lap.route(0),'right')
        self.assertEqual(lap.route(-1),'left')
        self.assertEqual(lap.route(1),lap.route(0))
        self.assertEqual(lap.route(-10),lap.route(-11))
        self.assertEqual(lap.frame('original',210)['x']-lap.frame('offset',210)['x'],2400)

    def test_reverse_only_the_two_press_edges(self):
        self.assertEqual(lap.frame('original',75)['events'],['L+','R+'])
        self.assertEqual(lap.frame('reverse',75)['events'],['R+','L+'])
        self.assertEqual(lap.frame('original',75)['steer'],1)
        self.assertEqual(lap.frame('reverse',75)['steer'],-1)
        self.assertEqual(lap.frame('original',76)['x'],-598)
        self.assertEqual(lap.frame('reverse',76)['x'],-602)
        self.assertEqual(lap.report()['trials']['reverse']['firstMotionDifference'],76)
        self.assertEqual(lap.frame('reverse',120)['gateX'],-1200)

    def test_wrong_tick_is_not_just_skipping_pictures(self):
        for t in range(0,lap.END+1,2):
            a,b=[lap.frame(k,t) for k in ('replay','slow')]
            self.assertEqual(a['z'],b['z'])
            self.assertEqual(a['step'],2*b['step'])
            if t<lap.END:
                held=lap.frame('slow',t+1)
                self.assertEqual(held,dict(b,tick=t+1))
        self.assertEqual(lap.frame('slow',60)['events'],['L+'])
        self.assertEqual(lap.frame('slow',120)['gateX'],-1120)
        self.assertEqual(lap.report()['trials']['slow']['firstSharedLateral'],32)
        self.assertEqual(lap.frame('replay',120)['lane'],'right')

    def test_gates_and_units(self):
        for k in lap.CASES:
            for t in range(lap.END+1):
                f=lap.frame(k,t)
                self.assertTrue(all(type(f[s])==int for s in ('x','z','vx','steer')))
                self.assertLessEqual(abs(f['vx']),lap.MAX_SIDE)
                self.assertEqual(f['vx']%f['hz'],0)
                self.assertLessEqual(abs(f['x']),lap.RAIL)
                self.assertEqual(f['z']>=lap.GATE,t>=120)
                self.assertEqual(f['gateX'] is None,t<120)
                if t>=120:
                    self.assertEqual(f['lane'],'right' if k in ('original','replay') else 'left')
            self.assertEqual(lap.frame(k,210)['z'],10500)

    def test_rounding_example_is_separate(self):
        r=lap.rounding()
        self.assertEqual(r['float32'],[0.,-2**-27])
        self.assertEqual(r['sensor'],['right','left'])
        self.assertEqual(r['integerMM'],[0,0])
        self.assertEqual(lap.report()['record'],json.loads(lap.tape()))

    def test_inputs_and_json_isolation(self):
        report=lap.report()
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        data=lap.frame('replay',75)
        data['events'].clear()
        data['held'].reverse()
        self.assertEqual(lap.frame('replay',75)['events'],['L+','R+'])
        self.assertEqual(lap.frame('replay',75)['held'],['L','R'])
        for k,t in [('lost',0),('reverse',-1),('slow',211),('replay',False),('offset',1.1),([],1)]:
            with self.assertRaises(ValueError):
                lap.frame(k,t)
        with self.assertRaises(ValueError):
            lap.project(data,'other')
        with self.assertRaises(ValueError):
            lap._run(lap.START,59,lap.EDGES)


if __name__=='__main__':
    unittest.main()
