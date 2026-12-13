"""A reproducible tag decision for an educational model. No game server values are inferred."""
from fractions import Fraction as F

def test_view(view_ms=100, request_ms=50, origin_ms=0, retention_ms=200):
    """Server position increases four metres per second. The tagger stays still at zero."""
    assert min(view_ms,request_ms,retention_ms)>=0
    caught=lambda x:abs(x)<=F(3,10)
    now_ms=origin_ms+view_ms+request_ms
    history={k:F(4*k,1000) for k in range((now_ms-retention_ms+9)//10*10,now_ms+1,10)}
    def sample(t):
        k=t//10*10
        if k not in history:return None
        if t==k:return history[k]
        if k+10 not in history:return None
        return history[k]+(history[k+10]-history[k])*F(t-k,10)
    earlier=sample(origin_ms)
    current=F(4*now_ms,1000)
    return dict(eventMs=origin_ms+view_ms,arrivalMs=now_ms,
                displayed=4*origin_ms/1000,serverOnInput=4*(origin_ms+view_ms)/1000,
                runnerOnInput=4*(origin_ms+view_ms+50)/1000,
                now=float(current),atArrival=caught(current),
                fromHistory=None if earlier is None else caught(earlier),
                currentPreserved=F(4*now_ms,1000)==current)

def verify_tag():
    a=test_view()
    assert (a['displayed'],a['serverOnInput'],a['runnerOnInput'],a['now'])==(0,.4,.6,.6)
    assert a['fromHistory'] and not a['atArrival']
    for t,want in [(0,True),(75,True),(76,False)]:
        r=test_view(0,0,t)
        assert r['atArrival']==want
        r=test_view(100,50,t)
        assert r['fromHistory']==want
    assert test_view(0,0)['atArrival']==test_view(0,0)['fromHistory']
    assert test_view(retention_ms=149)['fromHistory'] is None
    assert test_view(retention_ms=150)['fromHistory'] is True
    assert test_view(100,50,100)['fromHistory'] is False
    return [a,test_view(0,0),test_view(100,50,75),test_view(100,50,76),test_view(retention_ms=149)]

if __name__=='__main__':
    print(verify_tag())
