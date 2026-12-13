"""A teaching model at 60 Hz. No game constants are inferred from a recording."""
from fractions import Fraction as F

FPS = 60
G = F(20)
EDGE = (F(13,4), F(17,4))

def landing(x):
    if x < EDGE[0]:return 'short'
    if x > EDGE[1]:return 'long'
    return 'on'

def jump(speed, release=None, brake=None):
    """One jump from a level surface. Release and brake occur before the indexed step."""
    x = y = F(0)
    vx,vy = F(speed), F(8)
    track = [(x,y,vx,vy)]
    for frame in range(FPS*2):
        if release == frame and vy > 2:vy = F(2)
        if brake is not None and frame >= brake:vx = max(F(0),vx-F(12,FPS))
        vy -= G/FPS
        x += vx/FPS
        y += vy/FPS
        track.append((x,max(F(0),y),vx,vy))
        if y <= 0:return track
    raise ValueError('Jump did not land in the measurement window')

def roll(reverse):
    """Measure remaining movement until rest, ending the trace at the first stop."""
    x,vx = F(0),F(6)
    steps = [(x,vx)]
    while vx>0:
        vx=max(F(0),vx-F(24 if reverse else 9,FPS))
        x+=vx/FPS
        steps.append((x,vx))
    return steps

def report():
    slides=[roll(b) for b in (False,True)]
    experiments=[(4,None,None),(6,None,None),(6,None,26),(6,5,None),(6,32,None)]
    samples=[]
    for speed,release,brake in experiments:
        track=jump(speed,release,brake)
        distance=track[-1][0]
        samples.append(dict(v0=speed,release=release,brake=brake,
            airFrames=len(track)-1,apex=str(max(t[1]for t in track)),
            distance=str(distance),landing=landing(distance)))
    return dict(fps=FPS,stop=[str(s[-1][0])for s in slides],jumps=samples)
