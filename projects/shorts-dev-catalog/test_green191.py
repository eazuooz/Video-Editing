"""CPU checks for the independent greenhouse experiment."""
import json
import unittest

import green191 as g


def events(name):
    return [(t,e) for t in range(g.END+1) for e in g.frame(name,t)['events']]


class Greenhouse(unittest.TestCase):
    def test_inert_contact(self):
        self.assertEqual((g.fall(12),g.fall(30)),(196,1225))
        self.assertEqual(events('contact'),[(12,'contact')])
        for t in range(g.END+1):
            a=g.frame('contact',t)
            self.assertEqual(a['seated'],t>=12)
            self.assertEqual(a['top']-a['bottom'],100)
            self.assertEqual(a['top'],max(0,round(196-4900*(t/60)**2)))
            self.assertFalse(a['wet'] or a['lit'] or a['hot'])
            self.assertEqual(a['source'],'ice')
            for case in g.CASES:
                self.assertEqual(g.frame(case,t)['bottom'],a['bottom'])

    def test_heat_arrival_melt_and_return(self):
        self.assertEqual(events('chain'),[(12,'contact'),(24,'light'),(36,'rise'),(65,'melt'),
                                           (95,'land'),(95,'quench')])
        for t in range(g.END+1):
            f=g.frame('chain',t)
            self.assertEqual(f['pulse'],t==24)
            self.assertEqual(f['lit'],24<=t<95)
            self.assertEqual(f['hot'],36<=t<=106)
            self.assertEqual(f['wet'],t>=95)
            self.assertEqual(f['dose'],max(0,min(30,t-35)))
            self.assertEqual(f['source']=='ice',t<65)
            if 25<=t<=106:
                self.assertTrue(0<=f['low']<f['high']<=g.TANK)
                self.assertEqual(f['high']==g.TANK,t>=36)
                self.assertEqual(f['low']==0,t<=95)
            else:
                self.assertIsNone(f['low'])
                self.assertIsNone(f['high'])
            if 65<=t<95:
                self.assertEqual(f['drop'],g.TANK-g.fall(t-65))
                self.assertGreater(f['drop'],f['top'])
            else:
                self.assertIsNone(f['drop'])

    def test_material_wetness_and_missing_ice(self):
        for case in ('metal','wet'):
            self.assertEqual(events(case),[(12,'contact'),(24,'blocked')])
            end=g.frame(case,g.END)
            self.assertEqual(end['wet'],case=='wet')
            self.assertFalse(end['lit'])
            self.assertEqual(end['dose'],0)
        self.assertTrue(g.frame('empty',g.END)['lit'])
        self.assertEqual(events('empty'),[(12,'contact'),(24,'light'),(36,'rise')])
        self.assertEqual(events('metal_lamp'),[(12,'contact'),(24,'blocked'),(36,'lamp'),
                                                (65,'melt'),(95,'land')])
        self.assertTrue(g.frame('metal_lamp',g.END)['wet'])

    def test_equivalent_water_paths(self):
        for t in range(g.END+1):
            a,b,c=[g.frame(case,t) for case in ('chain','manual','lamp')]
            for k in ('wet','drop','lit','high','low','pulse'):
                self.assertEqual(a[k],b[k])
            for k in ('wet','drop','source','dose'):
                self.assertEqual(a[k],c[k])
            self.assertFalse(c['lit'])
        self.assertIn((65,'pour'),events('manual'))
        self.assertNotIn((65,'melt'),events('manual'))

    def test_one_tick_short_and_simultaneous_heating(self):
        self.assertEqual(events('short'),[(12,'contact'),(36,'lamp')])
        self.assertEqual(g.frame('short',150)['source'],'ice')
        self.assertEqual(g.frame('short',150)['dose'],29)
        both=g._run(g.Setup(lampTicks=30))
        for t in range(g.END+1):
            self.assertEqual(both[t]['dose'],g.frame('chain',t)['dose'])
            self.assertEqual(both[t]['drop'],g.frame('chain',t)['drop'])

    def test_simultaneous_rule(self):
        self.assertEqual(g.frame('early',94)['events'],['light'])
        self.assertEqual(g.frame('early',95)['events'],['land','quench'])
        self.assertEqual(g.frame('together',95)['events'],['land','blocked'])
        self.assertEqual(g.frame('early',106)['events'],['rise'])
        self.assertFalse(g.frame('together',106)['hot'])
        self.assertEqual(g.frame('early',106)['dose'],30)

    def test_conservation_events_and_roundtrip(self):
        report=g.report()
        self.assertEqual(report,json.loads(json.dumps(report,allow_nan=False)))
        for name,setup in g.CASES.items():
            count=int(setup.wet)+int(setup.source!='empty')
            self.assertEqual(report['outcomes'][name]['at'],
                             {e:t for t,e in events(name) if e!='contact'})
            for t in range(g.END+1):
                f=g.frame(name,t)
                self.assertEqual(count,int(f['wet'])+int(f['source']!='empty')+int(f['drop'] is not None))
                self.assertFalse(f['lit'] and f['wet'])
                self.assertEqual(f,json.loads(json.dumps(f,allow_nan=False)))

    def test_isolated_samples_and_bad_inputs(self):
        a=g.frame('chain',65)
        a['events'].clear()
        a['drop']=None
        self.assertEqual(g.frame('chain',65)['events'],['melt'])
        self.assertEqual(g.frame('chain',65)['drop'],1225)
        for case,t in [('absent',5),([],1),('chain',-1),('manual',False),('contact',1.5),('lamp',151)]:
            with self.assertRaises(ValueError):
                g.frame(case,t)
        for t in (True,2.5,-1):
            with self.assertRaises(ValueError):
                g.fall(t)


if __name__=='__main__':
    unittest.main()
