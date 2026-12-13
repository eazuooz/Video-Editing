"""Independent analytical projection in tray space. Compare with native Unity traces."""
from math import cos,sin,pi,radians,dist
from score043 import pose,span
def anchors(s):
    i=s['id']
    a,b,q,p,w=[s[k]*.0001 for k in ('x0','y0','x1','y1','local')]
    overhead=i>=25
    width=16.8 if overhead else 13.6
    def marker(x):
        dx=dz=h=0
        def wave(amplitude,length,angle,phase):
            nonlocal dx,dz,h
            u,v=cos(radians(angle)),sin(radians(angle))
            t=2*pi*(x*u/length-phase)
            h+=amplitude*cos(t)
            dx-=amplitude*q*u*sin(t)
            dz-=amplitude*q*v*sin(t)
        if not overhead:
            wave(1 if 8<=i<=14 else w,6,0,a)
            if 8<=i<=14:wave(w,3.8,0,b)
        elif i<=32:
            wave(.64,4.6,0,a)
            wave(.48*w,4.6,90,b)
        else:
            wave(.64,4.6,0,a)
            wave(.48,4.6-.81*w,90-29*w,1.25*a)
            wave(.27*w,2.91,-34,.137+1.55*a)
            wave(.17*w,2.15,119,.513+1.91*a)
        pitch=radians(p)
        focus=0 if overhead else max(0,(p-7)/23)*3.4
        return [540+1080/width*(x+dx),540-1080/width*((h+.12)*cos(pitch)+(dz-focus)*sin(pitch))]
    return marker(0)+marker(2)
def sample(i,t=1):
    return anchors(pose(i,round(span(i)[1]*t)))
def measurements():
    def height(i):
        return round((540-sample(i)[1])*13.6/(1080*cos(radians(7)))-.12,5)
    def spread(i):return round(sample(i)[2]-sample(i)[0],3)
    return dict(rise=[height(i) for i in (9,10,11,12,13)],dotsBefore=spread(19),dotsAfter=spread(22),
                orbit=[sample(23,j/4)[:2] for j in range(5)],grid=sample(32),mixed=sample(34,0))
