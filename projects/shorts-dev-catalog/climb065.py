"""Side-on analytic motion bound to the selected tourist's own arm/leg lengths."""
from math import dist, cos, sin, atan2, pi, sqrt
from functools import lru_cache
from ladder065 import smooth, two_bones
from decisions import P, sha, read

GRIP=1.10
PALM=.09
BOOT=.125

@lru_cache(None)
def lengths(side):
    f=P/'trials/065-rig-selection.json'
    assert sha(f)=='b075841c8f430b6046796dc4c1a3ce249fe7ef332a8d2c1b1a309c20385fa21f'
    bind=read(f)['rig']['bind']
    def joint(key):
        return bind[key+'.'+side]
    def bone(a,b):
        return dist(joint(a),joint(b))
    shoulder=joint('upper_arm')
    hip=joint('thigh')
    spine=dist(shoulder[1:],hip[1:])
    return (bone('upper_arm','forearm'),bone('forearm','hand'),
            bone('thigh','shin'),bone('shin','foot'),spine)


def wrist_path(u,gap,size,mode):
    rise=smooth(u)
    high=GRIP+.60*size*rise
    weight={'none':0.,'snap':float(u==1.),'blend':rise}[mode]
    return (-(PALM+.11*16*u*u*(u-1)**2)*size,high+weight*(2*gap-.60*size))


def chain(pose):
    return [*pose.root,*pose.hinge,*pose.end]


def stand(u,gap=.34,size=1.,mode='blend',body=0.,short=False):
    if not (0<=u<=1 and .30<=gap<=.34 and .76<=size<=1 and 0<=body<=.11):
        raise ValueError('outside study')
    if not short and (size<.88 or size<1. and gap>.30):
        raise ValueError('shorter reach requires a higher foothold')
    if short and u!=1:
        raise ValueError('the high support is for the reach comparison')
    # Near hand rises two rungs. Far hand stays on the rung in between.
    # A small body raising itself starts with both feet already supported on the high rung.
    phase=smooth(u)
    arms=[];legs=[]
    for near,side in [(True,'R'),(False,'L')]:
        a,b,c,d,torso=lengths(side)
        shoulder=(-.30*size,GRIP+(.02+.36*phase)*size+body)
        hip=(shoulder[0]-.24*size,shoulder[1]-sqrt(torso**2-.24**2)*size)
        wrist=wrist_path(u,gap,size,mode) if near else (-PALM*size,GRIP+gap)
        swing=16*u*u*(1-u)**2 if near and not short else 0.
        rung=(-3+2*phase if near else -2) if not short else -1
        ankle=(-(BOOT+.12*swing)*size,GRIP+gap*rung+.075*size)
        arm=two_bones(shoulder,wrist,a*size,b*size,-1)
        leg=two_bones(hip,ankle,c*size,d*size,1)
        if not near:assert arm.miss<1e-7
        assert leg.miss<1e-7
        arms.append(arm);legs.append(leg)
    main=arms[0]
    other=two_bones(main.root,main.goal,lengths('R')[0]*size,lengths('R')[1]*size,1)
    return dict(nearArm=chain(main),farArm=chain(arms[1]),nearLeg=chain(legs[0]),farLeg=chain(legs[1]),
                otherElbow=list(other.hinge),goal=list(main.goal),miss=main.miss,
                grip=[main.end[0]+size*PALM,main.end[1]],gap=gap,size=size,
                target=GRIP+2*gap,body=body,progress=u)


def forward(start,end,t):
    """Rotate the two segments without assigning an end goal."""
    points=[start[:2]]
    for j in (0,2):
        def angle(s):return atan2(s[j+3]-s[j+1],s[j+2]-s[j])
        a,b=angle(start),angle(end)
        phi=a+((b-a+pi)%(2*pi)-pi)*smooth(t)
        length=dist(start[j:j+2],start[j+2:j+4])
        x,y=points[-1]
        points.append((x+cos(phi)*length,y+sin(phi)*length))
    return [v for p in points for v in p]


def rotate_demo(t):
    if not 0<=t<=1:raise ValueError('fraction')
    final=stand(1.,mode='none')
    a,b,*_=lengths('R')
    start=chain(two_bones(final['nearArm'][:2],(-.24,1.57),a,b,-1))
    final['nearArm']=forward(start,final['nearArm'],t)
    wrist=final['nearArm'][4:]
    final.update(goal=wrist,grip=[wrist[0]+PALM,wrist[1]],miss=0.)
    return final


def solve_demo(t):
    if not 0<=t<=1:raise ValueError('fraction')
    final=stand(1.,mode='blend')
    a,b,*_=lengths('R')
    pivot=final['nearArm'][:2]
    wrist=(-PALM,GRIP+.60+.08*smooth(t))
    final['nearArm']=chain(two_bones(pivot,wrist,a,b,-1))
    final.update(grip=[0.,wrist[1]])
    return final


def slide(phase):
    """Descend one pair of rungs, transfer each hand to a rail, unweight the boots, land."""
    if not 0<=phase<=4:
        raise ValueError('phase')
    def ramp(at):
        return smooth(min(1.,max(0.,at)))
    result=stand(max(0.,1-phase))
    lift=3*.34
    release=ramp(phase-2.)
    drop=ramp(phase-3.)
    result.update(rails=[],lift=lift,landing=drop==1.)
    for near,side,tag in [(True,'R','near'),(False,'L','far')]:
        a,b,c,d,torso=lengths(side)
        arm=result[tag+'Arm'];leg=result[tag+'Leg']
        transfer=ramp((phase-1)*2-(0 if near else 1))
        lateral=(.30-(.170928 if near else .171173))*transfer
        fall=.985*drop
        root=(arm[0],arm[1]+lift-fall)
        gripY=arm[5]+lift-fall+(.17 if near else -.08)*transfer
        # Ease the palm clear of the bar before wrapping the rail.
        gripX=arm[4]-.075*4*transfer*(1-transfer)
        dx=gripX-root[0]
        distance=sqrt(dx*dx+lateral*lateral)
        pose=two_bones((0.,root[1]),(distance,gripY),a,b,-1)
        assert pose.miss<1e-7
        ratio=pose.hinge[0]/distance
        result[tag+'Arm']=[*root,root[0]+ratio*dx,pose.hinge[1],gripX,gripY]
        result['rails'].extend((lateral*ratio,lateral))
        pivot=(leg[0],leg[1]+lift-fall)
        startY=leg[5]+lift
        ankle=(leg[4]*(1-release)-.255*release,startY*(1-release)+(1.060-fall)*release)
        pose=two_bones(pivot,ankle,c,d,1)
        assert pose.miss<1e-7
        result[tag+'Leg']=chain(pose)
    result['goal']=result['nearArm'][4:]
    result['grip']=[result['goal'][0]+PALM,result['goal'][1]]
    result['target']=GRIP+lift
    result['otherElbow']=result['nearArm'][2:4]
    return result
