"""Independent 60 Hz comparisons for the tutorial. Distance units are metres."""
from dataclasses import dataclass

RATE = 60
SPEED = 4
FIRST = 4
START = 0
CHECKPOINT = 2
AIR = 48
COOLDOWN = 12
HEIGHT = .70
LEAD = 12


def remaining(reduction, losses=2):
    """Our 100-point gauge and 50-point examples use no game-specific rounding."""
    if not 0 <= reduction <= 100 or losses < 0:
        raise ValueError((reduction, losses))
    return max(0, 100 - losses * 50 * (100 - reduction) / 100)


def runners(frame, mode):
    """Measure both runners from the same starting positions and time."""
    if frame<0 or mode not in ('fixed', 'catch', 'excess'):
        raise ValueError((frame,mode))
    t=frame/RATE
    front=6+SPEED*t
    # Keep a two metre margin when the mild bonus wears off.
    extra={'fixed':0, 'catch':min(4,2*t), 'excess':3*t}[mode]
    return front, SPEED*t+extra


@dataclass(frozen=True)
class Step:
    frame: int
    x: float
    y: float
    airborne: bool
    commands: int
    jumped: int
    cleared: int
    blocked: int
    ready: bool


def race(failures, assistance=True, checkpoint=False):
    """Attempt the same jump 12 frames before each crossing. Stop on a missed jump."""
    if not isinstance(failures,int) or failures<0:
        raise ValueError(failures)
    origin=CHECKPOINT if checkpoint else START
    second=FIRST+(5 if assistance and failures>=2 else 3)
    marks=[(metres-origin)*RATE//SPEED for metres in (FIRST,second)]
    last=-AIR-COOLDOWN
    commands=jumped=cleared=blocked=0
    trajectory=[]
    for frame in range(marks[-1]+AIR+1):
        if frame+LEAD in marks:
            commands+=1
            if frame-last>=AIR+COOLDOWN:
                jumped+=1
                last=frame
        phase=(frame-last)/AIR
        y=4*phase*(1-phase)*1.4 if 0<phase<1 else 0.
        if frame in marks:
            if y>HEIGHT:
                cleared+=1
            else:
                blocked=marks.index(frame)+1
        trajectory.append(Step(frame,origin+frame*SPEED/RATE,y,y>0,commands,
                               jumped,cleared,blocked,frame-last>=AIR+COOLDOWN))
        if blocked:
            break
    return trajectory
