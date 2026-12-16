"""Original struck-string sound for the doorway experiment, stereo, sampled at 48 kHz."""
from math import pi
import numpy as np
from scipy.signal import butter, sosfilt
from portal098 import path, approach

RATE = 48000
PER_FRAME = RATE//60


def key(hz=261.6256, frames=66):
    """Slightly stretched partials with a soft impact, no recordings or song samples."""
    if not 100<=hz<=1100 or not isinstance(frames,int) or frames<9:
        raise ValueError("Outside the register or duration of this demonstration")
    t=np.arange(frames*PER_FRAME)/RATE
    result=np.zeros_like(t)
    for n,g in enumerate((1.,.77,.38,.45,.31,.27,.20,.25,.16,.11,.08,.10,.07,.05,.06,.04),1):
        f=hz*n*(1+.00015*n*n)**.5
        if f>=RATE*.43:
            break
        w=2*pi*f*t
        result+=g*np.exp(-t*(3.15+.37*n))*(np.sin(w)+.46*np.sin(1.0013*w))
    result+=.063*np.random.default_rng(98).normal(size=len(t))*np.exp(-t*92)
    result*=(1-np.exp(-t*330))
    end=PER_FRAME*4
    result[-end:]*=np.cos(np.linspace(0,pi/2,end))**2
    return .37*result/max(abs(result))


def play(mode,hz=261.6256,frames=66,u=0.):
    dry=key(hz,frames)
    route=path(approach(u))
    if mode=='direct':
        gains=(.5**.5,)*2
    elif mode in ('quiet','muffled'):
        gains=(.46*.5**.5,)*2
    elif mode=='door':
        gains=route.stereo()
    else:
        raise ValueError('Unknown comparison')
    if mode in ('muffled','door'):
        cutoff=path().cutoff if mode=='muffled' else route.cutoff
        dry=sosfilt(butter(2,cutoff,btype='lowpass',fs=RATE,output='sos'),dry)
    out=dry[:,None]*np.array(gains)[None,:]
    if not np.isfinite(out).all() or np.max(abs(out))>=.6:
        raise ValueError("Check levels before mixing")
    return out.astype(np.float32)
