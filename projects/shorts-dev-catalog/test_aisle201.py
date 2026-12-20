"""CPU-only constraints for the original warehouse rig."""
import json
import unittest

import aisle201 as m


def xs(scene,t):
    return [a['xyz'][0] for a in m.frame(scene,t)['units']]


class Warehouse(unittest.TestCase):
    def test_matched_approaches_and_first_forbidden_step(self):
        self.assertLess(2*(m.HALF-m.RADIUS),2*m.RADIUS)
        for t in range(71):
            a,b=(m.frame(name,t) for name in ('ordinary','haul'))
            for u,v in zip(a['units'],b['units']):
                self.assertEqual((u['xyz'],u['kind'],u['cargo']),(v['xyz'],v['kind'],v['cargo']))
            self.assertTrue(a['testUnits'])
            self.assertFalse(b['testUnits'])
        self.assertEqual(m.frame('ordinary',69)['block'],'none')
        self.assertEqual(m.frame('ordinary',70)['gap'],0.)
        self.assertEqual(m.frame('ordinary',70)['block'],'unit')
        self.assertEqual(xs('ordinary',188),[-.35,.35])
        self.assertEqual(xs('haul',71),[-.325,.325])

    def test_overlap_duration_and_end_of_job(self):
        overlap=[t for t in range(189) if m.frame('haul',t)['overlapping']]
        self.assertEqual(overlap,list(range(71,98)))
        self.assertEqual(xs('haul',84),[0.,0.])
        self.assertEqual(m.frame('haul',98)['gap'],0.)
        self.assertEqual(xs('haul',168),[2.1,-2.1])
        self.assertFalse(m.frame('haul',167)['testUnits'])
        self.assertTrue(m.frame('haul',168)['testUnits'])
        self.assertEqual([u['order'] for u in m.frame('haul',168)['units']],['stand','stand'])

    def test_stop_is_not_instant_deletion_or_continued_travel(self):
        for t in range(84):
            self.assertEqual(m.frame('haul',t)['units'],m.frame('stop',t)['units'])
        self.assertTrue(m.frame('stop',84)['testUnits'])
        self.assertEqual(xs('stop',84),[0.,0.])
        self.assertEqual(xs('stop',85),[-.025,.025])
        self.assertEqual(xs('haul',85),[.025,-.025])
        for t in range(84,98):
            p=m.frame('stop',t)
            self.assertTrue(p['testUnits'] and p['recovering'] and p['overlapping'])
            self.assertEqual(p['targets'],[-.35,.35])
            self.assertGreater(m.frame('stop',t+1)['gap'],p['gap'])
        self.assertFalse(m.frame('stop',98)['recovering'])
        self.assertEqual(m.frame('stop',98)['gap'],0.)
        self.assertEqual(xs('stop',188),[-.35,.35])
        self.assertTrue(all(u['vx']==0 for u in m.frame('stop',98)['units']))

    def test_free_slot_search_is_bounded_by_real_obstacles(self):
        self.assertEqual(m.vacancies(0),(-14,14))
        self.assertEqual(m.vacancies(-20,wall=True),(-48,-20))
        self.assertEqual(m.vacancies(0,fixed=(-28,)),(0,28))
        self.assertEqual(m.vacancies(106),(78,106))
        self.assertRaises(ValueError,m.vacancies,0,True)
        self.assertRaises(ValueError,m.vacancies,0,False,(-28,28))
        self.assertFalse(m.clear(-40,40,True))
        self.assertFalse(m.clear(-40,40,False,(0,)))
        self.assertTrue(m.clear(-40,-28,False,(0,)))
        self.assertTrue(m.clear(-30,-20,True))
        self.assertFalse(m.clear(-30,-19,True))

    def test_resource_filter_applies_to_a_different_unit_type(self):
        self.assertTrue(m.ignores('worker','return'))
        self.assertTrue(m.ignores('worker','gather'))
        for order in ('move','stop','stand'):
            self.assertFalse(m.ignores('worker',order))
        self.assertFalse(m.ignores('guard','gather'))
        for case in ('queue','gather','return'):
            a,b=m.frame(case,56)['units']
            self.assertEqual((b['kind'],b['order'],b['ignoresUnits']),('guard','stand',False))
            self.assertEqual(a['ignoresUnits'],case!='queue')
            self.assertEqual(m.frame(case,56)['gap'],0.)
        self.assertEqual(xs('queue',188),[-.7,0.])
        self.assertEqual(xs('gather',84),xs('return',84))
        self.assertEqual(xs('gather',188),[2.1,0.])
        self.assertEqual(xs('return',188),[-2.1,0.])

    def test_walkthrough_command_edges_and_solid_wall(self):
        for t in range(56,76):
            self.assertEqual(m.frame('walkthrough',t)['block'],'unit')
        self.assertEqual(xs('walkthrough',76),[-.7,0.])
        self.assertEqual(xs('walkthrough',77),[-.675,0.])
        self.assertEqual(xs('walkthrough',104),[0.,0.])
        self.assertEqual(xs('walkthrough',132),[.7,0.])
        self.assertFalse(m.frame('walkthrough',131)['testUnits'])
        self.assertTrue(m.frame('walkthrough',132)['testUnits'])
        self.assertEqual(xs('walkthrough',188),[2.1,0.])
        self.assertEqual(m.frame('wall',63)['block'],'none')
        for t in range(64,189):
            f=m.frame('wall',t)
            self.assertEqual((f['block'],f['wall']),('wall',True))
            self.assertEqual(len(f['units']),1)
            self.assertTrue(f['units'][0]['ignoresUnits'])
            self.assertEqual(f['units'][0]['xyz'][0],-.5)

    def test_air_is_separate_and_kinematics_consistent(self):
        for scene in m.SCENES:
            for t in range(188):
                f=m.frame(scene,t)
                if scene=='air':
                    self.assertFalse(f['groundRuleApplied'])
                    self.assertEqual(f['coincident'],t>=84)
                    self.assertTrue(all(u['order']=='rally' and u['xyz'][1]==2.5 for u in f['units']))
                elif f['testUnits'] and not f['recovering']:
                    self.assertGreaterEqual(f['gap'],0.)
                for unit,x in zip(f['units'],xs(scene,t+1),strict=True):
                    self.assertAlmostEqual((x-unit['xyz'][0])*60,unit['vx'])
                    self.assertLessEqual(abs(unit['vx']),1.5)

    def test_invalid_inputs_and_independent_json(self):
        for bad in (-1,189,False,1.5,None):
            self.assertRaises(ValueError,m.frame,'ordinary',bad)
        self.assertRaises(ValueError,m.frame,'no gate',0)
        self.assertRaises(ValueError,m.ignores,'worker','air')
        self.assertRaises(ValueError,m.clear,0.,1)
        changed=m.frame('haul',12)
        changed['units'][0]['xyz'][0]=10
        self.assertEqual(xs('haul',12),[-1.8,1.8])
        r=m.report()
        self.assertEqual(r,json.loads(json.dumps(r,allow_nan=False)))
        self.assertEqual(r['haul']['ticks'],27)
        self.assertEqual(r['walkthrough']['aligned'],104)
        self.assertEqual(r['air']['together'],84)
        self.assertFalse(r['gameImplementationMeasured'])


if __name__=='__main__':
    unittest.main()
