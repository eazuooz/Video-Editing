"""Controlled listening examples for 034. All sounds are synthetic, with one variable per comparison."""
from math import pi
import numpy as np

RATE=48000
C=343.
CAR_SPEED=28.
CARRIER=440.

def clock(seconds):
    return np.arange(round(seconds*RATE))/RATE

def step():
    # The heel lands first. The toe makes a shorter, brighter contact.
    t=clock(.4)
    rng=np.random.default_rng(34)
    def hit(offset,decay):
        x=np.maximum(t-offset,0)
        return (1-np.exp(-x*1500))*np.exp(-x/decay)
    noise=rng.standard_normal(len(t))
    heel=muffled(noise,310)*hit(0,.046)+.105*np.sin(2*pi*(126-165*t)*t)*hit(0,.032)
    sole=muffled(noise,550)*hit(.069,.054)
    tread=(muffled(noise,6200)-muffled(noise,1700))*hit(.066,.040)
    return 1.48*heel+.62*sole+.22*tread

def muffled(x,hz):
    # Demonstration EQ only. Neither this cutoff nor this speed is a game measurement.
    decay=np.exp(-2*pi*hz/RATE)
    impulse=(1-decay)*decay**np.arange(400)
    return np.convolve(x,impulse)[:len(x)]

def pitch(speed):
    assert abs(speed)<C
    return CARRIER*C/(C-speed)

def car(speed):
    t=clock(.75)
    ramp=np.minimum(1,np.minimum(t,t[-1]-t)*32)
    return .13*np.sin(2*pi*pitch(speed)*t)*ramp

def reflections(dry,retention):
    # Same positions and arrival times, different reflection amplitudes.
    taps=np.array([.024,.039,.056,.084,.118,.179,.238,.301,.392,.528,.628])
    y=np.zeros(RATE*6//5)
    y[:len(dry)]=dry
    for j,delay in enumerate(taps):
        first=round(delay*RATE)
        y[first:first+len(dry)]+=dry*.40*retention**(j+1)
    # Add a diffuse tail after the early reflections. The same noise impulse drives both rooms.
    t=clock(.82)
    ir=np.random.default_rng(340).standard_normal(len(t))*.016
    ir*=np.clip((t-.045)/.03,0,1)*np.exp(-t*3)*retention**(t*14)
    n=1<<(len(ir)+len(dry)-2).bit_length()
    y+=np.fft.irfft(np.fft.rfft(dry,n)*np.fft.rfft(ir,n),n)[:len(y)]
    y[:round(.024*RATE)]=dry[:round(.024*RATE)]
    return y

def examples():
    x=step()
    return dict(near=x,quiet=x*.4,distant=muffled(x*.4,880),
                coming=car(CAR_SPEED),still=car(0),going=car(-CAR_SPEED),
                hard=reflections(x,.87),soft=reflections(x,.29),
                open=x,screen=muffled(x,480)*.45)

def test():
    x=examples()
    assert all(np.isfinite(y).all() and max(abs(y))<.9 for y in x.values())
    def level_ratio(y):
        z=abs(np.fft.rfft(y))**2
        hz=np.fft.rfftfreq(len(y),1/RATE)
        return 10*np.log10(z[hz>=1800].sum()/z[hz<500].sum())
    ratios={name:round(float(level_ratio(x[name])),3)
            for name in ('near','quiet','distant','open','screen')}
    assert ratios['near']==ratios['quiet']==ratios['open']
    assert ratios['quiet']-ratios['distant']>6
    assert ratios['open']-ratios['screen']>10
    peaks=[]
    for name,v in [('coming',CAR_SPEED),('still',0.),('going',-CAR_SPEED)]:
        measured=int(np.argmax(abs(np.fft.rfft(x[name],RATE))))
        assert abs(measured-pitch(v))<=.5
        peaks.append(measured)
    assert peaks[0]>peaks[1]>peaks[2]
    n=round(.024*RATE)
    assert np.array_equal(x['hard'][:n],x['soft'][:n])
    energy=[float(np.sum(x[k][RATE//4:]**2)) for k in ('hard','soft')]
    assert energy[0]>energy[1]*10
    assert np.array_equal(x['hard'],reflections(step(),.87))
    return dict(highOverLowDb=ratios,measuredHz=peaks,firstReflectionSamples=n,
                tailEnergy=energy,rate=RATE,measuredInGame=False)

if __name__=='__main__':print(test())
