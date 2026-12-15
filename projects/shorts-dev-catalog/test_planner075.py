import unittest
from itertools import product
from planner075 import *

def forward(initial,actions,goal):
    serial=count()
    queue=[(0,next(serial),initial)]
    seen=set()
    while queue:
        price,_,state=heappop(queue)
        if state in seen:
            continue
        seen.add(state)
        if goal<=state:
            return price
        for act in actions:
            if act.needs<=state:
                heappush(queue,(price+act.cost,next(serial),act.apply(state)))
    return inf

class DeliveryTests(unittest.TestCase):
    def test_all_sensor_combinations(self):
        flags=['front_ok','switch_ok','rear_ok','lift_ok','side_fits','shutter_up','front_open','loaded']
        for selectors in product((False,True),repeat=len(flags)):
            s=facts('outside') | frozenset(k for k,on in zip(flags,selectors) if on)
            for table in (ACTIONS,EXPANDED):
                steps,value,_=plan(s,table)
                self.assertEqual(value,forward(s,table,GOAL))
                if steps is not None:
                    result=s
                    for step in steps:
                        result=step.apply(result)
                    self.assertTrue(GOAL<=result)
                    self.assertEqual(sum(a.cost for a in steps),value)

    def test_choose_complete_route(self):
        steps,cost,trace=plan(START)
        self.assertEqual([s.name for s in steps],['open_front','enter_front','drop'])
        self.assertEqual(cost,5)
        self.assertEqual(min(a.cost for a in ACTIONS if a.needs<=START),1)
        self.assertEqual(trace[-1][:3],([],5,0))

    def test_closed_front(self):
        history=deliver(Warehouse(shutter=180))
        self.assertEqual([r['forecast'] for r in history],[5,7])
        self.assertEqual(history[-1]['steps'],['press','enter_side','drop'])
        self.assertEqual(history[-1]['actions'][-1]['spent'],9)

    def test_new_beliefs(self):
        records=deliver()
        self.assertEqual([r['forecast'] for r in records],[5,7,9])
        self.assertEqual([r['actions'][0]['event'] for r in records],['locked','low_opening','ok'])
        self.assertEqual(records[-1]['steps'],['rear','drop'])
        self.assertEqual(records[-1]['actions'][-1]['spent'],12)
        self.assertNotIn('side_fits',records[-1]['state'])
        self.assertIn('shutter_up',records[-1]['state'])

    def test_new_actuator(self):
        records=deliver(actions=EXPANDED)
        self.assertEqual(records[-1]['steps'],['lower','enter_side','drop'])
        self.assertEqual(records[-1]['forecast'],7)
        self.assertEqual(records[-1]['actions'][-1]['spent'],10)
        self.assertEqual(records[2]['state'],deliver()[2]['state'])
        self.assertEqual([a.name for a in ACTIONS],[a.name for a in EXPANDED[:-1]])

    def test_fit_boundary(self):
        for height,count_plans in [(160,2),(159,3),(100,3),(99,4)]:
            records=deliver(Warehouse(shutter=height),actions=EXPANDED)
            self.assertEqual(len(records),count_plans)
        self.assertEqual(records[-1]['steps'],['rear','drop'])

    def test_other_conditions(self):
        self.assertEqual(len(deliver(Warehouse(unlocked=True))),1)
        self.assertEqual(deliver(actions=EXPANDED,state=START-facts('lift_ok'))[-1]['steps'],['rear','drop'])
        self.assertEqual(deliver(state=START-facts('rear_ok'))[-1]['forecast'],inf)
        self.assertEqual(plan(GOAL)[:2],((),0))

    def test_preconditions_and_conflicts(self):
        with self.assertRaises(ValueError):
            ACTIONS[0].apply(START)
        self.assertIsNone(ACTIONS[0].regress(facts('delivered loaded')))
        self.assertEqual(plan(START,goal=facts('delivered loaded'))[1],inf)

if __name__=='__main__':unittest.main()
