"""A small executable example of planning backwards from a delivery.
Costs are fictional. The robot updates beliefs only after observing the warehouse.
"""
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from math import inf

def facts(words):
    return frozenset(words.split())

@dataclass(frozen=True)
class Action:
    name: str
    cost: int
    needs: frozenset
    adds: frozenset
    removes: frozenset

    def apply(self, state):
        if not self.needs <= state:
            raise ValueError((self.name, self.needs - state))
        return (state - self.removes) | self.adds

    def regress(self, goal):
        if not self.adds & goal or self.removes & goal:
            return None
        return self.needs | (goal - self.adds)

def action(name, cost, needs, adds, removes=''):
    return Action(name, cost, facts(needs), facts(adds), facts(removes))

GOAL=facts('delivered')
START=facts('outside loaded front_ok switch_ok side_fits rear_ok lift_ok')
ACTIONS=(
    action('drop',1,'inside loaded','delivered','loaded'),
    action('enter_front',2,'outside front_open','inside','outside'),
    action('enter_side',5,'outside shutter_up side_fits','inside','outside'),
    action('rear',8,'outside rear_ok','inside','outside'),
    action('open_front',2,'outside front_ok','front_open'),
    action('press',1,'outside switch_ok','shutter_up'),
)
LOWER=action('lower',1,'outside loaded lift_ok shutter_up','side_fits lowered')
EXPANDED=ACTIONS+(LOWER,)

def plan(state, actions=ACTIONS, goal=GOAL):
    """Reverse A*. Any missing fact needs at least its cheapest producer.
    Use a maximum, as one action might achieve multiple facts.
    """
    costs={}
    for act in actions:
        for fact in act.adds:
            costs[fact]=min(costs.get(fact,inf),act.cost)

    def estimate(wanted):
        return max((costs.get(f,inf) for f in wanted-state),default=0)

    order=count()
    queue=[(estimate(goal),next(order),0,goal,())]
    best={goal:0}
    trace=[]
    while queue:
        total,_,spent,wanted,steps=heappop(queue)
        if spent!=best[wanted] or total==inf:
            continue
        trace.append((sorted(wanted-state),spent,total-spent,[a.name for a in steps]))
        if wanted<=state:
            return steps,spent,trace
        for act in actions:
            before=act.regress(wanted)
            if before is None:
                continue
            candidate=spent+act.cost
            if candidate>=best.get(before,inf):
                continue
            best[before]=candidate
            heappush(queue,(candidate+estimate(before),next(order),candidate,before,(act,)+steps))
    return None,inf,trace

@dataclass(frozen=True)
class Warehouse:
    unlocked: bool=False
    shutter: int=120
    high: int=160
    low: int=100

    def clear(self,state):
        return self.shutter >= (self.low if 'lowered' in state else self.high)

    def execute(self,act,state):
        predicted=act.apply(state)
        # Two observations, no hardcoded choice of what to try next.
        if act.name=='open_front' and not self.unlocked:
            return state - facts('front_ok'), 'locked'
        if act.name=='press' and not self.clear(predicted):
            return predicted - facts('side_fits'), 'low_opening'
        if act.name=='lower' and not self.clear(predicted):
            return predicted - facts('side_fits lift_ok'), 'too_tall'
        if act.name=='enter_side' and not self.clear(state):
            return state - facts('side_fits'), 'too_tall'
        return predicted, 'ok'

def deliver(warehouse=Warehouse(),actions=ACTIONS,state=START):
    """Conditional plans are re-evaluated only when an observation differs."""
    history=[]
    spent=0
    while not GOAL<=state:
        steps,forecast,trace=plan(state,actions)
        row=dict(state=sorted(state),forecast=forecast,steps=[],trace=trace,actions=[],spent=spent)
        history.append(row)
        if not steps:
            break
        row['steps']=[a.name for a in steps]
        for a in steps:
            state,result=warehouse.execute(a,state)
            spent+=a.cost
            row['actions'].append(dict(name=a.name,event=result,state=sorted(state),spent=spent))
            if result!='ok':
                break
        if len(history)>len(actions)+1:
            raise RuntimeError('Repeated action without new information')
    return history
