"""A dancing cook. Measure the same pose in world units and on a small sprite canvas."""
import math

SIZE = 48
CYCLE = 120
SWATCH = {'mint': '2bcfba', 'berry': 'dd4060'}
LINKS = (('pelvis','neck'), ('neck','hat'),
         ('leftShoulder','leftElbow'), ('leftElbow','leftHand'),
         ('rightShoulder','rightElbow'), ('rightElbow','rightHand'),
         ('leftHip','leftKnee'), ('leftKnee','leftToe'),
         ('rightHip','rightKnee'), ('rightKnee','rightToe'))


def phase(tick, delayed=False):
    if type(tick)!=int or not 0<=tick<=120 or type(delayed)!=bool:
        raise ValueError('Use 0..120 and a timing preset')
    # Keep both poses. Let the cook prepare for 45 ticks and recover in 15.
    if not delayed:
        return float(tick)
    beat,local=divmod(tick,60)
    return 60*beat+(local*2/3 if local<=45 else 30+2*(local-45))


def joints(tick, delayed=False):
    a=math.pi*phase(tick,delayed)/60
    sway=math.sin(a)
    x=2*sway
    h=13+1.5*sway*sway
    p={'pelvis':(x,h,0.), 'neck':(x+2*sway,h+11,0.), 'hat':(x+2*sway,h+20,0.)}
    for sign,key in ((-1,'left'),(1,'right')):
        hip=x+2*sign,h,0.
        toe=6*sign,1.,0.
        # Equal length links. The knee bends toward the viewer. Both feet remain planted.
        bend=math.sqrt(7.8**2-(math.dist(hip,toe)/2)**2)
        knee=(hip[0]+toe[0])/2,(hip[1]+toe[1])/2,-bend
        shoulder=x+2*sway+sign*4,h+9,0.
        b=math.radians(-28+sign*68*sway)
        c=b+math.radians(48)
        elbow=shoulder[0]+sign*6*math.cos(b),shoulder[1]+6*math.sin(b),0.
        hand=elbow[0]+sign*6*math.cos(c),elbow[1]+6*math.sin(c),0.
        for part,v in zip(('Hip','Knee','Toe','Shoulder','Elbow','Hand'),
                          (hip,knee,toe,shoulder,elbow,hand)):
            p[key+part]=v
    return p


def pixel(point,yaw=0):
    if not all(map(math.isfinite,(*point,yaw))) or len(point)!=3:
        raise ValueError('Expected finite 3D coordinates')
    x,y,z=point
    a=math.radians(yaw)
    u,v=math.floor(24+x*math.cos(a)+z*math.sin(a)),math.floor(43-y)
    if min(u,v)<0 or max(u,v)>=SIZE:
        raise ValueError('Clipped sprite')
    return [u,v]


def sample(tick,apron='mint',delayed=False,yaw=0):
    if apron not in SWATCH:
        raise ValueError('Unknown costume')
    p=joints(tick,delayed)
    return dict(tick=tick,phase=phase(tick,delayed),joints={k:list(v) for k,v in p.items()},
                cells={k:pixel(v,yaw) for k,v in p.items()},apron=SWATCH[apron],yaw=yaw)


def cel(tick):
    phase(tick)
    return (tick%120)//10


def report():
    poses=[sample(t) for t in range(121)]
    delayed=[sample(t,delayed=True) for t in range(121)]
    def peak(seq):
        return max(range(61),key=lambda t:seq[t]['joints']['rightHand'][1])
    return dict(size=SIZE,rate=60,interval=10,images=12,duration=2,
                rightPeak=[peak(poses),peak(delayed)],feet=[poses[0]['cells'][k+'Toe'] for k in ('left','right')],
                sameRig=all(p['joints']==sample(p['tick'],'berry')['joints'] for p in poses),
                changedCells=sum(p['cells']!=q['cells'] for p,q in zip(poses,delayed)),
                rightHands=[p['cells']['rightHand'] for p in poses[:-1:10]],
                scope='The 48-square grid, dance, timing curve and apron swap are independent examples. No game frames exported by this calculation.')
