"""CPU checks for the pond shader. World units are metres, y is up."""
from math import sin, cos, exp, pi, hypot, isfinite
from puddle064 import height


def normal(x,z,t):
    r=hypot(x,z)
    if t<=0 or r<1e-6:
        return (0.,1.,0.)
    d=r-1.2*t
    wave=2*pi/.31
    amp=.055*min(1.,t*20)*exp(-18*d*d-1.35*t)
    slope=amp*(wave*cos(wave*d)-36*d*sin(wave*d))
    u=1/hypot(1,slope)
    return -u*x*slope/r,u,-u*z*slope/r


def diffuse(x,z,t,light):
    length=hypot(*light)
    if len(light)!=3 or not isfinite(length) or not length:
        raise ValueError('expected a direction')
    return min(1.,max(0.,sum(a*b for a,b in zip(light,normal(x,z,t)))/length))


def gridpoint(i,j,steps,extent,t):
    if not (0<=i<=steps and 0<=j<=steps and steps>0 and extent>0):
        raise ValueError('outside mesh')
    x=(2*i/steps-1)*extent
    z=(2*j/steps-1)*extent
    return x,height(x,z,t),z


def geometry(steps):
    if type(steps) is not int or not 2<=steps<=256:
        raise ValueError('invalid subdivision')
    for j in range(steps):
        for i in range(steps):
            a=j*(steps+1)+i
            b=a+steps+1
            yield a,b,a+1
            yield a+1,b,b+1
