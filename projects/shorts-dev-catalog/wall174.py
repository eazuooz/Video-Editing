"""Toy courier course. Distances in metres. Discrete commands, ballistic motion at 60 Hz."""
from functools import lru_cache

HZ=60
R=.30
G=12.
JUMP=6.
SPEED=4.
SLIDE=1.2
WIDTH=3.
EXIT=3.70
CASES=('low','high','pulse','drop','ground','slip','once','twice','retry')


def gate(case,tick):
    # Run at a slab with the same pulse and jump controls throughout.
    elapsed=tick/HZ
    wall=.60 if case=='low' else 1.90
    pulse=case=='pulse' and tick>=12
    left=2.0
    top=max(0,wall-max(0,tick-12)*.11) if pulse else wall
    raw=elapsed*SPEED
    h=max(0,JUMP*elapsed-.5*G*elapsed**2)
    blocked=top>h and left-R<=raw<=left+.4+R
    x=min(raw,4.)
    if case=='high' and raw>=left-R:
        blocked=True
        x=left-R
    return dict(x=x,y=h,height=top,blocked=blocked,pulse=pulse,exit=x>=3.1)


@lru_cache(maxsize=8)
def shaft(case):
    x,y=R,0.
    vx,vy=SPEED,JUMP
    if case=='drop':
        x,y=WIDTH-R,EXIT-.1
        vx,vy=0.,0.
    kicks={'once':(46,), 'twice':(46,92), 'retry':(193,239)}.get(case,())
    history=[]
    for tick in range(289):
        edge=1 if x==WIDTH-R else -1 if x==R else 0
        stuck=(edge!=0 and 0<y<EXIT and vy<=0)
        if tick in kicks:
            if not stuck:
                raise AssertionError('Kick requires wall contact')
            vx,vy=-edge*SPEED,JUMP
        if case=='retry' and 108<=tick<144:
            vx=-SPEED
        if case=='retry' and tick==144:
            vx=0
            x=R
        if case=='retry' and tick==147:
            if y!=0:
                raise AssertionError('Jump requires landing')
            vx,vy=SPEED,JUMP
        on_top=y==EXIT and x>=WIDTH-R
        sliding=stuck and tick not in kicks and case!='ground'
        if sliding:
            vy=max(vy-G/HZ,-SLIDE)
        if on_top and x>=WIDTH+.86:
            vx=0.
        history.append((x,y,vx,vy,sliding,edge,tick in kicks,on_top))
        if on_top:
            x=min(WIDTH+.86,x+SPEED/HZ)
            continue
        if y==0 and vy==0:
            x=max(R,x+vx/HZ)
            continue
        x+=vx/HZ
        if sliding:
            y+=vy/HZ
        else:
            y+=vy/HZ-.5*G/HZ**2
            vy-=G/HZ
        if x<=R+1e-8:
            x=R
            vx=0
        if x>=WIDTH-R-1e-8 and y<EXIT:
            if history[-1][1]>=EXIT and vy<0:
                y=EXIT
                vy=0
            else:
                x=WIDTH-R
                vx=0
        if y<=1e-8:
            y=0
            vx=vy=0
    return tuple(history)


def frame(case,tick):
    if case not in CASES or type(tick) is not int or not 0<=tick<=288:
        raise ValueError('Unknown scene or time')
    if case in ('low','high','pulse'):
        result=gate(case,tick)
    else:
        x,y,vx,vy,slide,side,kick,reached=shaft(case)[tick]
        result=dict(x=x,y=y,vx=vx,vy=vy,sliding=slide,side=side,kick=kick,exit=reached)
    return {k:(round(v,6) if type(v) is float else v) for k,v in result.items()}


def report():
    result={}
    for case in CASES:
        frames=[frame(case,t) for t in range(289)]
        first=lambda k:next((t for t,f in enumerate(frames) if f.get(k)),None)
        result[case]=dict(peak=max(f['y'] for f in frames),exit=first('exit'),
                          wallSlide=first('sliding'),blocked=first('blocked'),
                          land=next((t for t,f in enumerate(frames) if t and f['y']==0),None),
                          kicks=[t for t,f in enumerate(frames) if f.get('kick')])
    return dict(hz=HZ,apex=JUMP**2/(2*G),ledge=EXIT,cases=result)
