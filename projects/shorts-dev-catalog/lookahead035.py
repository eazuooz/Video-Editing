"""An independent, constant-width camera track. Units are metres and 60 Hz ticks."""
from fractions import Fraction
from math import cos, pi

FPS=60
HALF=6
EDGE=24
CONE=18

def lead(speed):
    return min(3,abs(speed)*.5)

def track(speed,offset):
    return [(k,speed*k/FPS,speed*k/FPS+offset) for k in range(5*FPS+1)]

def first_contact(samples):
    return next(k for k,x,cam in samples if cam+HALF>=CONE)

def reversal(wait):
    # The rider briefly backs up half a metre, recovers, then backs up for real.
    facing=1
    x=Fraction()
    moved=Fraction()
    a=[]
    for frame in range(181):
        direction=1 if frame<=30 or 35<frame<=65 else -1
        x+=Fraction(direction,10)
        moved=moved+Fraction(1,10) if direction!=facing else Fraction()
        if direction!=facing and moved>=wait:
            facing=direction
            moved=Fraction()
        a.append((frame,round(float(x),3),facing))
    return a

def hidden(x,entered):
    # A one-way reveal in this test, never a claim about an existing game's camera code.
    return x if entered else min(x,EDGE-HALF)
def crossing(frames=48):
    for i in range(frames+1):
        yield EDGE-HALF+HALF*(1-cos(pi*i/frames))/2

def assess():
    result={}
    for speed in (3,6,9):
        fixed=track(speed,0)
        early=track(speed,lead(speed))
        assert [x for _,x,_ in fixed]==[x for _,x,_ in early]
        t1,t2=first_contact(fixed),first_contact(early)
        result[str(speed)]=dict(metresAhead=lead(speed),centred=t1,offset=t2,extraFrames=t1-t2)
    assert [x['extraFrames'] for x in result.values()]==[30,30,20]
    assert result['6']==dict(metresAhead=3,centred=120,offset=90,extraFrames=30)
    def changes(seq):
        return [b[0] for a,b in zip(seq,seq[1:]) if a[2]!=b[2]]
    now,later=changes(reversal(0)),changes(reversal(1))
    assert now==[31,36,66] and later==[75]
    assert hidden(19,False)+HALF==EDGE and 19+HALF>EDGE
    blend=list(crossing())
    assert blend[0]==hidden(EDGE,False) and blend[-1]==hidden(EDGE,True)
    assert all(a<b for a,b in zip(blend,blend[1:]))
    # With the camera centred on the gate, neither hazard leaves the comparison frame.
    hazards=(15,21)
    fixed=18
    assert all(abs(h-fixed)<HALF for h in hazards)
    assert [min(x+3,EDGE-HALF) for x in (15,18,21)]==[18]*3
    return dict(fps=FPS,width=2*HALF,obstacle=CONE,rides=result,instantSwitches=now,
                oneMetreSwitches=later,door=EDGE,holdCentre=EDGE-HALF,
                revealTicks=len(blend)-1,obstaclePair=hazards,worldStop=EDGE)
if __name__=='__main__':print(assess())
