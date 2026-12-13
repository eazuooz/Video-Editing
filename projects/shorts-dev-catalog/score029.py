"""Only independent mannequin geometry is animated. Unit increments are model units."""
from section029 import ease, pose
def shot(i,t):
    assert i in (*range(4,21),*range(24,30))
    t=round(min(1.,max(0.,float(t))),7)
    state=dict(id=i,t=t,view=0 if i<6 else 1 if i<9 else 2 if i<21 else 3 if i<28 else 4)
    if state['view'] in (2,4):
        state.update(pose(i,t))
    return state

def samples():
    return [shot(i,v) for i in (*range(4,21),*range(24,30)) for v in (0.,.5,1.)]
