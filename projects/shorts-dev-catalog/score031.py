"""World-space key poses for the four dot product demonstrations, before speech timing."""
from math import sin, cos, radians, hypot, isclose, atan, degrees, asinh
from dot031 import fov, light, ray, similarity, passage

def path_length(radius):
    # Exact length of the visitor's outward spiral from (1,0), not its straight chord.
    k=radians(70)/4.
    def integral(r):
        return (r*hypot(1,k*r)+asinh(k*r)/k)/2
    return integral(radius)-integral(1.)

def pose(i,t):
    assert i in ids and 0<=t<=1
    view=1 if i<10 else 2 if i<21 else 3 if i<29 else 4
    # +X is forward on the floor. In the last study it is the local normal of the probe.
    angle=0.
    radius=1.
    wall=0.
    weight=1.
    face=0.
    steps=0.
    if view==1:
        angle={4:0.,5:60*t,6:60.,7:90*t,8:90+90*t,9:180-120*t}[i]
    if view==2:
        # Compare a nearby visitor on the axis with a distant one outside the sector.
        if i==12:
            angle=70*t
            radius=1+4*t
            face=angle+degrees(atan(radians(70)*radius/4))
            steps=path_length(radius)
        if 13<=i<=15:
            radius=5.
            angle=70. if i!=15 else 70*(1-t)
            face=angle-90 if i==15 else angle+degrees(atan(radians(70)*radius/4))
            steps=path_length(radius)+radians(70.-angle)*radius
        if 16<=i<=20:
            radius=5.
            angle={16:60*t,17:60.,18:60+6*t,19:66-26*min(1.,t*2.5),20:40.}[i]
            face=angle+90 if i!=19 else angle-90
            steps=path_length(5)+radians(70+(angle if i!=19 else 132-angle))*radius
        if i==19:
            wall=max(0.,min(1.,(t-.5)*4))
        if i==20:
            wall=max(0.,1.-5*t)
            radius=5+1.7*min(1.,max(0.,(t-.25)*2))
            steps=path_length(5)+radians(162)*5+radius-5
            face=angle
        weight=0. if i<14 else t if i==14 else 1.
    if view==3:
        # Both crossings use the same facing direction. The return trip is a backstep.
        if i==23:pos=-1.9
        if i==24:pos=-1.9+.45*t
        if i==25:pos=-1.45
        if i==26:pos=-1.45+2.9*t
        if i==27:pos=1.45-2.9*t
        if i==28:
            pos=-1.45+1.45*(1-abs(2*t-1))
            face=180*min(1.,max(0.,(t-.45)*10))
        x,z=pos,0.
        steps=pos+1.9 if i!=28 or t<=.5 else 1.9-pos
    else:
        if view==4:
            angle={29:0.,30:0.,31:38*(1-t),32:0.,33:60*t,34:60.,35:60+60*t,36:120*(1-t)}[i]
        x,z=ray(angle,radius)
    return dict(id=i,t=round(t,7),view=view,x=x,z=z,angle=angle,radius=radius,wall=wall,
                weight=weight,face=face,step=(steps/1.28)%1)

ids=(*range(4,21),*range(23,37))
static={4,6,10,11,13,17,23,25,29,30,32,34}
def samples():
    return [pose(i,t) for i in ids for t in ([.5] if i in static else [0.,.25,.5,.75,1.])]

def verify():
    def point(r):return r['x'],r['z']
    def cone(i,t):
        r=pose(i,t)
        return fov(point(r),r['wall']>0)
    for i in ids:
        for t in range(101):
            r=pose(i,t/100)
            if r['view']==3:continue
            v=point(r)
            assert isclose(hypot(*v),r['radius'],abs_tol=1e-9)
            c=similarity((1.,0.),v)
            assert isclose(c,cos(radians(r['angle'])),abs_tol=1e-9)
            assert isclose(max(0,c),light(r['angle']),abs_tol=1e-9)
    for i in [12,15,16,18,19,20,24,26,27,28]:
        prior=pose(i,0)
        for j in range(1,101):
            current=pose(i,j/100)
            chord=hypot(current['x']-prior['x'],current['z']-prior['z'])
            phase=(current['step']-prior['step']+.5)%1-.5
            assert abs(chord-abs(phase)*1.28)<1e-5,(i,j,chord,phase)
            prior=current
    assert pose(11,.5)['x']<pose(13,.5)['x'] and cone(13,.5)=='angle'
    assert cone(17,1)=='visible' and cone(18,.01)=='angle'
    assert cone(19,.5)=='visible' and cone(19,1)=='wall'
    assert cone(20,.25)=='visible' and cone(20,1)=='range'
    events=[passage([point(pose(i,t/100))for t in range(101)])for i in range(23,29)]
    assert events==[[],[],[],['garden'],['hall'],[]]
    assert [round(light(pose(i,.5)['angle']),2) for i in (32,34,35)]==[1.,.5,0.]
    assert light(pose(35,1)['angle'])==0
    return dict(count=len(samples()),traces=len(ids)*101,gate=events,light=[1,.5,0])
if __name__=='__main__':print(verify())
