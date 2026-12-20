"""Line phase 0..60 drives one exact 60 Hz trial at a time."""
import catch139 as m

MODEL=m.report()
CUES=tuple((i,i+1,i+2) for i in range(3,54,3))
VIEWS={i:v for v,group in enumerate(CUES,1) for i in group}
# Resetting the experiment or freezing a decision is intentional.
SPANS={3:(18,28),4:(28,30),5:(30,33),12:(0,0),13:(0,28),14:(28,29),
       24:(28,29),25:(29,30),39:(21,27),40:(27,28),41:(28,34),
       42:(21,27),43:(27,28),44:(28,35),45:(21,28),46:(28,29),
       47:(29,35),48:(25,28),49:(28,29),50:(29,30),51:(28,30)}
# At the switch use a real pair of different inputs, never an interpolated hit.
SWITCH=(7,10,16,19,22,26,28,34,35,37,53)
KEYS=tuple((i,60) for i in VIEWS if i not in (7,12,19,22,24,27,30,36,39,42,45))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Use an experimental line and an integer phase in 0..60')
    v=VIEWS[i]
    a,b=SPANS.get(i,(30,30))
    t=a+((b-a)*min(42,max(0,tick-9))+21)//42
    def after(n):
        return i>n or i==n and tick>=24
    # View 1 is an uninterrupted front view. In plan view +Z is right.
    # The other catch shots pair the game-facing camera with a witness view.
    plan=v==3 or i in (12,13,21,22)
    jump=13<=v<=16
    trial=('arrow' if v==3 and after(10) or v==7 and not after(22) else
           'aimed' if v==4 else 'edge' if v==5 else
           'help' if v==8 and after(26) or v==11 and not after(34) or v==17 and after(53) else
           'lateral' if i==29 else 'side' if v==9 else
           'far' if v==10 else 'hidden' if v==11 else
           'outside' if i==38 else 'limit' if v==12 else 'strict')
    x,z,angle,helped,block,arrow,slide=m.CASES[trial]
    # Visible latency comparison uses two independent, synchronized mechanisms.
    mode={13:1,14:2,15:3,16:4}.get(v,0)
    measure=(1 if v==2 and after(7) or v==6 or v==17 and i>=52 else
             2 if v==5 and after(16) else 3 if v in (10,12) else 0)
    judge=(v==3 and i==11 or i==14 and t>=29 or i==17 or v==8 and after(26)
           or v==9 and after(28) or i==32 or v==11 and after(35)
           or v==12 and after(37) or v==17 and i>=52)
    return dict(id=i,tick=tick,view=v,clock=t,mode=mode,
                trial=-1 if jump else tuple(m.CASES).index(trial),
                x=0 if jump else x,z=0 if jump else z,slide=slide,
                side=int(angle=='side'),helped=int(helped),board=int(block),
                plan=int(plan),arrow=int(arrow and plan),
                measure=measure,rangeBand=int(25<=i<=29),accent=int(v==6 and after(19)),
                ray=int(v==11 and after(35)),judge=int(judge))


def poses():
    out=[]
    for i in VIEWS:
        samples={0,30,60}
        if i in SWITCH:
            samples.update((23,24))
        if i in SPANS:
            # Include the exact moments immediately before and after contact,
            # button press, storage, launch and the end of the tray movement.
            seen={pose(i,t)['clock'] for t in samples}
            for t in range(61):
                clock=pose(i,t)['clock']
                if clock in (10,20,26,27,28,29,30,31,32) and clock not in seen:
                    samples.add(t)
                    seen.add(clock)
        out.extend(pose(i,t) for t in sorted(samples))
    return out
